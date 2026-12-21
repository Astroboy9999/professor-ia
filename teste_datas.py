import unittest
from datetime import date

from datas import (
    data_brasilia,
    formatar_data_brasilia
)
from desempenho import calcular_evolucao


class TesteDatas(unittest.TestCase):

    def test_conversao_utc(self):
        self.assertEqual(
            formatar_data_brasilia(
                "2026-12-17T02:30:00Z", True
            ),
            "16/12/2026 às 23:30"
        )

    def test_fuso_brasileiro(self):
        self.assertEqual(
            data_brasilia("2026-12-16T23:30:00-03:00"),
            date(2026, 12, 16)
        )

    def test_mudanca_de_dia(self):
        self.assertEqual(
            data_brasilia("2026-12-17T03:30:00Z"),
            date(2026, 12, 17)
        )

    def test_data_sem_fuso(self):
        self.assertEqual(
            formatar_data_brasilia(
                "2026-12-17T12:00:00", True
            ),
            "17/12/2026 às 09:00"
        )

    def test_data_invalida(self):
        self.assertIsNone(
            data_brasilia("data invalida")
        )
        self.assertEqual(
            formatar_data_brasilia("data invalida"),
            "Data indisponível"
        )

    def test_data_ausente(self):
        self.assertIsNone(data_brasilia(None))
        self.assertEqual(
            formatar_data_brasilia(None),
            "Data indisponível"
        )

    def test_formatacao_sem_hora(self):
        self.assertEqual(
            formatar_data_brasilia(
                "2026-12-17T02:30:00Z"
            ),
            "16/12/2026"
        )

    def test_agrupamento_diario_brasilia(self):
        resultados = [
            {
                "criado_em": "2026-12-16T23:00:00Z",
                "nota": 1
            },
            {
                "criado_em": "2026-12-17T02:30:00Z",
                "nota": 0
            },
            {
                "criado_em": "2026-12-17T03:30:00Z",
                "nota": 1
            }
        ]

        evolucao = calcular_evolucao(resultados)

        self.assertEqual(len(evolucao), 2)
        self.assertEqual(evolucao[0]["data"], "2026-12-16")
        self.assertEqual(evolucao[0]["respondidas"], 2)
        self.assertAlmostEqual(
            evolucao[0]["aproveitamento_diario"], 0.5
        )
        self.assertEqual(evolucao[1]["data"], "2026-12-17")
        self.assertEqual(evolucao[1]["respondidas"], 1)
        self.assertAlmostEqual(
            evolucao[1]["aproveitamento_acumulado"], 2 / 3
        )


if __name__ == "__main__":
    unittest.main()
