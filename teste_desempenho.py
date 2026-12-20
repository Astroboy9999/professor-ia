
import unittest
from unittest.mock import patch

from desempenho import (
    validar_resultados,
    calcular_indicadores,
    analisar_disciplinas,
    interpretar_data,
    calcular_evolucao,
    identificar_prioridades,
    analisar_painel,
    carregar_painel
)


class TesteDesempenho(unittest.TestCase):

    def setUp(self):
        self.exercicios = [
            {
                "id": "lista1",
                "disciplina": "Microeconomia",
                "assunto": "Monopolio",
                "nivel": "Intermediario",
                "questoes": [
                    {"enunciado": f"Questao {i}"}
                    for i in range(5)
                ]
            },
            {
                "id": "lista2",
                "disciplina": "Matematica",
                "assunto": "Matrizes",
                "nivel": "Intermediario",
                "questoes": [
                    {"enunciado": f"Questao {i}"}
                    for i in range(3)
                ]
            }
        ]

        self.resultados = [
            {
                "exercicio_id": "lista1",
                "questao_indice": i,
                "nota": nota,
                "criado_em": "2026-12-16T12:00:00+00:00"
            }
            for i, nota in enumerate(
                [1, 1, 0.5, 0, 1]
            )
        ]

        self.resultados.extend([
            {
                "exercicio_id": "lista2",
                "questao_indice": i,
                "nota": nota,
                "criado_em": "2026-12-17T12:00:00+00:00"
            }
            for i, nota in enumerate([0, 0, 1])
        ])

    def obter_validos(self):
        return validar_resultados(
            self.exercicios,
            self.resultados
        )

    def test_resultados_validos(self):
        self.assertEqual(
            len(self.obter_validos()), 8
        )

    def test_historico_vazio(self):
        painel = analisar_painel([], [])

        self.assertEqual(
            painel["indicadores"]["respondidas"], 0
        )
        self.assertEqual(
            painel["indicadores"]["classificacao"],
            "Sem dados"
        )
        self.assertEqual(painel["disciplinas"], [])
        self.assertEqual(painel["evolucao"], [])
        self.assertEqual(painel["prioridades"], [])

    def test_aproveitamento_geral(self):
        indicadores = calcular_indicadores(
            self.obter_validos()
        )

        self.assertAlmostEqual(
            indicadores["aproveitamento"],
            0.5625
        )

    def test_contagem_acertos(self):
        indicadores = calcular_indicadores(
            self.obter_validos()
        )

        self.assertEqual(indicadores["acertos"], 4)
        self.assertEqual(indicadores["erros"], 3)
        self.assertEqual(
            indicadores["acertos_parciais"], 1
        )

    def test_resultado_duplicado(self):
        self.resultados.append(
            dict(self.resultados[0])
        )

        self.assertEqual(
            len(self.obter_validos()), 8
        )

    def test_notas_invalidas(self):
        for nota in [-1, 2, float("nan"),
                     float("inf"), "invalida", None]:

            with self.subTest(nota=nota):
                resultado = {
                    **self.resultados[0],
                    "nota": nota
                }

                validos = validar_resultados(
                    self.exercicios,
                    [resultado]
                )

                self.assertEqual(validos, [])

    def test_indice_invalido(self):
        for indice in [-1, 100, "1", True, None]:

            with self.subTest(indice=indice):
                resultado = {
                    **self.resultados[0],
                    "questao_indice": indice
                }

                self.assertEqual(
                    validar_resultados(
                        self.exercicios,
                        [resultado]
                    ),
                    []
                )

    def test_exercicio_inexistente(self):
        resultado = {
            **self.resultados[0],
            "exercicio_id": "inexistente"
        }

        self.assertEqual(
            validar_resultados(
                self.exercicios,
                [resultado]
            ),
            []
        )

    def test_disciplinas(self):
        disciplinas = analisar_disciplinas(
            self.obter_validos()
        )

        self.assertEqual(len(disciplinas), 2)

        self.assertEqual(
            disciplinas[0]["disciplina"],
            "Matematica"
        )

        self.assertAlmostEqual(
            disciplinas[0]["aproveitamento"],
            1 / 3
        )

        self.assertAlmostEqual(
            disciplinas[1]["aproveitamento"],
            0.70
        )

    def test_classificacao_preliminar(self):
        indicadores = calcular_indicadores(
            self.obter_validos()[:3]
        )

        self.assertEqual(
            indicadores["classificacao"],
            "Diagnóstico preliminar"
        )

    def test_evolucao_temporal(self):
        evolucao = calcular_evolucao(
            self.obter_validos()
        )

        self.assertEqual(len(evolucao), 2)

        self.assertEqual(
            evolucao[0]["data"],
            "2026-12-16"
        )

        self.assertAlmostEqual(
            evolucao[0]["aproveitamento_diario"],
            0.70
        )

        self.assertAlmostEqual(
            evolucao[1]["aproveitamento_diario"],
            1 / 3
        )

        self.assertAlmostEqual(
            evolucao[1]["aproveitamento_acumulado"],
            0.5625
        )

        self.assertEqual(
            evolucao[1]["respondidas_acumuladas"],
            8
        )

    def test_data_invalida(self):
        self.assertIsNone(
            interpretar_data("data invalida")
        )
        self.assertIsNone(
            interpretar_data(None)
        )

    def test_data_fuso_horario(self):
        data = interpretar_data(
            "2026-12-16T23:30:00-03:00"
        )

        self.assertEqual(
            data.isoformat(),
            "2026-12-17"
        )

    def test_evolucao_sem_data(self):
        resultado = {
            **self.obter_validos()[0],
            "criado_em": None
        }

        self.assertEqual(
            calcular_evolucao([resultado]),
            []
        )

    def test_prioridades(self):
        painel = analisar_painel(
            self.exercicios,
            self.resultados
        )

        prioridades = painel["prioridades"]

        self.assertEqual(len(prioridades), 1)

        self.assertEqual(
            prioridades[0]["assunto"],
            "Matrizes"
        )

        self.assertTrue(
            prioridades[0]["preliminar"]
        )

    def test_painel_completo(self):
        painel = analisar_painel(
            self.exercicios,
            self.resultados
        )

        indicadores = painel["indicadores"]

        self.assertEqual(
            indicadores["disciplinas_estudadas"], 2
        )
        self.assertEqual(
            indicadores["assuntos_estudados"], 2
        )
        self.assertEqual(
            indicadores["listas_geradas"], 2
        )
        self.assertEqual(
            indicadores["listas_praticadas"], 2
        )

    def test_lista_nao_praticada(self):
        painel = analisar_painel(
            self.exercicios,
            self.resultados[:5]
        )

        self.assertEqual(
            painel["indicadores"]["listas_geradas"],
            2
        )

        self.assertEqual(
            painel["indicadores"]["listas_praticadas"],
            1
        )

    @patch("desempenho.carregar_resultados")
    @patch("desempenho.carregar_exercicios")
    def test_carregar_painel(
        self,
        mock_exercicios,
        mock_resultados
    ):
        mock_exercicios.return_value = self.exercicios
        mock_resultados.return_value = self.resultados

        cliente = object()
        usuario_id = "usuario-teste"

        painel = carregar_painel(
            cliente,
            usuario_id
        )

        mock_exercicios.assert_called_once_with(
            cliente,
            usuario_id
        )

        mock_resultados.assert_called_once_with(
            cliente,
            usuario_id
        )

        self.assertEqual(
            painel["indicadores"]["respondidas"],
            8
        )


if __name__ == "__main__":
    unittest.main()
