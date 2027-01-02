import unittest
from io import BytesIO
from unittest.mock import patch

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_hex

from conversa import (
    preparar_resposta_visual,
    exibir_conteudo,
    exibir_graficos,
)

from graficos import (
    aplicar_tema_grafico,
    grafico_oferta_demanda,
    grafico_custos_producao,
    grafico_maximizacao_lucro,
    grafico_excedentes,
    grafico_lucro_marginal,
)


class TestApresentacaoSalaAula(unittest.TestCase):

    def test_remove_json_grafico(self):
        texto = (
            'Explicacao\n'
            '```json\n'
            '{"tipo":"excedentes","parametros":{"a":100}}\n'
            '```\n'
            'Conclusao'
        )
        resultado = preparar_resposta_visual(texto)
        self.assertNotIn('"parametros"', resultado)
        self.assertIn("Explicacao", resultado)
        self.assertIn("Conclusao", resultado)

    def test_preserva_json_comum(self):
        texto = '```json\n{"resultado": 400}\n```'
        self.assertEqual(
            preparar_resposta_visual(texto), texto
        )

    def test_preserva_codigo(self):
        texto = '```python\n# Comentario\nprint(400)\n```'
        self.assertEqual(
            preparar_resposta_visual(texto), texto
        )

    def test_preserva_json_invalido(self):
        texto = '```json\n{invalido}\n```'
        self.assertEqual(
            preparar_resposta_visual(texto), texto
        )

    def test_preserva_tipo_desconhecido(self):
        texto = (
            '```json\n'
            '{"tipo":"outro","parametros":{}}\n'
            '```'
        )
        self.assertEqual(
            preparar_resposta_visual(texto), texto
        )

    def test_hierarquia_titulos(self):
        self.assertEqual(
            preparar_resposta_visual(
                "# Aula\n## Equilibrio\n### Exemplo"
            ),
            "## Aula\n### Equilibrio\n### Exemplo",
        )

    def test_preserva_formula(self):
        texto = "$$\nP = 100 - 2Q\n$$"
        self.assertEqual(
            preparar_resposta_visual(texto), texto
        )

    @patch("conversa.st.markdown")
    def test_preserva_mensagem_aluno(self, markdown):
        exibir_conteudo("user", "# Minha pergunta")
        markdown.assert_called_once_with(
            "# Minha pergunta"
        )

    @patch("conversa.st.image")
    def test_renderizacao_grafico(self, imagem):
        exibir_graficos([
            {"imagem": b"png", "titulo": "Equilibrio"}
        ])
        imagem.assert_called_once_with(
            b"png",
            caption="Equilibrio",
            width="stretch",
        )


class TestTemasGraficos(unittest.TestCase):

    def verificar_tema(self, tema, fundo):
        casos = [
            (grafico_oferta_demanda, (100, 2, 20, 2)),
            (grafico_custos_producao, (100, 10, 2)),
            (grafico_maximizacao_lucro, (100, 10, 2, 50)),
            (grafico_excedentes, (100, 2, 20, 2)),
            (grafico_lucro_marginal, (100, 10, 2, 50)),
        ]

        for funcao, parametros in casos:
            with self.subTest(
                grafico=funcao.__name__, tema=tema
            ):
                fig = funcao(*parametros)

                try:
                    linhas = [
                        (linha.get_xdata().copy(),
                         linha.get_ydata().copy())
                        for ax in fig.axes
                        for linha in ax.lines
                    ]

                    aplicar_tema_grafico(fig, tema)

                    self.assertEqual(
                        to_hex(fig.get_facecolor()),
                        fundo.lower(),
                    )

                    atuais = [
                        linha
                        for ax in fig.axes
                        for linha in ax.lines
                    ]

                    self.assertEqual(
                        len(linhas), len(atuais)
                    )

                    for (x, y), linha in zip(linhas, atuais):
                        np.testing.assert_array_equal(
                            x, linha.get_xdata()
                        )
                        np.testing.assert_array_equal(
                            y, linha.get_ydata()
                        )

                    with BytesIO() as buffer:
                        fig.savefig(buffer, format="png")
                        self.assertTrue(
                            buffer.getvalue().startswith(
                                b"\x89PNG"
                            )
                        )

                finally:
                    plt.close(fig)

    def test_midnight_bordeaux(self):
        self.verificar_tema("dark", "#151E30")

    def test_bordeaux_light(self):
        self.verificar_tema("light", "#FFFFFF")


if __name__ == "__main__":
    unittest.main()
