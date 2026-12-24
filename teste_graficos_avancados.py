import unittest
from io import BytesIO

import matplotlib.pyplot as plt
import numpy as np

from graficos import (
    grafico_excedentes,
    grafico_lucro_marginal
)

from ferramentas import (
    FERRAMENTAS,
    gerar_grafico_excedentes,
    gerar_grafico_lucro_marginal
)

from ia import preparar_ferramentas


class TesteGraficosAvancados(unittest.TestCase):

    def tearDown(self):
        plt.close("all")

    def verificar_ponto(self, fig, esperado):
        pontos = [
            ponto
            for colecao in fig.axes[0].collections
            for ponto in colecao.get_offsets()
        ]

        self.assertTrue(
            any(np.allclose(p, esperado) for p in pontos)
        )

    def test_equilibrio_excedentes(self):
        fig = grafico_excedentes(100, 2, 20, 2)
        self.verificar_ponto(fig, [20, 60])

    def test_areas_excedentes(self):
        fig = grafico_excedentes(100, 2, 20, 2)
        _, labels = fig.axes[0].get_legend_handles_labels()

        self.assertIn(
            "Excedente do consumidor: 400.00", labels
        )
        self.assertIn(
            "Excedente do produtor: 400.00", labels
        )

    def test_equilibrio_marginal(self):
        fig = grafico_lucro_marginal(100, 10, 2, 50)
        self.verificar_ponto(fig, [10, 50])

    def test_lucro_positivo(self):
        fig = grafico_lucro_marginal(100, 10, 2, 50)
        _, labels = fig.axes[0].get_legend_handles_labels()

        self.assertIn(
            "Lucro econômico: R$ 100.00", labels
        )

    def test_producao_com_prejuizo(self):
        fig = grafico_lucro_marginal(100, 10, 2, 30)
        _, labels = fig.axes[0].get_legend_handles_labels()

        self.assertIn(
            "Lucro econômico: R$ -50.00", labels
        )

    def test_suspensao(self):
        fig = grafico_lucro_marginal(100, 10, 2, 5)

        self.assertTrue(
            any(
                "Produção suspensa" in t.get_text()
                for t in fig.axes[0].texts
            )
        )

    def test_mercado_invalido(self):
        with self.assertRaises(ValueError):
            grafico_excedentes(20, 2, 100, 2)

    def test_preco_invalido(self):
        with self.assertRaises(ValueError):
            grafico_lucro_marginal(100, 10, 2, -1)

    def test_exportacao_png(self):
        figuras = [
            grafico_excedentes(100, 2, 20, 2),
            grafico_lucro_marginal(100, 10, 2, 50)
        ]

        for fig in figuras:
            with BytesIO() as buffer:
                fig.savefig(buffer, format="png")
                self.assertTrue(
                    buffer.getvalue().startswith(
                        b"\x89PNG\r\n\x1a\n"
                    )
                )

    def test_ferramentas_registradas(self):
        self.assertIn(
            gerar_grafico_excedentes, FERRAMENTAS
        )
        self.assertIn(
            gerar_grafico_lucro_marginal, FERRAMENTAS
        )

    def test_captura_solicitacoes(self):
        solicitacoes = []

        ferramentas = {
            f.__name__: f
            for f in preparar_ferramentas(solicitacoes)
        }

        ferramentas["gerar_grafico_excedentes"](
            100, 2, 20, 2
        )

        ferramentas["gerar_grafico_lucro_marginal"](
            100, 10, 2, 50
        )

        self.assertEqual(
            [s["tipo"] for s in solicitacoes],
            ["excedentes", "lucro_marginal"]
        )

    def test_solicitacao_duplicada(self):
        solicitacoes = []

        ferramentas = {
            f.__name__: f
            for f in preparar_ferramentas(solicitacoes)
        }

        for _ in range(2):
            ferramentas["gerar_grafico_excedentes"](
                100, 2, 20, 2
            )

        self.assertEqual(len(solicitacoes), 1)


if __name__ == "__main__":
    unittest.main()
