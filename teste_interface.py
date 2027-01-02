"""Testes da camada de apresentação do Professor IA v1.1.

Cobrem a integridade das paletas, a seleção do tema ativo, o contraste das
combinações funcionais, o tratamento de valores ausentes, a independência dos
módulos de negócio e os contratos dos componentes implementados.
"""

import ast
import dataclasses
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import interface

RAIZ = Path(__file__).resolve().parent
CONFIG_TEMA = RAIZ / ".streamlit" / "config.toml"

# Módulos que a camada de apresentação pode importar.
IMPORTACOES_PERMITIDAS = {"__future__", "dataclasses", "types", "typing", "streamlit"}
# Módulos de negócio que não podem aparecer em interface.py nem no protótipo.
MODULOS_PROIBIDOS = {
    "app",
    "autenticacao",
    "biblioteca",
    "cache_embeddings",
    "conversa",
    "datas",
    "desempenho",
    "embeddings",
    "exercicios",
    "ferramentas",
    "formatacao_matematica",
    "graficos",
    "ia",
    "ia_claude",
    "ia_configuracao",
    "ia_consumo",
    "ia_contexto",
    "ia_contratos",
    "ia_custos",
    "ia_gemini",
    "ia_openai",
    "ia_orquestrador",
    "matematica",
    "memoria",
    "rag",
    "rag_hibrido",
    "rag_integrado",
    "rag_semantico",
    "revisao",
    "supabase",
}


def _cores_hexadecimais(paleta):
    for campo in dataclasses.fields(paleta):
        valor = getattr(paleta, campo.name)
        if isinstance(valor, interface.Tom):
            yield from (valor.texto, valor.fundo)
        elif campo.name != "nome":
            yield valor


def _importacoes(caminho):
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    nomes = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            nomes.update(alias.name.split(".")[0] for alias in no.names)
        elif isinstance(no, ast.ImportFrom) and no.module:
            nomes.add(no.module.split(".")[0])
    return nomes


class TestePaletas(unittest.TestCase):

    def test_paletas_sao_imutaveis(self):
        for paleta in (interface.PALETA_ESCURA, interface.PALETA_CLARA):
            with self.assertRaises(dataclasses.FrozenInstanceError):
                paleta.texto = "#000000"
            with self.assertRaises(dataclasses.FrozenInstanceError):
                paleta.sucesso.texto = "#000000"
        with self.assertRaises(TypeError):
            interface.PALETAS["light"] = interface.PALETA_ESCURA

    def test_identidade_aprovada(self):
        escura = interface.PALETA_ESCURA
        clara = interface.PALETA_CLARA
        self.assertEqual(escura.nome, "Midnight Bordeaux")
        self.assertEqual(clara.nome, "Bordeaux Light")
        self.assertEqual(escura.fundo, "#0B1120")
        self.assertEqual(escura.superficie_menu, "#111827")
        self.assertEqual(escura.superficie, "#151E30")
        self.assertEqual(escura.bordo, "#800020")
        self.assertEqual(escura.destaque, "#C86B85")
        self.assertEqual(escura.texto, "#F8FAFC")
        self.assertEqual(clara.fundo, "#F7F5F2")
        self.assertEqual(clara.superficie_menu, "#800020")
        self.assertEqual(clara.superficie, "#FFFFFF")
        self.assertEqual(clara.destaque, "#800020")
        self.assertEqual(clara.texto, "#25202A")

    def test_cores_sao_hexadecimais_validas(self):
        for paleta in (interface.PALETA_ESCURA, interface.PALETA_CLARA):
            for cor in _cores_hexadecimais(paleta):
                with self.subTest(paleta=paleta.nome, cor=cor):
                    self.assertRegex(cor, r"^#[0-9A-F]{6}$")

    def test_cores_funcionais_sao_distintas(self):
        for paleta in (interface.PALETA_ESCURA, interface.PALETA_CLARA):
            textos = {
                paleta.sucesso.texto,
                paleta.erro.texto,
                paleta.atencao.texto,
                paleta.informacao.texto,
            }
            self.assertEqual(len(textos), 4)

    def test_paletas_por_tema(self):
        self.assertEqual(interface.paleta(interface.TEMA_ESCURO).nome, "Midnight Bordeaux")
        self.assertEqual(interface.paleta(interface.TEMA_CLARO).nome, "Bordeaux Light")
        self.assertEqual(set(interface.PALETAS), {interface.TEMA_ESCURO, interface.TEMA_CLARO})


class TesteTema(unittest.TestCase):

    def test_tema_informado_pelo_contexto(self):
        for tipo in (interface.TEMA_CLARO, interface.TEMA_ESCURO):
            with mock.patch.object(interface, "_tipo_tema_contexto", return_value=tipo):
                self.assertEqual(interface.tema_ativo(), tipo)
                self.assertEqual(interface.paleta().nome, interface.PALETAS[tipo].nome)

    def test_tema_sem_contexto_usa_configuracao(self):
        with mock.patch.object(interface, "_tipo_tema_contexto", return_value=None):
            with mock.patch.object(
                interface.st, "get_option", return_value=interface.TEMA_CLARO
            ):
                self.assertEqual(interface.tema_ativo(), interface.TEMA_CLARO)

    def test_tema_indisponivel_assume_escuro(self):
        with mock.patch.object(interface, "_tipo_tema_contexto", return_value=None):
            with mock.patch.object(interface.st, "get_option", return_value=None):
                self.assertEqual(interface.tema_ativo(), interface.TEMA_ESCURO)

    def test_tema_invalido_assume_escuro(self):
        with mock.patch.object(interface, "_tipo_tema_contexto", return_value="sepia"):
            with mock.patch.object(
                interface.st, "get_option", side_effect=Exception("sem runtime")
            ):
                self.assertEqual(interface.tema_ativo(), interface.TEMA_ESCURO)


class TesteContraste(unittest.TestCase):

    def test_contraste_conhecido(self):
        self.assertAlmostEqual(interface.contraste("#000000", "#FFFFFF"), 21.0, places=2)
        self.assertAlmostEqual(interface.contraste("#123456", "#123456"), 1.0, places=2)

    def test_cor_invalida(self):
        for cor in ("#12345", "123456", "#GGGGGG", ""):
            with self.subTest(cor=cor):
                with self.assertRaises(ValueError):
                    interface.luminancia_relativa(cor)

    def test_combinacoes_funcionais_aprovadas(self):
        for paleta in (interface.PALETA_ESCURA, interface.PALETA_CLARA):
            for descricao, frente, fundo, meta in interface.combinacoes_funcionais(paleta):
                with self.subTest(paleta=paleta.nome, combinacao=descricao):
                    relacao = interface.contraste(frente, fundo)
                    self.assertGreaterEqual(
                        round(relacao, 2), meta, f"{descricao}: {relacao:.2f}:1"
                    )

    def test_configuracao_do_tema_corresponde_as_paletas(self):
        with open(CONFIG_TEMA, "rb") as arquivo:
            configuracao = tomllib.load(arquivo)["theme"]

        for tipo, paleta in (
            (interface.TEMA_ESCURO, interface.PALETA_ESCURA),
            (interface.TEMA_CLARO, interface.PALETA_CLARA),
        ):
            secao = configuracao[tipo]
            with self.subTest(tema=tipo):
                self.assertEqual(secao["backgroundColor"], paleta.fundo)
                self.assertEqual(secao["secondaryBackgroundColor"], paleta.superficie)
                self.assertEqual(secao["textColor"], paleta.texto)
                self.assertEqual(secao["primaryColor"], paleta.destaque_controle)
                self.assertEqual(secao["borderColor"], paleta.borda_controle)
                self.assertEqual(secao["greenColor"], paleta.sucesso.texto)
                self.assertEqual(secao["redColor"], paleta.erro.texto)
                self.assertEqual(secao["yellowColor"], paleta.atencao.texto)
                self.assertEqual(secao["blueColor"], paleta.informacao.texto)
                self.assertEqual(secao["greenTextColor"], paleta.sucesso.texto)
                self.assertEqual(secao["greenBackgroundColor"], paleta.sucesso.fundo)
                self.assertEqual(secao["redTextColor"], paleta.erro.texto)
                self.assertEqual(secao["redBackgroundColor"], paleta.erro.fundo)
                self.assertEqual(secao["yellowTextColor"], paleta.atencao.texto)
                self.assertEqual(secao["yellowBackgroundColor"], paleta.atencao.fundo)
                self.assertEqual(secao["blueTextColor"], paleta.informacao.texto)
                self.assertEqual(secao["blueBackgroundColor"], paleta.informacao.fundo)
                self.assertEqual(secao["sidebar"]["backgroundColor"], paleta.superficie_menu)
                self.assertEqual(secao["sidebar"]["textColor"], paleta.texto_menu)


class TesteIndependencia(unittest.TestCase):

    def test_interface_nao_importa_modulos_de_negocio(self):
        importacoes = _importacoes(RAIZ / "interface.py")
        self.assertTrue(importacoes.issubset(IMPORTACOES_PERMITIDAS), importacoes)
        self.assertFalse(importacoes & MODULOS_PROIBIDOS)

    def test_prototipo_nao_importa_modulos_de_negocio(self):
        importacoes = _importacoes(RAIZ / "prototipo_interface.py")
        self.assertTrue(importacoes.issubset({"streamlit", "interface"}), importacoes)
        self.assertFalse(importacoes & MODULOS_PROIBIDOS)


class TesteValoresAusentes(unittest.TestCase):

    def test_icone_material(self):
        self.assertIsNone(interface.icone_material(None))
        self.assertIsNone(interface.icone_material(""))
        self.assertEqual(interface.icone_material("school"), ":material/school:")
        self.assertEqual(interface.icone_material(":material/school:"), ":material/school:")
        self.assertEqual(interface.icone_material("vazio"), ":material/inbox:")

    def test_contraste_de_paleta_inexistente_usa_tema_ativo(self):
        with mock.patch.object(interface, "_tipo_tema_contexto", return_value=None):
            with mock.patch.object(
                interface.st, "get_option", return_value=interface.TEMA_CLARO
            ):
                self.assertEqual(interface.paleta("sepia").nome, "Bordeaux Light")


class TesteContratos(unittest.TestCase):

    def setUp(self):
        self.streamlit = mock.MagicMock()
        patch = mock.patch.object(interface, "st", self.streamlit)
        patch.start()
        self.addCleanup(patch.stop)

    def test_cartao_devolve_container(self):
        container = interface.cartao("Sala de aula", "Perguntas", icone="aula")
        self.assertIs(container, self.streamlit.container.return_value)
        self.streamlit.container.assert_called_once_with(border=True)
        self.streamlit.markdown.assert_called_once_with("#### :material/school: Sala de aula")
        self.streamlit.caption.assert_called_once_with("Perguntas")

    def test_cartao_sem_titulo_nao_escreve_cabecalho(self):
        container = interface.cartao()
        self.assertIs(container, self.streamlit.container.return_value)
        self.streamlit.markdown.assert_not_called()

    def test_indicador_repassa_valores(self):
        resultado = interface.indicador(
            "Exercícios", 12, variacao="+3", ajuda="Semana atual", icone="exercicio"
        )
        self.assertIs(resultado, self.streamlit.metric.return_value)
        self.streamlit.metric.assert_called_once_with(
            label="Exercícios",
            value=12,
            delta="+3",
            help="Semana atual",
            icon=":material/quiz:",
            border=True,
        )

    def test_indicador_sem_valor(self):
        interface.indicador("Aproveitamento", None)
        self.assertEqual(self.streamlit.metric.call_args.kwargs["value"], "—")

    def test_linha_indicadores_uma_coluna_por_item(self):
        self.streamlit.columns.return_value = [mock.MagicMock(), mock.MagicMock()]
        resultados = interface.linha_indicadores(
            [{"rotulo": "A", "valor": 1}, {"rotulo": "B", "valor": 2}]
        )
        self.streamlit.columns.assert_called_once_with(2)
        self.assertEqual(len(resultados), 2)
        self.assertEqual(self.streamlit.metric.call_count, 2)

    def test_linha_indicadores_vazia(self):
        self.assertEqual(interface.linha_indicadores([]), [])
        self.streamlit.columns.assert_not_called()

    def test_selo_mapeia_tipos(self):
        for tipo, cor in interface.CORES_SELO.items():
            interface.selo("Texto", tipo=tipo)
            self.assertEqual(self.streamlit.badge.call_args.kwargs["color"], cor)
        interface.selo("Texto", tipo="erro", icone="erro")
        self.assertEqual(self.streamlit.badge.call_args.kwargs["icon"], ":material/error:")

    def test_selo_sem_texto(self):
        self.assertIsNone(interface.selo(None))
        self.streamlit.badge.assert_not_called()

    def test_selo_tipo_desconhecido(self):
        with self.assertRaises(ValueError):
            interface.selo("Texto", tipo="aprovado")

    def test_barra_progresso_limita_intervalo(self):
        interface.barra_progresso(1.4, "Módulo")
        self.assertEqual(self.streamlit.progress.call_args.args, (1.0,))
        self.assertEqual(self.streamlit.progress.call_args.kwargs["text"], "Módulo")
        interface.barra_progresso(-2)
        self.assertEqual(self.streamlit.progress.call_args.args, (0.0,))
        interface.barra_progresso(None)
        self.assertEqual(self.streamlit.progress.call_args.args, (0.0,))
        self.assertIsNone(self.streamlit.progress.call_args.kwargs["text"])

    def test_estado_vazio(self):
        container = interface.estado_vazio("Nenhum item", "Descrição")
        self.assertIs(container, self.streamlit.container.return_value)
        self.streamlit.markdown.assert_called_once_with("#### :material/inbox: Nenhum item")
        self.streamlit.caption.assert_called_once_with("Descrição")

    def test_estado_vazio_sem_descricao(self):
        interface.estado_vazio("Nenhum item")
        self.streamlit.caption.assert_not_called()

    def test_mensagens(self):
        interface.mensagem_sucesso("ok", icone="sucesso")
        self.streamlit.success.assert_called_once_with("ok", icon=":material/check_circle:")
        interface.mensagem_erro("falha")
        self.streamlit.error.assert_called_once_with("falha", icon=None)
        interface.mensagem_atencao("parcial")
        self.streamlit.warning.assert_called_once_with("parcial", icon=None)
        interface.mensagem_informacao("informação")
        self.streamlit.info.assert_called_once_with("informação", icon=None)

    def test_cabecalho_e_secao(self):
        interface.cabecalho("Professor IA", "Economia", icone="school")
        self.streamlit.title.assert_called_once_with(":material/school: Professor IA")
        self.streamlit.caption.assert_called_once_with("Economia")
        interface.secao("Módulos", icone="biblioteca")
        self.streamlit.subheader.assert_called_once_with(":material/menu_book: Módulos")

    def test_cabecalho_sem_subtitulo(self):
        interface.cabecalho("Professor IA")
        self.streamlit.title.assert_called_once_with("Professor IA")
        self.streamlit.caption.assert_not_called()


if __name__ == "__main__":
    unittest.main()
