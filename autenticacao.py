
import streamlit as st
from supabase import create_client
from interface import cabecalho, secao


def exigir_autenticacao():
    if "cliente_supabase" not in st.session_state:
        st.session_state.cliente_supabase = create_client(
            st.secrets["SUPABASE_URL"],
            st.secrets["SUPABASE_KEY"]
        )

    cliente = st.session_state.cliente_supabase

    if "usuario_id" not in st.session_state:
        _, centro, _ = st.columns([1, 2, 1])

        with centro:
            cabecalho(
                "Professor IA",
                "Seu ambiente acadêmico de Economia",
                icone="school",
            )

            with st.form("form_login", border=True):
                secao(
                    "Acesse sua conta",
                    "Entre para continuar seus estudos.",
                )

                email = st.text_input(
                    "E-mail",
                    placeholder="Seu e-mail",
                )

                senha = st.text_input(
                    "Senha",
                    type="password",
                )

                entrar = st.form_submit_button(
                    "Entrar",
                    type="primary",
                    width="stretch",
                )

            aviso_login = st.empty()

            st.caption(
                "Ambiente pessoal de aprendizagem"
            )

        if entrar:
            if not email.strip() or not senha:
                aviso_login.warning("Preencha o e-mail e a senha.")
            else:
                try:
                    resposta = cliente.auth.sign_in_with_password({
                        "email": email.strip(),
                        "password": senha
                    })

                    if resposta.user:
                        st.session_state.usuario_id = resposta.user.id
                        st.rerun()

                except Exception:
                    aviso_login.error("Não foi possível entrar. Confira suas credenciais.")

        st.stop()

    return cliente, st.session_state.usuario_id


def exibir_logout(cliente):
    if st.sidebar.button(
        "Sair da conta",
        icon=":material/logout:",
        width="stretch",
        key="logout_conta",
    ):
        try:
            cliente.auth.sign_out()
        except Exception:
            st.warning("Não foi possível encerrar a sessão remota.")
        finally:
            st.session_state.clear()

        st.rerun()
