
import unittest
from unittest.mock import patch, MagicMock

import ia
from google.genai import types


class Erro429(Exception):

    code = 429


class TesteFallback(unittest.TestCase):

    @patch("ia.criar_cliente")
    def test_fallback_erro_429(self, mock_criar_cliente):

        cliente = MagicMock()

        mock_criar_cliente.return_value = cliente

        resposta_secundaria = types.GenerateContentResponse(
            candidates=[
                types.Candidate(
                    content=types.Content(
                        role="model",
                        parts=[
                            types.Part(
                                text="Professor IA funcionando com fallback!"
                            )
                        ]
                    )
                )
            ]
        )

        cliente.models.generate_content.side_effect = [
            Erro429("Limite da API atingido"),
            resposta_secundaria
        ]

        resposta = ia.gerar_resposta(
            "Explique o custo marginal."
        )

        self.assertEqual(
            resposta,
            "Professor IA funcionando com fallback!"
        )

        chamadas = (
            cliente.models.generate_content.call_args_list
        )

        self.assertEqual(len(chamadas), 2)

        self.assertEqual(
            chamadas[0].kwargs["model"],
            ia.MODELO
        )

        self.assertEqual(
            chamadas[1].kwargs["model"],
            ia.MODELO_FALLBACK
        )

        print("\nResposta:", resposta)
        print("Modelo principal:", ia.MODELO)
        print("Modelo secundario:", ia.MODELO_FALLBACK)
        print("FALLBACK APROVADO!")


if __name__ == "__main__":
    unittest.main(verbosity=2)
