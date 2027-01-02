"""Protótipo isolado do design system do Professor IA v1.1.

Execução:

    streamlit run prototipo_interface.py

Demonstração independente: não usa credenciais, autenticação, banco de dados,
chamadas de IA nem qualquer módulo da aplicação principal. Todos os valores
exibidos são dados demonstrativos fictícios.
"""

import streamlit as st

import interface

st.set_page_config(
    page_title="Protótipo — Design System v1.1",
    page_icon="🎨",
    layout="wide",
)

PALETA = interface.paleta()
TEMA = interface.tema_ativo()

with st.sidebar:
    st.markdown("### 🎓 Professor IA")
    st.caption(f"Tema informado por st.context.theme: **{PALETA.nome}**")
    st.divider()
    st.button("Iniciar estudos", type="primary", key="menu_primario")
    st.button("Ver biblioteca", key="menu_secundario")
    st.divider()
    st.caption(
        "Protótipo independente. Sem autenticação, banco de dados ou IA."
    )

interface.cabecalho(
    "Professor IA",
    "Protótipo do design system — etapa 1.4 da v1.1",
    icone="school",
)
st.warning(
    "Dados demonstrativos fictícios: nenhum valor desta página corresponde a "
    "desempenho acadêmico real.",
    icon=":material/science:",
)

aba_identidade, aba_componentes, aba_estados, aba_inicio = st.tabs(
    ["Identidade", "Componentes", "Estados pedagógicos", "Página inicial (proposta)"]
)


with aba_identidade:
    interface.secao(
        f"Paleta do tema ativo — {PALETA.nome}",
        "Cores institucionais, decorativas e funcionais.",
        icone="desempenho",
    )

    tokens = [
        ("Fundo", PALETA.fundo, "Institucional"),
        ("Superfície", PALETA.superficie, "Institucional"),
        ("Menu lateral", PALETA.superficie_menu, "Institucional"),
        ("Texto", PALETA.texto, "Institucional"),
        ("Texto do menu", PALETA.texto_menu, "Institucional"),
        ("Texto secundário", PALETA.texto_secundario, "Institucional"),
        ("Bordô institucional", PALETA.bordo, "Institucional"),
        ("Destaque", PALETA.destaque, "Institucional"),
        ("Botão principal", PALETA.destaque_controle, "Controle"),
        ("Borda decorativa", PALETA.borda_decorativa, "Decorativa"),
        ("Borda de controle", PALETA.borda_controle, "Controle"),
        ("Sucesso (texto)", PALETA.sucesso.texto, "Funcional"),
        ("Sucesso (fundo)", PALETA.sucesso.fundo, "Funcional"),
        ("Erro (texto)", PALETA.erro.texto, "Funcional"),
        ("Erro (fundo)", PALETA.erro.fundo, "Funcional"),
        ("Atenção (texto)", PALETA.atencao.texto, "Funcional"),
        ("Atenção (fundo)", PALETA.atencao.fundo, "Funcional"),
        ("Informação (texto)", PALETA.informacao.texto, "Funcional"),
        ("Informação (fundo)", PALETA.informacao.fundo, "Funcional"),
    ]
    st.dataframe(
        [{"Token": nome, "Valor": valor, "Papel": papel} for nome, valor, papel in tokens],
        hide_index=True,
        width="stretch",
    )

    interface.secao(
        "Contraste das combinações funcionais",
        f"Metas WCAG AA: {interface.META_TEXTO}:1 para texto e "
        f"{interface.META_CONTROLE}:1 para limites de controle.",
        icone="informacao",
    )
    linhas = []
    for descricao, frente, fundo, meta in interface.combinacoes_funcionais(PALETA):
        relacao = interface.contraste(frente, fundo)
        linhas.append(
            {
                "Combinação": descricao,
                "Frente": frente,
                "Fundo": fundo,
                "Relação": round(relacao, 2),
                "Meta": meta,
                "Situação": "Aprovado" if relacao >= meta else "Reprovado",
            }
        )
    st.dataframe(linhas, hide_index=True, width="stretch")


with aba_componentes:
    interface.secao("Indicadores acadêmicos", icone="insights")
    interface.linha_indicadores(
        [
            {
                "rotulo": "Exercícios respondidos",
                "valor": "18",
                "variacao": "+3 na semana",
                "icone": "exercicio",
            },
            {
                "rotulo": "Acertos",
                "valor": "13",
                "variacao": "+2",
                "icone": "sucesso",
            },
            {
                "rotulo": "Aproveitamento",
                "valor": "72%",
                "variacao": "-1 p.p.",
                "icone": "desempenho",
            },
        ]
    )
    st.caption("Valores fictícios, apenas para demonstração visual.")

    interface.secao("Cartões", icone="biblioteca")
    coluna_a, coluna_b = st.columns(2)
    with coluna_a:
        with interface.cartao(
            "Sala de aula",
            "Perguntas abertas sobre a disciplina.",
            icone="aula",
        ):
            st.write(
                "Explique o efeito de um imposto sobre o equilíbrio de mercado."
            )
            interface.selo("Em andamento", tipo="informacao")
    with coluna_b:
        with interface.cartao(
            "Biblioteca",
            "Materiais privados da disciplina.",
            icone="biblioteca",
        ):
            st.write("Microeconomia — Aula 4 (fictício)")
            interface.selo("2 materiais", tipo="neutro")

    interface.secao("Botões", icone="inicio")
    coluna_1, coluna_2, coluna_3 = st.columns(3)
    with coluna_1:
        st.button("Iniciar estudos", type="primary", key="demo_primario")
    with coluna_2:
        st.button("Ver exercícios", key="demo_secundario")
    with coluna_3:
        st.button("Indisponível", disabled=True, key="demo_desabilitado")
    st.caption("Botões demonstrativos: não executam nenhuma ação.")

    interface.secao("Campos de seleção", icone="exercicio")
    coluna_disciplina, coluna_modulo = st.columns(2)
    with coluna_disciplina:
        st.selectbox(
            "Disciplina",
            ["Microeconomia", "Macroeconomia", "Matemática aplicada"],
            key="demo_disciplina",
        )
    with coluna_modulo:
        st.segmented_control(
            "Período",
            ["Manhã", "Tarde", "Noite"],
            default="Noite",
            key="demo_periodo",
        )

    interface.secao("Selos semânticos", icone="informacao")
    colunas_selos = st.columns(5)
    for coluna, (texto, tipo) in zip(
        colunas_selos,
        [
            ("Acerto", "sucesso"),
            ("Erro", "erro"),
            ("Acerto parcial", "atencao"),
            ("Informação", "informacao"),
            ("Neutro", "neutro"),
        ],
    ):
        with coluna:
            interface.selo(texto, tipo=tipo)

    interface.secao("Barras de progresso", icone="desempenho")
    interface.barra_progresso(0.72, "Microeconomia — 72% do módulo (fictício)")
    interface.barra_progresso(0.35, "Macroeconomia — 35% do módulo (fictício)")
    interface.barra_progresso(0.0, "Matemática aplicada — não iniciado")


with aba_estados:
    interface.secao("Estados pedagógicos", icone="revisao")
    interface.mensagem_sucesso(
        "Resposta correta. O deslocamento da curva de oferta está bem explicado.",
        icone="sucesso",
    )
    interface.mensagem_atencao(
        "Resposta parcialmente correta: o raciocínio está adequado, mas falta a "
        "conclusão sobre o preço de equilíbrio.",
        icone="atencao",
    )
    interface.mensagem_erro(
        "Resposta incorreta: a curva de demanda não se desloca nesse caso.",
        icone="erro",
    )
    interface.mensagem_informacao(
        "A correção detalhada fica disponível na revisão do módulo.",
        icone="informacao",
    )
    st.caption("Mensagens fictícias, apenas para demonstração visual.")

    interface.secao("Selos", icone="informacao")
    coluna_sucesso, coluna_erro, coluna_atencao, coluna_info = st.columns(4)
    with coluna_sucesso:
        interface.selo("Acerto", tipo="sucesso", icone="sucesso")
    with coluna_erro:
        interface.selo("Erro", tipo="erro", icone="erro")
    with coluna_atencao:
        interface.selo("Acerto parcial", tipo="atencao", icone="atencao")
    with coluna_info:
        interface.selo("Informação", tipo="informacao", icone="informacao")

    interface.secao("Estado vazio", icone="vazio")
    interface.estado_vazio(
        "Nenhum exercício respondido",
        "Os resultados aparecem aqui depois da primeira correção.",
    )


with aba_inicio:
    interface.secao(
        "Proposta conceitual de página inicial",
        "Composição de referência, com dados fictícios.",
        icone="inicio",
    )
    interface.cabecalho("Bom estudo, estudante.", "Economia — v1.1", icone="aula")

    interface.linha_indicadores(
        [
            {"rotulo": "Módulos concluídos", "valor": "3 de 8", "icone": "biblioteca"},
            {"rotulo": "Exercícios respondidos", "valor": "18", "icone": "exercicio"},
            {"rotulo": "Aproveitamento", "valor": "72%", "icone": "desempenho"},
        ]
    )

    coluna_esquerda, coluna_direita = st.columns([3, 2])
    with coluna_esquerda:
        with interface.cartao(
            "Continuar de onde parei",
            "Microeconomia — elasticidade e excedentes.",
            icone="aula",
        ):
            st.write(
                "Retome a última aula ou faça os exercícios pendentes do módulo."
            )
            interface.barra_progresso(0.72, "Microeconomia — 72% do módulo")
            st.button("Continuar aula", type="primary", key="inicio_continuar")
    with coluna_direita:
        with interface.cartao("Revisão", "Pontos de atenção do último módulo.", icone="revisao"):
            interface.selo("2 acertos parciais", tipo="atencao", icone="atencao")
            st.caption("Revisar excedentes do consumidor e do produtor.")

    coluna_a, coluna_b, coluna_c = st.columns(3)
    with coluna_a:
        with interface.cartao("Sala de aula", "Perguntas abertas.", icone="aula"):
            st.caption("3 conversas nesta semana (fictício)")
    with coluna_b:
        with interface.cartao("Biblioteca", "Materiais da disciplina.", icone="biblioteca"):
            st.caption("2 materiais privados (fictício)")
    with coluna_c:
        with interface.cartao("Desempenho", "Evolução por módulo.", icone="desempenho"):
            st.caption("Última atualização: hoje (fictício)")

    interface.estado_vazio(
        "Nenhuma revisão pendente",
        "Quando houver acertos parciais, eles aparecem aqui.",
    )
