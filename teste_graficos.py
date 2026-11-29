
import unittest
from io import BytesIO

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from matplotlib.figure import Figure

from graficos import (
    grafico_oferta_demanda,
    grafico_custos_producao,
    grafico_maximizacao_lucro
)


class TesteGraficos(unittest.TestCase):

    def tearDown(self):
        plt.close("all")

    # OFERTA E DEMANDA

    def test_oferta_demanda_figura(self):
        fig = grafico_oferta_demanda(
            100, 2, 20, 2
        )

        self.assertIsInstance(fig, Figure)

    def test_equilibrio_mercado(self):
        fig = grafico_oferta_demanda(
            100, 2, 20, 2
        )

        ax = fig.axes[0]

        pontos = [
            ponto
            for colecao in ax.collections
            for ponto in colecao.get_offsets()
        ]

        self.assertTrue(
            any(
                np.allclose(ponto, [20, 60])
                for ponto in pontos
            )
        )

    def test_oferta_demanda_eixos(self):
        fig = grafico_oferta_demanda(
            100, 2, 20, 2
        )

        ax = fig.axes[0]

        self.assertTrue(ax.get_xlabel())
        self.assertTrue(ax.get_ylabel())
        self.assertTrue(ax.get_title())

    # CUSTOS DE PRODUCAO

    def test_custos_figura(self):
        fig = grafico_custos_producao(
            500, 20, 4
        )

        self.assertIsInstance(fig, Figure)

    def test_custos_quantidade_curvas(self):
        fig = grafico_custos_producao(
            500, 20, 4
        )

        ax = fig.axes[0]

        self.assertGreaterEqual(
            len(ax.lines), 4
        )

    def test_custo_medio_minimo(self):
        fig = grafico_custos_producao(
            500, 20, 4
        )

        q_minimo = np.sqrt(500 / 4)
        ctme_minimo = 20 + 8 * q_minimo

        pontos = [
            ponto
            for colecao in fig.axes[0].collections
            for ponto in colecao.get_offsets()
        ]

        self.assertTrue(
            any(
                np.allclose(
                    ponto,
                    [q_minimo, ctme_minimo]
                )
                for ponto in pontos
            )
        )

    def test_custo_fixo_invalido(self):
        with self.assertRaises(ValueError):
            grafico_custos_producao(
                -500, 20, 4
            )

    def test_coeficiente_custo_invalido(self):
        with self.assertRaises(ValueError):
            grafico_custos_producao(
                500, 20, 0
            )

    # MAXIMIZACAO DE LUCRO

    def test_lucro_figura(self):
        fig = grafico_maximizacao_lucro(
            500, 20, 4, 180
        )

        self.assertIsInstance(fig, Figure)

    def test_lucro_maximo(self):
        fig = grafico_maximizacao_lucro(
            500, 20, 4, 180
        )

        pontos = [
            ponto
            for colecao in fig.axes[0].collections
            for ponto in colecao.get_offsets()
        ]

        self.assertTrue(
            any(
                np.allclose(ponto, [20, 1100])
                for ponto in pontos
            )
        )

    def test_producao_com_prejuizo(self):
        fig = grafico_maximizacao_lucro(
            500, 20, 4, 60
        )

        pontos = [
            ponto
            for colecao in fig.axes[0].collections
            for ponto in colecao.get_offsets()
        ]

        self.assertTrue(
            any(
                np.allclose(ponto, [5, -400])
                for ponto in pontos
            )
        )

    def test_suspensao_producao(self):
        fig = grafico_maximizacao_lucro(
            500, 20, 4, 10
        )

        pontos = [
            ponto
            for colecao in fig.axes[0].collections
            for ponto in colecao.get_offsets()
        ]

        self.assertTrue(
            any(
                np.allclose(ponto, [0, -500])
                for ponto in pontos
            )
        )

    def test_preco_invalido(self):
        with self.assertRaises(ValueError):
            grafico_maximizacao_lucro(
                500, 20, 4, -10
            )

    # EXPORTACAO DOS GRAFICOS

    def test_exportacao_png(self):
        figuras = [
            grafico_oferta_demanda(
                100, 2, 20, 2
            ),
            grafico_custos_producao(
                500, 20, 4
            ),
            grafico_maximizacao_lucro(
                500, 20, 4, 180
            )
        ]

        for fig in figuras:
            with self.subTest(figura=fig):
                with BytesIO() as buffer:
                    fig.savefig(
                        buffer,
                        format="png"
                    )

                    self.assertTrue(
                        buffer.getvalue().startswith(
                            b"\x89PNG\r\n\x1a\n"
                        )
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
