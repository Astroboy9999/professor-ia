
import json
import math

from pathlib import Path
from time import perf_counter
from statistics import mean
from collections import defaultdict

from rag import recuperar_fragmentos


PASTA = Path(__file__).resolve().parent / "benchmarks"
K = 5
META_HIT_RATE = 0.90


def carregar_dados():
    corpus = json.loads(
        (PASTA / "corpus.json").read_text(encoding="utf-8")
    )

    perguntas = json.loads(
        (PASTA / "perguntas.json").read_text(encoding="utf-8")
    )

    return corpus, perguntas


def calcular_metricas(relevantes, recuperados, k=K):
    if k <= 0:
        raise ValueError("K deve ser positivo.")

    relevantes = set(relevantes)
    recuperados = recuperados[:k]

    if len(recuperados) != len(set(recuperados)):
        raise ValueError("Resultados duplicados.")

    if not relevantes:
        return {
            "rejeicao_correta": int(not recuperados)
        }

    acertos = relevantes.intersection(recuperados)

    posicao = next(
        (
            indice
            for indice, item in enumerate(recuperados, start=1)
            if item in relevantes
        ),
        None
    )

    return {
        "hit_rate_1": int(
            bool(recuperados)
            and recuperados[0] in relevantes
        ),
        "hit_rate_5": int(bool(acertos)),
        "precision_5": len(acertos) / k,
        "recall_5": len(acertos) / len(relevantes),
        "mrr": 1 / posicao if posicao else 0
    }


def percentil_95(valores):
    if not valores:
        return 0.0

    ordenados = sorted(valores)
    indice = math.ceil(0.95 * len(ordenados)) - 1

    return ordenados[indice]


def resumir_resultados(resultados):
    metricas = defaultdict(list)

    for resultado in resultados:
        for nome, valor in resultado["metricas"].items():
            metricas[nome].append(valor)

    resumo = {
        nome: mean(valores)
        for nome, valores in metricas.items()
    }

    tempos = [
        resultado["tempo_ms"]
        for resultado in resultados
    ]

    resumo["latencia_media_ms"] = (
        mean(tempos) if tempos else 0.0
    )

    resumo["latencia_p95_ms"] = percentil_95(tempos)

    resumo["total"] = len(resultados)

    resumo["com_resposta"] = sum(
        bool(resultado["relevantes"])
        for resultado in resultados
    )

    resumo["sem_resposta"] = (
        resumo["total"] - resumo["com_resposta"]
    )

    return resumo


def avaliar_motor(
    motor,
    corpus,
    perguntas,
    nome="RAG lexical",
    filtrar_disciplina=True
):
    resultados = []

    for item in perguntas:
        if filtrar_disciplina:
            candidatos = [
                fragmento
                for fragmento in corpus
                if fragmento["disciplina"] == item["disciplina"]
            ]
        else:
            candidatos = corpus

        inicio = perf_counter()

        recuperados = motor(
            item["pergunta"],
            candidatos,
            quantidade=K
        )

        tempo_ms = (perf_counter() - inicio) * 1000

        ids_recuperados = [
            fragmento["id"]
            for fragmento in recuperados
        ]

        ids_validos = {
            fragmento["id"]
            for fragmento in candidatos
        }

        if not set(ids_recuperados).issubset(ids_validos):
            raise ValueError(
                "Motor retornou fragmentos fora do corpus permitido."
            )

        if len(ids_recuperados) > K:
            raise ValueError(
                "Motor ultrapassou o limite de resultados."
            )

        metricas = calcular_metricas(
            item["relevantes"],
            ids_recuperados
        )

        resultados.append({
            "id": item["id"],
            "disciplina": item["disciplina"],
            "categoria": item["categoria"],
            "pergunta": item["pergunta"],
            "relevantes": item["relevantes"],
            "recuperados": ids_recuperados,
            "metricas": metricas,
            "tempo_ms": tempo_ms
        })

    por_disciplina = defaultdict(list)
    por_categoria = defaultdict(list)

    for resultado in resultados:
        por_disciplina[
            resultado["disciplina"]
        ].append(resultado)

        por_categoria[
            resultado["categoria"]
        ].append(resultado)

    return {
        "motor": nome,
        "escopo": (
            "disciplina"
            if filtrar_disciplina
            else "corpus_completo"
        ),
        "resumo": resumir_resultados(resultados),
        "por_disciplina": {
            nome: resumir_resultados(itens)
            for nome, itens in por_disciplina.items()
        },
        "por_categoria": {
            nome: resumir_resultados(itens)
            for nome, itens in por_categoria.items()
        },
        "resultados": resultados
    }


def imprimir_metricas(resumo):
    nomes = {
        "hit_rate_1": "Hit Rate@1",
        "hit_rate_5": "Hit Rate@5",
        "precision_5": "Precision@5",
        "recall_5": "Recall@5",
        "rejeicao_correta": "Rejeicao correta"
    }

    for chave, rotulo in nomes.items():
        if chave in resumo:
            print(f"{rotulo}: {resumo[chave]:.2%}")

    if "mrr" in resumo:
        print(f"MRR@5: {resumo['mrr']:.4f}")

    print(
        "Latencia media: "
        f"{resumo['latencia_media_ms']:.3f} ms"
    )

    print(
        "Latencia P95: "
        f"{resumo['latencia_p95_ms']:.3f} ms"
    )


def imprimir_relatorio(relatorio):
    resumo = relatorio["resumo"]

    print("\n" + "=" * 60)
    print("BENCHMARK ACADEMICO - PROFESSOR IA V0.12")
    print("=" * 60)

    print(f"Motor: {relatorio['motor']}")
    print(f"Escopo: {relatorio['escopo']}")
    print(f"Total de perguntas: {resumo['total']}")
    print(f"Com resposta: {resumo['com_resposta']}")
    print(f"Sem resposta: {resumo['sem_resposta']}")

    print("\n--- RESULTADO GERAL ---")
    imprimir_metricas(resumo)

    print("\n--- RESULTADOS POR DISCIPLINA ---")

    for nome, dados in sorted(
        relatorio["por_disciplina"].items()
    ):
        print(f"\n{nome}")
        imprimir_metricas(dados)

    print("\n--- RESULTADOS POR CATEGORIA ---")

    for nome, dados in sorted(
        relatorio["por_categoria"].items()
    ):
        print(f"\n{nome}")
        imprimir_metricas(dados)

    print("\n--- FALHAS DE RECUPERACAO ---")

    falhas = 0

    for item in relatorio["resultados"]:
        metricas = item["metricas"]

        falhou = (
            metricas.get("hit_rate_5") == 0
            or metricas.get("rejeicao_correta") == 0
        )

        if falhou:
            falhas += 1

            print(f"\n{item['id']} - {item['categoria']}")
            print(f"Pergunta: {item['pergunta']}")
            print(f"Esperado: {item['relevantes']}")
            print(f"Recuperado: {item['recuperados']}")

    print(f"\nTotal de falhas: {falhas}")

    print("\n--- META DE RECUPERACAO ---")

    hit_rate = resumo.get("hit_rate_5", 0)

    print(f"Meta: {META_HIT_RATE:.0%}")
    print(f"Resultado: {hit_rate:.2%}")

    if hit_rate >= META_HIT_RATE:
        print("META INICIAL ATINGIDA")
    else:
        print("META INICIAL NAO ATINGIDA")

    print("=" * 60)


def salvar_relatorio(relatorio, nome_arquivo):
    caminho = PASTA / nome_arquivo

    caminho.write_text(
        json.dumps(
            relatorio,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )

    print(f"\nRelatorio salvo em: {caminho}")


def executar_benchmark():
    corpus, perguntas = carregar_dados()

    cenarios = [
        (
            True,
            "resultado_lexical_disciplina.json"
        ),
        (
            False,
            "resultado_lexical_completo.json"
        )
    ]

    for filtrar, arquivo in cenarios:
        relatorio = avaliar_motor(
            recuperar_fragmentos,
            corpus,
            perguntas,
            nome="RAG lexical - TF-IDF",
            filtrar_disciplina=filtrar
        )

        imprimir_relatorio(relatorio)
        salvar_relatorio(relatorio, arquivo)


if __name__ == "__main__":
    executar_benchmark()
