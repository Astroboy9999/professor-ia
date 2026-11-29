
import unittest

from rag import (
    dividir_material,
    recuperar_fragmentos,
    montar_contexto_rag,
    TAMANHO_FRAGMENTO,
    SOBREPOSICAO,
    TOTAL_FRAGMENTOS
)


class TesteRAG(unittest.TestCase):

    def setUp(self):
        self.material = "microeconomia.pdf"

        self.texto = (
            "[Pagina 1]\n"
            "O custo marginal representa a variacao "
            "do custo total pela quantidade produzida.\n\n"
            "[Pagina 2]\n"
            "A inflacao representa o aumento generalizado "
            "dos precos na economia.\n\n"
            "[Pagina 3]\n"
            "Em concorrencia perfeita, a firma maximiza "
            "o lucro quando a receita marginal se iguala "
            "ao custo marginal."
        )

        self.fragmentos = dividir_material(
            self.texto,
            self.material
        )

    def test_divisao_material(self):
        self.assertEqual(len(self.fragmentos), 3)

    def test_preservacao_paginas(self):
        paginas = [
            fragmento["pagina"]
            for fragmento in self.fragmentos
        ]

        self.assertEqual(paginas, [1, 2, 3])

    def test_preservacao_nome_material(self):
        for fragmento in self.fragmentos:
            self.assertEqual(
                fragmento["material"],
                self.material
            )

    def test_material_vazio(self):
        self.assertEqual(
            dividir_material("", self.material),
            []
        )

    def test_pagina_vazia(self):
        texto = "[Pagina 1]\n\n"

        self.assertEqual(
            dividir_material(texto, self.material),
            []
        )

    def test_tamanho_fragmentos(self):
        texto = "[Pagina 1]\n" + "a" * 4000

        fragmentos = dividir_material(
            texto,
            self.material
        )

        self.assertGreater(len(fragmentos), 1)

        for fragmento in fragmentos:
            self.assertLessEqual(
                len(fragmento["texto"]),
                TAMANHO_FRAGMENTO
            )

    def test_sobreposicao_fragmentos(self):
        conteudo = (
            "abcdefghijklmnopqrstuvwxyz" * 150
        )

        texto = "[Pagina 1]\n" + conteudo

        fragmentos = dividir_material(
            texto,
            self.material
        )

        self.assertGreater(len(fragmentos), 1)

        primeiro = fragmentos[0]["texto"]
        segundo = fragmentos[1]["texto"]

        self.assertEqual(
            primeiro[-SOBREPOSICAO:],
            segundo[:SOBREPOSICAO]
        )

    def test_recuperacao_relevante(self):
        resultados = recuperar_fragmentos(
            "custo marginal",
            self.fragmentos
        )

        self.assertGreater(len(resultados), 0)

        self.assertIn(
            "custo marginal",
            resultados[0]["texto"].lower()
        )

        self.assertGreater(
            resultados[0]["similaridade"],
            0
        )

    def test_normalizacao_acentos(self):
        resultados = recuperar_fragmentos(
            "inflação",
            self.fragmentos
        )

        self.assertGreater(len(resultados), 0)

        self.assertEqual(
            resultados[0]["pagina"],
            2
        )

    def test_ordem_similaridade(self):
        resultados = recuperar_fragmentos(
            "custo marginal",
            self.fragmentos
        )

        self.assertGreaterEqual(len(resultados), 2)

        pontuacoes = [
            fragmento["similaridade"]
            for fragmento in resultados
        ]

        self.assertEqual(
            pontuacoes,
            sorted(pontuacoes, reverse=True)
        )

    def test_limite_fragmentos(self):
        texto = "\n\n".join(
            f"[Pagina {pagina}]\n"
            "Custo marginal e teoria da producao."
            for pagina in range(1, 11)
        )

        fragmentos = dividir_material(
            texto,
            self.material
        )

        resultados = recuperar_fragmentos(
            "custo marginal",
            fragmentos
        )

        self.assertEqual(
            len(resultados),
            TOTAL_FRAGMENTOS
        )

    def test_quantidade_personalizada(self):
        resultados = recuperar_fragmentos(
            "custo marginal",
            self.fragmentos,
            quantidade=1
        )

        self.assertEqual(len(resultados), 1)

    def test_quantidade_invalida(self):
        for quantidade in [0, -1]:
            self.assertEqual(
                recuperar_fragmentos(
                    "custo marginal",
                    self.fragmentos,
                    quantidade=quantidade
                ),
                []
            )

    def test_pergunta_vazia(self):
        self.assertEqual(
            recuperar_fragmentos(
                "   ",
                self.fragmentos
            ),
            []
        )

    def test_fragmentos_vazios(self):
        self.assertEqual(
            recuperar_fragmentos(
                "custo marginal",
                []
            ),
            []
        )

    def test_pergunta_sem_correspondencia(self):
        resultados = recuperar_fragmentos(
            "astronomia telescopio galaxia",
            self.fragmentos
        )

        self.assertEqual(resultados, [])

    def test_preservacao_fragmentos_originais(self):
        recuperar_fragmentos(
            "custo marginal",
            self.fragmentos
        )

        for fragmento in self.fragmentos:
            self.assertNotIn(
                "similaridade",
                fragmento
            )

    def test_montagem_contexto(self):
        contexto = montar_contexto_rag(
            self.fragmentos
        )

        self.assertIn(
            "[Material: microeconomia.pdf]",
            contexto
        )

        self.assertIn("[Pagina 1]", contexto)
        self.assertIn("[Pagina 2]", contexto)
        self.assertIn("[Pagina 3]", contexto)

        self.assertIn("custo marginal", contexto)

    def test_contexto_vazio(self):
        self.assertEqual(
            montar_contexto_rag([]),
            ""
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
