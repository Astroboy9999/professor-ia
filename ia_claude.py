"""Adaptador Claude para o orquestrador multimodelo."""

import json

from anthropic import APIConnectionError, APITimeoutError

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

    cache_leitura = getattr(
        uso, "cache_read_input_tokens", None
    )

    cache_criacao = getattr(
        uso, "cache_creation_input_tokens", None
    )

    if entrada is not None:
        entrada += (
            (cache_leitura or 0)
            + (cache_criacao or 0)
        )

    total = None

    if entrada is not None and saida is not None:
        total = entrada + saida

    return UsoTokens(
        entrada=entrada,
        saida=saida,
        total=total,
        cache=cache_leitura,
        cache_criacao=cache_criacao
    )


def normalizar_erro(erro):

    codigo = getattr(erro, "status_code", None)

    if codigo == 429:
        classe = ErroLimite

    elif (
        codigo in {408, 409, 500, 502, 503, 504, 529}
        or isinstance(
            erro,
            (APIConnectionError, APITimeoutError)
        )
    ):
        classe = ErroTemporario

    else:
        classe = ErroPermanente

    return classe(
        f"Falha na comunicacao com Claude ({codigo}).",
        codigo
    )


class ProvedorClaude:

    nome = "claude"

    def __init__(self, cliente):
        self._cliente = cliente

    def fechar(self):
        fechar = getattr(self._cliente, "close", None)

        if callable(fechar):
            fechar()

    def criar_sessao(self, requisicao, esquemas):
        return SessaoClaude(
            self._cliente,
            requisicao,
            esquemas
        )


class SessaoClaude:

    provedor = "claude"

    @property
    def modelo(self):
        return self._requisicao.modelo

    def __init__(self, cliente, requisicao, esquemas):

        self._cliente = cliente
        self._requisicao = requisicao
        self._pendentes = ()

        self._mensagens = [
            {
                "role": "user",
                "content": requisicao.prompt
            }
        ]

        self._ferramentas = [
            {
                "name": esquema["name"],
                "description": esquema["description"],
                "input_schema": esquema["parameters"]
            }
            for esquema in esquemas
        ]

    def gerar(self, permitir_ferramentas=True):

        if self._pendentes:
            raise ErroOrquestracao(
                "Existem ferramentas aguardando resultados."
            )

        parametros = {
            "model": self._requisicao.modelo,
            "messages": list(self._mensagens),
            "max_tokens": 8192
        }

        if self._requisicao.instrucao_sistema:
            parametros["system"] = (
                self._requisicao.instrucao_sistema
            )

        if self._ferramentas:
            parametros["tools"] = self._ferramentas

            parametros["tool_choice"] = {
                "type": (
                    "auto"
                    if permitir_ferramentas
                    else "none"
                )
            }

        try:
            resposta = self._cliente.messages.create(
                **parametros
            )

        except Exception as erro:
            raise normalizar_erro(erro) from erro

        uso = normalizar_uso(
            getattr(resposta, "usage", None)
        )

        if getattr(resposta, "stop_reason", None) in {
            "max_tokens",
            "refusal",
            "pause_turn",
            "model_context_window_exceeded"
        }:
            return RespostaRodada(uso=uso)

        textos = []
        chamadas = []

        blocos = list(resposta.content or [])

        for bloco in blocos:

            if bloco.type == "text":
                textos.append(bloco.text)

            elif bloco.type == "tool_use":

                chamadas.append(
                    ChamadaFerramenta(
                        nome=bloco.name,
                        argumentos=bloco.input,
                        identificador=bloco.id
                    )
                )

        self._mensagens.append({
            "role": "assistant",
            "content": [
                bloco.model_dump(
                    mode="json",
                    exclude_none=True
                )
                for bloco in blocos
            ]
        })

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

        blocos = []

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

            blocos.append({
                "type": "tool_result",
                "tool_use_id": resultado.identificador,
                "content": json.dumps(
                    resultado.resultado,
                    ensure_ascii=False,
                    allow_nan=False
                ),
                "is_error": not resultado.sucesso
            })

        self._mensagens.append({
            "role": "user",
            "content": blocos
        })

        self._pendentes = ()
