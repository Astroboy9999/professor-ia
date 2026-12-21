
import unittest

from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock, patch

from embeddings import ErroEmbedding

from rag_hibrido import (
    identificar_fragmento,
    validar_configuracao,
    combinar_rankings,
    recuperar_fragmentos_hibridos
)


class TesteRAGHibrido(unittest.TestCase):

    def setUp(self):

        self.cliente = Mock()

        self.a = {
            "id": "MIC01",
            "material": "microeconomia.pdf",
            "pagina": 1,
            "texto": "Modelo de Cournot",
            "similaridade": 0.85
        }

        self.b = {
            "id": "MIC02",
            "material": "microeconomia.pdf",
            "pagina": 2,
            "texto": "Modelo de Bertrand",
            "similaridade": 0.90
        }

        self.c = {
            "id": "MIC03",
            "material": "microeconomia.pdf",
            "pagina": 3,
            "texto": "Modelo de Stackelberg",
            "similaridade": 0.75
        }

        self.fragmentos = [
            self.a,
            self.b,
            self.c
        ]

        self.indice = [
            SimpleNamespace(fragmento=f)
            for f in self.fragmentos
        ]

    # Identificacao dos fragmentos

    def test_identificacao(self):

        self.assertEqual(
            identificar_fragmento(self.a),
            (
                "microeconomia.pdf",
                1,
                "Modelo de Cournot"
            )
        )

    def test_paginas_distintas(self):

        outro = deepcopy(self.a)
        outro["pagina"] = 10

        self.assertNotEqual(
            identificar_fragmento(self.a),
            identificar_fragmento(outro)
        )

    def test_materiais_distintos(self):

        outro = deepcopy(self.a)
        outro["material"] = "outro.pdf"

        self.assertNotEqual(
            identificar_fragmento(self.a),
            identificar_fragmento(outro)
        )

    # Validacao das configuracoes

    def test_configuracao_valida(self):

        validar_configuracao(
            0.70,
            0.30,
            60
        )

    def test_peso_negativo(self):

        with self.assertRaises(ValueError):

            validar_configuracao(
                -0.70,
                0.30,
                60
            )

    def test_pesos_zerados(self):

        with self.assertRaises(ValueError):

            validar_configuracao(0, 0, 60)

    def test_peso_invalido(self):

        for peso in (
            True,
            "0.7",
            float("nan"),
            float("inf")
        ):

            with self.subTest(peso=peso):

                with self.assertRaises(ValueError):

                    validar_configuracao(
                        peso,
                        0.30,
                        60
                    )

    def test_constante_invalida(self):

        for constante in (
            0,
            -1,
            True,
            1.5,
            "60"
        ):

            with self.subTest(constante=constante):

                with self.assertRaises(ValueError):

                    validar_configuracao(
                        0.70,
                        0.30,
                        constante
                    )

    # Fusao dos rankings

    def test_rankings_vazios(self):

        self.assertEqual(
            combinar_rankings([], []),
            []
        )

    def test_apenas_semantico(self):

        resultados = combinar_rankings(
            [],
            [self.b, self.a]
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

    def test_apenas_lexical(self):

        resultados = combinar_rankings(
            [self.a, self.b],
            []
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC01"
        )

    def test_prioridade_semantica(self):

        resultados = combinar_rankings(
            [self.a, self.b],
            [self.b, self.a]
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

    def test_prioridade_lexical(self):

        resultados = combinar_rankings(
            [self.a, self.b],
            [self.b, self.a],
            peso_semantico=0.20,
            peso_lexical=0.80
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC01"
        )

    def test_calculo_rrf(self):

        resultados = combinar_rankings(
            [self.a],
            [self.a]
        )

        esperado = (
            0.70 / 61
            + 0.30 / 61
        )

        self.assertAlmostEqual(
            resultados[0]["pontuacao_rrf"],
            esperado
        )

    def test_concordancia_dos_motores(self):

        resultados = combinar_rankings(
            [self.a, self.b],
            [self.c, self.b]
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

    def test_remocao_duplicidades(self):

        resultados = combinar_rankings(
            [self.a, self.a],
            [self.a, self.a]
        )

        self.assertEqual(
            len(resultados),
            1
        )

        self.assertAlmostEqual(
            resultados[0]["pontuacao_rrf"],
            1 / 61
        )

    def test_limite_resultados(self):

        resultados = combinar_rankings(
            [self.a, self.b],
            [self.c, self.b],
            quantidade=1
        )

        self.assertEqual(
            len(resultados),
            1
        )

    def test_quantidade_zero(self):

        self.assertEqual(
            combinar_rankings(
                [self.a],
                [self.b],
                quantidade=0
            ),
            []
        )

    def test_quantidade_negativa(self):

        self.assertEqual(
            combinar_rankings(
                [self.a],
                [self.b],
                quantidade=-1
            ),
            []
        )

    def test_quantidade_invalida(self):

        for quantidade in (
            True,
            "5",
            1.5
        ):

            with self.subTest(
                quantidade=quantidade
            ):

                with self.assertRaises(ValueError):

                    combinar_rankings(
                        [self.a],
                        [self.b],
                        quantidade=quantidade
                    )

    def test_peso_semantico_zero(self):

        resultados = combinar_rankings(
            [self.a],
            [self.b],
            peso_semantico=0,
            peso_lexical=1
        )

        self.assertEqual(
            len(resultados),
            1
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC01"
        )

    def test_peso_lexical_zero(self):

        resultados = combinar_rankings(
            [self.a],
            [self.b],
            peso_semantico=1,
            peso_lexical=0
        )

        self.assertEqual(
            len(resultados),
            1
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

    def test_preservacao_referencias(self):

        resultado = combinar_rankings(
            [self.a],
            [self.a]
        )[0]

        for campo in (
            "id",
            "material",
            "pagina",
            "texto"
        ):

            self.assertEqual(
                resultado[campo],
                self.a[campo]
            )

    def test_preservacao_originais(self):

        original = deepcopy(self.a)

        combinar_rankings(
            [self.a],
            [self.a]
        )

        self.assertEqual(
            self.a,
            original
        )

    def test_metadados_similaridade(self):

        lexical = deepcopy(self.a)
        semantico = deepcopy(self.a)

        lexical["similaridade"] = 0.40
        semantico["similaridade"] = 0.90

        resultado = combinar_rankings(
            [lexical],
            [semantico]
        )[0]

        self.assertEqual(
            resultado["similaridade_lexical"],
            0.40
        )

        self.assertEqual(
            resultado["similaridade_semantica"],
            0.90
        )

        self.assertEqual(
            resultado["motor"],
            "hibrido"
        )

    # Recuperacao hibrida

    @patch(
        "rag_hibrido.recuperar_fragmentos_semanticos"
    )
    @patch(
        "rag_hibrido.recuperar_fragmentos"
    )
    def test_recuperacao_hibrida(
        self,
        lexical,
        semantico
    ):

        lexical.return_value = [
            self.a,
            self.b
        ]

        semantico.return_value = [
            self.b,
            self.a
        ]

        resultados = recuperar_fragmentos_hibridos(
            self.cliente,
            "Concorrencia por precos",
            self.fragmentos,
            self.indice
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

        self.assertEqual(
            resultados[0]["motor"],
            "hibrido"
        )

        lexical.assert_called_once()
        semantico.assert_called_once()

    @patch(
        "rag_hibrido.recuperar_fragmentos_semanticos"
    )
    @patch(
        "rag_hibrido.recuperar_fragmentos"
    )
    def test_rejeicao_semantica(
        self,
        lexical,
        semantico
    ):

        lexical.return_value = [self.a]
        semantico.return_value = []

        resultados = recuperar_fragmentos_hibridos(
            self.cliente,
            "Assunto inexistente",
            self.fragmentos,
            self.indice
        )

        self.assertEqual(resultados, [])

    @patch(
        "rag_hibrido.recuperar_fragmentos_semanticos"
    )
    @patch(
        "rag_hibrido.recuperar_fragmentos"
    )
    def test_filtro_candidatos_lexicais(
        self,
        lexical,
        semantico
    ):

        lexical.return_value = [
            self.a,
            self.c
        ]

        semantico.return_value = [
            self.b
        ]

        resultados = recuperar_fragmentos_hibridos(
            self.cliente,
            "Bertrand",
            self.fragmentos,
            self.indice
        )

        self.assertEqual(
            len(resultados),
            1
        )

        self.assertEqual(
            resultados[0]["id"],
            "MIC02"
        )

    @patch(
        "rag_hibrido.recuperar_fragmentos_semanticos"
    )
    @patch(
        "rag_hibrido.recuperar_fragmentos"
    )
    def test_fallback_api(
        self,
        lexical,
        semantico
    ):

        lexical.return_value = [
            deepcopy(self.a)
        ]

        semantico.side_effect = ErroEmbedding(
            "Falha simulada"
        )

        resultados = recuperar_fragmentos_hibridos(
            self.cliente,
            "Cournot",
            self.fragmentos,
            self.indice
        )

        self.assertEqual(
            resultados[0]["motor"],
            "lexical_fallback"
        )

    @patch(
        "rag_hibrido.recuperar_fragmentos_semanticos"
    )
    @patch(
        "rag_hibrido.recuperar_fragmentos"
    )
    def test_fallback_indice_vazio(
        self,
        lexical,
        semantico
    ):

        lexical.return_value = [
            deepcopy(self.a)
        ]

        resultados = recuperar_fragmentos_hibridos(
            self.cliente,
            "Cournot",
            self.fragmentos,
            []
        )

        self.assertEqual(
            resultados[0]["motor"],
            "lexical_fallback"
        )

        semantico.assert_not_called()

    @patch(
        "rag_hibrido.recuperar_fragmentos_semanticos"
    )
    @patch(
        "rag_hibrido.recuperar_fragmentos"
    )
    def test_isolamento_fragmentos(
        self,
        lexical,
        semantico
    ):

        lexical.return_value = [self.a]
        semantico.return_value = [self.a]

        recuperar_fragmentos_hibridos(
            self.cliente,
            "Cournot",
            [self.a],
            self.indice
        )

        indice_recebido = (
            semantico.call_args.args[2]
        )

        self.assertEqual(
            len(indice_recebido),
            1
        )

        self.assertEqual(
            indice_recebido[0].fragmento["id"],
            "MIC01"
        )

    @patch(
        "rag_hibrido.recuperar_fragmentos_semanticos"
    )
    @patch(
        "rag_hibrido.recuperar_fragmentos"
    )
    def test_limite_semantico(
        self,
        lexical,
        semantico
    ):

        lexical.return_value = []
        semantico.return_value = [self.b]

        recuperar_fragmentos_hibridos(
            self.cliente,
            "Bertrand",
            self.fragmentos,
            self.indice,
            limite_semantico=0.75
        )

        self.assertEqual(
            semantico.call_args.kwargs[
                "limite_similaridade"
            ],
            0.75
        )

    @patch(
        "rag_hibrido.recuperar_fragmentos_semanticos"
    )
    @patch(
        "rag_hibrido.recuperar_fragmentos"
    )
    def test_pergunta_vazia_sem_api(
        self,
        lexical,
        semantico
    ):

        resultados = recuperar_fragmentos_hibridos(
            self.cliente,
            "   ",
            self.fragmentos,
            self.indice
        )

        self.assertEqual(resultados, [])

        lexical.assert_not_called()
        semantico.assert_not_called()

    def test_pergunta_invalida(self):

        with self.assertRaises(ValueError):

            recuperar_fragmentos_hibridos(
                self.cliente,
                None,
                self.fragmentos,
                self.indice
            )

    def test_fragmentos_vazios(self):

        self.assertEqual(
            recuperar_fragmentos_hibridos(
                self.cliente,
                "Cournot",
                [],
                []
            ),
            []
        )

    def test_limite_semantico_invalido(self):

        with self.assertRaises(ValueError):

            recuperar_fragmentos_hibridos(
                self.cliente,
                "Cournot",
                self.fragmentos,
                self.indice,
                limite_semantico=1.5
            )


if __name__ == "__main__":

    unittest.main()
