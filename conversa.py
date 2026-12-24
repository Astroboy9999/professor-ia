
import streamlit as st

from formatacao_matematica import normalizar_latex


def iniciar_conversa():
    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []


def adicionar_mensagem(papel, conteudo, graficos=None):
    iniciar_conversa()

    st.session_state.mensagens.append({
        "role": papel,
        "content": conteudo,
        "graficos": list(graficos) if graficos else []
    })


def obter_historico():
    iniciar_conversa()

    return [
        {
            "role": mensagem["role"],
            "content": mensagem["content"]
        }
        for mensagem in st.session_state.mensagens
    ]


def limpar_conversa():
    st.session_state.mensagens = []


def exibir_conversa():
    iniciar_conversa()

    for mensagem in st.session_state.mensagens:
        with st.chat_message(mensagem["role"]):
            conteudo = mensagem["content"]

            if mensagem["role"] == "assistant":
                conteudo = normalizar_latex(conteudo)

            st.markdown(conteudo)

            for grafico in mensagem.get("graficos", []):
                st.image(
                    grafico["imagem"],
                    caption=grafico.get("titulo", ""),
                    width="stretch"
                )
