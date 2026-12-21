
import io
import tempfile
import unittest

from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import benchmark_semantico as bs

from embeddings import (
    ConfiguracaoEmbedding,
    Embedding
)

from rag_semantico import FragmentoIndexado


class TesteBenchmarkSemantico(unittest.TestCase):

    def setUp(self):

        self.config = ConfiguracaoEmbedding(
            modelo="gemini-embedding-2",
            dimensao=3
        )

        self.vetor = Embedding(
            self.config.modelo,
            3,
            [1, 0, 0]
        )

        self.fragmento = {
            "id": "MIC01",
            "disciplina": "Microeconomia",
            "material": "teste.pdf",
            "pagina": 1,
            "texto": "Concorrencia perfeita."
        }

        self.pergunta = {
            "id": "P001",
            "disciplina": "Microeconomia",
            "categoria": "direta",
            "pergunta": "O que e concorrencia perfeita?",
            "relevantes": ["MIC01"]
        }

        self.estatisticas = {
            "chamadas": 0,
            "cache": 0,
            "tempo_api_s": 0.0
        }

        self.temporario = tempfile.TemporaryDirectory()

        self.addCleanup(
            self.temporario.cleanup
        )

        patch_pasta = patch.object(
            bs,
            "PASTA",
            Path(self.temporario.name)
        )

        patch_pasta.start()

        self.addCleanup(
            patch_pasta.stop
        )

    # Identificacao dos textos

    def test_identificacao_deterministica(self):

        self.assertEqual(
            bs.identificar_texto("Economia"),
            bs.identificar_texto("Economia")
        )

    def test_identificacao_textos_distintos(self):

        self.assertNotEqual(
            bs.identificar_texto("Economia"),
            bs.identificar_texto("Estatistica")
        )

    def test_tamanho_identificador(self):

        self.assertEqual(
            len(bs.identificar_texto("Economia")),
            64
        )

    # Cache

    def test_cache_inexistente(self):

        self.assertEqual(
            bs.carregar_cache(self.config),
            {}
        )

    def test_salvar_carregar_cache(self):

        cache = {
            "teste": [1.0, 0.0, 0.0]
        }

        bs.salvar_cache(
            cache,
            self.config
        )

        self.assertEqual(
            bs.carregar_cache(self.config),
            cache
        )

    def test_cache_modelos_separados(self):

        outra = ConfiguracaoEmbedding(
            modelo="gemini-embedding-001",
            dimensao=3
        )

        self.assertNotEqual(
            bs.caminho_cache(self.config),
            bs.caminho_cache(outra)
        )

    def test_cache_dimensoes_separadas(self):

        outra = ConfiguracaoEmbedding(
            modelo=self.config.modelo,
            dimensao=768
        )

        self.assertNotEqual(
            bs.caminho_cache(self.config),
            bs.caminho_cache(outra)
        )

    def test_cache_incompativel(self):

        caminho = bs.caminho_cache(
            self.config
        )

        caminho.write_text(
            '{"modelo":"incorreto",'
            '"dimensao":3,"vetores":{}}',
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):

            bs.carregar_cache(self.config)

    def test_cache_sem_arquivo_temporario(self):

        bs.salvar_cache(
            {},
            self.config
        )

        self.assertFalse(
            bs.caminho_cache(
                self.config
            ).with_suffix(".tmp").exists()
        )

    # Geracao de embeddings

    @patch("benchmark_semantico.gerar_embedding")
    def test_embedding_do_cache(self, gerar):

        cache = {
            bs.identificar_texto("Economia"):
                [1, 0, 0]
        }

        resultado = bs.obter_embedding(
            None,
            "Economia",
            self.config,
            cache,
            self.estatisticas,
            intervalo=0
        )

        gerar.assert_not_called()

        self.assertEqual(
            self.estatisticas["cache"],
            1
        )

        self.assertEqual(
            self.estatisticas["chamadas"],
            0
        )

        self.assertEqual(
            resultado.dimensao,
            3
        )

    @patch("benchmark_semantico.gerar_embedding")
    def test_embedding_novo(self, gerar):

        gerar.return_value = self.vetor

        cache = {}

        with redirect_stdout(io.StringIO()):

            bs.obter_embedding(
                None,
                "Economia",
                self.config,
                cache,
                self.estatisticas,
                intervalo=0
            )

        gerar.assert_called_once()

        self.assertEqual(
            self.estatisticas["chamadas"],
            1
        )

        self.assertIn(
            bs.identificar_texto("Economia"),
            cache
        )

    @patch("benchmark_semantico.gerar_embedding")
    def test_reutilizacao_embedding(self, gerar):

        gerar.return_value = self.vetor

        cache = {}

        with redirect_stdout(io.StringIO()):

            for _ in range(2):

                bs.obter_embedding(
                    None,
                    "Economia",
                    self.config,
                    cache,
                    self.estatisticas,
                    intervalo=0
                )

        gerar.assert_called_once()

        self.assertEqual(
            self.estatisticas["cache"],
            1
        )

    @patch("benchmark_semantico.gerar_embedding")
    def test_falha_api_nao_salva_vetor(self, gerar):

        gerar.side_effect = RuntimeError(
            "Falha simulada"
        )

        cache = {}

        with self.assertRaises(RuntimeError):

            bs.obter_embedding(
                None,
                "Economia",
                self.config,
                cache,
                self.estatisticas,
                intervalo=0
            )

        self.assertEqual(cache, {})

        self.assertFalse(
            bs.caminho_cache(
                self.config
            ).exists()
        )

    @patch("benchmark_semantico.sleep")
    @patch("benchmark_semantico.gerar_embedding")
    def test_intervalo_api(self, gerar, esperar):

        gerar.return_value = self.vetor

        with redirect_stdout(io.StringIO()):

            bs.obter_embedding(
                None,
                "Economia",
                self.config,
                {},
                self.estatisticas,
                intervalo=2
            )

        esperar.assert_called_once_with(2)

    # Preparacao do benchmark

    @patch("benchmark_semantico.gerar_embedding")
    def test_preparacao_embeddings(self, gerar):

        gerar.return_value = self.vetor

        with redirect_stdout(io.StringIO()):

            indice, perguntas, estatisticas = (
                bs.preparar_embeddings(
                    None,
                    [self.fragmento],
                    [self.pergunta],
                    self.config,
                    intervalo=0
                )
            )

        self.assertIn("MIC01", indice)

        self.assertIn(
            self.pergunta["pergunta"],
            perguntas
        )

        self.assertEqual(
            estatisticas["chamadas"],
            2
        )

        self.assertEqual(
            gerar.call_count,
            2
        )

    @patch("benchmark_semantico.gerar_embedding")
    def test_preparacao_reutiliza_cache(self, gerar):

        gerar.return_value = self.vetor

        with redirect_stdout(io.StringIO()):

            for _ in range(2):

                _, _, estatisticas = (
                    bs.preparar_embeddings(
                        None,
                        [self.fragmento],
                        [self.pergunta],
                        self.config,
                        intervalo=0
                    )
                )

        self.assertEqual(
            gerar.call_count,
            2
        )

        self.assertEqual(
            estatisticas["chamadas"],
            0
        )

        self.assertEqual(
            estatisticas["cache"],
            2
        )

    # Adaptador semantico

    def test_motor_recuperacao(self):

        indice = {
            "MIC01": FragmentoIndexado(
                self.fragmento,
                self.vetor
            )
        }

        motor = bs.criar_motor_semantico(
            indice,
            {
                self.pergunta["pergunta"]:
                    self.vetor
            }
        )

        resultados = motor(
            self.pergunta["pergunta"],
            [self.fragmento]
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC01"
        )

    def test_motor_respeita_candidatos(self):

        motor = bs.criar_motor_semantico(
            {
                "MIC01": FragmentoIndexado(
                    self.fragmento,
                    self.vetor
                )
            },
            {
                self.pergunta["pergunta"]:
                    self.vetor
            }
        )

        resultados = motor(
            self.pergunta["pergunta"],
            []
        )

        self.assertEqual(resultados, [])

    def test_motor_respeita_limite(self):

        vetor_ortogonal = Embedding(
            self.config.modelo,
            3,
            [0, 1, 0]
        )

        motor = bs.criar_motor_semantico(
            {
                "MIC01": FragmentoIndexado(
                    self.fragmento,
                    vetor_ortogonal
                )
            },
            {
                self.pergunta["pergunta"]:
                    self.vetor
            },
            limite=0.5
        )

        resultados = motor(
            self.pergunta["pergunta"],
            [self.fragmento]
        )

        self.assertEqual(resultados, [])

    # Avaliacao dos cenarios

    @patch("benchmark_semantico.avaliar_motor")
    def test_quantidade_cenarios(self, avaliar):

        avaliar.side_effect = (
            lambda *args, **kwargs: {}
        )

        relatorios = bs.avaliar_limites(
            [],
            [],
            {},
            {},
            self.config
        )

        self.assertEqual(
            len(relatorios),
            18
        )

        self.assertEqual(
            avaliar.call_count,
            18
        )

    @patch("benchmark_semantico.avaliar_motor")
    def test_limites_personalizados(self, avaliar):

        avaliar.side_effect = (
            lambda *args, **kwargs: {}
        )

        relatorios = bs.avaliar_limites(
            [],
            [],
            {},
            {},
            self.config,
            limites=(None, 0.7)
        )

        self.assertEqual(
            len(relatorios),
            4
        )

        self.assertEqual(
            [
                item["limite_similaridade"]
                for item in relatorios
            ],
            [None, 0.7, None, 0.7]
        )

    @patch("benchmark_semantico.avaliar_motor")
    def test_escopos_avaliacao(self, avaliar):

        avaliar.side_effect = (
            lambda *args, **kwargs: {}
        )

        bs.avaliar_limites(
            [],
            [],
            {},
            {},
            self.config,
            limites=(None,)
        )

        escopos = [
            chamada.kwargs["filtrar_disciplina"]
            for chamada in avaliar.call_args_list
        ]

        self.assertEqual(
            escopos,
            [True, False]
        )


if __name__ == "__main__":

    unittest.main()
