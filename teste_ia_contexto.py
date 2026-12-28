import unittest
from copy import deepcopy

from ia_contexto import (
    formatar_historico_limitado,
    AVISO_OMISSAO
)


class TesteContexto(unittest.TestCase):

    def mensagens(self, quantidade, tamanho=100):
        return [
            {
                "role": (
                    "user" if i % 2 == 0
                    else "assistant"
                ),
                "content": (
                    f"Mensagem-{i:02d}: "
                    + "x" * tamanho
                )
            }
            for i in range(quantidade)
        ]

    def test_historico_vazio(self):
        self.assertEqual(
            formatar_historico_limitado([]),
            "Nenhuma conversa anterior."
        )

    def test_historico_curto_preservado(self):
        historico = [
            {"role": "user", "content": "P = 100 - 2Q"},
            {"role": "assistant", "content": "Demanda."}
        ]

        self.assertEqual(
            formatar_historico_limitado(historico),
            "Aluno: P = 100 - 2Q\n\nProfessor: Demanda."
        )

    def test_limite_de_mensagens(self):
        resultado = formatar_historico_limitado(
            self.mensagens(20)
        )

        self.assertNotIn("Mensagem-11:", resultado)
        self.assertIn("Mensagem-12:", resultado)
        self.assertIn("Mensagem-19:", resultado)

    def test_limite_de_caracteres(self):
        resultado = formatar_historico_limitado(
            self.mensagens(20, 2000)
        )

        self.assertLessEqual(len(resultado), 8000)
        self.assertIn("Mensagem-19:", resultado)

    def test_ordem_cronologica(self):
        resultado = formatar_historico_limitado(
            self.mensagens(20)
        )

        self.assertLess(
            resultado.index("Mensagem-12:"),
            resultado.index("Mensagem-19:")
        )

    def test_aviso_de_omissao(self):
        resultado = formatar_historico_limitado(
            self.mensagens(20)
        )

        self.assertTrue(
            resultado.startswith(AVISO_OMISSAO)
        )

    def test_historico_original_preservado(self):
        historico = self.mensagens(20)
        copia = deepcopy(historico)

        formatar_historico_limitado(historico)

        self.assertEqual(historico, copia)

    def test_mensagem_extensa_nao_fragmentada(self):
        historico = [
            {
                "role": "assistant",
                "content": "x" * 10000
            }
        ]

        resultado = formatar_historico_limitado(
            historico
        )

        self.assertEqual(resultado, AVISO_OMISSAO)

    def test_limites_invalidos(self):
        with self.assertRaises(ValueError):
            formatar_historico_limitado(
                [], max_mensagens=0
            )

        with self.assertRaises(ValueError):
            formatar_historico_limitado(
                [], max_caracteres=10
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
