import unittest
from unittest.mock import Mock, patch

import ia

from ia_gemini import ProvedorGemini
from ia_openai import ProvedorOpenAI
from ia_claude import ProvedorClaude


class TesteEncerramento(unittest.TestCase):

    def test_encerramento_dos_tres_provedores(self):

        for classe in (
            ProvedorGemini,
            ProvedorOpenAI,
            ProvedorClaude
        ):
            with self.subTest(provedor=classe.nome):
                cliente = Mock()
                provedor = classe(cliente)

                provedor.fechar()

                cliente.close.assert_called_once_with()

    @patch("ia.OrquestradorIA")
    @patch("ia.selecionar_provedor")
    def test_encerramento_apos_sucesso(
        self, selecionar, orquestrador
    ):
        provedor = Mock()

        selecionar.return_value = (
            provedor, ("modelo-teste",)
        )

        orquestrador.return_value.executar_com_fallback.return_value = (
            "Resposta correta"
        )

        resposta = ia.gerar_resposta("Pergunta teste")

        self.assertEqual(resposta, "Resposta correta")
        provedor.fechar.assert_called_once_with()

    @patch("ia.OrquestradorIA")
    @patch("ia.selecionar_provedor")
    def test_encerramento_apos_erro(
        self, selecionar, orquestrador
    ):
        provedor = Mock()

        selecionar.return_value = (
            provedor, ("modelo-teste",)
        )

        orquestrador.return_value.executar_com_fallback.side_effect = (
            RuntimeError("Falha simulada")
        )

        with self.assertRaisesRegex(
            RuntimeError, "Falha simulada"
        ):
            ia.gerar_resposta("Pergunta teste")

        provedor.fechar.assert_called_once_with()

    @patch("ia.OrquestradorIA")
    @patch("ia.selecionar_provedor")
    def test_falha_no_encerramento(
        self, selecionar, orquestrador
    ):
        provedor = Mock()
        provedor.fechar.side_effect = RuntimeError(
            "Falha ao fechar"
        )

        selecionar.return_value = (
            provedor, ("modelo-teste",)
        )

        orquestrador.return_value.executar_com_fallback.return_value = (
            "Resposta preservada"
        )

        resposta = ia.gerar_resposta("Pergunta teste")

        self.assertEqual(resposta, "Resposta preservada")
        provedor.fechar.assert_called_once_with()


if __name__ == "__main__":
    unittest.main(verbosity=2)
