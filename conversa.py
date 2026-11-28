import streamlit as st


def iniciar_conversa():
    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []


def adicionar_mensagem(papel, conteudo):
    iniciar_conversa()

    st.session_state.mensagens.append({
        "role": papel,
        "content": conteudo
    })


def obter_historico():
    iniciar_conversa()

    return st.session_state.mensagens.copy()


def limpar_conversa():
    st.session_state.mensagens = []


def exibir_conversa():
    iniciar_conversa()

    for mensagem in st.session_state.mensagens:
        with st.chat_message(mensagem["role"]):
            st.markdown(mensagem["content"])
