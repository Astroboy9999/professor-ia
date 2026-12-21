from embeddings import (
    ConfiguracaoEmbedding,
    ErroEmbedding
)

from cache_embeddings import (
    obter_indice,
    ErroCacheEmbedding
)

from rag_hibrido import (
    recuperar_fragmentos_hibridos
)

from rag import (
    TOTAL_FRAGMENTOS,
    recuperar_fragmentos
)


CONFIGURACAO = ConfiguracaoEmbedding(
    modelo="gemini-embedding-2",
    dimensao=768
)

LIMITE_SIMILARIDADE = 0.60


def recuperar_fragmentos_integrados(
    cliente_storage,
    cliente_embedding,
    usuario_id,
    pergunta,
    fragmentos,
    quantidade=TOTAL_FRAGMENTOS
):

    if not isinstance(pergunta, str):
        raise ValueError("Pergunta invalida.")

    if (
        not pergunta.strip()
        or not fragmentos
        or quantidade <= 0
    ):
        return []

    try:

        indice, origem = obter_indice(
            cliente_storage,
            cliente_embedding,
            usuario_id,
            fragmentos,
            CONFIGURACAO
        )

        print(f"[RAG] Origem do indice: {origem}")

        resultados = recuperar_fragmentos_hibridos(
            cliente_embedding,
            pergunta,
            fragmentos,
            indice,
            quantidade=quantidade,
            limite_semantico=LIMITE_SIMILARIDADE
        )

        motor = (
            resultados[0].get("motor", "hibrido")
            if resultados
            else "hibrido_sem_resultados"
        )

        print(f"[RAG] Motor: {motor}")
        print(f"[RAG] Resultados: {len(resultados)}")

        return resultados

    except (ErroEmbedding, ErroCacheEmbedding) as erro:

        print(f"[RAG] Falha: {type(erro).__name__}")
        print("[RAG] Motor: lexical_fallback")

        resultados = recuperar_fragmentos(
            pergunta,
            fragmentos,
            quantidade=quantidade
        )

        for fragmento in resultados:
            fragmento["motor"] = "lexical_fallback"

        return resultados