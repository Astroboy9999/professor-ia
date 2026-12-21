
import unittest

from unittest.mock import patch

from embeddings import (
    ConfiguracaoEmbedding,
    Embedding
)

from rag_semantico import (
    FragmentoIndexado
)

from benchmark_hibrido import (
    CONFIGURACOES,
    obter_embedding_cache,
    preparar_vetores,
    criar_recuperador_cache,
    criar_motor,
    avaliar_configuracoes
)

from benchmark_semantico import (
    identificar_texto
)


class TesteBenchmarkHibrido(unittest.TestCase):

    def setUp(self):

        self.config = ConfiguracaoEmbedding(
            modelo="gemini-embedding-2",
            dimensao=3
        )

        self.corpus = [
            {
                "id": "MIC01",
                "disciplina": "Microeconomia",
                "material": "micro.pdf",
                "pagina": 1,
                "texto": "Modelo de Cournot"
            },
            {
                "id": "MIC02",
                "disciplina": "Microeconomia",
                "material": "micro.pdf",
                "pagina": 2,
                "texto": "Modelo de Bertrand"
            },
            {
                "id": "MAC01",
                "disciplina": "Macroeconomia",
                "material": "macro.pdf",
                "pagina": 1,
                "texto": "Politica monetaria"
            }
        ]

        self.perguntas = [
            {
                "id": "P001",
                "disciplina": "Microeconomia",
                "categoria": "direta",
                "pergunta": "Explique Bertrand",
                "relevantes": ["MIC02"]
            },
            {
                "id": "P002",
                "disciplina": "Microeconomia",
                "categoria": "sem_resposta",
                "pergunta": "Explique astronomia",
                "relevantes": []
            }
        ]

        self.cache = {
            identificar_texto(
                "Modelo de Cournot"
            ): [0, 1, 0],

            identificar_texto(
                "Modelo de Bertrand"
            ): [1, 0, 0],

            identificar_texto(
                "Politica monetaria"
            ): [0, 0, 1],

            identificar_texto(
                "Explique Bertrand"
            ): [1, 0, 0],

            identificar_texto(
                "Explique astronomia"
            ): [0, 0, 1]
        }

        with patch(
            "benchmark_hibrido.carregar_cache",
            return_value=self.cache
        ):

            (
                self.indice,
                self.vetores
            ) = preparar_vetores(
                self.corpus,
                self.perguntas,
                self.config
            )

        self.candidatos = self.corpus[:2]


    # Testes do cache

    def test_embedding_cache(self):

        resultado = obter_embedding_cache(
            "Modelo de Bertrand",
            self.cache,
            self.config
        )

        self.assertIsInstance(
            resultado,
            Embedding
        )

        self.assertEqual(
            resultado.dimensao,
            3
        )


    def test_cache_ausente(self):

        with self.assertRaises(ValueError):

            obter_embedding_cache(
                "Texto inexistente",
                self.cache,
                self.config
            )


    def test_cache_invalido(self):

        cache = {
            identificar_texto("Teste"): [0, 0, 0]
        }

        with self.assertRaises(ValueError):

            obter_embedding_cache(
                "Teste",
                cache,
                self.config
            )


    def test_cache_espacos(self):

        resultado = obter_embedding_cache(
            "  Modelo de Bertrand  ",
            self.cache,
            self.config
        )

        self.assertEqual(
            resultado.dimensao,
            3
        )


    # Testes da preparacao

    def test_quantidade_fragmentos(self):

        self.assertEqual(
            len(self.indice),
            3
        )


    def test_quantidade_perguntas(self):

        self.assertEqual(
            len(self.vetores),
            2
        )


    def test_estrutura_indice(self):

        self.assertIsInstance(
            self.indice["MIC02"],
            FragmentoIndexado
        )


    def test_preservacao_referencias(self):

        fragmento = (
            self.indice["MIC02"].fragmento
        )

        self.assertEqual(
            fragmento["material"],
            "micro.pdf"
        )

        self.assertEqual(
            fragmento["pagina"],
            2
        )


    def test_preparacao_cache_incompleto(self):

        with patch(
            "benchmark_hibrido.carregar_cache",
            return_value={}
        ):

            with self.assertRaises(ValueError):

                preparar_vetores(
                    self.corpus,
                    self.perguntas,
                    self.config
                )


    # Testes do recuperador local

    def test_recuperador_cache(self):

        recuperar = criar_recuperador_cache(
            self.vetores
        )

        resultados = recuperar(
            None,
            "Explique Bertrand",
            list(self.indice.values()),
            quantidade=1
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )


    def test_recuperador_limite(self):

        recuperar = criar_recuperador_cache(
            self.vetores
        )

        resultados = recuperar(
            None,
            "Explique Bertrand",
            list(self.indice.values()),
            limite_similaridade=0.70
        )

        self.assertEqual(
            len(resultados),
            1
        )


    # Testes dos motores

    def test_motor_lexical(self):

        motor = criar_motor(
            self.indice,
            self.vetores,
            peso_lexical=1,
            peso_semantico=0
        )

        resultados = motor(
            "Explique Bertrand",
            self.candidatos
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )


    def test_motor_semantico(self):

        motor = criar_motor(
            self.indice,
            self.vetores,
            peso_lexical=0,
            peso_semantico=1
        )

        resultados = motor(
            "Explique Bertrand",
            self.candidatos
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )


    def test_motor_hibrido(self):

        motor = criar_motor(
            self.indice,
            self.vetores,
            peso_lexical=0.30,
            peso_semantico=0.70
        )

        resultados = motor(
            "Explique Bertrand",
            self.candidatos
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

        self.assertEqual(
            resultados[0]["motor"],
            "hibrido"
        )


    def test_motor_respeita_candidatos(self):

        motor = criar_motor(
            self.indice,
            self.vetores,
            peso_lexical=0.30,
            peso_semantico=0.70
        )

        resultados = motor(
            "Explique astronomia",
            self.candidatos
        )

        self.assertEqual(
            resultados,
            []
        )


    def test_rejeicao_semantica(self):

        motor = criar_motor(
            self.indice,
            self.vetores,
            peso_lexical=0,
            peso_semantico=1
        )

        resultados = motor(
            "Explique astronomia",
            self.candidatos
        )

        self.assertEqual(
            resultados,
            []
        )


    def test_limite_quantidade(self):

        motor = criar_motor(
            self.indice,
            self.vetores,
            peso_lexical=0.30,
            peso_semantico=0.70,
            limite=None
        )

        resultados = motor(
            "Explique Bertrand",
            self.corpus,
            quantidade=1
        )

        self.assertEqual(
            len(resultados),
            1
        )


    def test_aplicacao_pesos(self):

        motor = criar_motor(
            self.indice,
            self.vetores,
            peso_lexical=0.20,
            peso_semantico=0.80
        )

        with patch(
            "benchmark_hibrido."
            "recuperar_fragmentos_hibridos",
            return_value=[]
        ) as recuperar:

            motor(
                "Explique Bertrand",
                self.candidatos
            )

        argumentos = recuperar.call_args.kwargs

        self.assertEqual(
            argumentos["peso_lexical"],
            0.20
        )

        self.assertEqual(
            argumentos["peso_semantico"],
            0.80
        )


    def test_sem_chamadas_api(self):

        with patch(
            "rag_semantico.gerar_embedding",
            side_effect=AssertionError(
                "A API nao deveria ser chamada."
            )
        ) as gerar:

            motor = criar_motor(
                self.indice,
                self.vetores,
                peso_lexical=0.30,
                peso_semantico=0.70
            )

            resultados = motor(
                "Explique Bertrand",
                self.candidatos
            )

            self.assertEqual(
                resultados[0]["id"],
                "MIC02"
            )

            gerar.assert_not_called()


    # Testes dos cenarios

    def test_configuracoes_padrao(self):

        self.assertEqual(
            len(CONFIGURACOES),
            7
        )


    def test_soma_dos_pesos(self):

        for _, lexical, semantico in CONFIGURACOES:

            self.assertAlmostEqual(
                lexical + semantico,
                1.0
            )


    def test_quantidade_cenarios(self):

        relatorios = avaliar_configuracoes(
            self.corpus,
            self.perguntas,
            self.indice,
            self.vetores
        )

        self.assertEqual(
            len(relatorios),
            14
        )


    def test_escopos_avaliacao(self):

        relatorios = avaliar_configuracoes(
            self.corpus,
            self.perguntas,
            self.indice,
            self.vetores
        )

        escopos = {
            item["escopo"]
            for item in relatorios
        }

        self.assertEqual(
            escopos,
            {
                "disciplina",
                "corpus_completo"
            }
        )


    def test_metadados_relatorio(self):

        relatorios = avaliar_configuracoes(
            self.corpus,
            self.perguntas,
            self.indice,
            self.vetores,
            configuracoes=(
                ("hibrido_teste", 0.30, 0.70),
            )
        )

        for relatorio in relatorios:

            self.assertEqual(
                relatorio["peso_lexical"],
                0.30
            )

            self.assertEqual(
                relatorio["peso_semantico"],
                0.70
            )

            self.assertEqual(
                relatorio["chamadas_api"],
                0
            )

            self.assertFalse(
                relatorio["latencia_inclui_api"]
            )


    def test_resultados_semanticos(self):

        relatorios = avaliar_configuracoes(
            self.corpus,
            self.perguntas,
            self.indice,
            self.vetores,
            configuracoes=(
                ("semantico", 0, 1),
            )
        )

        disciplina = next(
            item
            for item in relatorios
            if item["escopo"] == "disciplina"
        )

        self.assertEqual(
            disciplina["resumo"]["hit_rate_1"],
            1.0
        )

        self.assertEqual(
            disciplina["resumo"]["rejeicao_correta"],
            1.0
        )


if __name__ == "__main__":
    unittest.main()
