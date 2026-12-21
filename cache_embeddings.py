
import hashlib
import json

from uuid import UUID

from embeddings import (
    ConfiguracaoEmbedding,
    Embedding
)

from rag_semantico import (
    FragmentoIndexado,
    indexar_fragmentos,
    validar_fragmento
)


BUCKET = "embeddings-privados"

VERSAO_CACHE = 1
VERSAO_FRAGMENTACAO = 1

LIMITE_BYTES = 20 * 1024 * 1024


class ErroCacheEmbedding(RuntimeError):
    pass


def gerar_hash(conteudo):

    if isinstance(conteudo, str):
        conteudo = conteudo.encode("utf-8")

    if not isinstance(conteudo, bytes):
        raise ValueError("Conteudo invalido.")

    return hashlib.sha256(conteudo).hexdigest()


def identificar_fragmentos(fragmentos):

    registros = [
        {
            "material": f["material"],
            "pagina": int(f["pagina"]),
            "texto": f["texto"]
        }
        for f in fragmentos
    ]

    conteudo = json.dumps(
        registros,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":")
    )

    return gerar_hash(conteudo)


def caminho_cache(
    usuario_id,
    fragmentos,
    configuracao
):

    usuario_id = str(UUID(str(usuario_id)))

    identificador = identificar_fragmentos(
        fragmentos
    )

    return (
        f"{usuario_id}/"
        f"v{VERSAO_CACHE}/"
        f"fragmentacao-{VERSAO_FRAGMENTACAO}/"
        f"{configuracao.modelo}/"
        f"{configuracao.dimensao}/"
        f"{identificador}.json"
    )


def serializar_indice(
    indice,
    fragmentos,
    configuracao
):

    if len(indice) != len(fragmentos):
        raise ValueError(
            "Quantidade de vetores incompatível."
        )

    vetores = []

    for item, fragmento in zip(
        indice,
        fragmentos
    ):

        if item.fragmento != fragmento:
            raise ValueError(
                "Fragmento incompatível."
            )

        if (
            item.embedding.modelo != configuracao.modelo
            or item.embedding.dimensao != configuracao.dimensao
        ):
            raise ValueError(
                "Configuracao incompatível."
            )

        vetores.append(
            item.embedding.vetor.tolist()
        )

    registro = {
        "versao": VERSAO_CACHE,
        "versao_fragmentacao": VERSAO_FRAGMENTACAO,
        "modelo": configuracao.modelo,
        "dimensao": int(configuracao.dimensao),
        "hash": identificar_fragmentos(fragmentos),
        "quantidade": len(fragmentos),
        "vetores": vetores
    }

    dados = json.dumps(
        registro,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":")
    ).encode("utf-8")

    if len(dados) > LIMITE_BYTES:
        raise ErroCacheEmbedding(
            "Cache excede o limite de 20 MB."
        )

    return dados


def desserializar_indice(
    dados,
    fragmentos,
    configuracao
):

    if len(dados) > LIMITE_BYTES:
        raise ValueError("Cache muito grande.")

    registro = json.loads(
        dados.decode("utf-8")
    )

    if not isinstance(registro, dict):
        raise ValueError("Cache invalido.")

    esperado = {
        "versao": VERSAO_CACHE,
        "versao_fragmentacao": VERSAO_FRAGMENTACAO,
        "modelo": configuracao.modelo,
        "dimensao": configuracao.dimensao,
        "hash": identificar_fragmentos(fragmentos),
        "quantidade": len(fragmentos)
    }

    for campo, valor in esperado.items():

        if registro.get(campo) != valor:
            raise ValueError(
                f"Cache incompatível: {campo}"
            )

    vetores = registro.get("vetores")

    if (
        not isinstance(vetores, list)
        or len(vetores) != len(fragmentos)
    ):
        raise ValueError(
            "Quantidade de vetores invalida."
        )

    return [
        FragmentoIndexado(
            fragmento=validar_fragmento(fragmento),
            embedding=Embedding(
                modelo=configuracao.modelo,
                dimensao=configuracao.dimensao,
                vetor=vetor
            )
        )
        for fragmento, vetor in zip(
            fragmentos,
            vetores
        )
    ]


def carregar_indice(
    cliente_storage,
    usuario_id,
    fragmentos,
    configuracao
):

    caminho = caminho_cache(
        usuario_id,
        fragmentos,
        configuracao
    )

    try:

        dados = cliente_storage.storage.from_(
            BUCKET
        ).download(caminho)

    except Exception as erro:

        codigo = getattr(
            erro,
            "status",
            None
        )

        if codigo is None:
            codigo = getattr(
                erro,
                "status_code",
                None
            )

        if str(codigo) == "404":
            return None

        raise ErroCacheEmbedding(
            "Falha ao consultar o cache."
        ) from erro

    try:

        return desserializar_indice(
            dados,
            fragmentos,
            configuracao
        )

    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        OverflowError
    ) as erro:

        raise ErroCacheEmbedding(
            "Cache invalido ou corrompido."
        ) from erro


def salvar_indice(
    cliente_storage,
    usuario_id,
    fragmentos,
    indice,
    configuracao
):

    caminho = caminho_cache(
        usuario_id,
        fragmentos,
        configuracao
    )

    dados = serializar_indice(
        indice,
        fragmentos,
        configuracao
    )

    try:

        cliente_storage.storage.from_(
            BUCKET
        ).upload(
            path=caminho,
            file=dados,
            file_options={
                "content-type": "application/json",
                "upsert": "true"
            }
        )

    except Exception as erro:

        raise ErroCacheEmbedding(
            "Falha ao salvar o cache."
        ) from erro

    return caminho


def obter_indice(
    cliente_storage,
    cliente_embedding,
    usuario_id,
    fragmentos,
    configuracao=None
):

    if configuracao is None:
        configuracao = ConfiguracaoEmbedding()

    if not isinstance(fragmentos, (list, tuple)):
        raise ValueError("Fragmentos invalidos.")

    fragmentos = [
        validar_fragmento(fragmento)
        for fragmento in fragmentos
    ]

    if not fragmentos:
        return [], "vazio"

    indice = carregar_indice(
        cliente_storage,
        usuario_id,
        fragmentos,
        configuracao
    )

    if indice is not None:
        return indice, "cache"

    indice = indexar_fragmentos(
        cliente_embedding,
        fragmentos,
        configuracao
    )

    try:

        salvar_indice(
            cliente_storage,
            usuario_id,
            fragmentos,
            indice,
            configuracao
        )

    except ErroCacheEmbedding:

        return indice, "gerado_sem_cache"

    return indice, "gerado"
