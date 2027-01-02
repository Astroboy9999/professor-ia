import streamlit as st

from interface import (
    cabecalho,
    secao,
    cartao,
    linha_indicadores,
    mensagem_atencao,
    icone_material,
)
from navegacao import navegar_para
from desempenho import carregar_painel


def exibir_inicio(cliente, usuario_id, carregar_materiais):
    cabecalho(
        "Bom estudo!",
        "Seu ambiente acadêmico de Economia.",
        icone="school",
    )

    materiais = None
    indicadores = {}

    try:
        materiais = carregar_materiais()
    except Exception:
        mensagem_atencao(
            "Não foi possível consultar seus materiais."
        )

    try:
        painel = carregar_painel(cliente, usuario_id)
        indicadores = painel["indicadores"]
    except Exception:
        mensagem_atencao(
            "Não foi possível consultar seu desempenho."
        )

    respondidas = indicadores.get("respondidas")

    aproveitamento = (
        f"{indicadores['aproveitamento']:.0%}"
        if respondidas
        else None
    )

    secao("Sua visão acadêmica")

    linha_indicadores([
        {
            "rotulo": "Materiais",
            "valor": len(materiais)
            if materiais is not None else None,
            "icone": "menu_book",
        },
        {
            "rotulo": "Respondidas",
            "valor": respondidas,
            "ajuda": "Quantidade de questões respondidas.",
            "icone": "assignment",
        },
    ])

    linha_indicadores([
        {
            "rotulo": "Aproveitamento",
            "valor": aproveitamento,
            "icone": "monitoring",
        },
        {
            "rotulo": "Disciplinas",
            "valor": indicadores.get(
                "disciplinas_estudadas"
            ),
            "ajuda": "Disciplinas com questões respondidas.",
            "icone": "school",
        },
    ])

    if respondidas == 0:
        st.caption(
            "Responda exercícios para acompanhar "
            "seu aproveitamento acadêmico."
        )

    secao("Sua jornada de estudos")

    with cartao(
        "Aprenda no seu ritmo",
        "Estude Economia com seus materiais e "
        "o professor de inteligência artificial.",
        icone="school",
    ):
        if materiais is not None and len(materiais) == 0:
            st.caption(
                "Adicione um material para começar."
            )

            st.button(
                "Adicionar material",
                type="primary",
                width="stretch",
                key="inicio_adicionar_material",
                on_click=navegar_para,
                args=("Meus materiais",),
            )
        else:
            st.button(
                "Ir para sala de aula",
                type="primary",
                width="stretch",
                key="inicio_sala",
                on_click=navegar_para,
                args=("Sala de aula",),
            )

    secao("Acesso rápido")

    atalhos = (
        (
            "Meus materiais",
            "Organize sua biblioteca privada.",
            "menu_book",
        ),
        (
            "Exercícios",
            "Pratique seus conhecimentos.",
            "assignment",
        ),
        (
            "Revisão inteligente",
            "Aprenda com seus erros.",
            "psychology",
        ),
        (
            "Meu desempenho",
            "Acompanhe sua evolução.",
            "monitoring",
        ),
    )

    for indice in range(0, len(atalhos), 2):
        colunas = st.columns(2)

        for coluna, atalho in zip(
            colunas, atalhos[indice:indice + 2]
        ):
            destino, descricao, icone = atalho

            with coluna:
                with st.container(
                    border=True,
                    height="stretch",
                    gap="small",
                ):
                    st.markdown(
                        f"**{icone_material(icone)} {destino}**"
                    )
                    st.caption(descricao)

                    st.button(
                        "Acessar",
                        key=f"inicio_atalho_{destino}",
                        width="stretch",
                        on_click=navegar_para,
                        args=(destino,),
                    )
