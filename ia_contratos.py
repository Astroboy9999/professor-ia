"""Contratos independentes de provedor para a camada de IA.

Este modulo nao importa SDKs de fornecedores: descreve apenas as
estruturas de dados e as interfaces que os adaptadores implementam.

A geracao de texto e os embeddings sao contratos separados. Um
provedor de texto implementa somente ProvedorGeracao; embeddings sao
um contrato opcional e independente (ProvedorEmbeddings).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import (
    Any,
    Callable,
    Optional,
    Protocol,
    Sequence,
    runtime_checkable
)


@dataclass(frozen=True)
class RequisicaoGeracao:
    """Pedido de geracao de texto, sem dependencia de provedor."""

    prompt: str
    instrucao_sistema: str = ""
    modelo: str = ""
    ferramentas: Sequence[Callable[..., Any]] = field(
        default_factory=tuple
    )


@dataclass(frozen=True)
class RespostaGeracao:
    """Resposta de texto normalizada pelo adaptador."""

    texto: Optional[str] = None
    modelo: str = ""
    uso: Optional[Any] = None

    @property
    def usage_metadata(self) -> Optional[Any]:
        """Metadados de uso no formato lido por registrar_tokens."""
        return self.uso


@dataclass(frozen=True)
class RequisicaoEmbedding:
    """Pedido de embeddings, sem dependencia de provedor."""

    textos: Sequence[str] = field(default_factory=tuple)
    modelo: str = ""


@dataclass(frozen=True)
class RespostaEmbedding:
    """Vetores normalizados pelo adaptador de embeddings."""

    vetores: Sequence[Sequence[float]] = field(
        default_factory=tuple
    )
    modelo: str = ""


@runtime_checkable
class ProvedorGeracao(Protocol):
    """Contrato de um provedor de geracao de texto."""

    nome: str

    def gerar(
        self,
        requisicao: RequisicaoGeracao
    ) -> RespostaGeracao:
        """Gera texto para a requisicao informada."""
        ...


@runtime_checkable
class ProvedorEmbeddings(Protocol):
    """Contrato de um provedor de embeddings.

    Independente de ProvedorGeracao: provedores de texto nao precisam
    implementar este contrato.
    """

    nome: str

    def gerar_embeddings(
        self,
        requisicao: RequisicaoEmbedding
    ) -> RespostaEmbedding:
        """Gera vetores para os textos informados."""
        ...
