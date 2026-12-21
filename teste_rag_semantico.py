
import unittest
from unittest.mock import patch

from embeddings import (
    Embedding,
    ConfiguracaoEmbedding,
    ErroEmbedding
)

from rag_semantico import (
    FragmentoIndexado,
    validar_fragmento,
    validar_indice,
    validar_limite_similaridade,
    indexar_fragmentos,
    recuperar_por_embedding,
    recuperar_fragmentos_semanticos
)

from rag import montar_contexto_rag


class TesteRAGSemantico(unittest.TestCase):

    def setUp(self):

        self.modelo = "gemini-embedding-2"

        self.config = ConfiguracaoEmbedding(
            modelo=self.modelo,
            dimensao=3
        )

        self.fragmentos = [
            {
                "id": "MIC01",
                "material": "Microeconomia.pdf",
                "pagina": 1,
                "texto": "Modelo de Cournot."
            },
            {
                "id": "MIC02",
                "material": "Microeconomia.pdf",
                "pagina": 2,
                "texto": "Modelo de Bertrand."
            },
            {
                "id": "MIC03",
                "material": "Microeconomia.pdf",
                "pagina": 3,
                "texto": "Modelo de Stackelberg."
            }
        ]

        self.vetores = [
            Embedding(self.modelo, 3, [0, 1, 0]),
            Embedding(self.modelo, 3, [1, 0, 0]),
            Embedding(self.modelo, 3, [0, 0, 1])
        ]

        self.indice = [
            FragmentoIndexado(fragmento, vetor)
            for fragmento, vetor in zip(
                self.fragmentos,
                self.vetores
            )
        ]

        self.pergunta = Embedding(
            self.modelo, 3, [1, 0, 0]
        )

    # Validacao dos fragmentos

    def test_fragmento_valido(self):

        resultado = validar_fragmento(
            self.fragmentos[0]
        )

        self.assertEqual(
            resultado,
            self.fragmentos[0]
        )

        self.assertIsNot(
            resultado,
            self.fragmentos[0]
        )

    def test_fragmento_invalido(self):

        with self.assertRaises(ValueError):
            validar_fragmento("texto")

    def test_campos_ausentes(self):

        for campo in ("material", "pagina", "texto"):

            with self.subTest(campo=campo):

                fragmento = self.fragmentos[0].copy()
                del fragmento[campo]

                with self.assertRaises(ValueError):
                    validar_fragmento(fragmento)

    def test_material_invalido(self):

        fragmento = self.fragmentos[0].copy()
        fragmento["material"] = 123

        with self.assertRaises(ValueError):
            validar_fragmento(fragmento)

    def test_pagina_invalida(self):

        for pagina in (0, -1, True, "1", 1.5):

            with self.subTest(pagina=pagina):

                fragmento = self.fragmentos[0].copy()
                fragmento["pagina"] = pagina

                with self.assertRaises(ValueError):
                    validar_fragmento(fragmento)

    def test_texto_vazio(self):

        fragmento = self.fragmentos[0].copy()
        fragmento["texto"] = "   "

        with self.assertRaises(ValueError):
            validar_fragmento(fragmento)

    # Indexacao semantica

    @patch("rag_semantico.gerar_embeddings")
    def test_indexacao(self, gerar):

        gerar.return_value = self.vetores

        indice = indexar_fragmentos(
            None,
            self.fragmentos,
            self.config
        )

        self.assertEqual(len(indice), 3)

        self.assertEqual(
            indice[1].fragmento["id"],
            "MIC02"
        )

        gerar.assert_called_once_with(
            None,
            [f["texto"] for f in self.fragmentos],
            self.config
        )

    @patch("rag_semantico.gerar_embeddings")
    def test_indexacao_vazia(self, gerar):

        resultado = indexar_fragmentos(
            None, [], self.config
        )

        self.assertEqual(resultado, [])
        gerar.assert_not_called()

    def test_colecao_invalida(self):

        with self.assertRaises(ValueError):
            indexar_fragmentos(None, "texto")

    @patch("rag_semantico.gerar_embeddings")
    def test_validacao_antes_da_api(self, gerar):

        fragmentos = [
            self.fragmentos[0],
            {"texto": "Fragmento incompleto"}
        ]

        with self.assertRaises(ValueError):
            indexar_fragmentos(
                None,
                fragmentos,
                self.config
            )

        gerar.assert_not_called()

    @patch("rag_semantico.gerar_embeddings")
    def test_quantidade_embeddings_incorreta(self, gerar):

        gerar.return_value = self.vetores[:1]

        with self.assertRaises(ValueError):
            indexar_fragmentos(
                None,
                self.fragmentos,
                self.config
            )

    @patch("rag_semantico.gerar_embeddings")
    def test_indexacao_preserva_originais(self, gerar):

        gerar.return_value = self.vetores

        indice = indexar_fragmentos(
            None,
            self.fragmentos,
            self.config
        )

        indice[0].fragmento["texto"] = "Alterado"

        self.assertEqual(
            self.fragmentos[0]["texto"],
            "Modelo de Cournot."
        )

    # Validacao do indice

    def test_indice_valido(self):

        self.assertEqual(
            validar_indice(self.indice),
            self.config
        )

    def test_indice_vazio(self):

        self.assertIsNone(validar_indice([]))

    def test_indice_invalido(self):

        for indice in ("texto", [123]):

            with self.subTest(indice=indice):

                with self.assertRaises(ValueError):
                    validar_indice(indice)

    def test_modelos_incompativeis(self):

        diferente = FragmentoIndexado(
            self.fragmentos[0],
            Embedding(
                "gemini-embedding-001",
                3,
                [1, 0, 0]
            )
        )

        with self.assertRaises(ValueError):
            validar_indice(
                self.indice + [diferente]
            )

    def test_dimensoes_incompativeis(self):

        diferente = FragmentoIndexado(
            self.fragmentos[0],
            Embedding(self.modelo, 2, [1, 0])
        )

        with self.assertRaises(ValueError):
            validar_indice(
                self.indice + [diferente]
            )

    # Recuperacao semantica

    def test_ordenacao(self):

        resultados = recuperar_por_embedding(
            self.pergunta,
            self.indice,
            quantidade=3
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

        self.assertAlmostEqual(
            resultados[0]["similaridade"],
            1.0
        )

        pontuacoes = [
            item["similaridade"]
            for item in resultados
        ]

        self.assertEqual(
            pontuacoes,
            sorted(pontuacoes, reverse=True)
        )

    def test_quantidade_personalizada(self):

        resultados = recuperar_por_embedding(
            self.pergunta,
            self.indice,
            quantidade=1
        )

        self.assertEqual(len(resultados), 1)

    def test_quantidade_zero_ou_negativa(self):

        for quantidade in (0, -1):

            with self.subTest(quantidade=quantidade):

                self.assertEqual(
                    recuperar_por_embedding(
                        self.pergunta,
                        self.indice,
                        quantidade=quantidade
                    ),
                    []
                )

    def test_quantidade_invalida(self):

        for quantidade in (True, 1.5, "2"):

            with self.subTest(quantidade=quantidade):

                with self.assertRaises(ValueError):
                    recuperar_por_embedding(
                        self.pergunta,
                        self.indice,
                        quantidade=quantidade
                    )

    def test_recuperacao_indice_vazio(self):

        self.assertEqual(
            recuperar_por_embedding(
                self.pergunta, []
            ),
            []
        )

    def test_filtro_similaridade(self):

        resultados = recuperar_por_embedding(
            self.pergunta,
            self.indice,
            limite_similaridade=0.5
        )

        self.assertEqual(len(resultados), 1)

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

    def test_limite_inclusivo(self):

        resultados = recuperar_por_embedding(
            self.pergunta,
            self.indice,
            limite_similaridade=1.0
        )

        self.assertEqual(len(resultados), 1)

    def test_limites_invalidos(self):

        for limite in (
            -1.1, 1.1, True, "0.5",
            float("nan"), float("inf")
        ):

            with self.subTest(limite=limite):

                with self.assertRaises(ValueError):
                    validar_limite_similaridade(limite)

    def test_ausencia_de_relevancia(self):

        pergunta = Embedding(
            self.modelo, 3, [-1, 0, 0]
        )

        resultados = recuperar_por_embedding(
            pergunta,
            self.indice,
            limite_similaridade=0.5
        )

        self.assertEqual(resultados, [])

    def test_pergunta_modelo_incompativel(self):

        pergunta = Embedding(
            "gemini-embedding-001",
            3,
            [1, 0, 0]
        )

        with self.assertRaises(ValueError):
            recuperar_por_embedding(
                pergunta,
                self.indice
            )

    def test_pergunta_dimensao_incompativel(self):

        pergunta = Embedding(
            self.modelo, 2, [1, 0]
        )

        with self.assertRaises(ValueError):
            recuperar_por_embedding(
                pergunta,
                self.indice
            )

    def test_preservacao_fragmentos(self):

        resultados = recuperar_por_embedding(
            self.pergunta,
            self.indice
        )

        self.assertNotIn(
            "similaridade",
            self.indice[1].fragmento
        )

        resultados[0]["texto"] = "Alterado"

        self.assertEqual(
            self.indice[1].fragmento["texto"],
            "Modelo de Bertrand."
        )

    def test_preservacao_referencias(self):

        resultado = recuperar_por_embedding(
            self.pergunta,
            self.indice,
            quantidade=1
        )[0]

        self.assertEqual(
            resultado["material"],
            "Microeconomia.pdf"
        )

        self.assertEqual(resultado["pagina"], 2)
        self.assertEqual(resultado["id"], "MIC02")

    def test_compatibilidade_contexto_rag(self):

        resultados = recuperar_por_embedding(
            self.pergunta,
            self.indice,
            quantidade=1
        )

        contexto = montar_contexto_rag(resultados)

        self.assertIn(
            "[Material: Microeconomia.pdf]",
            contexto
        )

        self.assertIn("[Pagina 2]", contexto)

        self.assertIn(
            "Modelo de Bertrand.",
            contexto
        )

    # Recuperacao com API simulada

    @patch("rag_semantico.gerar_embedding")
    def test_recuperacao_por_pergunta(self, gerar):

        gerar.return_value = self.pergunta

        resultados = recuperar_fragmentos_semanticos(
            None,
            "Competicao por precos",
            self.indice,
            quantidade=1
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

        gerar.assert_called_once_with(
            None,
            "Competicao por precos",
            self.config
        )

    @patch("rag_semantico.gerar_embedding")
    def test_pergunta_vazia_sem_api(self, gerar):

        resultado = recuperar_fragmentos_semanticos(
            None, "   ", self.indice
        )

        self.assertEqual(resultado, [])
        gerar.assert_not_called()

    @patch("rag_semantico.gerar_embedding")
    def test_indice_vazio_sem_api(self, gerar):

        resultado = recuperar_fragmentos_semanticos(
            None, "Bertrand", []
        )

        self.assertEqual(resultado, [])
        gerar.assert_not_called()

    @patch("rag_semantico.gerar_embedding")
    def test_quantidade_zero_sem_api(self, gerar):

        resultado = recuperar_fragmentos_semanticos(
            None,
            "Bertrand",
            self.indice,
            quantidade=0
        )

        self.assertEqual(resultado, [])
        gerar.assert_not_called()

    @patch("rag_semantico.gerar_embedding")
    def test_pergunta_invalida_sem_api(self, gerar):

        with self.assertRaises(ValueError):
            recuperar_fragmentos_semanticos(
                None, 123, self.indice
            )

        gerar.assert_not_called()

    @patch("rag_semantico.gerar_embedding")
    def test_falha_api(self, gerar):

        gerar.side_effect = ErroEmbedding(
            "Falha simulada"
        )

        with self.assertRaises(ErroEmbedding):
            recuperar_fragmentos_semanticos(
                None,
                "Bertrand",
                self.indice
            )

    @patch("rag_semantico.gerar_embedding")
    @patch("rag_semantico.gerar_embeddings")
    def test_reutilizacao_indice(
        self, gerar_documentos, gerar_pergunta
    ):

        gerar_documentos.return_value = self.vetores
        gerar_pergunta.return_value = self.pergunta

        indice = indexar_fragmentos(
            None,
            self.fragmentos,
            self.config
        )

        for pergunta in (
            "Competicao por precos",
            "Modelo de Bertrand"
        ):

            recuperar_fragmentos_semanticos(
                None,
                pergunta,
                indice
            )

        self.assertEqual(
            gerar_documentos.call_count, 1
        )

        self.assertEqual(
            gerar_pergunta.call_count, 2
        )


if __name__ == "__main__":
    unittest.main()
