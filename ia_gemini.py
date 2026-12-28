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

    def fechar(self):
        fechar = getattr(self._cliente, "close", None)

        if callable(fechar):
            fechar()

    def criar_sessao(self, requisicao, esquemas):
        return SessaoGemini(
            self._cliente,
            requisicao,
            esquemas
        )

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


from ia_contratos import (
    ChamadaFerramenta,
    RespostaRodada,
    UsoTokens,
    ErroTemporario,
    ErroLimite,
    ErroPermanente,
    ErroOrquestracao
)


def normalizar_uso(metadados):
    campos = {
        "entrada": "prompt_token_count",
        "saida": "candidates_token_count",
        "total": "total_token_count",
        "raciocinio": "thoughts_token_count",
        "cache": "cached_content_token_count",
        "ferramentas": "tool_use_prompt_token_count"
    }

    def obter(nome):
        if isinstance(metadados, dict):
            return metadados.get(nome)
        return getattr(metadados, nome, None)

    return UsoTokens(**{
        destino: obter(origem)
        for destino, origem in campos.items()
    })


def normalizar_erro(erro):
    codigo = getattr(erro, "code", None)

    if str(codigo) == "429":
        classe = ErroLimite
    elif str(codigo) in {"500", "502", "503", "504"}:
        classe = ErroTemporario
    else:
        classe = ErroPermanente

    return classe(
        f"Falha na comunicacao com Gemini ({codigo}).",
        codigo
    )


class SessaoGemini:
    """Sessao com execucao explicita de ferramentas."""

    provedor = "gemini"

    @property
    def modelo(self):
        return self._requisicao.modelo

    def __init__(self, cliente, requisicao, esquemas):
        self._cliente = cliente
        self._requisicao = requisicao
        self._pendentes = ()

        self._conteudos = [
            types.Content(
                role="user",
                parts=[
                    types.Part(text=requisicao.prompt)
                ]
            )
        ]

        self._ferramentas = [
            types.Tool(
                function_declarations=[
                    types.FunctionDeclaration(
                        name=esquema["name"],
                        description=esquema["description"],
                        parameters_json_schema=esquema["parameters"]
                    )
                    for esquema in esquemas
                ]
            )
        ]

    def gerar(self, permitir_ferramentas=True):

        if self._pendentes:
            raise ErroOrquestracao(
                "Existem ferramentas aguardando resultados."
            )

        config = types.GenerateContentConfig(
            system_instruction=(
                self._requisicao.instrucao_sistema
            ),
            tools=self._ferramentas,
            candidate_count=1,
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            ),
            tool_config=types.ToolConfig(
                function_calling_config=(
                    types.FunctionCallingConfig(
                        mode=(
                            "AUTO"
                            if permitir_ferramentas
                            else "NONE"
                        )
                    )
                )
            )
        )

        try:
            resposta = self._cliente.models.generate_content(
                model=self._requisicao.modelo,
                contents=list(self._conteudos),
                config=config
            )
        except Exception as erro:
            raise normalizar_erro(erro) from erro

        uso = normalizar_uso(
            getattr(resposta, "usage_metadata", None)
        )

        candidatos = resposta.candidates or []

        if not candidatos:
            return RespostaRodada(uso=uso)

        conteudo = candidatos[0].content

        if conteudo is None:
            return RespostaRodada(uso=uso)

        textos = []
        chamadas = []

        for parte in conteudo.parts or []:

            if parte.text and not parte.thought:
                textos.append(parte.text)

            chamada = parte.function_call

            if chamada is not None:
                chamadas.append(
                    ChamadaFerramenta(
                        nome=chamada.name or "",
                        argumentos=dict(chamada.args or {}),
                        identificador=chamada.id
                    )
                )

        # Preserva o conteudo original, inclusive
        # thought signatures e metadados do Gemini.
        self._conteudos.append(conteudo)
        self._pendentes = tuple(chamadas)

        return RespostaRodada(
            texto="\n".join(textos) or None,
            chamadas=self._pendentes,
            uso=uso
        )

    def adicionar_resultados(self, resultados):

        resultados = tuple(resultados)

        if not self._pendentes:
            raise ErroOrquestracao(
                "Nenhuma ferramenta pendente."
            )

        if len(resultados) != len(self._pendentes):
            raise ErroOrquestracao(
                "Quantidade incorreta de resultados."
            )

        partes = []

        for chamada, resultado in zip(
            self._pendentes, resultados
        ):
            if (
                chamada.nome != resultado.nome
                or chamada.identificador
                != resultado.identificador
            ):
                raise ErroOrquestracao(
                    "Resultado incompativel com a chamada."
                )

            partes.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        name=resultado.nome,
                        id=resultado.identificador,
                        response=resultado.resultado
                    )
                )
            )

        self._conteudos.append(
            types.Content(
                role="user",
                parts=partes
            )
        )

        self._pendentes = ()
