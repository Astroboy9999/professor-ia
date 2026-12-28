import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from google.genai import types

import ia

from ia_contratos import ProvedorGeracao, RequisicaoGeracao
from ia_gemini import ProvedorGemini


class ErroSimulado(Exception):
    code = 503


class Uso:
    prompt_token_count = 10
    candidates_token_count = 5
    total_token_count = 15


def ferramenta_exemplo(valor: float) -> dict:
    """Ferramenta simples usada nos testes."""
    return {"tipo": "custos", "valor": valor}


def configuracao_simples(system_instruction, tools):
    """Substitui GenerateContentConfig preservando os argumentos."""
    return SimpleNamespace(
        system_instruction=system_instruction,
        tools=tools
    )


class TesteAdaptadorGemini(unittest.TestCase):

    def criar_cliente(self, texto="Resposta do professor"):
        cliente = MagicMock()
        resposta = MagicMock()
        resposta.text = texto
        resposta.usage_metadata = Uso()
        cliente.models.generate_content.return_value = resposta
        return cliente

    def requisicao(self, ferramentas=()):
        return RequisicaoGeracao(
            prompt="Pergunta do aluno",
            instrucao_sistema="Diretrizes do professor",
            modelo="gemini-teste",
            ferramentas=ferramentas
        )

    def test_nome_e_contrato(self):
        provedor = ProvedorGemini(self.criar_cliente())

        self.assertEqual(provedor.nome, "gemini")
        self.assertIsInstance(provedor, ProvedorGeracao)

    def test_argumentos_enviados_ao_sdk(self):
        cliente = self.criar_cliente()
        ferramentas = [ferramenta_exemplo]

        with patch(
            "ia_gemini.types.GenerateContentConfig"
        ) as config:
            ProvedorGemini(cliente).gerar(
                self.requisicao(ferramentas)
            )

        config.assert_called_once_with(
            system_instruction="Diretrizes do professor",
            tools=ferramentas
        )
        self.assertIs(
            config.call_args.kwargs["tools"],
            ferramentas
        )

        chamada = cliente.models.generate_content.call_args

        self.assertEqual(
            set(chamada.kwargs),
            {"model", "contents", "config"}
        )
        self.assertEqual(
            chamada.kwargs["model"],
            "gemini-teste"
        )
        self.assertEqual(
            chamada.kwargs["contents"],
            "Pergunta do aluno"
        )
        self.assertIs(
            chamada.kwargs["config"],
            config.return_value
        )
        self.assertEqual(
            cliente.models.generate_content.call_count,
            1
        )

    def test_resposta_normalizada(self):
        cliente = self.criar_cliente("Texto final")

        resposta = ProvedorGemini(cliente).gerar(
            self.requisicao()
        )

        self.assertEqual(resposta.texto, "Texto final")
        self.assertEqual(resposta.modelo, "gemini-teste")
        self.assertIsInstance(resposta.uso, Uso)
        self.assertIs(resposta.usage_metadata, resposta.uso)

    def test_resposta_sem_metadados_de_uso(self):
        cliente = MagicMock()
        resposta = MagicMock(spec=["text"])
        resposta.text = "Texto"
        cliente.models.generate_content.return_value = resposta

        normalizada = ProvedorGemini(cliente).gerar(
            self.requisicao()
        )

        self.assertEqual(normalizada.texto, "Texto")
        self.assertIsNone(normalizada.uso)

    def test_configuracao_real_do_sdk(self):
        cliente = self.criar_cliente()

        ProvedorGemini(cliente).gerar(
            self.requisicao([ferramenta_exemplo])
        )

        config = cliente.models.generate_content.call_args.kwargs[
            "config"
        ]

        self.assertIsInstance(
            config,
            types.GenerateContentConfig
        )
        self.assertEqual(
            config.system_instruction,
            "Diretrizes do professor"
        )
        self.assertTrue(config.tools)

    def test_erro_do_sdk_propagado(self):
        cliente = self.criar_cliente()
        cliente.models.generate_content.side_effect = (
            ErroSimulado("Servidor indisponivel")
        )

        with self.assertRaises(ErroSimulado):
            ProvedorGemini(cliente).gerar(self.requisicao())


class TesteParidadeGeracao(unittest.TestCase):

    def criar_cliente(self, texto="Resposta"):
        cliente = MagicMock()
        resposta = MagicMock()
        resposta.text = texto
        resposta.usage_metadata = None
        cliente.models.generate_content.return_value = resposta
        return cliente

    @patch("ia.criar_cliente")
    def test_argumentos_repassados_ao_sdk(self, mock_criar):
        cliente = self.criar_cliente()
        mock_criar.return_value = cliente

        historico = [{"role": "user", "content": "Ola"}]
        solicitacoes = []

        with patch(
            "ia_gemini.types.GenerateContentConfig",
            side_effect=configuracao_simples
        ) as config:
            texto = ia.gerar_resposta(
                "Explique o custo marginal.",
                contexto="Material",
                historico=historico,
                solicitacoes_graficas=solicitacoes
            )

        self.assertEqual(texto, "Resposta")

        argumentos = config.call_args.kwargs

        self.assertEqual(
            argumentos["system_instruction"],
            ia.PROMPT_PROFESSOR
        )
        self.assertEqual(
            [f.__name__ for f in argumentos["tools"]],
            [f.__name__ for f in ia.FERRAMENTAS]
        )
        self.assertIsNot(
            argumentos["tools"][0],
            ia.FERRAMENTAS[0]
        )

        chamada = cliente.models.generate_content.call_args

        self.assertEqual(chamada.kwargs["model"], ia.MODELO)
        self.assertEqual(
            chamada.kwargs["contents"],
            ia.montar_prompt(
                "Explique o custo marginal.",
                "Material",
                historico
            )
        )
        self.assertEqual(
            solicitacoes,
            []
        )

    @patch("ia.criar_cliente")
    def test_ferramentas_originais_sem_solicitacoes(
        self, mock_criar
    ):
        cliente = self.criar_cliente()
        mock_criar.return_value = cliente

        with patch(
            "ia_gemini.types.GenerateContentConfig",
            side_effect=configuracao_simples
        ) as config:
            ia.gerar_resposta("Pergunta")

        self.assertIs(
            config.call_args.kwargs["tools"],
            ia.FERRAMENTAS
        )

    @patch("ia.criar_cliente")
    def test_captura_de_graficos_pelo_adaptador(
        self, mock_criar
    ):
        cliente = self.criar_cliente()
        resposta = cliente.models.generate_content.return_value
        solicitacoes = []

        def executar(model, contents, config):
            for ferramenta in config.tools:
                if (
                    ferramenta.__name__
                    == "gerar_grafico_excedentes"
                ):
                    ferramenta(100, 2, 20, 2)
            return resposta

        cliente.models.generate_content.side_effect = executar
        mock_criar.return_value = cliente

        with patch(
            "ia_gemini.types.GenerateContentConfig",
            side_effect=configuracao_simples
        ):
            ia.gerar_resposta(
                "Pergunta",
                solicitacoes_graficas=solicitacoes
            )

        self.assertEqual(
            [s["tipo"] for s in solicitacoes],
            ["excedentes"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
