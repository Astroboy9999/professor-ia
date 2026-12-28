"""Registro minimo e extensivel de provedores de IA.

Guarda fabricas de provedores por nome. Novos provedores de geracao
podem ser adicionados sem alterar o codigo que os consome.
"""

from typing import Callable, Dict, List

from ia_contratos import ProvedorGeracao


class ProvedorNaoRegistrado(KeyError):
    """Levantado quando o provedor solicitado nao esta registrado."""


FabricaProvedor = Callable[..., ProvedorGeracao]

_PROVEDORES: Dict[str, FabricaProvedor] = {}


def registrar_provedor(
    nome: str,
    fabrica: FabricaProvedor
) -> None:
    """Registra (ou substitui) a fabrica de um provedor."""
    if not nome:
        raise ValueError("O nome do provedor nao pode ser vazio.")

    _PROVEDORES[nome] = fabrica


def obter_provedor(nome: str) -> FabricaProvedor:
    """Devolve a fabrica registrada para o nome informado."""
    try:
        return _PROVEDORES[nome]
    except KeyError:
        raise ProvedorNaoRegistrado(
            f"Provedor de IA nao registrado: {nome}"
        ) from None


def remover_provedor(nome: str) -> bool:
    """Remove um provedor registrado.

    Devolve True quando havia um provedor com o nome informado.
    """
    return _PROVEDORES.pop(nome, None) is not None


def listar_provedores() -> List[str]:
    """Nomes dos provedores registrados, em ordem alfabetica."""
    return sorted(_PROVEDORES)
