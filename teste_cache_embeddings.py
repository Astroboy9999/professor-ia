
import json
import unittest

from unittest.mock import MagicMock, patch
from uuid import uuid4

from storage3.exceptions import StorageApiError

from embeddings import (
    ConfiguracaoEmbedding,
    Embedding
)

from rag_semantico import FragmentoIndexado

from cache_embeddings import (
    ErroCacheEmbedding,
    gerar_hash,
    identificar_fragmentos,
    caminho_cache,
    serializar_indice,
    desserializar_indice,
    carregar_indice,
    salvar_indice,
    obter_indice
)


class TesteCacheEmbeddings(unittest.TestCase):

    def setUp(self):

        self.usuario = str(uuid4())

        self.config = ConfiguracaoEmbedding(
            modelo="gemini-embedding-2",
            dimensao=3
        )

        self.fragmentos = [
            {
                "material": "Microeconomia.pdf",
                "pagina": 1,
                "texto": "Maximizacao de lucro."
            },
            {
                "material": "Microeconomia.pdf",
                "pagina": 2,
                "texto": "Custo marginal."
            }
        ]

        self.indice = [
            FragmentoIndexado(
                fragmento=fragmento.copy(),
                embedding=Embedding(
                    modelo=self.config.modelo,
                    dimensao=3,
                    vetor=[1, 0, 0]
                )
            )
            for fragmento in self.fragmentos
        ]

        self.cliente = MagicMock()
        self.api = MagicMock()

        self.storage = (
            self.cliente.storage.from_.return_value
        )

    def dados(self):

        return serializar_indice(
            self.indice,
            self.fragmentos,
            self.config
        )

    def caminho(self):

        return caminho_cache(
            self.usuario,
            self.fragmentos,
            self.config
        )

    def simular_cache_ausente(self):

        self.storage.download.side_effect = (
            StorageApiError(
                "Object not found",
                "not_found",
                404
            )
        )

    def test_hash_deterministico(self):

        self.assertEqual(
            gerar_hash("economia"),
            gerar_hash("economia")
        )

    def test_hash_bytes(self):

        self.assertEqual(
            gerar_hash("economia"),
            gerar_hash(b"economia")
        )

    def test_hash_distinto(self):

        self.assertNotEqual(
            gerar_hash("microeconomia"),
            gerar_hash("macroeconomia")
        )

    def test_hash_invalido(self):

        with self.assertRaises(ValueError):
            gerar_hash(123)

    def test_identificacao_fragmentos(self):

        self.assertEqual(
            identificar_fragmentos(self.fragmentos),
            identificar_fragmentos(self.fragmentos)
        )

    def test_alteracao_texto(self):

        alterados = [
            f.copy() for f in self.fragmentos
        ]

        alterados[0]["texto"] = "Outro conteudo."

        self.assertNotEqual(
            identificar_fragmentos(self.fragmentos),
            identificar_fragmentos(alterados)
        )

    def test_alteracao_pagina(self):

        alterados = [
            f.copy() for f in self.fragmentos
        ]

        alterados[0]["pagina"] = 10

        self.assertNotEqual(
            identificar_fragmentos(self.fragmentos),
            identificar_fragmentos(alterados)
        )

    def test_alteracao_ordem(self):

        self.assertNotEqual(
            identificar_fragmentos(self.fragmentos),
            identificar_fragmentos(
                list(reversed(self.fragmentos))
            )
        )

    def test_caminho_usuario(self):

        self.assertTrue(
            self.caminho().startswith(
                self.usuario + "/"
            )
        )

    def test_isolamento_usuarios(self):

        outro = caminho_cache(
            str(uuid4()),
            self.fragmentos,
            self.config
        )

        self.assertNotEqual(
            self.caminho(),
            outro
        )

    def test_usuario_invalido(self):

        with self.assertRaises(ValueError):

            caminho_cache(
                "../outro_usuario",
                self.fragmentos,
                self.config
            )

    def test_isolamento_modelos(self):

        outra_config = ConfiguracaoEmbedding(
            modelo="gemini-embedding-001",
            dimensao=3
        )

        self.assertNotEqual(
            self.caminho(),
            caminho_cache(
                self.usuario,
                self.fragmentos,
                outra_config
            )
        )

    def test_isolamento_dimensoes(self):

        outra_config = ConfiguracaoEmbedding(
            dimensao=768
        )

        self.assertNotEqual(
            self.caminho(),
            caminho_cache(
                self.usuario,
                self.fragmentos,
                outra_config
            )
        )

    def test_serializacao(self):

        registro = json.loads(self.dados())

        self.assertEqual(
            registro["quantidade"], 2
        )

        self.assertEqual(
            registro["dimensao"], 3
        )

        self.assertEqual(
            len(registro["vetores"]), 2
        )

    def test_cache_nao_armazena_texto(self):

        self.assertNotIn(
            b"Maximizacao de lucro.",
            self.dados()
        )

    def test_desserializacao(self):

        resultado = desserializar_indice(
            self.dados(),
            self.fragmentos,
            self.config
        )

        self.assertEqual(len(resultado), 2)

        self.assertEqual(
            resultado[0].fragmento,
            self.fragmentos[0]
        )

        self.assertEqual(
            resultado[0].embedding.vetor.tolist(),
            [1, 0, 0]
        )

    def test_quantidade_incompativel(self):

        with self.assertRaises(ValueError):

            serializar_indice(
                self.indice[:1],
                self.fragmentos,
                self.config
            )

    def test_json_corrompido(self):

        with self.assertRaises(ValueError):

            desserializar_indice(
                b"json invalido",
                self.fragmentos,
                self.config
            )

    def test_versao_incompativel(self):

        registro = json.loads(self.dados())

        registro["versao"] = 999

        with self.assertRaises(ValueError):

            desserializar_indice(
                json.dumps(registro).encode(),
                self.fragmentos,
                self.config
            )

    def test_vetor_invalido(self):

        registro = json.loads(self.dados())

        registro["vetores"][0] = [0, 0, 0]

        with self.assertRaises(ValueError):

            desserializar_indice(
                json.dumps(registro).encode(),
                self.fragmentos,
                self.config
            )

    def test_cache_ausente(self):

        self.simular_cache_ausente()

        resultado = carregar_indice(
            self.cliente,
            self.usuario,
            self.fragmentos,
            self.config
        )

        self.assertIsNone(resultado)

    def test_acesso_negado(self):

        self.storage.download.side_effect = (
            StorageApiError(
                "Forbidden",
                "forbidden",
                403
            )
        )

        with self.assertRaises(ErroCacheEmbedding):

            carregar_indice(
                self.cliente,
                self.usuario,
                self.fragmentos,
                self.config
            )

    def test_carregar_cache(self):

        self.storage.download.return_value = (
            self.dados()
        )

        resultado = carregar_indice(
            self.cliente,
            self.usuario,
            self.fragmentos,
            self.config
        )

        self.assertEqual(len(resultado), 2)

    def test_salvar_cache(self):

        caminho = salvar_indice(
            self.cliente,
            self.usuario,
            self.fragmentos,
            self.indice,
            self.config
        )

        self.assertEqual(
            caminho,
            self.caminho()
        )

        self.storage.upload.assert_called_once()

        self.assertEqual(
            self.storage.upload.call_args.kwargs[
                "file_options"
            ]["content-type"],
            "application/json"
        )

    @patch("cache_embeddings.indexar_fragmentos")
    def test_reutilizacao_sem_api(self, indexar):

        self.storage.download.return_value = (
            self.dados()
        )

        indice, origem = obter_indice(
            self.cliente,
            self.api,
            self.usuario,
            self.fragmentos,
            self.config
        )

        self.assertEqual(origem, "cache")
        self.assertEqual(len(indice), 2)

        indexar.assert_not_called()
        self.storage.upload.assert_not_called()

    @patch("cache_embeddings.indexar_fragmentos")
    def test_geracao_novo_cache(self, indexar):

        self.simular_cache_ausente()

        indexar.return_value = self.indice

        indice, origem = obter_indice(
            self.cliente,
            self.api,
            self.usuario,
            self.fragmentos,
            self.config
        )

        self.assertEqual(origem, "gerado")
        self.assertEqual(len(indice), 2)

        indexar.assert_called_once()
        self.storage.upload.assert_called_once()

    @patch("cache_embeddings.indexar_fragmentos")
    def test_falha_salvamento(self, indexar):

        self.simular_cache_ausente()

        indexar.return_value = self.indice

        self.storage.upload.side_effect = (
            RuntimeError("Storage indisponivel")
        )

        indice, origem = obter_indice(
            self.cliente,
            self.api,
            self.usuario,
            self.fragmentos,
            self.config
        )

        self.assertEqual(
            origem,
            "gerado_sem_cache"
        )

        self.assertEqual(len(indice), 2)

    @patch("cache_embeddings.indexar_fragmentos")
    def test_fragmentos_vazios(self, indexar):

        indice, origem = obter_indice(
            self.cliente,
            self.api,
            self.usuario,
            [],
            self.config
        )

        self.assertEqual(indice, [])
        self.assertEqual(origem, "vazio")

        indexar.assert_not_called()
        self.storage.download.assert_not_called()

    @patch("cache_embeddings.indexar_fragmentos")
    def test_cache_corrompido_sem_api(self, indexar):

        self.storage.download.return_value = (
            b"cache invalido"
        )

        with self.assertRaises(ErroCacheEmbedding):

            obter_indice(
                self.cliente,
                self.api,
                self.usuario,
                self.fragmentos,
                self.config
            )

        indexar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
