import unittest
import json
from io import StringIO
from contextlib import redirect_stdout
from unittest.mock import Mock

from ia_consumo import RegistroConsumo, RegistroChamada
from ia_contratos import (
    UsoTokens,
    RespostaRodada,
    ErroTemporario,
    ErroLimite
)
from ia_orquestrador import (
    OrcamentoGeracao,
    OrquestradorIA
)


class TesteConsumo(unittest.TestCase):

    def setUp(self):
        self.orcamento = OrcamentoGeracao()
        self.orquestrador = OrquestradorIA(
            Mock(), esperar=lambda _: None
        )

    def sessao(self, modelo="principal"):
        sessao = Mock()
        sessao.provedor = "gemini"
        sessao.modelo = modelo
        return sessao

    def resposta(self):
        return RespostaRodada(
            texto="Resposta teste",
            uso=UsoTokens(
                entrada=100,
                saida=20,
                total=120
            )
        )

    def test_consumo_conhecido(self):
        sessao = self.sessao()
        sessao.gerar.return_value = self.resposta()

        self.orquestrador.executar(
            sessao, self.orcamento
        )

        resumo = self.orcamento.consumo.resumo()
        grupo = resumo["modelos"][0]

        self.assertEqual(resumo["chamadas"], 1)
        self.assertEqual(grupo["modelo"], "principal")
        self.assertEqual(grupo["uso"]["total"], {
            "conhecido": 120,
            "completo": True
        })

    def test_retry_com_consumo_desconhecido(self):
        sessao = self.sessao()

        sessao.gerar.side_effect = [
            ErroTemporario("Falha simulada"),
            self.resposta()
        ]

        self.orquestrador.executar(
            sessao, self.orcamento
        )

        resumo = self.orcamento.consumo.resumo()
        grupo = resumo["modelos"][0]

        self.assertEqual(resumo["chamadas"], 2)
        self.assertEqual(grupo["falhas"], 1)
        self.assertEqual(grupo["sucessos"], 1)
        self.assertEqual(grupo["uso"]["total"], {
            "conhecido": 120,
            "completo": False
        })

    def test_consumo_separado_por_modelo(self):
        principal = self.sessao("principal")
        fallback = self.sessao("fallback")

        principal.gerar.side_effect = ErroLimite(
            "Limite simulado"
        )

        fallback.gerar.return_value = self.resposta()

        self.orquestrador.executar_com_fallback(
            [lambda: principal, lambda: fallback],
            self.orcamento
        )

        grupos = self.orcamento.consumo.resumo()["modelos"]

        self.assertEqual(len(grupos), 2)
        self.assertEqual(grupos[0]["modelo"], "principal")
        self.assertIsNone(
            grupos[0]["uso"]["total"]["conhecido"]
        )
        self.assertEqual(grupos[1]["modelo"], "fallback")
        self.assertEqual(
            grupos[1]["uso"]["total"]["conhecido"], 120
        )

    def test_zero_diferente_de_desconhecido(self):
        registro = RegistroConsumo()

        registro.registrar(
            RegistroChamada(
                numero=1,
                provedor="gemini",
                modelo="teste",
                duracao_ms=10,
                status="sucesso",
                uso=UsoTokens(cache=0)
            )
        )

        uso = registro.resumo()["modelos"][0]["uso"]

        self.assertEqual(uso["cache"]["conhecido"], 0)
        self.assertTrue(uso["cache"]["completo"])
        self.assertIsNone(uso["total"]["conhecido"])
        self.assertFalse(uso["total"]["completo"])

    def test_identificadores_independentes(self):
        self.assertNotEqual(
            RegistroConsumo().identificador,
            RegistroConsumo().identificador
        )

    def test_logs_json(self):
        sessao = self.sessao()
        sessao.gerar.return_value = self.resposta()

        self.orquestrador.executar(
            sessao, self.orcamento
        )

        saida = StringIO()

        with redirect_stdout(saida):
            self.orcamento.consumo.emitir_logs()

        linhas = saida.getvalue().splitlines()

        self.assertEqual(len(linhas), 2)

        for linha in linhas:
            dados = json.loads(linha.split(" ", 1)[1])

            self.assertEqual(
                dados["geracao_id"],
                self.orcamento.consumo.identificador
            )

        self.assertNotIn("Resposta teste", saida.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
