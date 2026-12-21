
import unittest

from collections import Counter

from benchmark_rag import (
    carregar_dados,
    calcular_metricas,
    percentil_95,
    resumir_resultados,
    avaliar_motor,
    K
)


class TesteMetricas(unittest.TestCase):

    def test_acerto_primeira_posicao(self):
        resultado = calcular_metricas(
            ["A"], ["A", "B", "C"]
        )

        self.assertEqual(resultado["hit_rate_1"], 1)
        self.assertEqual(resultado["hit_rate_5"], 1)
        self.assertEqual(resultado["mrr"], 1.0)

    def test_acerto_segunda_posicao(self):
        resultado = calcular_metricas(
            ["A"], ["B", "A", "C"]
        )

        self.assertEqual(resultado["hit_rate_1"], 0)
        self.assertEqual(resultado["hit_rate_5"], 1)
        self.assertEqual(resultado["mrr"], 0.5)

    def test_acerto_quinta_posicao(self):
        resultado = calcular_metricas(
            ["A"], ["B", "C", "D", "E", "A"]
        )

        self.assertEqual(resultado["hit_rate_5"], 1)
        self.assertAlmostEqual(resultado["mrr"], 0.2)

    def test_acerto_fora_do_limite(self):
        resultado = calcular_metricas(
            ["A"], ["B", "C", "D", "E", "F", "A"]
        )

        self.assertEqual(resultado["hit_rate_5"], 0)
        self.assertEqual(resultado["recall_5"], 0)
        self.assertEqual(resultado["mrr"], 0)

    def test_precision(self):
        resultado = calcular_metricas(
            ["A", "B"], ["A", "C", "B", "D", "E"]
        )

        self.assertAlmostEqual(
            resultado["precision_5"], 0.4
        )

    def test_recall_parcial(self):
        resultado = calcular_metricas(
            ["A", "B"], ["A", "C", "D"]
        )

        self.assertAlmostEqual(
            resultado["recall_5"], 0.5
        )

    def test_nenhum_resultado(self):
        resultado = calcular_metricas(["A"], [])

        for valor in resultado.values():
            self.assertEqual(valor, 0)

    def test_rejeicao_correta(self):
        resultado = calcular_metricas([], [])

        self.assertEqual(
            resultado, {"rejeicao_correta": 1}
        )

    def test_rejeicao_incorreta(self):
        resultado = calcular_metricas([], ["A"])

        self.assertEqual(
            resultado, {"rejeicao_correta": 0}
        )

    def test_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            calcular_metricas(["A"], ["A"], k=0)

        with self.assertRaises(ValueError):
            calcular_metricas(["A"], ["A"], k=-1)

        with self.assertRaises(ValueError):
            calcular_metricas(["A"], ["A", "A"])


class TesteLatencia(unittest.TestCase):

    def test_percentil_vazio(self):
        self.assertEqual(percentil_95([]), 0.0)

    def test_percentil_valor_unico(self):
        self.assertEqual(percentil_95([10]), 10)

    def test_percentil_lista_desordenada(self):
        valores = list(range(100, 0, -1))

        self.assertEqual(percentil_95(valores), 95)


class TesteConsolidacao(unittest.TestCase):

    def test_media_metricas(self):
        resultados = [
            {
                "relevantes": ["A"],
                "metricas": {"hit_rate_5": 1},
                "tempo_ms": 10
            },
            {
                "relevantes": ["B"],
                "metricas": {"hit_rate_5": 0},
                "tempo_ms": 20
            }
        ]

        resumo = resumir_resultados(resultados)

        self.assertEqual(resumo["hit_rate_5"], 0.5)
        self.assertEqual(resumo["latencia_media_ms"], 15)
        self.assertEqual(resumo["latencia_p95_ms"], 20)

    def test_separacao_perguntas_sem_resposta(self):
        resultados = [
            {
                "relevantes": ["A"],
                "metricas": {"hit_rate_5": 1},
                "tempo_ms": 5
            },
            {
                "relevantes": [],
                "metricas": {"rejeicao_correta": 0},
                "tempo_ms": 5
            }
        ]

        resumo = resumir_resultados(resultados)

        self.assertEqual(resumo["total"], 2)
        self.assertEqual(resumo["com_resposta"], 1)
        self.assertEqual(resumo["sem_resposta"], 1)
        self.assertEqual(resumo["hit_rate_5"], 1)
        self.assertEqual(resumo["rejeicao_correta"], 0)

    def test_consolidacao_vazia(self):
        resumo = resumir_resultados([])

        self.assertEqual(resumo["total"], 0)
        self.assertEqual(resumo["com_resposta"], 0)
        self.assertEqual(resumo["sem_resposta"], 0)
        self.assertEqual(resumo["latencia_media_ms"], 0)
        self.assertEqual(resumo["latencia_p95_ms"], 0)


class TesteIntegracaoBenchmark(unittest.TestCase):

    def setUp(self):
        self.corpus = [
            {
                "id": "A",
                "disciplina": "Microeconomia",
                "texto": "Custo marginal"
            },
            {
                "id": "B",
                "disciplina": "Macroeconomia",
                "texto": "Inflacao"
            }
        ]

        self.perguntas = [
            {
                "id": "P1",
                "disciplina": "Microeconomia",
                "categoria": "direta",
                "pergunta": "Custo marginal",
                "relevantes": ["A"]
            }
        ]

    def test_motor_com_acerto(self):
        def motor(pergunta, fragmentos, quantidade):
            return fragmentos[:1]

        relatorio = avaliar_motor(
            motor, self.corpus, self.perguntas
        )

        self.assertEqual(
            relatorio["resumo"]["hit_rate_5"], 1
        )

        self.assertEqual(
            relatorio["resultados"][0]["recuperados"],
            ["A"]
        )

    def test_motor_sem_resultados(self):
        def motor(pergunta, fragmentos, quantidade):
            return []

        relatorio = avaliar_motor(
            motor, self.corpus, self.perguntas
        )

        self.assertEqual(
            relatorio["resumo"]["hit_rate_5"], 0
        )

    def test_filtro_por_disciplina(self):
        def motor(pergunta, fragmentos, quantidade):
            self.assertEqual(len(fragmentos), 1)

            self.assertEqual(
                fragmentos[0]["disciplina"],
                "Microeconomia"
            )

            return fragmentos

        relatorio = avaliar_motor(
            motor,
            self.corpus,
            self.perguntas,
            filtrar_disciplina=True
        )

        self.assertEqual(relatorio["escopo"], "disciplina")

    def test_busca_corpus_completo(self):
        def motor(pergunta, fragmentos, quantidade):
            self.assertEqual(len(fragmentos), 2)
            return fragmentos

        relatorio = avaliar_motor(
            motor,
            self.corpus,
            self.perguntas,
            filtrar_disciplina=False
        )

        self.assertEqual(
            relatorio["escopo"], "corpus_completo"
        )

        self.assertEqual(
            relatorio["resultados"][0]["recuperados"],
            ["A", "B"]
        )

    def test_rejeitar_fragmento_externo(self):
        def motor(pergunta, fragmentos, quantidade):
            return [{"id": "EXTERNO"}]

        with self.assertRaises(ValueError):
            avaliar_motor(
                motor, self.corpus, self.perguntas
            )

    def test_rejeitar_excesso_de_resultados(self):
        corpus = [
            {
                "id": str(i),
                "disciplina": "Microeconomia",
                "texto": "Fragmento"
            }
            for i in range(K + 1)
        ]

        perguntas = [
            {
                **self.perguntas[0],
                "relevantes": ["0"]
            }
        ]

        def motor(pergunta, fragmentos, quantidade):
            return fragmentos

        with self.assertRaises(ValueError):
            avaliar_motor(motor, corpus, perguntas)


class TesteIntegridadeDados(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.corpus, cls.perguntas = carregar_dados()

    def test_integridade_corpus(self):
        ids = [item["id"] for item in self.corpus]

        self.assertEqual(len(self.corpus), 50)
        self.assertEqual(len(set(ids)), 50)

        distribuicao = Counter(
            item["disciplina"]
            for item in self.corpus
        )

        self.assertEqual(len(distribuicao), 5)

        for quantidade in distribuicao.values():
            self.assertEqual(quantidade, 10)

        for item in self.corpus:
            self.assertTrue(item["texto"].strip())
            self.assertTrue(item["material"].strip())
            self.assertGreater(item["pagina"], 0)

    def test_integridade_perguntas(self):
        ids = [
            item["id"]
            for item in self.perguntas
        ]

        self.assertEqual(len(self.perguntas), 50)
        self.assertEqual(len(set(ids)), 50)

        categorias = Counter(
            item["categoria"]
            for item in self.perguntas
        )

        self.assertEqual(
            set(categorias),
            {
                "direta",
                "parafrase",
                "natural",
                "formula",
                "sem_resposta"
            }
        )

        for quantidade in categorias.values():
            self.assertEqual(quantidade, 10)

        distribuicao = Counter(
            (item["disciplina"], item["categoria"])
            for item in self.perguntas
        )

        self.assertEqual(len(distribuicao), 25)

        for quantidade in distribuicao.values():
            self.assertEqual(quantidade, 2)

    def test_integridade_referencias(self):
        mapa = {
            item["id"]: item
            for item in self.corpus
        }

        com_resposta = 0
        sem_resposta = 0

        for pergunta in self.perguntas:
            self.assertTrue(pergunta["pergunta"].strip())

            relevantes = pergunta["relevantes"]

            self.assertIsInstance(relevantes, list)

            self.assertEqual(
                len(relevantes), len(set(relevantes))
            )

            if pergunta["categoria"] == "sem_resposta":
                self.assertFalse(relevantes)
                sem_resposta += 1
            else:
                self.assertTrue(relevantes)
                com_resposta += 1

            for referencia in relevantes:
                self.assertIn(referencia, mapa)

                self.assertEqual(
                    mapa[referencia]["disciplina"],
                    pergunta["disciplina"]
                )

        self.assertEqual(com_resposta, 40)
        self.assertEqual(sem_resposta, 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
