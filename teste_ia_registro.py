import unittest
from unittest.mock import MagicMock, patch

import ia_registro

from ia_registro import (
    ProvedorNaoRegistrado,
    listar_provedores,
    obter_provedor,
    registrar_provedor,
    remover_provedor
)


class ProvedorFalso:
    nome = "falso"

    def __init__(self, cliente):
        self.cliente = cliente


class TesteRegistro(unittest.TestCase):

    def tearDown(self):
        remover_provedor("teste")
        remover_provedor("outro")

    def test_registrar_e_obter(self):
        registrar_provedor("teste", ProvedorFalso)

        self.assertIs(obter_provedor("teste"), ProvedorFalso)

    def test_fabrica_recebe_cliente(self):
        registrar_provedor("teste", ProvedorFalso)
        cliente = object()

        provedor = obter_provedor("teste")(cliente)

        self.assertIsInstance(provedor, ProvedorFalso)
        self.assertIs(provedor.cliente, cliente)

    def test_provedor_desconhecido(self):
        with self.assertRaises(ProvedorNaoRegistrado):
            obter_provedor("inexistente")

    def test_erro_de_registro_e_keyerror(self):
        self.assertTrue(
            issubclass(ProvedorNaoRegistrado, KeyError)
        )

    def test_nome_vazio(self):
        with self.assertRaises(ValueError):
            registrar_provedor("", ProvedorFalso)

    def test_registro_substitui_fabrica(self):
        registrar_provedor("teste", ProvedorFalso)
        registrar_provedor("teste", MagicMock)

        self.assertIs(obter_provedor("teste"), MagicMock)

    def test_listar_provedores_ordenado(self):
        registrar_provedor("outro", ProvedorFalso)
        registrar_provedor("teste", ProvedorFalso)

        nomes = listar_provedores()

        self.assertIn("teste", nomes)
        self.assertIn("outro", nomes)
        self.assertEqual(nomes, sorted(nomes))

    def test_remover_provedor(self):
        registrar_provedor("teste", ProvedorFalso)

        self.assertTrue(remover_provedor("teste"))
        self.assertFalse(remover_provedor("teste"))

        with self.assertRaises(ProvedorNaoRegistrado):
            obter_provedor("teste")

    def test_gemini_registrado_por_ia(self):
        import ia
        from ia_gemini import ProvedorGemini

        self.assertIs(
            obter_provedor(ia.PROVEDOR_PADRAO),
            ProvedorGemini
        )
        self.assertEqual(ia.PROVEDOR_PADRAO, "gemini")

    def test_modulo_nao_importa_sdk_de_fornecedor(self):
        self.assertFalse(hasattr(ia_registro, "genai"))
        self.assertFalse(hasattr(ia_registro, "types"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
