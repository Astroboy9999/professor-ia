import unittest
from unittest.mock import MagicMock, patch

import navegacao


class TesteNavegacao(unittest.TestCase):

    def setUp(self):
        substituicao = patch("navegacao.st")
        self.st = substituicao.start()
        self.addCleanup(substituicao.stop)

        self.st.session_state = {}
        self.st.sidebar = MagicMock()
        self.st.selectbox.side_effect = (
            lambda *args, **kwargs:
            self.st.session_state["provedor_ia"]
        )

        self.opcoes = {
            "gemini": "Google Gemini",
            "openai": "OpenAI",
            "claude": "Claude",
        }

    def test_seis_destinos_validos(self):
        self.assertEqual(len(navegacao.PAGINAS), 6)

        for pagina in navegacao.PAGINAS:
            with self.subTest(pagina=pagina):
                navegacao.navegar_para(pagina)
                self.assertEqual(
                    self.st.session_state["pagina_atual"],
                    pagina,
                )

    def test_destino_invalido(self):
        navegacao.navegar_para("Início")

        with self.assertRaises(ValueError):
            navegacao.navegar_para("Inexistente")

        self.assertEqual(
            self.st.session_state["pagina_atual"],
            "Início",
        )

    def test_estado_inicial(self):
        pagina, provedor = navegacao.exibir_navegacao(
            self.opcoes
        )

        self.assertEqual(pagina, "Início")
        self.assertEqual(provedor, "gemini")

    def test_pagina_invalida_na_sessao(self):
        self.st.session_state["pagina_atual"] = "Invalida"

        pagina, _ = navegacao.exibir_navegacao(self.opcoes)

        self.assertEqual(pagina, "Início")

    def test_preserva_pagina_selecionada(self):
        navegacao.navegar_para("Exercícios")

        pagina, _ = navegacao.exibir_navegacao(self.opcoes)

        self.assertEqual(pagina, "Exercícios")

    def test_preserva_provedor_disponivel(self):
        for nome in self.opcoes:
            with self.subTest(provedor=nome):
                self.st.session_state["provedor_ia"] = nome

                _, provedor = navegacao.exibir_navegacao(
                    self.opcoes
                )

                self.assertEqual(provedor, nome)

    def test_provedor_indisponivel_retorna_gemini(self):
        self.st.session_state["provedor_ia"] = "openai"

        _, provedor = navegacao.exibir_navegacao({
            "gemini": "Google Gemini"
        })

        self.assertEqual(provedor, "gemini")

    def test_botoes_e_pagina_ativa(self):
        navegacao.navegar_para("Sala de aula")
        navegacao.exibir_navegacao(self.opcoes)

        chamadas = self.st.button.call_args_list

        self.assertEqual(len(chamadas), 6)

        for chamada, pagina in zip(
            chamadas, navegacao.PAGINAS
        ):
            self.assertEqual(chamada.args[0], pagina)
            self.assertEqual(
                chamada.kwargs["args"], (pagina,)
            )
            self.assertIs(
                chamada.kwargs["on_click"],
                navegacao.navegar_para,
            )
            self.assertEqual(
                chamada.kwargs["type"],
                "primary" if pagina == "Sala de aula"
                else "tertiary",
            )


if __name__ == "__main__":
    unittest.main()
