import unittest
import sympy as sp

from matematica import (
    q, x, y,
    derivar,
    derivada_parcial,
    integrar,
    integral_definida,
    resolver_equacao,
    simplificar,
    calcular_valor,
    converter_latex,
    maximizar_lucro
)


class TesteMatematica(unittest.TestCase):

    def test_derivada(self):
        resultado = derivar(
            100 + 2*q + 3*q**2, q
        )
        self.assertEqual(resultado, 2 + 6*q)

    def test_derivada_parcial(self):
        resultado = derivada_parcial(
            x**2 * y + 3*y**2, x
        )
        self.assertEqual(resultado, 2*x*y)

    def test_integral(self):
        resultado = integrar(6*q + 2, q)
        self.assertEqual(resultado, 3*q**2 + 2*q)

    def test_integral_definida(self):
        resultado = integral_definida(q, q, 0, 10)
        self.assertEqual(resultado, 50)

    def test_equacao(self):
        resultado = resolver_equacao(
            sp.Eq(2 + 6*q, 62), q
        )
        self.assertEqual(resultado, [10])

    def test_simplificacao(self):
        resultado = simplificar(2*q + 3*q)
        self.assertEqual(resultado, 5*q)

    def test_substituicao(self):
        resultado = calcular_valor(
            100 + 2*q + 3*q**2, q, 10
        )
        self.assertEqual(resultado, 420)

    def test_latex(self):
        resultado = converter_latex(q**2)
        self.assertEqual(resultado, "q^{2}")

    def test_lucro_positivo(self):
        resultado = maximizar_lucro(
            100 + 2*q + 3*q**2, 62
        )
        self.assertEqual(
            resultado["quantidade_otima"], 10
        )
        self.assertEqual(
            resultado["lucro_maximo"], 200
        )

    def test_producao_com_prejuizo(self):
        resultado = maximizar_lucro(
            100 + 2*q + 3*q**2, 20
        )
        self.assertEqual(
            resultado["quantidade_otima"], 3
        )
        self.assertEqual(
            resultado["lucro_maximo"], -73
        )
        self.assertEqual(
            resultado["decisao"], "Produzir"
        )

    def test_suspensao_da_producao(self):
        resultado = maximizar_lucro(
            100 + 2*q + 3*q**2, 1
        )
        self.assertEqual(
            resultado["quantidade_otima"], 0
        )
        self.assertEqual(
            resultado["lucro_maximo"], -100
        )
        self.assertEqual(
            resultado["decisao"],
            "Suspender a producao"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)