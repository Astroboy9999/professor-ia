
import unittest
from unittest.mock import MagicMock, patch

from autenticacao import exigir_autenticacao, exibir_logout


class InterromperExecucao(BaseException):
    pass


class ReiniciarAplicacao(BaseException):
    pass


class EstadoSessao(dict):

    def __getattr__(self, nome):
        try:
            return self[nome]
        except KeyError:
            raise AttributeError(nome)

    def __setattr__(self, nome, valor):
        self[nome] = valor


class TesteAutenticacao(unittest.TestCase):

    def setUp(self):
        self.patch_st = patch("autenticacao.st")
        self.patch_cliente = patch(
            "autenticacao.create_client"
        )

        self.st = self.patch_st.start()
        self.criar_cliente = self.patch_cliente.start()

        self.addCleanup(self.patch_st.stop)
        self.addCleanup(self.patch_cliente.stop)

        self.cliente = MagicMock()
        self.criar_cliente.return_value = self.cliente

        self.st.session_state = EstadoSessao()

        self.st.columns.return_value = [
            MagicMock(),
            MagicMock(),
            MagicMock(),
        ]

        self.aviso_login = MagicMock()
        self.st.empty.return_value = self.aviso_login

        for componente in ("cabecalho", "secao"):
            substituicao = patch(
                f"autenticacao.{componente}"
            )
            substituicao.start()
            self.addCleanup(substituicao.stop)


        self.st.secrets = {
            "SUPABASE_URL": "https://teste.example.com",
            "SUPABASE_KEY": "chave-ficticia"
        }

        self.st.stop.side_effect = InterromperExecucao
        self.st.rerun.side_effect = ReiniciarAplicacao

        self.st.sidebar.button.return_value = False
        self.st.form_submit_button.return_value = False

        self.st.text_input.side_effect = [
            "aluno@example.com",
            "senha-ficticia"
        ]

    def preparar_login(self, email, senha):
        self.st.text_input.side_effect = [email, senha]
        self.st.form_submit_button.return_value = True

    def preparar_sessao(self):
        self.st.session_state.cliente_supabase = self.cliente
        self.st.session_state.usuario_id = "usuario-teste"

    def test_criacao_cliente(self):
        with self.assertRaises(InterromperExecucao):
            exigir_autenticacao()

        self.criar_cliente.assert_called_once_with(
            "https://teste.example.com",
            "chave-ficticia"
        )

        self.assertIs(
            self.st.session_state.cliente_supabase,
            self.cliente
        )

    def test_bloquear_usuario_nao_autenticado(self):
        with self.assertRaises(InterromperExecucao):
            exigir_autenticacao()

        self.st.stop.assert_called_once()

        self.assertNotIn(
            "usuario_id",
            self.st.session_state
        )

    def test_login_valido(self):
        self.preparar_login(
            "aluno@example.com",
            "senha-ficticia"
        )

        resposta = MagicMock()
        resposta.user.id = "usuario-teste"

        self.cliente.auth.sign_in_with_password \
            .return_value = resposta

        with self.assertRaises(ReiniciarAplicacao):
            exigir_autenticacao()

        self.assertEqual(
            self.st.session_state.usuario_id,
            "usuario-teste"
        )

        self.cliente.auth.sign_in_with_password \
            .assert_called_once_with({
                "email": "aluno@example.com",
                "password": "senha-ficticia"
            })

    def test_login_invalido(self):
        self.preparar_login(
            "aluno@example.com",
            "senha-incorreta"
        )

        self.cliente.auth.sign_in_with_password \
            .side_effect = Exception("Credenciais invalidas")

        with self.assertRaises(InterromperExecucao):
            exigir_autenticacao()

        self.aviso_login.error.assert_called_once()

        self.assertNotIn(
            "usuario_id",
            self.st.session_state
        )

    def test_email_vazio(self):
        self.preparar_login("", "senha-ficticia")

        with self.assertRaises(InterromperExecucao):
            exigir_autenticacao()

        self.aviso_login.warning.assert_called_once()

        self.cliente.auth.sign_in_with_password \
            .assert_not_called()

    def test_senha_vazia(self):
        self.preparar_login("aluno@example.com", "")

        with self.assertRaises(InterromperExecucao):
            exigir_autenticacao()

        self.aviso_login.warning.assert_called_once()

        self.cliente.auth.sign_in_with_password \
            .assert_not_called()

    def test_email_com_espacos(self):
        self.preparar_login(
            "  aluno@example.com  ",
            "senha-ficticia"
        )

        resposta = MagicMock()
        resposta.user.id = "usuario-teste"

        self.cliente.auth.sign_in_with_password \
            .return_value = resposta

        with self.assertRaises(ReiniciarAplicacao):
            exigir_autenticacao()

        self.cliente.auth.sign_in_with_password \
            .assert_called_once_with({
                "email": "aluno@example.com",
                "password": "senha-ficticia"
            })

    def test_login_sem_usuario_retornado(self):
        self.preparar_login(
            "aluno@example.com",
            "senha-ficticia"
        )

        resposta = MagicMock()
        resposta.user = None

        self.cliente.auth.sign_in_with_password \
            .return_value = resposta

        with self.assertRaises(InterromperExecucao):
            exigir_autenticacao()

        self.assertNotIn(
            "usuario_id",
            self.st.session_state
        )

    def test_sessao_autenticada(self):
        self.preparar_sessao()

        cliente, usuario_id = exigir_autenticacao()

        self.assertIs(cliente, self.cliente)
        self.assertEqual(usuario_id, "usuario-teste")

        self.st.stop.assert_not_called()
        self.criar_cliente.assert_not_called()

    def test_logout(self):
        self.preparar_sessao()

        self.st.session_state.historico = [
            "Conversa privada"
        ]

        self.st.sidebar.button.return_value = True

        with self.assertRaises(ReiniciarAplicacao):
            exibir_logout(self.cliente)

        self.cliente.auth.sign_out.assert_called_once()

        self.assertEqual(
            self.st.session_state,
            {}
        )

    def test_logout_com_falha_remota(self):
        self.preparar_sessao()

        self.st.sidebar.button.return_value = True

        self.cliente.auth.sign_out.side_effect = (
            Exception("Falha de conexao")
        )

        with self.assertRaises(ReiniciarAplicacao):
            exibir_logout(self.cliente)

        self.st.warning.assert_called_once()

        self.assertEqual(
            self.st.session_state,
            {}
        )


if __name__ == "__main__":
    unittest.main()
