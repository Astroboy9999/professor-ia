
from unittest.mock import patch, MagicMock
from ia import gerar_resposta


class ErroSimulado(Exception):
    code = 503


cliente = MagicMock()

cliente.models.generate_content.side_effect = [
    ErroSimulado("Servidor indisponível"),
    ErroSimulado("Servidor indisponível"),
    MagicMock(text="Professor IA funcionando!")
]


with patch("ia.criar_cliente", return_value=cliente):
    with patch("ia.time.sleep") as espera:

        resposta = gerar_resposta("Pergunta de teste")

        assert resposta == "Professor IA funcionando!"
        assert cliente.models.generate_content.call_count == 3
        assert espera.call_count == 2
        assert espera.call_args_list[0].args == (2,)
        assert espera.call_args_list[1].args == (4,)

        print("Resposta:", resposta)
        print("Tentativas realizadas:", 3)
        print("TESTE APROVADO!")
