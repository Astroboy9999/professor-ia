
import unittest

from revisao import (
    classificar_desempenho,
    analisar_desempenho
)


class TesteRevisao(unittest.TestCase):

    def setUp(self):
        self.exercicios = [{
            "id": "lista-1",
            "disciplina": "Microeconomia",
            "assunto": "Monopolio",
            "material": "micro.pdf",
            "nivel": "Intermediario",
            "questoes": [
                {
                    "enunciado": f"Questao {i}",
                    "gabarito": "A"
                }
                for i in range(10)
            ]
        }]

    def criar_resultados(self, notas):
        return [
            {
                "exercicio_id": "lista-1",
                "questao_indice": i,
                "nota": nota,
                "resposta": "A",
                "feedback": "Feedback de teste"
            }
            for i, nota in enumerate(notas)
        ]

    def test_diagnostico_preliminar(self):
        self.assertEqual(
            classificar_desempenho(0.30, 3),
            "Diagnóstico preliminar"
        )

    def test_dificuldade_elevada(self):
        self.assertEqual(
            classificar_desempenho(0.40, 10),
            "Dificuldade elevada"
        )

    def test_precisa_revisar(self):
        self.assertEqual(
            classificar_desempenho(0.50, 10),
            "Precisa revisar"
        )

    def test_bom_desempenho(self):
        self.assertEqual(
            classificar_desempenho(0.70, 10),
            "Bom desempenho"
        )

    def test_desempenho_elevado(self):
        self.assertEqual(
            classificar_desempenho(0.90, 10),
            "Desempenho elevado"
        )

    def test_historico_vazio(self):
        self.assertEqual(
            analisar_desempenho([], []),
            []
        )

    def test_calculo_aproveitamento(self):
        resultados = self.criar_resultados(
            [1, 1, 0, 0, 0.5]
        )

        diagnostico = analisar_desempenho(
            self.exercicios, resultados
        )[0]

        self.assertAlmostEqual(
            diagnostico["aproveitamento"], 0.50
        )

        self.assertEqual(diagnostico["respondidas"], 5)
        self.assertEqual(diagnostico["acertos"], 2)
        self.assertEqual(diagnostico["erros"], 2)
        self.assertEqual(
            diagnostico["acertos_parciais"], 1
        )

    def test_questoes_para_revisar(self):
        resultados = self.criar_resultados(
            [1, 0, 0.5]
        )

        diagnostico = analisar_desempenho(
            self.exercicios, resultados
        )[0]

        self.assertEqual(
            len(diagnostico["questoes_para_revisar"]),
            2
        )

    def test_resultado_duplicado(self):
        resultados = self.criar_resultados([1, 0])
        resultados.append(resultados[0])

        diagnostico = analisar_desempenho(
            self.exercicios, resultados
        )[0]

        self.assertEqual(diagnostico["respondidas"], 2)

    def test_notas_invalidas(self):
        resultados = self.criar_resultados(
            [-1, 2, float("nan"), 1]
        )

        diagnostico = analisar_desempenho(
            self.exercicios, resultados
        )[0]

        self.assertEqual(diagnostico["respondidas"], 1)
        self.assertEqual(diagnostico["aproveitamento"], 1)

    def test_exercicio_inexistente(self):
        resultados = self.criar_resultados([1])
        resultados[0]["exercicio_id"] = "inexistente"

        self.assertEqual(
            analisar_desempenho(
                self.exercicios, resultados
            ),
            []
        )

    def test_indice_invalido(self):
        resultados = self.criar_resultados([1])
        resultados[0]["questao_indice"] = 99

        self.assertEqual(
            analisar_desempenho(
                self.exercicios, resultados
            ),
            []
        )

    def test_prioridade_revisao(self):
        exercicios = self.exercicios + [{
            **self.exercicios[0],
            "id": "lista-2",
            "assunto": "Oligopolio"
        }]

        resultados = self.criar_resultados([1] * 5)

        resultados += [
            {
                "exercicio_id": "lista-2",
                "questao_indice": i,
                "nota": 0
            }
            for i in range(5)
        ]

        diagnosticos = analisar_desempenho(
            exercicios, resultados
        )

        self.assertEqual(
            diagnosticos[0]["assunto"],
            "Oligopolio"
        )


if __name__ == "__main__":
    unittest.main()
