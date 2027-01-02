import json
import re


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


def preparar_resposta_visual(conteudo):
    """Ajusta somente a apresentacao da resposta."""
    tipos_graficos = {
        "oferta_demanda",
        "custos_producao",
        "maximizacao_lucro",
        "excedentes",
        "lucro_marginal",
    }

    def tratar_bloco(achado):
        bloco = achado.group(0)

        try:
            dados = json.loads(achado.group(1))
        except (ValueError, TypeError):
            return bloco

        if (
            isinstance(dados, dict)
            and set(dados) == {"tipo", "parametros"}
            and isinstance(dados["tipo"], str)
            and dados["tipo"] in tipos_graficos
            and isinstance(dados["parametros"], dict)
        ):
            return ""

        return bloco

    conteudo = re.sub(
        r"^```(?:json)?[ \t]*\n(.*?)^```[ \t]*$",
        tratar_bloco,
        conteudo,
        flags=re.MULTILINE | re.DOTALL,
    )

    partes = re.split(
        r"(```.*?```|~~~.*?~~~)",
        conteudo,
        flags=re.DOTALL,
    )

    for i in range(0, len(partes), 2):
        partes[i] = re.sub(
            r"^(#{1,2})([ \t]+)",
            r"#\1\2",
            partes[i],
            flags=re.MULTILINE,
        )

    return "".join(partes)


def exibir_conteudo(papel, conteudo):
    if papel == "assistant":
        conteudo = normalizar_latex(
            preparar_resposta_visual(conteudo)
        )

    st.markdown(conteudo)


def exibir_graficos(graficos):
    for grafico in graficos:
        st.image(
            grafico["imagem"],
            caption=grafico.get("titulo", ""),
            width="stretch",
        )


def exibir_conversa():
    iniciar_conversa()

    for mensagem in st.session_state.mensagens:
        papel = mensagem["role"]
        avatar = ":material/school:" if papel == "assistant" else None

        with st.chat_message(papel, avatar=avatar):
            exibir_conteudo(papel, mensagem["content"])
            exibir_graficos(mensagem.get("graficos", []))
