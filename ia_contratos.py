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


@dataclass(frozen=True)
class ChamadaFerramenta:
    """Solicitacao de ferramenta feita pelo modelo."""

    nome: str
    argumentos: dict[str, Any]
    identificador: Optional[str] = None


@dataclass(frozen=True)
class ResultadoFerramenta:
    """Resultado da execucao controlada de uma ferramenta."""

    nome: str
    resultado: dict[str, Any]
    identificador: Optional[str] = None
    sucesso: bool = True


@dataclass(frozen=True)
class UsoTokens:
    """Metadados normalizados de consumo."""

    entrada: Optional[int] = None
    saida: Optional[int] = None
    total: Optional[int] = None
    raciocinio: Optional[int] = None
    cache: Optional[int] = None
    ferramentas: Optional[int] = None
    cache_criacao: Optional[int] = None


@dataclass(frozen=True)
class RespostaRodada:
    """Resposta de uma rodada de comunicacao com o modelo."""

    texto: Optional[str] = None
    chamadas: Sequence[ChamadaFerramenta] = field(
        default_factory=tuple
    )
    uso: UsoTokens = field(default_factory=UsoTokens)


class ErroProvedor(RuntimeError):
    """Erro normalizado de comunicacao com um provedor."""

    def __init__(self, mensagem, codigo=None):
        super().__init__(mensagem)
        self.code = codigo


class ErroTemporario(ErroProvedor):
    """Falha potencialmente recuperavel."""


class ErroLimite(ErroProvedor):
    """Limite de utilizacao atingido."""


class ErroPermanente(ErroProvedor):
    """Falha que nao deve ser repetida automaticamente."""


class ErroOrquestracao(RuntimeError):
    """Falha ou limite do fluxo de orquestracao."""


@runtime_checkable
class SessaoGeracao(Protocol):
    """Sessao de comunicacao controlada pelo orquestrador."""

    def gerar(
        self,
        permitir_ferramentas: bool = True
    ) -> RespostaRodada:
        ...

    def adicionar_resultados(
        self,
        resultados: Sequence[ResultadoFerramenta]
    ) -> None:
        ...


@runtime_checkable
class ProvedorOrquestrado(Protocol):
    """Provedor compativel com o orquestrador multimodelo."""

    nome: str

    def criar_sessao(
        self,
        requisicao: RequisicaoGeracao,
        esquemas: Sequence[dict[str, Any]]
    ) -> SessaoGeracao:
        ...
