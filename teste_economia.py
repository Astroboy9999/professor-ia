import unittest
import sympy as sp

from matematica import (
    q,
    equilibrio_mercado,
    calcular_excedentes,
    indicadores_custos
)

from ferramentas import (
    FERRAMENTAS,
    calcular_equilibrio_mercado,
    calcular_excedentes_mercado,
    calcular_indicadores_custos
)


class TesteEconomia(unittest.TestCase):

    def test_equilibrio(self):
        r = equilibrio_mercado(100, 2, 20, 2)
        self.assertEqual(r["quantidade_equilibrio"], 20)
        self.assertEqual(r["preco_equilibrio"], 60)

    def test_excedentes(self):
        r = calcular_excedentes(100, 2, 20, 2)
        self.assertEqual(r["excedente_consumidor"], 400)
        self.assertEqual(r["excedente_produtor"], 400)
        self.assertEqual(r["excedente_total"], 800)

    def test_equilibrio_fracionario(self):
        r = equilibrio_mercado(10, 2, 3, 1)
        self.assertEqual(
            r["quantidade_equilibrio"], sp.Rational(7, 3)
        )

    def test_sem_equilibrio(self):
        with self.assertRaises(ValueError):
            equilibrio_mercado(10, 2, 20, 2)

    def test_coeficiente_invalido(self):
        with self.assertRaises(ValueError):
            equilibrio_mercado(100, 0, 20, 2)

    def test_valores_nao_finitos(self):
        for valor in (float("nan"), float("inf"), True):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    equilibrio_mercado(valor, 2, 20, 2)

    def test_custos(self):
        r = indicadores_custos(100, 10, 2)
        self.assertEqual(r["custo_marginal"], 10 + 4*q)
        self.assertEqual(r["custo_variavel_medio"], 10 + 2*q)
        self.assertEqual(r["custo_total"].subs(q, 10), 400)

    def test_custo_medio_minimo(self):
        r = indicadores_custos(100, 10, 4)
        self.assertEqual(r["quantidade_ctme_minimo"], 5)
        self.assertEqual(r["ctme_minimo"], 50)

    def test_limite_suspensao(self):
        r = indicadores_custos(100, 10, 2)
        self.assertEqual(r["preco_limite_suspensao"], 10)

    def test_custo_invalido(self):
        with self.assertRaises(ValueError):
            indicadores_custos(100, 10, -2)

    def test_ferramenta_equilibrio(self):
        r = calcular_equilibrio_mercado(100, 2, 20, 2)
        self.assertEqual(r["preco_equilibrio"], "60")

    def test_ferramenta_excedentes(self):
        r = calcular_excedentes_mercado(100, 2, 20, 2)
        self.assertEqual(r["excedente_total"], "800")

    def test_ferramenta_custos(self):
        r = calcular_indicadores_custos(100, 10, 2)
        self.assertEqual(r["preco_limite_suspensao"], "10")

    def test_registro_ferramentas(self):
        for ferramenta in (
            calcular_equilibrio_mercado,
            calcular_excedentes_mercado,
            calcular_indicadores_custos
        ):
            self.assertIn(ferramenta, FERRAMENTAS)


if __name__ == "__main__":
    unittest.main()
