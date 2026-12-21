
from time import perf_counter
from unittest.mock import patch

from embeddings import (
    ConfiguracaoEmbedding,
    Embedding
)

from rag import recuperar_fragmentos

from rag_semantico import (
    FragmentoIndexado,
    recuperar_por_embedding,
    validar_fragmento
)

from rag_hibrido import (
    recuperar_fragmentos_hibridos
)

from benchmark_semantico import (
    carregar_cache,
    identificar_texto
)

from benchmark_rag import (
    carregar_dados,
    avaliar_motor,
    salvar_relatorio
)


# Configuracoes do benchmark

MODELO = "gemini-embedding-2"
DIMENSAO = 768

LIMITE_SEMANTICO = 0.70
CONSTANTE_RRF = 60

CONFIGURACOES = (
    ("lexical", 1.00, 0.00),
    ("hibrido_50_50", 0.50, 0.50),
    ("hibrido_40_60", 0.40, 0.60),
    ("hibrido_30_70", 0.30, 0.70),
    ("hibrido_20_80", 0.20, 0.80),
    ("hibrido_10_90", 0.10, 0.90),
    ("semantico", 0.00, 1.00)
)


# Recuperacao exclusiva pelo cache

def obter_embedding_cache(
    texto,
    cache,
    configuracao
):

    chave = identificar_texto(
        texto.strip()
    )

    if chave not in cache:
        raise ValueError(
            "Embedding ausente no cache. "
            "Benchmark interrompido."
        )

    return Embedding(
        modelo=configuracao.modelo,
        dimensao=configuracao.dimensao,
        vetor=cache[chave]
    )


# Preparacao dos vetores

def preparar_vetores(
    corpus,
    perguntas,
    configuracao
):

    cache = carregar_cache(
        configuracao
    )

    indice = {}
    vetores_perguntas = {}

    for fragmento in corpus:

        fragmento = validar_fragmento(
            fragmento
        )

        embedding = obter_embedding_cache(
            fragmento["texto"],
            cache,
            configuracao
        )

        indice[fragmento["id"]] = (
            FragmentoIndexado(
                fragmento=fragmento,
                embedding=embedding
            )
        )

    for item in perguntas:

        pergunta = item["pergunta"]

        vetores_perguntas[pergunta] = (
            obter_embedding_cache(
                pergunta,
                cache,
                configuracao
            )
        )

    return indice, vetores_perguntas


# Adaptador semantico sem acesso a API

def criar_recuperador_cache(
    vetores_perguntas
):

    def recuperar(
        cliente,
        pergunta,
        indice,
        quantidade=5,
        limite_similaridade=None
    ):

        return recuperar_por_embedding(
            vetores_perguntas[pergunta],
            indice,
            quantidade=quantidade,
            limite_similaridade=(
                limite_similaridade
            )
        )

    return recuperar


# Criacao dos motores experimentais

def criar_motor(
    indice,
    vetores_perguntas,
    peso_lexical,
    peso_semantico,
    limite=LIMITE_SEMANTICO
):

    recuperador_cache = (
        criar_recuperador_cache(
            vetores_perguntas
        )
    )

    def motor(
        pergunta,
        candidatos,
        quantidade=5
    ):

        # Motor lexical puro

        if peso_semantico == 0:

            return recuperar_fragmentos(
                pergunta,
                candidatos,
                quantidade=quantidade
            )

        indice_filtrado = [
            indice[fragmento["id"]]
            for fragmento in candidatos
        ]

        # Motor semantico puro

        if peso_lexical == 0:

            return recuperador_cache(
                None,
                pergunta,
                indice_filtrado,
                quantidade=quantidade,
                limite_similaridade=limite
            )

        # Motor hibrido real, usando cache

        with patch(
            "rag_hibrido."
            "recuperar_fragmentos_semanticos",
            new=recuperador_cache
        ):

            return recuperar_fragmentos_hibridos(
                cliente=None,
                pergunta=pergunta,
                fragmentos=candidatos,
                indice=indice_filtrado,
                quantidade=quantidade,
                limite_semantico=limite,
                peso_semantico=peso_semantico,
                peso_lexical=peso_lexical,
                constante_rrf=CONSTANTE_RRF
            )

    return motor


# Avaliacao das configuracoes

def avaliar_configuracoes(
    corpus,
    perguntas,
    indice,
    vetores_perguntas,
    configuracoes=CONFIGURACOES
):

    relatorios = []

    for filtrar in (True, False):

        for (
            nome,
            peso_lexical,
            peso_semantico
        ) in configuracoes:

            motor = criar_motor(
                indice,
                vetores_perguntas,
                peso_lexical,
                peso_semantico
            )

            relatorio = avaliar_motor(
                motor,
                corpus,
                perguntas,
                nome=nome,
                filtrar_disciplina=filtrar
            )

            relatorio["peso_lexical"] = (
                peso_lexical
            )

            relatorio["peso_semantico"] = (
                peso_semantico
            )

            relatorio["modelo_embedding"] = (
                MODELO
                if peso_semantico > 0
                else None
            )

            relatorio["dimensao"] = (
                DIMENSAO
                if peso_semantico > 0
                else None
            )

            relatorio["limite_semantico"] = (
                LIMITE_SEMANTICO
                if peso_semantico > 0
                else None
            )

            relatorio["constante_rrf"] = (
                CONSTANTE_RRF
                if peso_lexical > 0
                and peso_semantico > 0
                else None
            )

            relatorio["latencia_inclui_api"] = (
                False
            )

            relatorio["chamadas_api"] = 0

            relatorios.append(
                relatorio
            )

    return relatorios


# Apresentacao dos resultados

def imprimir_comparacao(relatorios):

    print("\n=== BENCHMARK HIBRIDO ===")

    for escopo in (
        "disciplina",
        "corpus_completo"
    ):

        print(
            f"\nESCOPO: {escopo.upper()}"
        )

        print(
            f"{'Motor':<20}"
            f"{'Hit@1':>9}"
            f"{'Hit@5':>9}"
            f"{'Rejeicao':>11}"
            f"{'MRR':>9}"
            f"{'ms':>10}"
        )

        for relatorio in relatorios:

            if relatorio["escopo"] != escopo:
                continue

            resumo = relatorio["resumo"]

            print(
                f"{relatorio['motor']:<20}"
                f"{resumo['hit_rate_1']:>9.1%}"
                f"{resumo['hit_rate_5']:>9.1%}"
                f"{resumo['rejeicao_correta']:>11.1%}"
                f"{resumo['mrr']:>9.4f}"
                f"{resumo['latencia_media_ms']:>10.3f}"
            )


# Execucao principal

def executar_benchmark():

    inicio = perf_counter()

    configuracao = ConfiguracaoEmbedding(
        modelo=MODELO,
        dimensao=DIMENSAO
    )

    corpus, perguntas = carregar_dados()

    print("=== PREPARACAO DO BENCHMARK ===")

    print("Modelo:", MODELO)
    print("Dimensao:", DIMENSAO)
    print("Fragmentos:", len(corpus))
    print("Perguntas:", len(perguntas))
    print("Modo: exclusivamente local")

    indice, vetores_perguntas = (
        preparar_vetores(
            corpus,
            perguntas,
            configuracao
        )
    )

    print(
        "Fragmentos indexados:",
        len(indice)
    )

    print(
        "Perguntas indexadas:",
        len(vetores_perguntas)
    )

    relatorios = avaliar_configuracoes(
        corpus,
        perguntas,
        indice,
        vetores_perguntas
    )

    for relatorio in relatorios:

        arquivo = (
            "resultado_benchmark_hibrido_"
            f"{relatorio['motor']}_"
            f"{relatorio['escopo']}.json"
        )

        salvar_relatorio(
            relatorio,
            arquivo
        )

    imprimir_comparacao(
        relatorios
    )

    tempo_total = (
        perf_counter() - inicio
    )

    print("\n=== RESUMO DA EXECUCAO ===")

    print(
        "Cenarios avaliados:",
        len(relatorios)
    )

    print(
        "Avaliacoes realizadas:",
        len(relatorios) * len(perguntas)
    )

    print("Chamadas a API: 0")

    print(
        "Tempo total:",
        round(tempo_total, 3),
        "segundos"
    )

    print("\nBENCHMARK CONCLUIDO")


if __name__ == "__main__":
    executar_benchmark()
