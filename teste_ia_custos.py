import unittest
from decimal import Decimal

from ia_contratos import UsoTokens
from ia_consumo import RegistroChamada, RegistroConsumo
from ia_custos import (
    TarifaModelo,
    estimar_chamada,
    estimar_consumo
)


class TesteCustos(unittest.TestCase):

    def setUp(self):
        self.tarifa = TarifaModelo(
            entrada=2,
            saida=8,
            cache_leitura="0.5",
            cache_criacao=3
        )

    def chamada(self, provedor, uso, status="sucesso"):
        return RegistroChamada(
            numero=1,
            provedor=provedor,
            modelo="teste",
            duracao_ms=10,
            status=status,
            uso=uso
        )

    def test_openai_sem_dupla_contagem(self):
        chamada = self.chamada(
            "openai",
            UsoTokens(
                entrada=1000,
                saida=200,
                raciocinio=50,
                cache=100
            )
        )

        self.assertEqual(
            estimar_chamada(chamada, self.tarifa),
            Decimal("0.00345")
        )

    def test_gemini_raciocinio_separado(self):
        chamada = self.chamada(
            "gemini",
            UsoTokens(
                entrada=1000,
                saida=200,
                raciocinio=50,
                ferramentas=0,
                cache=100,
                total=1250
            )
        )

        self.assertEqual(
            estimar_chamada(chamada, self.tarifa),
            Decimal("0.00385")
        )

    def test_claude_criacao_cache(self):
        chamada = self.chamada(
            "claude",
            UsoTokens(
                entrada=1000,
                saida=200,
                cache=100,
                cache_criacao=200
            )
        )

        self.assertEqual(
            estimar_chamada(chamada, self.tarifa),
            Decimal("0.00365")
        )

    def test_tarifa_ausente(self):
        chamada = self.chamada(
            "openai", UsoTokens()
        )

        self.assertIsNone(
            estimar_chamada(chamada, None)
        )

    def test_cache_desconhecido(self):
        chamada = self.chamada(
            "openai",
            UsoTokens(entrada=1000, saida=200)
        )

        self.assertIsNone(
            estimar_chamada(chamada, self.tarifa)
        )

    def test_falha_indeterminada(self):
        chamada = self.chamada(
            "gemini", UsoTokens(), status="erro"
        )

        self.assertIsNone(
            estimar_chamada(chamada, self.tarifa)
        )

    def test_tarifas_invalidas(self):
        for valor in (-1, "NaN", "Infinity"):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    TarifaModelo(valor, 8)

    def test_consumo_parcial(self):
        registro = RegistroConsumo()

        registro.registrar(
            self.chamada(
                "openai",
                UsoTokens(
                    entrada=1000,
                    saida=200,
                    cache=0
                )
            )
        )

        registro.registrar(
            self.chamada("gemini", UsoTokens())
        )

        resumo = estimar_consumo(
            registro,
            {("openai", "teste"): self.tarifa}
        )

        self.assertEqual(
            Decimal(resumo["custo_conhecido"]),
            Decimal("0.0036")
        )

        self.assertFalse(resumo["completo"])
        self.assertEqual(
            resumo["chamadas_calculadas"], 1
        )
        self.assertEqual(
            resumo["chamadas_indeterminadas"], 1
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
