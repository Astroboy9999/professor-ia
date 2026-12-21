
import unittest
from unittest.mock import Mock
from types import SimpleNamespace

import numpy as np

from embeddings import (
    MODELO_PADRAO,
    DIMENSAO_PADRAO,
    ConfiguracaoEmbedding,
    Embedding,
    ErroEmbedding,
    validar_texto,
    normalizar_vetor,
    gerar_embedding,
    gerar_embeddings,
    similaridade_cosseno,
    ordenar_por_similaridade
)


class TesteEmbeddings(unittest.TestCase):

    def setUp(self):

        self.config = ConfiguracaoEmbedding(
            modelo="gemini-embedding-2",
            dimensao=3
        )

        self.cliente = Mock()

        self.api = (
            self.cliente.models.embed_content
        )

        self.api.return_value = SimpleNamespace(
            embeddings=[
                SimpleNamespace(
                    values=[3, 4, 0]
                )
            ]
        )

    # Configuracao

    def test_configuracao_padrao(self):

        config = ConfiguracaoEmbedding()

        self.assertEqual(
            config.modelo,
            MODELO_PADRAO
        )

        self.assertEqual(
            config.dimensao,
            DIMENSAO_PADRAO
        )

    def test_modelos_suportados(self):

        for modelo in (
            "gemini-embedding-001",
            "gemini-embedding-2"
        ):
            with self.subTest(modelo=modelo):

                config = ConfiguracaoEmbedding(
                    modelo=modelo
                )

                self.assertEqual(
                    config.modelo,
                    modelo
                )

    def test_modelo_invalido(self):

        with self.assertRaises(ValueError):

            ConfiguracaoEmbedding(
                modelo="modelo-inexistente"
            )

    def test_dimensao_invalida(self):

        for dimensao in (
            0, -1, 1.5, True, "768", None
        ):
            with self.subTest(dimensao=dimensao):

                with self.assertRaises(ValueError):

                    ConfiguracaoEmbedding(
                        dimensao=dimensao
                    )

    # Validacao de textos

    def test_texto_valido(self):

        self.assertEqual(
            validar_texto("  Microeconomia  "),
            "Microeconomia"
        )

    def test_texto_vazio(self):

        for texto in ("", " ", "\n", "\t"):

            with self.subTest(texto=texto):

                with self.assertRaises(ValueError):

                    validar_texto(texto)

    def test_texto_tipo_invalido(self):

        for texto in (None, 123, [], {}):

            with self.subTest(texto=texto):

                with self.assertRaises(ValueError):

                    validar_texto(texto)

    # Normalizacao dos vetores

    def test_normalizacao(self):

        vetor = normalizar_vetor([3, 4, 0])

        np.testing.assert_allclose(
            vetor,
            [0.6, 0.8, 0],
            atol=1e-6
        )

        self.assertAlmostEqual(
            float(np.linalg.norm(vetor)),
            1.0,
            places=6
        )

    def test_tipo_float32(self):

        vetor = normalizar_vetor([1, 2, 3])

        self.assertEqual(
            vetor.dtype,
            np.dtype("float32")
        )

    def test_vetor_nulo(self):

        with self.assertRaises(ValueError):

            normalizar_vetor([0, 0, 0])

    def test_vetor_vazio(self):

        with self.assertRaises(ValueError):

            normalizar_vetor([])

    def test_vetor_nao_finito(self):

        for valor in (
            np.nan,
            np.inf,
            -np.inf
        ):
            with self.subTest(valor=valor):

                with self.assertRaises(ValueError):

                    normalizar_vetor([1, valor])

    def test_vetor_nao_numerico(self):

        with self.assertRaises(ValueError):

            normalizar_vetor(["abc", "def"])

    def test_vetor_multidimensional(self):

        with self.assertRaises(ValueError):

            normalizar_vetor(
                [[1, 2], [3, 4]]
            )

    def test_dimensao_incorreta(self):

        with self.assertRaises(ValueError):

            normalizar_vetor(
                [1, 2, 3],
                dimensao=4
            )

    def test_preservacao_vetor_original(self):

        original = np.array(
            [3.0, 4.0, 0.0]
        )

        copia = original.copy()

        normalizar_vetor(original)

        np.testing.assert_array_equal(
            original,
            copia
        )

    def test_normalizacao_valores_extremos(self):

        for valor in (1e300, 1e-300):

            with self.subTest(valor=valor):

                vetor = normalizar_vetor(
                    [valor, valor]
                )

                self.assertTrue(
                    np.all(np.isfinite(vetor))
                )

                self.assertAlmostEqual(
                    float(np.linalg.norm(vetor)),
                    1.0,
                    places=6
                )

    # Estrutura do embedding

    def test_vetor_protegido(self):

        embedding = Embedding(
            self.config.modelo,
            3,
            [1, 2, 3]
        )

        self.assertFalse(
            embedding.vetor.flags.writeable
        )

        with self.assertRaises(ValueError):

            embedding.vetor[0] = 10

    # Similaridade

    def test_vetores_iguais(self):

        a = Embedding(
            self.config.modelo, 3, [1, 0, 0]
        )

        b = Embedding(
            self.config.modelo, 3, [2, 0, 0]
        )

        self.assertAlmostEqual(
            similaridade_cosseno(a, b),
            1.0
        )

    def test_vetores_ortogonais(self):

        a = Embedding(
            self.config.modelo, 3, [1, 0, 0]
        )

        b = Embedding(
            self.config.modelo, 3, [0, 1, 0]
        )

        self.assertAlmostEqual(
            similaridade_cosseno(a, b),
            0.0
        )

    def test_vetores_opostos(self):

        a = Embedding(
            self.config.modelo, 3, [1, 0, 0]
        )

        b = Embedding(
            self.config.modelo, 3, [-1, 0, 0]
        )

        self.assertAlmostEqual(
            similaridade_cosseno(a, b),
            -1.0
        )

    def test_modelos_incompativeis(self):

        a = Embedding(
            "gemini-embedding-001",
            3,
            [1, 0, 0]
        )

        b = Embedding(
            "gemini-embedding-2",
            3,
            [1, 0, 0]
        )

        with self.assertRaises(ValueError):

            similaridade_cosseno(a, b)

    def test_dimensoes_incompativeis(self):

        a = Embedding(
            self.config.modelo, 2, [1, 0]
        )

        b = Embedding(
            self.config.modelo, 3, [1, 0, 0]
        )

        with self.assertRaises(ValueError):

            similaridade_cosseno(a, b)

    def test_ordenacao_semantica(self):

        pergunta = Embedding(
            self.config.modelo, 3, [1, 0, 0]
        )

        candidatos = [

            Embedding(
                self.config.modelo,
                3,
                [-1, 0, 0]
            ),

            Embedding(
                self.config.modelo,
                3,
                [0, 1, 0]
            ),

            Embedding(
                self.config.modelo,
                3,
                [1, 0, 0]
            )
        ]

        resultados = ordenar_por_similaridade(
            pergunta,
            candidatos
        )

        self.assertEqual(
            [
                item["indice"]
                for item in resultados
            ],
            [2, 1, 0]
        )

    def test_ordenacao_vazia(self):

        pergunta = Embedding(
            self.config.modelo, 3, [1, 0, 0]
        )

        self.assertEqual(
            ordenar_por_similaridade(
                pergunta, []
            ),
            []
        )

    # Comunicacao simulada com a API

    def test_geracao_embedding(self):

        resultado = gerar_embedding(
            self.cliente,
            "Concorrencia perfeita",
            self.config
        )

        self.assertEqual(
            resultado.modelo,
            self.config.modelo
        )

        self.assertEqual(
            resultado.dimensao,
            3
        )

        np.testing.assert_allclose(
            resultado.vetor,
            [0.6, 0.8, 0],
            atol=1e-6
        )

        self.api.assert_called_once()

    def test_parametros_api(self):

        gerar_embedding(
            self.cliente,
            "  Monopolio  ",
            self.config
        )

        parametros = self.api.call_args.kwargs

        self.assertEqual(
            parametros["model"],
            self.config.modelo
        )

        self.assertEqual(
            parametros["contents"],
            "Monopolio"
        )

        self.assertEqual(
            parametros["config"].output_dimensionality,
            3
        )

    def test_texto_invalido_sem_chamada(self):

        with self.assertRaises(ValueError):

            gerar_embedding(
                self.cliente,
                "",
                self.config
            )

        self.api.assert_not_called()

    def test_falha_api(self):

        self.api.side_effect = RuntimeError(
            "Servico indisponivel"
        )

        with self.assertRaises(ErroEmbedding):

            gerar_embedding(
                self.cliente,
                "Econometria",
                self.config
            )

    def test_resposta_api_vazia(self):

        self.api.return_value = SimpleNamespace(
            embeddings=[]
        )

        with self.assertRaises(ErroEmbedding):

            gerar_embedding(
                self.cliente,
                "Estatistica",
                self.config
            )

    def test_resposta_api_dimensao_incorreta(self):

        self.api.return_value = SimpleNamespace(
            embeddings=[
                SimpleNamespace(
                    values=[1, 2]
                )
            ]
        )

        with self.assertRaises(ErroEmbedding):

            gerar_embedding(
                self.cliente,
                "Matematica",
                self.config
            )

    def test_resposta_api_vetor_invalido(self):

        self.api.return_value = SimpleNamespace(
            embeddings=[
                SimpleNamespace(
                    values=[0, 0, 0]
                )
            ]
        )

        with self.assertRaises(ErroEmbedding):

            gerar_embedding(
                self.cliente,
                "Microeconomia",
                self.config
            )

    def test_resposta_api_multiplos_vetores(self):

        self.api.return_value = SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=[1, 0, 0]),
                SimpleNamespace(values=[0, 1, 0])
            ]
        )

        with self.assertRaises(ErroEmbedding):

            gerar_embedding(
                self.cliente,
                "Macroeconomia",
                self.config
            )

    # Processamento de varios textos

    def test_geracao_varios_embeddings(self):

        resultados = gerar_embeddings(
            self.cliente,
            [
                "Microeconomia",
                "Macroeconomia",
                "Econometria"
            ],
            self.config
        )

        self.assertEqual(
            len(resultados),
            3
        )

        self.assertEqual(
            self.api.call_count,
            3
        )

    def test_preservacao_ordem_embeddings(self):

        self.api.side_effect = [

            SimpleNamespace(
                embeddings=[
                    SimpleNamespace(
                        values=[1, 0, 0]
                    )
                ]
            ),

            SimpleNamespace(
                embeddings=[
                    SimpleNamespace(
                        values=[0, 1, 0]
                    )
                ]
            )
        ]

        resultados = gerar_embeddings(
            self.cliente,
            ["Primeiro", "Segundo"],
            self.config
        )

        np.testing.assert_array_equal(
            resultados[0].vetor,
            [1, 0, 0]
        )

        np.testing.assert_array_equal(
            resultados[1].vetor,
            [0, 1, 0]
        )

    def test_lista_vazia(self):

        self.assertEqual(
            gerar_embeddings(
                self.cliente,
                [],
                self.config
            ),
            []
        )

        self.api.assert_not_called()

    def test_lista_tipo_invalido(self):

        with self.assertRaises(ValueError):

            gerar_embeddings(
                self.cliente,
                "Texto isolado",
                self.config
            )

        self.api.assert_not_called()

    def test_validacao_previa_da_lista(self):

        with self.assertRaises(ValueError):

            gerar_embeddings(
                self.cliente,
                ["Texto valido", ""],
                self.config
            )

        self.api.assert_not_called()


if __name__ == "__main__":

    unittest.main()
