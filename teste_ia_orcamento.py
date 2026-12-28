import unittest
from unittest.mock import Mock

from ia_contratos import (
    UsoTokens,
    RespostaRodada,
    ChamadaFerramenta,
    ErroOrquestracao
)

from ia_orquestrador import (
    OrcamentoGeracao,
    OrquestradorIA
)


class TesteOrcamento(unittest.TestCase):

    def setUp(self):
        self.orcamento = OrcamentoGeracao(
            limite_tokens=1000
        )

    def test_consumo_abaixo_limite(self):
        self.orcamento.usos.append(
            UsoTokens(total=500)
        )

        self.orcamento.registrar_chamada()

        self.assertEqual(
            self.orcamento.chamadas, 1
        )

    def test_limite_exato(self):
        self.orcamento.usos.append(
            UsoTokens(total=1000)
        )

        with self.assertRaises(ErroOrquestracao):
            self.orcamento.registrar_chamada()

        self.assertEqual(
            self.orcamento.chamadas, 0
        )

    def test_limite_ultrapassado(self):
        self.orcamento.usos.append(
            UsoTokens(total=1200)
        )

        with self.assertRaises(ErroOrquestracao):
            self.orcamento.registrar_chamada()

    def test_metadados_parciais(self):
        self.orcamento.usos.extend([
            UsoTokens(total=600),
            UsoTokens(),
            UsoTokens(total=400)
        ])

        self.assertEqual(
            self.orcamento.tokens_conhecidos(),
            1000
        )

        self.assertIsNone(
            self.orcamento.uso_acumulado().total
        )

        with self.assertRaises(ErroOrquestracao):
            self.orcamento.registrar_chamada()

    def test_metadados_ausentes(self):
        self.orcamento.usos.append(UsoTokens())

        self.orcamento.registrar_chamada()

        self.assertEqual(
            self.orcamento.chamadas, 1
        )

    def test_limites_invalidos(self):
        for valor in (0, -1, True, 1.5, None):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    OrcamentoGeracao(
                        limite_tokens=valor
                    )

    def test_resposta_final_preservada(self):
        sessao = Mock()

        sessao.gerar.return_value = RespostaRodada(
            texto="Resposta completa",
            uso=UsoTokens(total=1200)
        )

        orquestrador = OrquestradorIA(Mock())

        resposta = orquestrador.executar(
            sessao, self.orcamento
        )

        self.assertEqual(
            resposta, "Resposta completa"
        )

        sessao.gerar.assert_called_once()

    def test_interrompe_antes_da_ferramenta(self):
        sessao = Mock()
        registro = Mock()

        sessao.gerar.return_value = RespostaRodada(
            chamadas=(
                ChamadaFerramenta(
                    nome="calcular_equilibrio_mercado",
                    argumentos={
                        "a": 100,
                        "b": 2,
                        "c": 20,
                        "d": 2
                    }
                ),
            ),
            uso=UsoTokens(total=1000)
        )

        orquestrador = OrquestradorIA(registro)

        with self.assertRaises(ErroOrquestracao):
            orquestrador.executar(
                sessao, self.orcamento
            )

        sessao.gerar.assert_called_once()
        registro.executar.assert_not_called()

    def test_orcamento_compartilhado(self):
        self.orcamento.usos.append(
            UsoTokens(total=1000)
        )

        sessao = Mock()
        orquestrador = OrquestradorIA(Mock())

        with self.assertRaises(ErroOrquestracao):
            orquestrador.executar_com_fallback(
                [lambda: sessao],
                self.orcamento
            )

        sessao.gerar.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
