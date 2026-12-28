"""Configuracao dos provedores de geracao de respostas."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ConfiguracaoProvedor:

    nome: str
    rotulo: str
    chave: str
    modelo: str
    fallback: Optional[str] = None


def obter_configuracoes(secrets):

    configuracoes = {}

    candidatos = (
        ("openai", "OpenAI - GPT", "OPENAI"),
        ("claude", "Anthropic - Claude", "ANTHROPIC")
    )

    for nome, rotulo, prefixo in candidatos:

        chave = secrets.get(
            f"{prefixo}_API_KEY", ""
        )

        modelo = secrets.get(
            f"{prefixo}_MODEL", ""
        )

        fallback = secrets.get(
            f"{prefixo}_MODEL_FALLBACK", ""
        )

        if not isinstance(chave, str):
            continue

        if not isinstance(modelo, str):
            continue

        if not chave.strip() or not modelo.strip():
            continue

        configuracoes[nome] = ConfiguracaoProvedor(
            nome=nome,
            rotulo=rotulo,
            chave=f"{prefixo}_API_KEY",
            modelo=modelo.strip(),
            fallback=(
                fallback.strip()
                if isinstance(fallback, str)
                else None
            ) or None
        )

    return configuracoes


def provedores_disponiveis(secrets):

    disponiveis = {
        "gemini": "Google Gemini"
    }

    for nome, configuracao in (
        obter_configuracoes(secrets).items()
    ):
        disponiveis[nome] = configuracao.rotulo

    return disponiveis
