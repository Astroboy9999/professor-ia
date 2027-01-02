"""Testes da página de exercícios (Fase 4 da v1.1).

Cobrem configuração, geração, correção, resultados, histórico, estados de erro
e a preservação das chaves de sessão e dos contratos de persistência.
"""

import unittest
from unittest.mock import MagicMock, Mock, patch

import pagina_exercicios
from biblioteca import Material
from exercicios import ErroGeracaoExercicios

QUESTAO = {
    "tipo": "Múltipla escolha",
    "enunciado": "Quanto é 2+2?",
    "opcoes": ["1", "2", "3", "4"],
    "gabarito": "4",
    "explicacao": "2+2=4",
}

REGISTRO = {
    "id": "lista-1",
    "disciplina": "Microeconomia",
    "assunto": "Elasticidade",
    "nivel": "Básico",
    "questoes": [dict(QUESTAO)],
    "criado_em": "2027-01-01T12:00:00+00:00",
}


def lista_fixture(**alteracoes):
    lista = {
        "id": "lista-1",
        "questoes": [dict(QUESTAO)],
        "contexto": "contexto",
        "disciplina": "Microeconomia",
        "assunto": "Elasticidade",
        "material": "aula.pdf",
        "nivel": "Básico",
        "correcoes": {},
    }
    lista.update(alteracoes)
    return lista


class TestePaginaExercicios(unittest.TestCase):

    def setUp(self):
        for nome in (
            "st",
            "cabecalho",
            "secao",
            "cartao",
            "estado_vazio",
            "linha_indicadores",
            "mensagem_atencao",
            "mensagem_erro",
            "mensagem_informacao",
            "mensagem_sucesso",
            "selo",
            "barra_progresso",
            "carregar_exercicios",
            "carregar_resultados",
            "salvar_exercicio",
            "salvar_resultado",
            "corrigir",
            "gerar_questoes",
            "recuperar_lista",
            "formatar_data_brasilia",
        ):
            substituicao = patch(f"pagina_exercicios.{nome}")
            setattr(self, nome, substituicao.start())
            self.addCleanup(substituicao.stop)

        self.st.session_state = {}
        self.st.columns.side_effect = (
            lambda especificacao: [
                MagicMock()
                for _ in range(
                    especificacao
                    if isinstance(especificacao, int)
                    else len(especificacao)
                )
            ]
        )
        self.st.button.return_value = False
        self.st.form_submit_button.return_value = False
        self.st.radio.return_value = "4"
        self.st.text_input.return_value = "Elasticidade"
        self.st.selectbox.side_effect = (
            lambda rotulo, opcoes, *args, **kwargs: {
                "Disciplina": "Microeconomia",
                "Dificuldade": "Básico",
                "Tipo de questão": "Múltipla escolha",
                "Quantidade": 3,
            }.get(rotulo, opcoes[0])
        )
        self.cartao.return_value = MagicMock()

        self.cliente = Mock()
        self.usuario = "usuario-teste"
        self.disciplinas = ["Microeconomia", "Macroeconomia"]

        self.listar_materiais = Mock(return_value=[
            Material(
                name="aula.pdf",
                disciplina="Microeconomia",
                caminho="usuario-teste/Microeconomia/aula.pdf",
            )
        ])
        self.ler_material = Mock(return_value="texto do material")
        self.dividir = Mock(return_value=["fragmento"])
        self.recuperar = Mock(return_value=["fragmento"])
        self.montar = Mock(return_value="contexto")
        self.gerador = Mock()

        self.carregar_exercicios.return_value = []
        self.carregar_resultados.return_value = []
        self.gerar_questoes.return_value = [dict(QUESTAO)]
        self.salvar_exercicio.return_value = "lista-1"
        self.corrigir.return_value = {
            "nota": 1.0,
            "feedback": "Resposta correta.",
        }
        self.salvar_resultado.return_value = "resultado-1"
        self.recuperar_lista.return_value = lista_fixture()
        self.formatar_data_brasilia.return_value = "01/01/2027"

    def exibir(self):
        pagina_exercicios.exibir_exercicios(
            self.disciplinas,
            self.listar_materiais,
            self.ler_material,
            self.dividir,
            self.recuperar,
            self.montar,
            self.gerador,
            self.cliente,
            self.usuario,
        )

    def clicar(self, *alvos):
        permitidos = set(alvos)
        self.st.button.side_effect = (
            lambda *args, **kwargs: (
                kwargs.get("key") in permitidos
                or (bool(args) and args[0] in permitidos)
            )
        )

    def preparar_lista(self, **alteracoes):
        self.st.session_state["exercicios_usuario"] = self.usuario
        self.st.session_state["lista_exercicios"] = (
            lista_fixture(**alteracoes)
        )
        self.st.session_state["historico_exercicios"] = []
        self.st.session_state["resultados_exercicios"] = []

    def botoes(self):
        return {
            chamada.kwargs["key"]: chamada
            for chamada in self.st.button.call_args_list
            if chamada.kwargs.get("key")
        }

    def rotulos(self):
        return [
            chamada.args[0]
            for chamada in self.st.button.call_args_list
            if chamada.args
        ]

    def indicadores(self):
        return {
            item["rotulo"]: item["valor"]
            for chamada in self.linha_indicadores.call_args_list
            for item in chamada.args[0]
        }

    def test_recupera_memoria_do_usuario(self):
        self.exibir()

        self.carregar_exercicios.assert_called_once_with(
            self.cliente, self.usuario
        )
        self.carregar_resultados.assert_called_once_with(
            self.cliente, self.usuario
        )
        self.assertEqual(
            self.st.session_state["exercicios_usuario"],
            self.usuario,
        )

    def test_falha_na_memoria_interrompe_pagina(self):
        self.carregar_exercicios.side_effect = RuntimeError("Falha")

        self.exibir()

        self.mensagem_erro.assert_called_once()
        self.estado_vazio.assert_not_called()

    def test_configuracao_com_material(self):
        self.exibir()

        rotulos = [
            chamada.args[0]
            for chamada in self.st.selectbox.call_args_list
        ]

        self.assertEqual(rotulos, [
            "Disciplina",
            "Material",
            "Dificuldade",
            "Tipo de questão",
            "Quantidade",
        ])

        self.st.text_input.assert_called_once()

        self.assertIn("Gerar nova lista", self.rotulos())

    def test_configuracao_sem_material(self):
        self.listar_materiais.return_value = []

        self.exibir()

        self.assertEqual(
            self.estado_vazio.call_args_list[0].args[0],
            "Nenhum material disponível",
        )
        self.assertNotIn("Gerar nova lista", self.rotulos())
        self.gerar_questoes.assert_not_called()

    def test_sem_lista_mostra_estado_vazio(self):
        self.exibir()

        self.estado_vazio.assert_called_once()

    def test_gera_lista_e_salva(self):
        self.clicar("Gerar nova lista")

        self.exibir()

        self.gerar_questoes.assert_called_once_with(
            self.gerador,
            "Microeconomia",
            "Elasticidade",
            "Básico",
            "Múltipla escolha",
            3,
            "contexto",
        )

        self.salvar_exercicio.assert_called_once()

        lista = self.st.session_state["lista_exercicios"]

        self.assertEqual(
            set(lista), {
                "id",
                "questoes",
                "contexto",
                "disciplina",
                "assunto",
                "material",
                "nivel",
                "correcoes",
            }
        )
        self.assertEqual(lista["id"], "lista-1")
        self.assertEqual(lista["material"], "aula.pdf")

        self.assertEqual(
            self.st.session_state[pagina_exercicios.CHAVE_AVISO],
            "Lista gerada e salva com sucesso!",
        )
        self.st.rerun.assert_called_once()

    def test_contexto_sem_trechos(self):
        self.montar.return_value = ""
        self.clicar("Gerar nova lista")

        self.exibir()

        self.mensagem_atencao.assert_called_once()
        self.gerar_questoes.assert_not_called()
        self.salvar_exercicio.assert_not_called()

    def test_ia_nao_gera_questoes_validas(self):
        self.gerar_questoes.side_effect = ErroGeracaoExercicios(
            "invalido"
        )
        self.clicar("Gerar nova lista")

        self.exibir()

        self.mensagem_atencao.assert_called_once()
        self.salvar_exercicio.assert_not_called()

    def test_falha_inesperada_na_geracao(self):
        self.gerar_questoes.side_effect = RuntimeError("Falha")
        self.clicar("Gerar nova lista")

        self.exibir()

        self.mensagem_erro.assert_called_once()
        self.salvar_exercicio.assert_not_called()

    def test_falha_ao_salvar_lista(self):
        self.salvar_exercicio.side_effect = RuntimeError("Falha")
        self.clicar("Gerar nova lista")

        self.exibir()

        self.mensagem_erro.assert_called_once()
        self.assertNotIn(
            "lista_exercicios", self.st.session_state
        )
        self.st.rerun.assert_not_called()

    def test_historico_abre_lista(self):
        self.carregar_exercicios.return_value = [
            dict(REGISTRO),
            dict(REGISTRO, id="lista-2", assunto="Custos"),
        ]

        self.exibir()

        self.assertIn("abrir_lista_lista-2", self.botoes())
        self.assertEqual(self.botoes()[
            "abrir_lista_lista-2"
        ].kwargs["key"], "abrir_lista_lista-2")

        self.st.button.side_effect = None
        self.st.button.return_value = False
        self.st.button.call_args_list.clear()
        self.st.session_state["exercicios_usuario"] = self.usuario
        self.clicar("abrir_lista_lista-2")

        self.exibir()

        self.recuperar_lista.assert_called()
        self.st.rerun.assert_called_once()

    def test_correcao_objetiva_registra_resultado(self):
        self.preparar_lista()
        self.st.form_submit_button.return_value = True

        self.exibir()

        self.corrigir.assert_called_once_with(
            QUESTAO, "4", self.gerador, "contexto"
        )

        self.salvar_resultado.assert_called_once_with(
            self.cliente,
            self.usuario,
            "lista-1",
            0,
            "4",
            1.0,
            "Resposta correta.",
        )

        correcao = self.st.session_state[
            "lista_exercicios"
        ]["correcoes"][0]

        self.assertEqual(correcao["nota"], 1.0)
        self.assertEqual(
            correcao["disciplina"], "Microeconomia"
        )
        self.assertEqual(correcao["exercicio_id"], "lista-1")
        self.assertEqual(correcao["questao_indice"], 0)

        self.assertEqual(
            self.st.session_state["resultados_exercicios"],
            [correcao],
        )
        self.st.rerun.assert_called_once()

    def test_resposta_vazia_nao_corrige(self):
        self.preparar_lista()
        self.st.form_submit_button.return_value = True
        self.st.radio.return_value = None

        self.exibir()

        self.mensagem_atencao.assert_called_once()
        self.corrigir.assert_not_called()

    def test_falha_ao_salvar_correcao_fica_pendente(self):
        self.preparar_lista()
        self.st.form_submit_button.return_value = True
        self.salvar_resultado.side_effect = RuntimeError("Falha")

        self.exibir()

        pendente = self.st.session_state["correcao_pendente"]

        self.assertEqual(pendente["exercicio_id"], "lista-1")
        self.assertEqual(pendente["indice"], 0)
        self.assertEqual(pendente["nota"], 1.0)
        self.st.rerun.assert_called_once()

    def test_tela_de_correcao_pendente(self):
        self.preparar_lista()
        self.st.session_state["correcao_pendente"] = {
            "exercicio_id": "lista-1",
            "indice": 0,
            "resposta": "4",
            "nota": 1.0,
            "feedback": "Resposta correta.",
        }
        self.clicar("Tentar salvar correção novamente")

        self.exibir()

        self.mensagem_atencao.assert_called_once()
        self.salvar_resultado.assert_called_once()

        self.assertEqual(
            self.st.session_state["lista_exercicios"][
                "correcoes"
            ][0]["nota"],
            1.0,
        )
        self.assertNotIn(
            "correcao_pendente", self.st.session_state
        )
        self.st.rerun.assert_called_once()

    def test_correcao_pendente_com_falha(self):
        self.preparar_lista()
        self.st.session_state["correcao_pendente"] = {
            "exercicio_id": "lista-1",
            "indice": 0,
            "resposta": "4",
            "nota": 1.0,
            "feedback": "Resposta correta.",
        }
        self.salvar_resultado.side_effect = RuntimeError("Falha")
        self.clicar("Tentar salvar correção novamente")

        self.exibir()

        self.mensagem_erro.assert_called_once()
        self.assertIn(
            "correcao_pendente", self.st.session_state
        )
        self.st.rerun.assert_not_called()

    def test_selo_de_acerto(self):
        self.preparar_lista(correcoes={
            0: {
                "nota": 1.0,
                "resposta": "4",
                "feedback": "Resposta correta.",
            }
        })

        self.exibir()

        self.assertEqual(
            self.selo.call_args.kwargs["tipo"], "sucesso"
        )

    def test_selo_de_acerto_parcial(self):
        self.preparar_lista(correcoes={
            0: {
                "nota": 0.5,
                "resposta": "4",
                "feedback": "Parcial.",
            }
        })

        self.exibir()

        self.assertEqual(
            self.selo.call_args.kwargs["tipo"], "atencao"
        )

    def test_selo_de_erro(self):
        self.preparar_lista(correcoes={
            0: {
                "nota": 0.0,
                "resposta": "3",
                "feedback": "Incorreta.",
            }
        })

        self.exibir()

        self.assertEqual(
            self.selo.call_args.kwargs["tipo"], "erro"
        )

    def test_classificar_nota(self):
        self.assertEqual(
            pagina_exercicios.classificar_nota(1.0),
            ("sucesso", "Acerto"),
        )
        self.assertEqual(
            pagina_exercicios.classificar_nota(0.0),
            ("erro", "Erro"),
        )
        self.assertEqual(
            pagina_exercicios.classificar_nota(0.42),
            ("atencao", "Acerto parcial"),
        )

    def test_resultados_da_lista(self):
        self.preparar_lista(correcoes={
            0: {
                "nota": 0.5,
                "resposta": "4",
                "feedback": "Parcial.",
            }
        })

        self.exibir()

        self.assertEqual(self.indicadores(), {
            "Respondidas": "1/1",
            "Aproveitamento": "50%",
        })

        self.barra_progresso.assert_called_once_with(
            0.5, "1 de 1 questões corrigidas"
        )

    def test_formula_padronizada(self):
        self.preparar_lista(questoes=[
            dict(
                QUESTAO,
                enunciado="Calcule \\(P = 100 - 2Q\\)",
            )
        ])

        self.exibir()

        textos = [
            chamada.args[0]
            for chamada in self.st.markdown.call_args_list
            if chamada.args
        ]

        self.assertTrue(any(
            "$P = 100 - 2Q$" in str(texto)
            for texto in textos
        ))


if __name__ == "__main__":
    unittest.main()
