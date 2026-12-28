"""Adaptador OpenAI para o orquestrador multimodelo."""

import json

from openai import APIConnectionError, APITimeoutError

from ia_contratos import (
    ChamadaFerramenta,
    RespostaRodada,
    UsoTokens,
    ErroTemporario,
    ErroLimite,
    ErroPermanente,
    ErroOrquestracao
)


def normalizar_uso(uso):
    entrada = getattr(uso, "input_tokens", None)
    saida = getattr(uso, "output_tokens", None)

    detalhes_entrada = getattr(
        uso, "input_tokens_details", None
    )

    detalhes_saida = getattr(
        uso, "output_tokens_details", None
    )

    return UsoTokens(
        entrada=entrada,
        saida=saida,
        total=getattr(uso, "total_tokens", None),
        raciocinio=getattr(
            detalhes_saida, "reasoning_tokens", None
        ),
        cache=getattr(
            detalhes_entrada, "cached_tokens", None
        )
    )


def normalizar_erro(erro):
    codigo = getattr(erro, "status_code", None)

    if codigo == 429:
        classe = ErroLimite

    elif (
        codigo in {408, 409, 500, 502, 503, 504}
        or isinstance(
            erro,
            (APIConnectionError, APITimeoutError)
        )
    ):
        classe = ErroTemporario

    else:
        classe = ErroPermanente

    return classe(
        f"Falha na comunicacao com OpenAI ({codigo}).",
        codigo
    )


class ProvedorOpenAI:

    nome = "openai"

    def __init__(self, cliente):
        self._cliente = cliente

    def fechar(self):
        fechar = getattr(self._cliente, "close", None)

        if callable(fechar):
            fechar()

    def criar_sessao(self, requisicao, esquemas):
        return SessaoOpenAI(
            self._cliente,
            requisicao,
            esquemas
        )


class SessaoOpenAI:

    provedor = "openai"

    @property
    def modelo(self):
        return self._requisicao.modelo

    def __init__(self, cliente, requisicao, esquemas):
        self._cliente = cliente
        self._requisicao = requisicao
        self._pendentes = ()

        self._conteudos = [
            {
                "role": "user",
                "content": requisicao.prompt
            }
        ]

        self._ferramentas = [
            {
                "type": "function",
                "name": esquema["name"],
                "description": esquema["description"],
                "parameters": esquema["parameters"],
                "strict": False
            }
            for esquema in esquemas
        ]

    def gerar(self, permitir_ferramentas=True):

        if self._pendentes:
            raise ErroOrquestracao(
                "Existem ferramentas aguardando resultados."
            )

        try:
            resposta = self._cliente.responses.create(
                model=self._requisicao.modelo,
                instructions=(
                    self._requisicao.instrucao_sistema
                ),
                input=list(self._conteudos),
                tools=self._ferramentas,
                tool_choice=(
                    "auto"
                    if permitir_ferramentas
                    else "none"
                ),
                store=False,
                include=["reasoning.encrypted_content"],
                max_output_tokens=8192
            )

        except Exception as erro:
            raise normalizar_erro(erro) from erro

        uso = normalizar_uso(
            getattr(resposta, "usage", None)
        )

        if getattr(resposta, "status", None) in {
            "incomplete", "failed", "cancelled"
        }:
            return RespostaRodada(uso=uso)

        chamadas = []
        itens = list(resposta.output or [])

        for item in itens:

            if item.type != "function_call":
                continue

            try:
                argumentos = json.loads(item.arguments)

                if not isinstance(argumentos, dict):
                    argumentos = None

            except (ValueError, TypeError):
                argumentos = None

            chamadas.append(
                ChamadaFerramenta(
                    nome=item.name,
                    argumentos=argumentos,
                    identificador=item.call_id
                )
            )

        # Preserva os itens originais, incluindo
        # chamadas e contexto de raciocinio criptografado.
        self._conteudos.extend(itens)
        self._pendentes = tuple(chamadas)

        return RespostaRodada(
            texto=resposta.output_text or None,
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

        itens = []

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

            itens.append({
                "type": "function_call_output",
                "call_id": resultado.identificador,
                "output": json.dumps(
                    resultado.resultado,
                    ensure_ascii=False,
                    allow_nan=False
                )
            })

        self._conteudos.extend(itens)
        self._pendentes = ()
