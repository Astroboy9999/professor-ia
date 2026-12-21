
import argparse
import hashlib
import json

from pathlib import Path
from time import perf_counter, sleep

from embeddings import (
    ConfiguracaoEmbedding,
    Embedding,
    gerar_embedding,
    MODELOS_SUPORTADOS
)

from rag_semantico import (
    FragmentoIndexado,
    recuperar_por_embedding,
    validar_fragmento
)

from benchmark_rag import (
    carregar_dados,
    avaliar_motor,
    imprimir_relatorio,
    salvar_relatorio
)


# Configuracoes do benchmark

PASTA = Path(__file__).resolve().parent / "benchmarks"

DIMENSAO = 768

INTERVALO_API = 2.0

LIMITES = (
    None,
    0.50,
    0.55,
    0.60,
    0.65,
    0.70,
    0.75,
    0.80,
    0.85
)


# Identificacao dos textos

def identificar_texto(texto):

    return hashlib.sha256(
        texto.encode("utf-8")
    ).hexdigest()


# Caminho do cache de embeddings

def caminho_cache(configuracao):

    return PASTA / (
        f"cache_{configuracao.modelo}_"
        f"{configuracao.dimensao}.json"
    )


# Carregamento do cache

def carregar_cache(configuracao):

    caminho = caminho_cache(configuracao)

    if not caminho.exists():
        return {}

    dados = json.loads(
        caminho.read_text(encoding="utf-8")
    )

    if (
        dados["modelo"] != configuracao.modelo
        or dados["dimensao"] != configuracao.dimensao
    ):
        raise ValueError(
            "Cache de embeddings incompatível."
        )

    return dados["vetores"]


# Salvamento seguro do cache

def salvar_cache(cache, configuracao):

    caminho = caminho_cache(configuracao)

    temporario = caminho.with_suffix(".tmp")

    dados = {
        "modelo": configuracao.modelo,
        "dimensao": configuracao.dimensao,
        "vetores": cache
    }

    temporario.write_text(
        json.dumps(
            dados,
            ensure_ascii=False,
            allow_nan=False
        ),
        encoding="utf-8"
    )

    temporario.replace(caminho)


# Geracao ou recuperacao de um embedding

def obter_embedding(
    cliente,
    texto,
    configuracao,
    cache,
    estatisticas,
    intervalo=INTERVALO_API
):

    texto = texto.strip()

    chave = identificar_texto(texto)

    if chave in cache:

        embedding = Embedding(
            modelo=configuracao.modelo,
            dimensao=configuracao.dimensao,
            vetor=cache[chave]
        )

        estatisticas["cache"] += 1

        return embedding

    inicio = perf_counter()

    estatisticas["chamadas"] += 1

    embedding = gerar_embedding(
        cliente,
        texto,
        configuracao
    )

    tempo = perf_counter() - inicio

    estatisticas["tempo_api_s"] += tempo

    cache[chave] = embedding.vetor.tolist()

    salvar_cache(cache, configuracao)

    print(
        f"[API] Vetor gerado | "
        f"Chamadas: {estatisticas['chamadas']} | "
        f"Tempo: {tempo:.3f}s"
    )

    if intervalo > 0:
        sleep(intervalo)

    return embedding


# Preparacao dos vetores do benchmark

def preparar_embeddings(
    cliente,
    corpus,
    perguntas,
    configuracao,
    intervalo=INTERVALO_API
):

    corpus = [
        validar_fragmento(fragmento)
        for fragmento in corpus
    ]

    cache = carregar_cache(configuracao)

    estatisticas = {
        "chamadas": 0,
        "cache": 0,
        "tempo_api_s": 0.0
    }

    indice = {}

    vetores_perguntas = {}

    inicio = perf_counter()

    print("\n=== INDEXACAO DO CORPUS ===")

    for numero, fragmento in enumerate(
        corpus,
        start=1
    ):

        print(
            f"Fragmento {numero}/{len(corpus)}: "
            f"{fragmento['id']}"
        )

        embedding = obter_embedding(
            cliente,
            fragmento["texto"],
            configuracao,
            cache,
            estatisticas,
            intervalo
        )

        indice[fragmento["id"]] = FragmentoIndexado(
            fragmento=fragmento,
            embedding=embedding
        )

    print("\n=== INDEXACAO DAS PERGUNTAS ===")

    for numero, item in enumerate(
        perguntas,
        start=1
    ):

        print(
            f"Pergunta {numero}/{len(perguntas)}: "
            f"{item['id']}"
        )

        vetores_perguntas[item["pergunta"]] = (
            obter_embedding(
                cliente,
                item["pergunta"],
                configuracao,
                cache,
                estatisticas,
                intervalo
            )
        )

    estatisticas["tempo_total_s"] = (
        perf_counter() - inicio
    )

    return (
        indice,
        vetores_perguntas,
        estatisticas
    )


# Adaptador para o benchmark original

def criar_motor_semantico(
    indice,
    vetores_perguntas,
    limite=None
):

    def motor(
        pergunta,
        candidatos,
        quantidade=5
    ):

        indice_filtrado = [
            indice[fragmento["id"]]
            for fragmento in candidatos
        ]

        return recuperar_por_embedding(
            vetores_perguntas[pergunta],
            indice_filtrado,
            quantidade=quantidade,
            limite_similaridade=limite
        )

    return motor


# Avaliacao dos limites de similaridade

def avaliar_limites(
    corpus,
    perguntas,
    indice,
    vetores_perguntas,
    configuracao,
    limites=LIMITES
):

    resultados = []

    for filtrar in (True, False):

        for limite in limites:

            motor = criar_motor_semantico(
                indice,
                vetores_perguntas,
                limite
            )

            relatorio = avaliar_motor(
                motor,
                corpus,
                perguntas,
                nome=configuracao.modelo,
                filtrar_disciplina=filtrar
            )

            relatorio["limite_similaridade"] = limite

            resultados.append(relatorio)

    return resultados


# Apresentacao dos resultados

def imprimir_comparacao(relatorios):

    print("\n=== COMPARACAO DOS LIMITES ===")

    print(
        f"{'Escopo':<17}"
        f"{'Limite':<10}"
        f"{'Hit@1':>9}"
        f"{'Hit@5':>9}"
        f"{'Rejeicao':>11}"
        f"{'MRR':>9}"
    )

    for relatorio in relatorios:

        resumo = relatorio["resumo"]

        limite = relatorio["limite_similaridade"]

        limite_texto = (
            "Nenhum"
            if limite is None
            else f"{limite:.2f}"
        )

        print(
            f"{relatorio['escopo']:<17}"
            f"{limite_texto:<10}"
            f"{resumo['hit_rate_1']:>9.1%}"
            f"{resumo['hit_rate_5']:>9.1%}"
            f"{resumo['rejeicao_correta']:>11.1%}"
            f"{resumo['mrr']:>9.4f}"
        )


# Execucao do benchmark

def executar_benchmark(
    modelo,
    intervalo=INTERVALO_API
):

    from ia import criar_cliente

    configuracao = ConfiguracaoEmbedding(
        modelo=modelo,
        dimensao=DIMENSAO
    )

    corpus, perguntas = carregar_dados()

    cliente = criar_cliente()

    print("\n=== BENCHMARK SEMANTICO ===")

    print("Modelo:", configuracao.modelo)
    print("Dimensao:", configuracao.dimensao)
    print("Fragmentos:", len(corpus))
    print("Perguntas:", len(perguntas))

    (
        indice,
        vetores_perguntas,
        estatisticas
    ) = preparar_embeddings(
        cliente,
        corpus,
        perguntas,
        configuracao,
        intervalo
    )

    relatorios = avaliar_limites(
        corpus,
        perguntas,
        indice,
        vetores_perguntas,
        configuracao
    )

    for relatorio in relatorios:

        relatorio["dimensao"] = (
            configuracao.dimensao
        )

        relatorio["latencia_inclui_api"] = False

        relatorio["estatisticas_indexacao"] = (
            estatisticas.copy()
        )

        limite = relatorio["limite_similaridade"]

        sufixo = (
            "sem_filtro"
            if limite is None
            else f"limite_{limite:.2f}"
        )

        arquivo = (
            f"resultado_{modelo}_"
            f"{relatorio['escopo']}_"
            f"{sufixo}.json"
        )

        salvar_relatorio(
            relatorio,
            arquivo
        )

        if limite is None:
            imprimir_relatorio(relatorio)

    imprimir_comparacao(relatorios)

    print("\n=== CONSUMO DA API ===")

    print(
        "Chamadas realizadas:",
        estatisticas["chamadas"]
    )

    print(
        "Vetores recuperados do cache:",
        estatisticas["cache"]
    )

    print(
        "Tempo de API:",
        round(estatisticas["tempo_api_s"], 3),
        "s"
    )

    print(
        "Tempo total de preparacao:",
        round(estatisticas["tempo_total_s"], 3),
        "s"
    )

    print("\nBENCHMARK CONCLUIDO")


# Interface de linha de comando

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Benchmark semantico do Professor IA"
    )

    parser.add_argument(
        "--modelo",
        choices=MODELOS_SUPORTADOS,
        required=True
    )

    parser.add_argument(
        "--intervalo",
        type=float,
        default=INTERVALO_API
    )

    argumentos = parser.parse_args()

    if argumentos.intervalo < 0:
        parser.error(
            "O intervalo nao pode ser negativo."
        )

    executar_benchmark(
        argumentos.modelo,
        argumentos.intervalo
    )
