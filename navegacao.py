import streamlit as st

from interface import icone_material


PAGINAS = (
    "Início",
    "Meus materiais",
    "Sala de aula",
    "Exercícios",
    "Revisão inteligente",
    "Meu desempenho",
)

CHAVE_PAGINA = "pagina_atual"

ICONES_PAGINAS = {
    "Início": "home",
    "Meus materiais": "menu_book",
    "Sala de aula": "school",
    "Exercícios": "assignment",
    "Revisão inteligente": "psychology",
    "Meu desempenho": "monitoring",
}


def navegar_para(pagina):
    if pagina not in PAGINAS:
        raise ValueError("Pagina desconhecida.")

    st.session_state[CHAVE_PAGINA] = pagina


def exibir_navegacao(opcoes_ia):
    if st.session_state.get(CHAVE_PAGINA) not in PAGINAS:
        navegar_para("Início")

    if st.session_state.get("provedor_ia") not in opcoes_ia:
        st.session_state["provedor_ia"] = "gemini"

    with st.sidebar, st.container(gap="small"):
        st.markdown("### :material/school: Professor IA")
        st.caption("Ambiente acadêmico de Economia")

        st.divider()

        grupos = (
            ("Visão geral", PAGINAS[:1]),
            ("Estudos", PAGINAS[1:4]),
            ("Acompanhamento", PAGINAS[4:]),
        )

        for titulo, paginas in grupos:
            st.caption(titulo)

            for pagina in paginas:
                st.button(
                    pagina,
                    key=f"nav_{pagina}",
                    icon=icone_material(
                        ICONES_PAGINAS[pagina]
                    ),
                    type=(
                        "primary"
                        if st.session_state[CHAVE_PAGINA] == pagina
                        else "tertiary"
                    ),
                    width="stretch",
                    on_click=navegar_para,
                    args=(pagina,),
                )

        st.divider()

        provedor = st.selectbox(
            "Inteligência artificial",
            options=list(opcoes_ia),
            format_func=lambda nome: opcoes_ia[nome],
            key="provedor_ia",
        )

    return st.session_state[CHAVE_PAGINA], provedor
