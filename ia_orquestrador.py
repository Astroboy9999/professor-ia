"""Orquestracao de ferramentas independente de provedor."""

from dataclasses import dataclass, field
import json
from fractions import Fraction
import time

from ia_contratos import (
    ResultadoFerramenta,
    UsoTokens,
    ErroTemporario,
    ErroLimite,
    ErroOrquestracao
)


MAX_RODADAS = 4
MAX_CHAMADAS = 10
MAX_EXECUCOES = 16
MAX_TENTATIVAS = 3


@dataclass
class OrcamentoGeracao:
    chamadas: int = 0
    execucoes: int = 0
    usos: list[UsoTokens] = field(default_factory=list)
    resultados: dict = field(default_factory=dict)
    resultados_sessao: list = field(default_factory=list)

    def registrar_chamada(self):
        if self.chamadas >= MAX_CHAMADAS:
            raise ErroOrquestracao(
                "Limite global de chamadas atingido."
            )

        self.chamadas += 1

    def registrar_execucao(self):
        if self.execucoes >= MAX_EXECUCOES:
            raise ErroOrquestracao(
                "Limite de execucoes atingido."
            )

        self.execucoes += 1

    def uso_acumulado(self):
        acumulado = {}

        for campo in UsoTokens.__dataclass_fields__:
            valores = [
                getattr(uso, campo)
                for uso in self.usos
            ]

            acumulado[campo] = (
                sum(valores)
                if valores and all(
                    valor is not None
                    for valor in valores
                )
                else None
            )

        return UsoTokens(**acumulado)


class OrquestradorIA:

    def __init__(
        self,
        registro,
        esperar=time.sleep
    ):
        self._registro = registro
        self._esperar = esperar

    def _gerar(
        self,
        sessao,
        orcamento,
        permitir_ferramentas
    ):
        for tentativa in range(MAX_TENTATIVAS):

            orcamento.registrar_chamada()

            try:
                resposta = sessao.gerar(
                    permitir_ferramentas
                )

                orcamento.usos.append(resposta.uso)
                return resposta

            except ErroTemporario:
                if (
                    tentativa == MAX_TENTATIVAS - 1
                    or orcamento.chamadas >= MAX_CHAMADAS
                ):
                    raise

                self._esperar(2 ** (tentativa + 1))

    def _executar(self, chamada, orcamento):

        try:
            argumentos = self._registro.validar(
                chamada.nome,
                chamada.argumentos
            )

            chave = (
                chamada.nome,
                tuple(
                    (nome, Fraction(str(valor)))
                    for nome, valor in sorted(
                        argumentos.items()
                    )
                )
            )

        except Exception:
            return ResultadoFerramenta(
                nome=chamada.nome,
                identificador=chamada.identificador,
                resultado={
                    "erro": "Ferramenta ou argumentos invalidos."
                },
                sucesso=False
            )

        if chave not in orcamento.resultados:

            orcamento.registrar_execucao()

            try:
                resultado = self._registro.executar(
                    chamada.nome,
                    argumentos
                )

                if not isinstance(resultado, dict):
                    resultado = {"resultado": resultado}

                json.dumps(resultado, allow_nan=False)

                sucesso = True

            except Exception:
                resultado = {
                    "erro": "Falha na execucao da ferramenta."
                }
                sucesso = False

            orcamento.resultados[chave] = (
                resultado,
                sucesso
            )

        resultado, sucesso = orcamento.resultados[chave]

        return ResultadoFerramenta(
            nome=chamada.nome,
            identificador=chamada.identificador,
            resultado=resultado,
            sucesso=sucesso
        )

    def executar(self, sessao, orcamento=None):

        if orcamento is None:
            orcamento = OrcamentoGeracao()

        orcamento.resultados_sessao.clear()

        for rodada in range(MAX_RODADAS + 1):

            permitir = rodada < MAX_RODADAS

            resposta = self._gerar(
                sessao,
                orcamento,
                permitir
            )

            if not resposta.chamadas:

                if resposta.texto and resposta.texto.strip():
                    return resposta.texto

                raise ErroOrquestracao(
                    "O modelo retornou uma resposta vazia."
                )

            if not permitir:
                raise ErroOrquestracao(
                    "Limite de rodadas de ferramentas atingido."
                )

            if len(resposta.chamadas) > MAX_EXECUCOES:
                raise ErroOrquestracao(
                    "Quantidade excessiva de ferramentas."
                )

            resultados = [
                self._executar(chamada, orcamento)
                for chamada in resposta.chamadas
            ]

            sessao.adicionar_resultados(resultados)

            orcamento.resultados_sessao.extend(
                resultado.resultado
                for resultado in resultados
                if resultado.sucesso
            )

        raise ErroOrquestracao(
            "Nao foi possivel concluir a geracao."
        )

    def executar_com_fallback(
        self,
        fabricas,
        orcamento=None
    ):
        if orcamento is None:
            orcamento = OrcamentoGeracao()

        fabricas = tuple(fabricas)

        if not fabricas:
            raise ErroOrquestracao(
                "Nenhum modelo configurado."
            )

        for indice, fabrica in enumerate(fabricas):

            try:
                return self.executar(
                    fabrica(),
                    orcamento
                )

            except (ErroTemporario, ErroLimite):
                if (
                    indice == len(fabricas) - 1
                    or orcamento.chamadas >= MAX_CHAMADAS
                ):
                    raise
