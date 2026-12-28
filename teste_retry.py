import unittest
from unittest.mock import patch, MagicMock

from google.genai import types
from ia import gerar_resposta


class ErroSimulado(Exception):
    code = 503


class TesteRetry(unittest.TestCase):

    @patch("ia.time.sleep")
    @patch("ia.criar_cliente")
    def test_retry_com_espera_exponencial(
        self, mock_criar, espera
    ):
        cliente = MagicMock()
        mock_criar.return_value = cliente

        cliente.models.generate_content.side_effect = [
            ErroSimulado("Servidor indisponivel"),
            ErroSimulado("Servidor indisponivel"),
            types.GenerateContentResponse(
                candidates=[
                    types.Candidate(
                        content=types.Content(
                            role="model",
                            parts=[
                                types.Part(
                                    text="Professor IA funcionando!"
                                )
                            ]
                        )
                    )
                ]
            )
        ]

        resposta = gerar_resposta("Pergunta de teste")

        self.assertEqual(
            resposta, "Professor IA funcionando!"
        )
        self.assertEqual(
            cliente.models.generate_content.call_count, 3
        )
        self.assertEqual(espera.call_count, 2)
        self.assertEqual(
            espera.call_args_list[0].args, (2,)
        )
        self.assertEqual(
            espera.call_args_list[1].args, (4,)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
