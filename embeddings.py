
from dataclasses import dataclass
from numbers import Integral

import numpy as np
from google.genai import types


# Configuracoes iniciais

MODELO_PADRAO = "gemini-embedding-2"

MODELOS_SUPORTADOS = (
    "gemini-embedding-001",
    "gemini-embedding-2",
)

DIMENSAO_PADRAO = 768


# Excecao especifica do motor semantico

class ErroEmbedding(RuntimeError):
    pass


# Configuracao dos vetores

@dataclass(frozen=True)
class ConfiguracaoEmbedding:

    modelo: str = MODELO_PADRAO
    dimensao: int = DIMENSAO_PADRAO

    def __post_init__(self):

        if self.modelo not in MODELOS_SUPORTADOS:
            raise ValueError(
                "Modelo de embedding nao suportado."
            )

        if (
            isinstance(self.dimensao, bool)
            or not isinstance(self.dimensao, Integral)
            or self.dimensao <= 0
        ):
            raise ValueError(
                "Dimensao do vetor invalida."
            )


# Validacao dos textos

def validar_texto(texto):

    if not isinstance(texto, str):
        raise ValueError(
            "O texto deve ser uma string."
        )

    texto = texto.strip()

    if not texto:
        raise ValueError(
            "O texto nao pode estar vazio."
        )

    return texto


# Validacao e normalizacao dos vetores

def normalizar_vetor(valores, dimensao=None):

    try:
        vetor = np.asarray(
            valores,
            dtype=np.float64
        )

    except (TypeError, ValueError) as erro:
        raise ValueError(
            "Vetor numerico invalido."
        ) from erro

    if vetor.ndim != 1 or vetor.size == 0:
        raise ValueError(
            "O vetor deve possuir uma dimensao."
        )

    if (
        dimensao is not None
        and vetor.size != dimensao
    ):
        raise ValueError(
            "Quantidade de dimensoes incorreta."
        )

    if not np.all(np.isfinite(vetor)):
        raise ValueError(
            "O vetor possui valores invalidos."
        )

    escala = np.max(np.abs(vetor))

    if escala == 0:
        raise ValueError(
            "Nao e possivel normalizar um vetor nulo."
        )

    vetor = vetor / escala
    norma = np.linalg.norm(vetor)

    return (vetor / norma).astype(np.float32)


# Estrutura de um embedding

@dataclass(frozen=True, eq=False)
class Embedding:

    modelo: str
    dimensao: int
    vetor: np.ndarray

    def __post_init__(self):

        ConfiguracaoEmbedding(
            modelo=self.modelo,
            dimensao=self.dimensao
        )

        vetor = normalizar_vetor(
            self.vetor,
            self.dimensao
        )

        vetor.setflags(write=False)

        object.__setattr__(
            self,
            "vetor",
            vetor
        )


# Geracao de embedding individual

def gerar_embedding(
    cliente,
    texto,
    configuracao=None
):

    if configuracao is None:
        configuracao = ConfiguracaoEmbedding()

    texto = validar_texto(texto)

    try:

        resposta = cliente.models.embed_content(
            model=configuracao.modelo,
            contents=texto,
            config=types.EmbedContentConfig(
                output_dimensionality=(
                    configuracao.dimensao
                )
            )
        )

    except Exception as erro:

        codigo = getattr(erro, "code", None)

        raise ErroEmbedding(
            "Falha na API de embeddings. "
            f"Codigo: {codigo}"
        ) from erro

    try:

        if (
            not resposta.embeddings
            or len(resposta.embeddings) != 1
        ):
            raise ValueError(
                "Quantidade inesperada de embeddings."
            )

        return Embedding(
            modelo=configuracao.modelo,
            dimensao=configuracao.dimensao,
            vetor=resposta.embeddings[0].values
        )

    except (
        AttributeError,
        TypeError,
        ValueError,
        IndexError
    ) as erro:

        raise ErroEmbedding(
            "A API retornou um embedding invalido."
        ) from erro


# Geracao sequencial de embeddings

def gerar_embeddings(
    cliente,
    textos,
    configuracao=None
):

    if configuracao is None:
        configuracao = ConfiguracaoEmbedding()

    if not isinstance(textos, (list, tuple)):
        raise ValueError(
            "Os textos devem formar uma lista ou tupla."
        )

    # Valida todos os textos antes de consumir a API

    textos = [
        validar_texto(texto)
        for texto in textos
    ]

    resultados = []

    for texto in textos:

        embedding = gerar_embedding(
            cliente,
            texto,
            configuracao
        )

        resultados.append(embedding)

    return resultados


# Similaridade de cosseno

def similaridade_cosseno(
    primeiro,
    segundo
):

    if primeiro.modelo != segundo.modelo:
        raise ValueError(
            "Nao e permitido comparar modelos diferentes."
        )

    if primeiro.dimensao != segundo.dimensao:
        raise ValueError(
            "Os vetores possuem dimensoes diferentes."
        )

    similaridade = float(
        np.dot(
            primeiro.vetor,
            segundo.vetor
        )
    )

    return float(
        np.clip(similaridade, -1.0, 1.0)
    )


# Ordenacao por similaridade semantica

def ordenar_por_similaridade(
    pergunta,
    candidatos
):

    resultados = []

    for indice, candidato in enumerate(candidatos):

        similaridade = similaridade_cosseno(
            pergunta,
            candidato
        )

        resultados.append(
            {
                "indice": indice,
                "similaridade": similaridade
            }
        )

    return sorted(
        resultados,
        key=lambda item: item["similaridade"],
        reverse=True
    )
