"""Testes da página Meus materiais (Fase 4 da v1.1).

Cobrem agrupamento por disciplina, estados vazio/erro/sucesso, validação de
PDF, confirmação de exclusão e preservação do isolamento por usuário.
"""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

import pagina_materiais
from biblioteca import Material


class ArquivoFalso:
    name = "aula.pdf"

    def getvalue(self):
        return b"%PDF-1.4 conteudo"


def leitor_falso(*textos):
    return SimpleNamespace(
        pages=[
            SimpleNamespace(extract_text=lambda t=texto: t)
            for texto in (textos or ("texto extraido",))
        ]
    )


class TestePaginaMateriais(unittest.TestCase):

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
            "validar_pdf",
            "salvar_material",
            "excluir_material",
        ):
            substituicao = patch(f"pagina_materiais.{nome}")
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
        self.st.file_uploader.return_value = None
        self.st.button.return_value = False
        self.st.checkbox.return_value = False
        self.st.selectbox.return_value = "Microeconomia"
        self.cartao.return_value = MagicMock()

        self.cliente = Mock()
        self.usuario = "usuario-teste"
        self.disciplinas = ["Microeconomia", "Macroeconomia"]

        self.materiais = {
            "Microeconomia": [
                Material(
                    name="aula1.pdf",
                    disciplina="Microeconomia",
                    caminho="usuario-teste/Microeconomia/aula1.pdf",
                ),
                Material(
                    name="aula2.pdf",
                    disciplina="Microeconomia",
                    caminho="usuario-teste/Microeconomia/aula2.pdf",
                ),
            ],
            "Macroeconomia": [],
        }

        self.listar = Mock(
            side_effect=lambda disciplina: self.materiais[disciplina]
        )
        self.ler = Mock(return_value="conteudo do material")

    def exibir(self):
        pagina_materiais.exibir_materiais(
            self.cliente,
            self.usuario,
            self.disciplinas,
            self.listar,
            self.ler,
        )

    def clicar(self, *alvos):
        permitidos = set(alvos)
        self.st.button.side_effect = (
            lambda *args, **kwargs: (
                kwargs.get("key") in permitidos
                or (bool(args) and args[0] in permitidos)
            )
        )

    def botoes(self):
        return {
            chamada.kwargs["key"]: chamada
            for chamada in self.st.button.call_args_list
            if chamada.kwargs.get("key")
        }

    def indicadores(self):
        return {
            item["rotulo"]: item["valor"]
            for chamada in self.linha_indicadores.call_args_list
            for item in chamada.args[0]
        }

    def titulos_de_cartao(self):
        return [
            chamada.args[0]
            for chamada in self.cartao.call_args_list
            if chamada.args
        ]

    def test_consulta_uma_vez_por_disciplina(self):
        self.exibir()

        self.assertEqual(
            self.listar.call_args_list,
            [unittest.mock.call("Microeconomia"),
             unittest.mock.call("Macroeconomia")],
        )

    def test_indicadores_da_biblioteca(self):
        self.exibir()

        self.assertEqual(self.indicadores(), {
            "Materiais": 2,
            "Disciplinas com materiais": 1,
        })

    def test_agrupa_materiais_por_disciplina(self):
        self.exibir()

        self.assertEqual(
            self.titulos_de_cartao(), ["Microeconomia"]
        )

    def test_biblioteca_vazia(self):
        self.materiais["Microeconomia"] = []

        self.exibir()

        self.estado_vazio.assert_called_once()
        self.mensagem_informacao.assert_called_once()
        self.assertEqual(self.indicadores()["Materiais"], 0)
        self.assertEqual(self.titulos_de_cartao(), [])

    def test_erro_na_listagem(self):
        self.listar.side_effect = RuntimeError("Falha simulada")

        self.exibir()

        self.mensagem_erro.assert_called_once()
        self.estado_vazio.assert_not_called()
        self.assertEqual(self.titulos_de_cartao(), [])
        self.linha_indicadores.assert_not_called()

    def test_aviso_pendente_e_exibido_uma_vez(self):
        self.st.session_state[pagina_materiais.CHAVE_AVISO] = (
            "Material salvo com sucesso: aula.pdf"
        )

        self.exibir()

        self.mensagem_sucesso.assert_called_once_with(
            "Material salvo com sucesso: aula.pdf"
        )
        self.assertNotIn(
            pagina_materiais.CHAVE_AVISO, self.st.session_state
        )

    def test_sem_arquivo_nao_valida(self):
        self.exibir()

        self.validar_pdf.assert_not_called()
        self.salvar_material.assert_not_called()

    def test_pdf_invalido(self):
        self.st.file_uploader.return_value = ArquivoFalso()
        self.validar_pdf.side_effect = ValueError("PDF invalido")

        self.exibir()

        self.mensagem_erro.assert_called_once()
        self.salvar_material.assert_not_called()

    def test_salva_material_apos_revisao(self):
        self.st.file_uploader.return_value = ArquivoFalso()
        self.validar_pdf.return_value = leitor_falso(
            "primeira pagina", "segunda pagina"
        )
        self.clicar("Salvar na biblioteca")

        self.exibir()

        self.salvar_material.assert_called_once_with(
            self.cliente,
            self.usuario,
            "Microeconomia",
            "aula.pdf",
            b"%PDF-1.4 conteudo",
        )

        self.assertEqual(
            self.st.session_state[pagina_materiais.CHAVE_AVISO],
            "Material salvo com sucesso: aula.pdf",
        )
        self.st.rerun.assert_called_once()

    def test_falha_ao_salvar(self):
        self.st.file_uploader.return_value = ArquivoFalso()
        self.validar_pdf.return_value = leitor_falso()
        self.salvar_material.side_effect = RuntimeError("Falha")
        self.clicar("Salvar na biblioteca")

        self.exibir()

        self.mensagem_erro.assert_called_once()
        self.st.rerun.assert_not_called()
        self.assertNotIn(
            pagina_materiais.CHAVE_AVISO, self.st.session_state
        )

    def test_exclusao_exige_confirmacao(self):
        self.exibir()

        botao = self.botoes()[
            "excluir_usuario-teste/Microeconomia/aula1.pdf"
        ]

        self.assertTrue(botao.kwargs["disabled"])
        self.excluir_material.assert_not_called()

    def test_exclusao_confirmada(self):
        self.st.checkbox.return_value = True
        self.clicar("excluir_usuario-teste/Microeconomia/aula1.pdf")

        self.exibir()

        self.excluir_material.assert_called_once()
        self.assertEqual(
            self.st.session_state[pagina_materiais.CHAVE_AVISO],
            "Material excluído: aula1.pdf",
        )
        self.st.rerun.assert_called_once()

    def test_exclusao_bloqueada_por_conversa_pendente(self):
        self.st.session_state["conversa_pendente"] = True
        self.st.checkbox.return_value = True
        self.clicar("excluir_usuario-teste/Microeconomia/aula1.pdf")

        self.exibir()

        self.excluir_material.assert_not_called()
        self.mensagem_atencao.assert_called_once()
        self.st.rerun.assert_not_called()

    def test_consulta_de_conteudo(self):
        self.clicar("ler_usuario-teste/Microeconomia/aula1.pdf")

        self.exibir()

        self.ler.assert_called_once()
        self.st.text_area.assert_called_once()

    def test_conteudo_sem_texto(self):
        self.ler.return_value = "   "
        self.clicar("ler_usuario-teste/Microeconomia/aula1.pdf")

        self.exibir()

        self.mensagem_atencao.assert_called_once()
        self.st.text_area.assert_not_called()

    def test_falha_ao_ler_material(self):
        self.ler.side_effect = RuntimeError("Falha simulada")
        self.clicar("ler_usuario-teste/Microeconomia/aula1.pdf")

        self.exibir()

        self.mensagem_erro.assert_called_once()


if __name__ == "__main__":
    unittest.main()
