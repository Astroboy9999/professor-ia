
from pathlib import Path
from time import perf_counter

from biblioteca import ler_material
from ia import criar_cliente, montar_prompt, MODELO
from rag import (
    dividir_material,
    recuperar_fragmentos,
    montar_contexto_rag
)


def executar_benchmark():

    pergunta = (
        "Explique brevemente o conceito de "
        "custo marginal em microeconomia."
    )

    # Localizacao do material
    material = next(
        Path("materiais").rglob("CONC_PERFEITA*.pdf"),
        None
    )

    if material is None:
        print("Material de referencia nao encontrado.")
        return

    cliente = criar_cliente()

    # Contexto original
    contexto_original = ler_material(material)

    # Processamento RAG
    inicio = perf_counter()

    fragmentos = dividir_material(
        contexto_original,
        material.name
    )

    resultados = recuperar_fragmentos(
        pergunta,
        fragmentos
    )

    contexto_rag = montar_contexto_rag(resultados)

    tempo_rag = perf_counter() - inicio

    if not contexto_rag.strip():
        print("Nenhum contexto relevante recuperado.")
        return

    # Montagem dos prompts
    prompt_original = montar_prompt(
        pergunta,
        contexto_original
    )

    prompt_rag = montar_prompt(
        pergunta,
        contexto_rag
    )

    # Contagem de tokens
    tokens_original = cliente.models.count_tokens(
        model=MODELO,
        contents=prompt_original
    ).total_tokens

    tokens_rag = cliente.models.count_tokens(
        model=MODELO,
        contents=prompt_rag
    ).total_tokens

    # Calculo da economia
    economia_caracteres = (
        1 - len(contexto_rag) / len(contexto_original)
    ) * 100

    economia_tokens = (
        1 - tokens_rag / tokens_original
    ) * 100

    paginas = sorted({
        fragmento["pagina"]
        for fragmento in resultados
    })

    # Relatorio
    print("\n" + "=" * 50)
    print("BENCHMARK RAG - PROFESSOR IA V0.6")
    print("=" * 50)

    print(f"Modelo: {MODELO}")
    print(f"Material: {material.name}")
    print(f"Pergunta: {pergunta}")

    print("\n--- CARACTERES ---")
    print(f"Original: {len(contexto_original)}")
    print(f"Com RAG: {len(contexto_rag)}")
    print(f"Reducao: {economia_caracteres:.2f}%")

    print("\n--- TOKENS DO PROMPT ---")
    print(f"Original: {tokens_original}")
    print(f"Com RAG: {tokens_rag}")
    print(f"Economizados: {tokens_original - tokens_rag}")
    print(f"Reducao: {economia_tokens:.2f}%")

    print("\n--- RECUPERACAO ---")
    print(f"Fragmentos totais: {len(fragmentos)}")
    print(f"Fragmentos recuperados: {len(resultados)}")
    print(f"Paginas recuperadas: {paginas}")
    print(f"Tempo RAG: {tempo_rag:.4f} segundos")

    print("=" * 50)


if __name__ == "__main__":
    executar_benchmark()
