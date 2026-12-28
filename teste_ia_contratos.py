import unittest
from dataclasses import FrozenInstanceError

from ia_contratos import (
    ProvedorEmbeddings,
    ProvedorGeracao,
    RequisicaoEmbedding,
    RequisicaoGeracao,
    RespostaEmbedding,
    RespostaGeracao
)


class ProvedorSomenteTexto:
    """Provedor de texto que nao implementa embeddings."""

    nome = "texto"

    def gerar(self, requisicao):
        return RespostaGeracao(
            texto="resposta",
            modelo=requisicao.modelo
        )


class ProvedorDeEmbeddings:
    """Provedor de embeddings sem geracao de texto."""

    nome = "embeddings"

    def gerar_embeddings(self, requisicao):
        return RespostaEmbedding(
            vetores=[[0.1, 0.2]],
            modelo=requisicao.modelo
        )


class TesteContratos(unittest.TestCase):

    def test_requisicao_padroes(self):
        requisicao = RequisicaoGeracao(prompt="Pergunta")

        self.assertEqual(requisicao.instrucao_sistema, "")
        self.assertEqual(requisicao.modelo, "")
        self.assertEqual(requisicao.ferramentas, ())

    def test_requisicao_imutavel(self):
        requisicao = RequisicaoGeracao(prompt="Pergunta")

        with self.assertRaises(FrozenInstanceError):
            requisicao.prompt = "Outra pergunta"

    def test_resposta_padroes(self):
        resposta = RespostaGeracao()

        self.assertIsNone(resposta.texto)
        self.assertEqual(resposta.modelo, "")
        self.assertIsNone(resposta.uso)

    def test_resposta_expoe_usage_metadata(self):
        uso = {"total_token_count": 10}

        resposta = RespostaGeracao(
            texto="ok",
            modelo="modelo",
            uso=uso
        )

        self.assertIs(resposta.usage_metadata, uso)

    def test_provedor_somente_texto_cumpre_contrato(self):
        provedor = ProvedorSomenteTexto()

        self.assertIsInstance(provedor, ProvedorGeracao)

        resposta = provedor.gerar(
            RequisicaoGeracao(prompt="oi", modelo="modelo")
        )

        self.assertEqual(resposta.texto, "resposta")
        self.assertEqual(resposta.modelo, "modelo")

    def test_texto_nao_obriga_embeddings(self):
        provedor = ProvedorSomenteTexto()

        self.assertNotIsInstance(provedor, ProvedorEmbeddings)

    def test_provedor_embeddings_cumpre_contrato(self):
        provedor = ProvedorDeEmbeddings()

        self.assertIsInstance(provedor, ProvedorEmbeddings)
        self.assertNotIsInstance(provedor, ProvedorGeracao)

    def test_requisicao_embedding_padroes(self):
        requisicao = RequisicaoEmbedding()

        self.assertEqual(requisicao.textos, ())
        self.assertEqual(requisicao.modelo, "")

    def test_resposta_embedding_padroes(self):
        resposta = RespostaEmbedding()

        self.assertEqual(resposta.vetores, ())
        self.assertEqual(resposta.modelo, "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
