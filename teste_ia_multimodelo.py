import json
import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock

from ia_openai import ProvedorOpenAI
from ia_claude import ProvedorClaude
from ia_contratos import (
    RequisicaoGeracao,
    ErroLimite,
    ErroTemporario,
    ErroPermanente,
)
from ia_configuracao import (
    obter_configuracoes,
    provedores_disponiveis,
)
from ia_orquestrador import (
    OrquestradorIA,
    OrcamentoGeracao,
)
from ferramentas_esquema import RegistroFerramentas


class TesteMultimodelo(unittest.TestCase):

    def setUp(self):
        self.registro = RegistroFerramentas()
        self.esquemas = self.registro.esquemas()
        self.requisicao = RequisicaoGeracao(
            prompt="Calcule o equilibrio.",
            modelo="modelo-teste"
        )
        self.argumentos = {
            "a": 100, "b": 2,
            "c": 20, "d": 2
        }

    def test_openai_resposta_direta(self):
        cliente = Mock()

        cliente.responses.create.return_value = NS(
            status="completed",
            output=[],
            output_text="Resposta correta",
            usage=NS(
                input_tokens=100,
                output_tokens=20,
                total_tokens=120,
                input_tokens_details=NS(
                    cached_tokens=10
                ),
                output_tokens_details=NS(
                    reasoning_tokens=5
                )
            )
        )

        sessao = ProvedorOpenAI(cliente).criar_sessao(
            self.requisicao, self.esquemas
        )

        resposta = sessao.gerar()

        self.assertEqual(
            resposta.texto, "Resposta correta"
        )
        self.assertEqual(resposta.uso.total, 120)
        self.assertEqual(resposta.uso.cache, 10)
        self.assertEqual(resposta.uso.raciocinio, 5)

        parametros = (
            cliente.responses.create.call_args.kwargs
        )

        self.assertFalse(parametros["store"])
        self.assertEqual(len(parametros["tools"]), 9)

    def test_openai_fluxo_ferramenta(self):
        cliente = Mock()

        chamada = NS(
            type="function_call",
            name="calcular_equilibrio_mercado",
            arguments=json.dumps(self.argumentos),
            call_id="call_1"
        )

        cliente.responses.create.side_effect = [
            NS(
                status="completed",
                output=[chamada],
                output_text="",
                usage=None
            ),
            NS(
                status="completed",
                output=[],
                output_text="Equilibrio calculado",
                usage=None
            )
        ]

        sessao = ProvedorOpenAI(cliente).criar_sessao(
            self.requisicao, self.esquemas
        )

        orcamento = OrcamentoGeracao()

        resposta = OrquestradorIA(
            self.registro
        ).executar(sessao, orcamento)

        self.assertEqual(
            resposta, "Equilibrio calculado"
        )
        self.assertEqual(orcamento.chamadas, 2)
        self.assertEqual(orcamento.execucoes, 1)

        itens = (
            cliente.responses.create.call_args
            .kwargs["input"]
        )

        resultado = itens[-1]

        self.assertEqual(
            resultado["type"], "function_call_output"
        )
        self.assertEqual(resultado["call_id"], "call_1")

        dados = json.loads(resultado["output"])

        self.assertEqual(
            dados["quantidade_equilibrio"], "20"
        )
        self.assertEqual(
            dados["preco_equilibrio"], "60"
        )

    def test_claude_resposta_direta(self):
        cliente = Mock()

        bloco = Mock()
        bloco.type = "text"
        bloco.text = "Resposta correta"
        bloco.model_dump.return_value = {
            "type": "text",
            "text": bloco.text
        }

        cliente.messages.create.return_value = NS(
            stop_reason="end_turn",
            content=[bloco],
            usage=NS(
                input_tokens=100,
                output_tokens=20,
                cache_read_input_tokens=30,
                cache_creation_input_tokens=10
            )
        )

        sessao = ProvedorClaude(cliente).criar_sessao(
            self.requisicao, self.esquemas
        )

        resposta = sessao.gerar()

        self.assertEqual(
            resposta.texto, "Resposta correta"
        )
        self.assertEqual(resposta.uso.entrada, 140)
        self.assertEqual(resposta.uso.total, 160)
        self.assertEqual(resposta.uso.cache, 30)

    def test_claude_fluxo_ferramenta(self):
        cliente = Mock()

        chamada = Mock()
        chamada.type = "tool_use"
        chamada.name = "calcular_equilibrio_mercado"
        chamada.input = self.argumentos
        chamada.id = "tool_1"

        chamada.model_dump.return_value = {
            "type": "tool_use",
            "name": chamada.name,
            "input": chamada.input,
            "id": chamada.id
        }

        texto = Mock()
        texto.type = "text"
        texto.text = "Equilibrio calculado"
        texto.model_dump.return_value = {
            "type": "text",
            "text": texto.text
        }

        cliente.messages.create.side_effect = [
            NS(
                stop_reason="tool_use",
                content=[chamada],
                usage=None
            ),
            NS(
                stop_reason="end_turn",
                content=[texto],
                usage=None
            )
        ]

        sessao = ProvedorClaude(cliente).criar_sessao(
            self.requisicao, self.esquemas
        )

        orcamento = OrcamentoGeracao()

        resposta = OrquestradorIA(
            self.registro
        ).executar(sessao, orcamento)

        self.assertEqual(
            resposta, "Equilibrio calculado"
        )
        self.assertEqual(orcamento.chamadas, 2)
        self.assertEqual(orcamento.execucoes, 1)

        mensagens = (
            cliente.messages.create.call_args
            .kwargs["messages"]
        )

        resultado = mensagens[-1]["content"][0]

        self.assertEqual(
            resultado["type"], "tool_result"
        )
        self.assertEqual(
            resultado["tool_use_id"], "tool_1"
        )
        self.assertFalse(resultado["is_error"])

        dados = json.loads(resultado["content"])

        self.assertEqual(
            dados["quantidade_equilibrio"], "20"
        )
        self.assertEqual(
            dados["preco_equilibrio"], "60"
        )

    def test_erros_dos_provedores(self):

        for classe in (ProvedorOpenAI, ProvedorClaude):
            for codigo, esperado in (
                (429, ErroLimite),
                (503, ErroTemporario),
                (401, ErroPermanente),
                (400, ErroPermanente)
            ):
                with self.subTest(
                    provedor=classe.nome,
                    codigo=codigo
                ):
                    cliente = Mock()

                    erro = RuntimeError("Erro simulado")
                    erro.status_code = codigo

                    cliente.responses.create.side_effect = erro
                    cliente.messages.create.side_effect = erro

                    sessao = classe(cliente).criar_sessao(
                        self.requisicao, self.esquemas
                    )

                    with self.assertRaises(esperado):
                        sessao.gerar()

    def test_sem_credenciais_opcionais(self):
        self.assertEqual(
            provedores_disponiveis({}),
            {"gemini": "Google Gemini"}
        )

    def test_configuracao_incompleta(self):
        self.assertEqual(
            obter_configuracoes({
                "OPENAI_API_KEY": "teste"
            }),
            {}
        )

    def test_tres_provedores_disponiveis(self):
        secrets = {
            "OPENAI_API_KEY": "teste",
            "OPENAI_MODEL": "modelo-openai",
            "ANTHROPIC_API_KEY": "teste",
            "ANTHROPIC_MODEL": "modelo-claude"
        }

        self.assertEqual(
            set(provedores_disponiveis(secrets)),
            {"gemini", "openai", "claude"}
        )

    def test_credenciais_nao_armazenadas_na_config(self):
        configuracao = obter_configuracoes({
            "OPENAI_API_KEY": "segredo-simulado",
            "OPENAI_MODEL": "modelo-teste"
        })["openai"]

        self.assertEqual(
            configuracao.chave, "OPENAI_API_KEY"
        )
        self.assertNotIn(
            "segredo-simulado", repr(configuracao)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
