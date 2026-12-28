"""Adaptador do Google Gemini para os contratos de ia_contratos.

Concentra o unico ponto que conhece o SDK google-genai na geracao de
texto. Prompts, modelos, ferramentas e configuracao continuam
definidos em ia.py e chegam aqui pela requisicao.
"""

from typing import Any

from google.genai import types

from ia_contratos import RequisicaoGeracao, RespostaGeracao


class ProvedorGemini:
    """Implementa ProvedorGeracao sobre o SDK google-genai."""

    nome = "gemini"

    def __init__(self, cliente: Any):
        self._cliente = cliente

    @property
    def cliente(self) -> Any:
        """Cliente Gemini usado nas chamadas."""
        return self._cliente

    def gerar(
        self,
        requisicao: RequisicaoGeracao
    ) -> RespostaGeracao:
        resposta = self._cliente.models.generate_content(
            model=requisicao.modelo,
            contents=requisicao.prompt,
            config=types.GenerateContentConfig(
                system_instruction=requisicao.instrucao_sistema,
                tools=requisicao.ferramentas
            )
        )

        return RespostaGeracao(
            texto=resposta.text,
            modelo=requisicao.modelo,
            uso=getattr(resposta, "usage_metadata", None)
        )
