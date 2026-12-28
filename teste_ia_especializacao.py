import unittest
from unittest.mock import Mock, patch

import ia

from ia_contratos import RespostaRodada
from ia_contexto import (
    PROMPT_GERACAO_EXERCICIOS,
    PROMPT_CORRECAO_EXERCICIOS
)


class TesteEspecializacao(unittest.TestCase):

    def verificar(self, finalidade, instrucao, quantidade):

        provedor = Mock()
        sessao = Mock()

        sessao.provedor = "gemini"
        sessao.modelo = "teste"

        sessao.gerar.return_value = RespostaRodada(
            texto="Resposta simulada"
        )

        provedor.criar_sessao.return_value = sessao

        with patch.object(
            ia,
            "selecionar_provedor",
            return_value=(provedor, ("teste",))
        ):
            resposta = ia.gerar_resposta(
                pergunta="Pergunta teste",
                contexto="Material academico teste",
                finalidade=finalidade
            )

        self.assertEqual(resposta, "Resposta simulada")

        requisicao, esquemas = (
            provedor.criar_sessao.call_args.args
        )

        self.assertEqual(
            requisicao.instrucao_sistema,
            instrucao
        )

        self.assertEqual(len(esquemas), quantidade)

        self.assertIn(
            "Material academico teste",
            requisicao.prompt
        )

        provedor.fechar.assert_called_once()

        return {esquema["name"] for esquema in esquemas}

    def test_finalidade_geral(self):
        self.verificar(
            "geral", ia.PROMPT_PROFESSOR, 9
        )

    def test_geracao_exercicios(self):
        nomes = self.verificar(
            "geracao_exercicios",
            PROMPT_GERACAO_EXERCICIOS,
            4
        )

        self.verificar_matematica(nomes)

    def test_correcao_exercicios(self):
        nomes = self.verificar(
            "correcao_exercicios",
            PROMPT_CORRECAO_EXERCICIOS,
            4
        )

        self.verificar_matematica(nomes)

    def verificar_matematica(self, nomes):
        self.assertEqual(nomes, {
            "maximizar_lucro_firma",
            "calcular_equilibrio_mercado",
            "calcular_excedentes_mercado",
            "calcular_indicadores_custos"
        })

    def test_finalidade_invalida(self):
        with patch.object(
            ia, "selecionar_provedor"
        ) as selecionar:

            with self.assertRaises(ValueError):
                ia.gerar_resposta(
                    "Pergunta",
                    finalidade="invalida"
                )

            selecionar.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
