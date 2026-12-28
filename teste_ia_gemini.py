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

    def resposta(self, *partes):
        return types.GenerateContentResponse(
            candidates=[
                types.Candidate(
                    content=types.Content(
                        role="model",
                        parts=list(partes)
                    )
                )
            ]
        )

    def criar_cliente(self, texto="Resposta"):
        cliente = MagicMock()

        cliente.models.generate_content.return_value = (
            self.resposta(types.Part(text=texto))
        )

        return cliente

    @patch("ia.criar_cliente")
    def test_argumentos_repassados_ao_sdk(self, mock_criar):
        cliente = self.criar_cliente()
        mock_criar.return_value = cliente

        historico = [{"role": "user", "content": "Ola"}]
        solicitacoes = []

        texto = ia.gerar_resposta(
            "Explique o custo marginal.",
            contexto="Material",
            historico=historico,
            solicitacoes_graficas=solicitacoes
        )

        self.assertEqual(texto, "Resposta")

        chamada = cliente.models.generate_content.call_args
        config = chamada.kwargs["config"]

        self.assertEqual(
            config.system_instruction,
            ia.PROMPT_PROFESSOR
        )

        self.assertTrue(
            config.automatic_function_calling.disable
        )

        declaracoes = config.tools[0].function_declarations

        self.assertEqual(
            [f.name for f in declaracoes],
            [f.__name__ for f in ia.FERRAMENTAS]
        )

        self.assertEqual(
            chamada.kwargs["model"],
            ia.MODELO
        )

        self.assertEqual(
            chamada.kwargs["contents"][0].parts[0].text,
            ia.montar_prompt(
                "Explique o custo marginal.",
                "Material",
                historico
            )
        )

        self.assertEqual(solicitacoes, [])

    @patch("ia.criar_cliente")
    def test_ferramentas_originais_sem_solicitacoes(
        self, mock_criar
    ):
        cliente = self.criar_cliente()
        mock_criar.return_value = cliente

        ia.gerar_resposta("Pergunta")

        config = (
            cliente.models.generate_content.call_args
            .kwargs["config"]
        )

        declaracoes = config.tools[0].function_declarations

        self.assertEqual(
            [f.name for f in declaracoes],
            [f.__name__ for f in ia.FERRAMENTAS]
        )

        self.assertEqual(len(declaracoes), 9)

    @patch("ia.criar_cliente")
    def test_captura_de_graficos_pelo_adaptador(
        self, mock_criar
    ):
        cliente = self.criar_cliente()
        mock_criar.return_value = cliente

        solicitacoes = []

        cliente.models.generate_content.side_effect = [
            self.resposta(
                types.Part(
                    function_call=types.FunctionCall(
                        name="gerar_grafico_excedentes",
                        id="grafico-1",
                        args={
                            "a": 100,
                            "b": 2,
                            "c": 20,
                            "d": 2
                        }
                    ),
                    thought_signature=b"assinatura-teste"
                )
            ),
            self.resposta(
                types.Part(text="Grafico solicitado.")
            )
        ]

        texto = ia.gerar_resposta(
            "Pergunta",
            solicitacoes_graficas=solicitacoes
        )

        self.assertEqual(texto, "Grafico solicitado.")

        self.assertEqual(
            [s["tipo"] for s in solicitacoes],
            ["excedentes"]
        )

        self.assertEqual(
            cliente.models.generate_content.call_count,
            2
        )

        chamada = (
            cliente.models.generate_content.call_args
        )

        conteudos = chamada.kwargs["contents"]

        self.assertEqual(
            conteudos[1].parts[0].thought_signature,
            b"assinatura-teste"
        )

        resultado = conteudos[-1].parts[0].function_response

        self.assertEqual(resultado.id, "grafico-1")
        self.assertEqual(
            resultado.name,
            "gerar_grafico_excedentes"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
