
from copy import deepcopy
from math import isfinite
from numbers import Integral, Real

from embeddings import ErroEmbedding

from rag import (
    TOTAL_FRAGMENTOS,
    recuperar_fragmentos
)

from rag_semantico import (
    recuperar_fragmentos_semanticos,
    validar_limite_similaridade
)


# Configuracoes do motor hibrido

PESO_SEMANTICO = 0.70
PESO_LEXICAL = 0.30

CONSTANTE_RRF = 60

LIMITE_SEMANTICO = 0.70


# Identificacao dos fragmentos

def identificar_fragmento(fragmento):

    return (
        fragmento["material"],
        fragmento["pagina"],
        fragmento["texto"]
    )


# Validacao dos parametros

def validar_configuracao(
    peso_semantico,
    peso_lexical,
    constante_rrf
):

    for peso in (
        peso_semantico,
        peso_lexical
    ):

        if (
            isinstance(peso, bool)
            or not isinstance(peso, Real)
            or not isfinite(peso)
            or peso < 0
        ):
            raise ValueError(
                "Peso invalido."
            )

    if peso_semantico + peso_lexical <= 0:
        raise ValueError(
            "A soma dos pesos deve ser positiva."
        )

    if (
        isinstance(constante_rrf, bool)
        or not isinstance(constante_rrf, Integral)
        or constante_rrf <= 0
    ):
        raise ValueError(
            "Constante RRF invalida."
        )


# Fusao ponderada dos rankings

def combinar_rankings(
    resultados_lexicais,
    resultados_semanticos,
    quantidade=TOTAL_FRAGMENTOS,
    peso_semantico=PESO_SEMANTICO,
    peso_lexical=PESO_LEXICAL,
    constante_rrf=CONSTANTE_RRF
):

    validar_configuracao(
        peso_semantico,
        peso_lexical,
        constante_rrf
    )

    if (
        isinstance(quantidade, bool)
        or not isinstance(quantidade, Integral)
    ):
        raise ValueError(
            "Quantidade invalida."
        )

    if quantidade <= 0:
        return []

    total_pesos = (
        peso_semantico + peso_lexical
    )

    registros = {}

    rankings = (
        (
            resultados_semanticos,
            peso_semantico / total_pesos,
            "semantico"
        ),
        (
            resultados_lexicais,
            peso_lexical / total_pesos,
            "lexical"
        )
    )

    for resultados, peso, origem in rankings:

        if peso == 0:
            continue

        vistos = set()

        for posicao, fragmento in enumerate(
            resultados,
            start=1
        ):

            chave = identificar_fragmento(
                fragmento
            )

            if chave in vistos:
                continue

            vistos.add(chave)

            if chave not in registros:

                registros[chave] = {
                    "fragmento": deepcopy(fragmento),
                    "pontuacao_rrf": 0.0,
                    "similaridade_semantica": None,
                    "similaridade_lexical": None
                }

            registro = registros[chave]

            registro["pontuacao_rrf"] += (
                peso / (constante_rrf + posicao)
            )

            campo = (
                "similaridade_semantica"
                if origem == "semantico"
                else "similaridade_lexical"
            )

            registro[campo] = fragmento.get(
                "similaridade"
            )

    ordenados = sorted(
        registros.values(),
        key=lambda item: item["pontuacao_rrf"],
        reverse=True
    )

    resultados = []

    for registro in ordenados[:quantidade]:

        fragmento = registro["fragmento"]

        fragmento["pontuacao_rrf"] = (
            registro["pontuacao_rrf"]
        )

        fragmento["similaridade_semantica"] = (
            registro["similaridade_semantica"]
        )

        fragmento["similaridade_lexical"] = (
            registro["similaridade_lexical"]
        )

        fragmento["motor"] = "hibrido"

        resultados.append(fragmento)

    return resultados


# Recuperacao hibrida

def recuperar_fragmentos_hibridos(
    cliente,
    pergunta,
    fragmentos,
    indice,
    quantidade=TOTAL_FRAGMENTOS,
    limite_semantico=LIMITE_SEMANTICO,
    peso_semantico=PESO_SEMANTICO,
    peso_lexical=PESO_LEXICAL,
    constante_rrf=CONSTANTE_RRF
):

    validar_configuracao(
        peso_semantico,
        peso_lexical,
        constante_rrf
    )

    validar_limite_similaridade(
        limite_semantico
    )

    if (
        isinstance(quantidade, bool)
        or not isinstance(quantidade, Integral)
    ):
        raise ValueError(
            "Quantidade invalida."
        )

    if not isinstance(pergunta, str):
        raise ValueError(
            "Pergunta invalida."
        )

    if (
        not pergunta.strip()
        or not fragmentos
        or quantidade <= 0
    ):
        return []

    chaves_permitidas = {
        identificar_fragmento(fragmento)
        for fragmento in fragmentos
    }

    indice_filtrado = [
        item
        for item in indice
        if identificar_fragmento(
            item.fragmento
        ) in chaves_permitidas
    ]

    resultados_lexicais = recuperar_fragmentos(
        pergunta,
        fragmentos,
        quantidade=quantidade
    )

    # Fallback quando nao existe indice semantico

    if not indice_filtrado:

        for fragmento in resultados_lexicais:
            fragmento["motor"] = "lexical_fallback"

        return resultados_lexicais

    # Recuperacao semantica

    try:

        resultados_semanticos = (
            recuperar_fragmentos_semanticos(
                cliente,
                pergunta,
                indice_filtrado,
                quantidade=quantidade,
                limite_similaridade=limite_semantico
            )
        )

    except ErroEmbedding:

        for fragmento in resultados_lexicais:
            fragmento["motor"] = "lexical_fallback"

        return resultados_lexicais

    # Rejeicao de perguntas sem relevancia semantica

    if not resultados_semanticos:
        return []

    # Apenas candidatos aprovados pelo filtro semantico

    chaves_relevantes = {
        identificar_fragmento(fragmento)
        for fragmento in resultados_semanticos
    }

    resultados_lexicais = [
        fragmento
        for fragmento in resultados_lexicais
        if identificar_fragmento(
            fragmento
        ) in chaves_relevantes
    ]

    return combinar_rankings(
        resultados_lexicais,
        resultados_semanticos,
        quantidade=quantidade,
        peso_semantico=peso_semantico,
        peso_lexical=peso_lexical,
        constante_rrf=constante_rrf
    )
