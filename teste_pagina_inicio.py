import unittest
from unittest.mock import MagicMock, Mock, patch

import pagina_inicio


class TestePaginaInicio(unittest.TestCase):

    def setUp(self):
        for nome in (
            "st",
            "cabecalho",
            "secao",
            "cartao",
            "linha_indicadores",
            "mensagem_atencao",
            "carregar_painel",
        ):
            substituicao = patch(
                f"pagina_inicio.{nome}"
            )
            setattr(self, nome, substituicao.start())
            self.addCleanup(substituicao.stop)

        self.st.columns.side_effect = (
            lambda quantidade: [
                MagicMock() for _ in range(quantidade)
            ]
        )

        self.cliente = Mock()
        self.usuario = "usuario-teste"
        self.materiais = Mock(return_value=["material.pdf"])

        self.carregar_painel.return_value = {
            "indicadores": {
                "respondidas": 20,
                "aproveitamento": 0.70,
                "disciplinas_estudadas": 2,
            }
        }

    def executar_inicio(self):
        pagina_inicio.exibir_inicio(
            self.cliente,
            self.usuario,
            self.materiais,
        )

    def valores_exibidos(self):
        return {
            item["rotulo"]: item["valor"]
            for chamada in
            self.linha_indicadores.call_args_list
            for item in chamada.args[0]
        }

    def botoes(self):
        return {
            chamada.kwargs["key"]: chamada
            for chamada in self.st.button.call_args_list
        }

    def test_consulta_dados_do_usuario(self):
        self.executar_inicio()

        self.materiais.assert_called_once_with()

        self.carregar_painel.assert_called_once_with(
            self.cliente,
            self.usuario,
        )

    def test_indicadores_academicos(self):
        self.executar_inicio()

        self.assertEqual(self.valores_exibidos(), {
            "Materiais": 1,
            "Respondidas": 20,
            "Aproveitamento": "70%",
            "Disciplinas": 2,
        })

    def test_independe_de_resultados_na_sessao(self):
        self.st.session_state = {
            "resultados_exercicios": []
        }

        self.executar_inicio()

        self.assertEqual(
            self.valores_exibidos()["Respondidas"],
            20,
        )

    def test_conta_sem_exercicios(self):
        self.carregar_painel.return_value = {
            "indicadores": {
                "respondidas": 0,
                "aproveitamento": 0.0,
                "disciplinas_estudadas": 0,
            }
        }

        self.executar_inicio()

        valores = self.valores_exibidos()

        self.assertEqual(valores["Respondidas"], 0)
        self.assertEqual(valores["Disciplinas"], 0)
        self.assertIsNone(valores["Aproveitamento"])

    def test_aproveitamento_zero_com_respostas(self):
        self.carregar_painel.return_value[
            "indicadores"
        ]["aproveitamento"] = 0.0

        self.executar_inicio()

        self.assertEqual(
            self.valores_exibidos()["Aproveitamento"],
            "0%",
        )

    def test_conta_sem_materiais(self):
        self.materiais.return_value = []

        self.executar_inicio()

        self.assertEqual(
            self.valores_exibidos()["Materiais"], 0
        )

        botoes = self.botoes()

        self.assertIn(
            "inicio_adicionar_material", botoes
        )
        self.assertNotIn("inicio_sala", botoes)

        self.assertEqual(
            botoes["inicio_adicionar_material"].kwargs[
                "args"
            ],
            ("Meus materiais",),
        )

    def test_botao_sala_de_aula(self):
        self.executar_inicio()

        botao = self.botoes()["inicio_sala"]

        self.assertEqual(
            botao.kwargs["args"], ("Sala de aula",)
        )

        self.assertIs(
            botao.kwargs["on_click"],
            pagina_inicio.navegar_para,
        )

    def test_quatro_atalhos(self):
        self.executar_inicio()

        botoes = self.botoes()

        destinos = (
            "Meus materiais",
            "Exercícios",
            "Revisão inteligente",
            "Meu desempenho",
        )

        for destino in destinos:
            with self.subTest(destino=destino):
                botao = botoes[
                    f"inicio_atalho_{destino}"
                ]

                self.assertEqual(
                    botao.kwargs["args"], (destino,)
                )

                self.assertIs(
                    botao.kwargs["on_click"],
                    pagina_inicio.navegar_para,
                )

    def test_falha_na_consulta_de_materiais(self):
        self.materiais.side_effect = RuntimeError(
            "Falha simulada"
        )

        self.executar_inicio()

        valores = self.valores_exibidos()

        self.assertIsNone(valores["Materiais"])
        self.assertEqual(valores["Respondidas"], 20)
        self.mensagem_atencao.assert_called_once()

    def test_falha_na_consulta_de_desempenho(self):
        self.carregar_painel.side_effect = RuntimeError(
            "Falha simulada"
        )

        self.executar_inicio()

        valores = self.valores_exibidos()

        self.assertEqual(valores["Materiais"], 1)
        self.assertIsNone(valores["Respondidas"])
        self.assertIsNone(valores["Aproveitamento"])
        self.assertIsNone(valores["Disciplinas"])
        self.mensagem_atencao.assert_called_once()

    def test_falha_nas_duas_consultas(self):
        self.materiais.side_effect = RuntimeError()
        self.carregar_painel.side_effect = RuntimeError()

        self.executar_inicio()

        self.assertTrue(all(
            valor is None
            for valor in self.valores_exibidos().values()
        ))

        self.assertEqual(
            self.mensagem_atencao.call_count, 2
        )


if __name__ == "__main__":
    unittest.main()
