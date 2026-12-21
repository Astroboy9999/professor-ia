import unittest
from copy import deepcopy

from revisao import (
    normalizar_assunto,
    analisar_desempenho
)
from desempenho import analisar_painel


class TesteNormalizacao(unittest.TestCase):

    def setUp(self):
        self.exercicios = [
            {
                "id": str(i),
                "disciplina": "Microeconomia",
                "assunto": assunto,
                "questoes": [{"enunciado": "Questao"}]
            }
            for i, assunto in enumerate([
                "Concorrência perfeita",
                "CONCORRENCIA PERFEITA",
                "  concorrencia   perfeita  "
            ])
        ]

        self.resultados = [
            {
                "exercicio_id": str(i),
                "questao_indice": 0,
                "nota": nota
            }
            for i, nota in enumerate([1, 0, 1])
        ]

    def test_acentos(self):
        self.assertEqual(
            normalizar_assunto("Monopólio"),
            normalizar_assunto("Monopolio")
        )

    def test_maiusculas_e_espacos(self):
        self.assertEqual(
            normalizar_assunto(
                "  CONCORRENCIA   PERFEITA  "
            ),
            "concorrencia perfeita"
        )

    def test_assuntos_distintos(self):
        self.assertNotEqual(
            normalizar_assunto("max lucro"),
            normalizar_assunto("Maximização de lucro")
        )

    def test_consolidacao_revisao(self):
        diagnosticos = analisar_desempenho(
            self.exercicios,
            self.resultados
        )

        self.assertEqual(len(diagnosticos), 1)
        self.assertEqual(
            diagnosticos[0]["respondidas"], 3
        )
        self.assertAlmostEqual(
            diagnosticos[0]["aproveitamento"], 2 / 3
        )

    def test_consolidacao_painel(self):
        painel = analisar_painel(
            self.exercicios,
            self.resultados
        )

        indicadores = painel["indicadores"]

        self.assertEqual(
            indicadores["assuntos_estudados"], 1
        )
        self.assertEqual(
            indicadores["listas_geradas"], 3
        )
        self.assertEqual(
            indicadores["respondidas"], 3
        )

    def test_preservacao_dados(self):
        originais = deepcopy(self.exercicios)
        resultados = deepcopy(self.resultados)

        analisar_painel(
            self.exercicios,
            self.resultados
        )

        self.assertEqual(self.exercicios, originais)
        self.assertEqual(self.resultados, resultados)


if __name__ == "__main__":
    unittest.main()
