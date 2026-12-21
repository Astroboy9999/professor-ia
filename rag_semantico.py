
from dataclasses import dataclass
from numbers import Integral, Real
from math import isfinite
from copy import deepcopy

from embeddings import (
    ConfiguracaoEmbedding,
    Embedding,
    gerar_embedding,
    gerar_embeddings,
    ordenar_por_similaridade,
    validar_texto
)

from rag import TOTAL_FRAGMENTOS


# Estrutura de um fragmento indexado

@dataclass(frozen=True, eq=False)
class FragmentoIndexado:

    fragmento: dict
    embedding: Embedding


# Validacao dos fragmentos

def validar_fragmento(fragmento):

    if not isinstance(fragmento, dict):
        raise ValueError(
            "O fragmento deve ser um dicionario."
        )

    campos = (
        "material",
        "pagina",
        "texto"
    )

    for campo in campos:

        if campo not in fragmento:
            raise ValueError(
                f"Campo obrigatorio ausente: {campo}"
            )

    if not isinstance(fragmento["material"], str):
        raise ValueError(
            "Nome do material invalido."
        )

    pagina = fragmento["pagina"]

    if (
        isinstance(pagina, bool)
        or not isinstance(pagina, Integral)
        or pagina <= 0
    ):
        raise ValueError(
            "Numero de pagina invalido."
        )

    validar_texto(fragmento["texto"])

    return deepcopy(fragmento)


# Indexacao semantica dos fragmentos

def indexar_fragmentos(
    cliente,
    fragmentos,
    configuracao=None
):

    if configuracao is None:
        configuracao = ConfiguracaoEmbedding()

    if not isinstance(fragmentos, (list, tuple)):
        raise ValueError(
            "Os fragmentos devem formar uma lista ou tupla."
        )

    if not fragmentos:
        return []

    # Valida todos os fragmentos antes de consumir a API

    fragmentos_validados = [
        validar_fragmento(fragmento)
        for fragmento in fragmentos
    ]

    textos = [
        fragmento["texto"]
        for fragmento in fragmentos_validados
    ]

    vetores = gerar_embeddings(
        cliente,
        textos,
        configuracao
    )

    if len(vetores) != len(fragmentos_validados):
        raise ValueError(
            "Quantidade de embeddings incompatível."
        )

    return [
        FragmentoIndexado(
            fragmento=fragmento,
            embedding=vetor
        )
        for fragmento, vetor in zip(
            fragmentos_validados,
            vetores
        )
    ]


# Validacao do limite de similaridade

def validar_limite_similaridade(limite):

    if limite is None:
        return

    if (
        isinstance(limite, bool)
        or not isinstance(limite, Real)
        or not isfinite(limite)
        or not -1.0 <= limite <= 1.0
    ):
        raise ValueError(
            "O limite de similaridade deve estar entre -1 e 1."
        )


# Validacao da configuracao do indice

def validar_indice(indice):

    if not isinstance(indice, (list, tuple)):
        raise ValueError(
            "Indice semantico invalido."
        )

    if not indice:
        return None

    if not all(
        isinstance(item, FragmentoIndexado)
        for item in indice
    ):
        raise ValueError(
            "O indice possui fragmentos invalidos."
        )

    primeiro = indice[0].embedding

    configuracao = ConfiguracaoEmbedding(
        modelo=primeiro.modelo,
        dimensao=primeiro.dimensao
    )

    for item in indice:

        if (
            item.embedding.modelo != configuracao.modelo
            or item.embedding.dimensao != configuracao.dimensao
        ):
            raise ValueError(
                "O indice possui embeddings incompatíveis."
            )

    return configuracao


# Recuperacao utilizando um vetor ja calculado

def recuperar_por_embedding(
    embedding_pergunta,
    indice,
    quantidade=TOTAL_FRAGMENTOS,
    limite_similaridade=None
):

    validar_limite_similaridade(
        limite_similaridade
    )

    if (
        isinstance(quantidade, bool)
        or not isinstance(quantidade, Integral)
    ):
        raise ValueError(
            "Quantidade de resultados invalida."
        )

    if quantidade <= 0 or not indice:
        return []

    configuracao = validar_indice(indice)

    if (
        embedding_pergunta.modelo != configuracao.modelo
        or embedding_pergunta.dimensao != configuracao.dimensao
    ):
        raise ValueError(
            "Embedding da pergunta incompatível com o indice."
        )

    candidatos = [
        item.embedding
        for item in indice
    ]

    ordenados = ordenar_por_similaridade(
        embedding_pergunta,
        candidatos
    )

    resultados = []

    for item in ordenados:

        similaridade = item["similaridade"]

        if (
            limite_similaridade is not None
            and similaridade < limite_similaridade
        ):
            continue

        fragmento = deepcopy(
            indice[item["indice"]].fragmento
        )

        fragmento["similaridade"] = similaridade

        resultados.append(fragmento)

        if len(resultados) >= quantidade:
            break

    return resultados


# Recuperacao semantica a partir de uma pergunta

def recuperar_fragmentos_semanticos(
    cliente,
    pergunta,
    indice,
    quantidade=TOTAL_FRAGMENTOS,
    limite_similaridade=None
):

    validar_limite_similaridade(
        limite_similaridade
    )

    if (
        isinstance(quantidade, bool)
        or not isinstance(quantidade, Integral)
    ):
        raise ValueError(
            "Quantidade de resultados invalida."
        )

    if not isinstance(pergunta, str):
        raise ValueError(
            "A pergunta deve ser uma string."
        )

    if (
        not pergunta.strip()
        or not indice
        or quantidade <= 0
    ):
        return []

    configuracao = validar_indice(indice)

    embedding_pergunta = gerar_embedding(
        cliente,
        pergunta,
        configuracao
    )

    return recuperar_por_embedding(
        embedding_pergunta,
        indice,
        quantidade=quantidade,
        limite_similaridade=limite_similaridade
    )
