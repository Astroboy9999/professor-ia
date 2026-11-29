
import streamlit as st
from supabase import create_client


def exigir_autenticacao():
    if "cliente_supabase" not in st.session_state:
        st.session_state.cliente_supabase = create_client(
            st.secrets["SUPABASE_URL"],
            st.secrets["SUPABASE_KEY"]
        )

    cliente = st.session_state.cliente_supabase

    if "usuario_id" not in st.session_state:
        st.title("🎓 Professor IA")
        st.caption("Seu ambiente pessoal de aprendizagem.")

        with st.form("form_login"):
            email = st.text_input("E-mail")
            senha = st.text_input("Senha", type="password")
            entrar = st.form_submit_button("Entrar")

        if entrar:
            if not email.strip() or not senha:
                st.warning("Preencha o e-mail e a senha.")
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
                    st.error("Não foi possível entrar. Confira suas credenciais.")

        st.stop()

    if st.sidebar.button("Sair da conta"):
        try:
            cliente.auth.sign_out()
        except Exception:
            st.warning("Não foi possível encerrar a sessão remota.")
        finally:
            st.session_state.clear()

        st.rerun()

    return cliente, st.session_state.usuario_id
