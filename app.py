from datas import formatar_data_brasilia
import streamlit as st
from io import BytesIO
from functools import partial
from ia import gerar_resposta as gerar_resposta_ia, criar_cliente
from ia_configuracao import provedores_disponiveis
from exercicios import exibir_exercicios
import matplotlib.pyplot as plt
from autenticacao import exigir_autenticacao
from memoria import salvar_conversa, carregar_conversas
from uuid import uuid4
from revisao import carregar_diagnostico, montar_prompt_revisao
from desempenho import carregar_painel
from graficos import (
    grafico_oferta_demanda,
    grafico_custos_producao,
    grafico_maximizacao_lucro,
    grafico_excedentes,
    grafico_lucro_marginal
)
from biblioteca import (
    listar_materiais as listar_materiais_privados,
    ler_material as ler_material_privado,
    listar_todos_materiais,
    salvar_material,
    excluir_material,
    validar_pdf
)
from rag import (
    dividir_material,
    montar_contexto_rag
)

from rag_integrado import (
    recuperar_fragmentos_integrados
)
from conversa import (
    iniciar_conversa,
    adicionar_mensagem,
    obter_historico,
    limpar_conversa,
    exibir_conversa
)
from formatacao_matematica import normalizar_latex

st.set_page_config(
    page_title="Professor IA",
    page_icon="🎓",
    layout="wide"
)
cliente, usuario_id = exigir_autenticacao()
def recuperar_fragmentos(pergunta, fragmentos):
    return recuperar_fragmentos_integrados(
        cliente_storage=cliente,
        cliente_embedding=criar_cliente(),
        usuario_id=usuario_id,
        pergunta=pergunta,
        fragmentos=fragmentos
    )

def listar_materiais(disciplina):
    try:
        return listar_materiais_privados(cliente, usuario_id, disciplina)
    except Exception:
        st.error("Não foi possível consultar a biblioteca privada.")
        st.stop()


def ler_material(material):
    return ler_material_privado(cliente, usuario_id, material)


def todos_materiais():
    try:
        return listar_todos_materiais(cliente, usuario_id, DISCIPLINAS)
    except Exception:
        st.error("Não foi possível consultar a biblioteca privada.")
        st.stop()


# Processamento das solicitacoes graficas
def processar_graficos(solicitacoes):
    graficos = []

    funcoes = {
        "oferta_demanda": (
            grafico_oferta_demanda,
            "Equilíbrio de Mercado"
        ),
        "custos": (
            grafico_custos_producao,
            "Curvas de Custos de Produção"
        ),
        "lucro": (
            grafico_maximizacao_lucro,
            "Maximização de Lucro"
        ),
        "excedentes": (
            grafico_excedentes,
            "Excedentes Econômicos"
        ),
        "lucro_marginal": (
            grafico_lucro_marginal,
            "Maximização de Lucro — Análise Marginal"
        )
    }

    for solicitacao in solicitacoes:
        fig = None

        try:
            tipo = solicitacao["tipo"]
            parametros = solicitacao["parametros"]

            if tipo not in funcoes:
                continue

            funcao, titulo = funcoes[tipo]

            fig = funcao(**parametros)

            buffer = BytesIO()

            fig.savefig(
                buffer,
                format="png",
                dpi=150,
                bbox_inches="tight"
            )

            graficos.append({
                "titulo": titulo,
                "imagem": buffer.getvalue()
            })

            buffer.close()

            print(
                f"[GRAFICOS] Gerado: {tipo}",
                flush=True
            )

        except Exception as erro:
            print(
                f"[ERRO GRAFICO] {type(erro).__name__}: {erro}",
                flush=True
            )

            st.warning(
                "Não foi possível gerar um dos gráficos solicitados."
            )

        finally:
            if fig is not None:
                plt.close(fig)

    return graficos

# Configuração da biblioteca

DISCIPLINAS = [
    "Microeconomia",
    "Macroeconomia",
    "Estatística",
    "Econometria",
    "Matemática",
    "Mercado Financeiro",
    "Outras"
]


# Inicialização da memória
iniciar_conversa()

# Menu lateral
st.sidebar.title("🎓 Professor IA")

opcoes_ia = provedores_disponiveis(st.secrets)

if st.session_state.get("provedor_ia") not in opcoes_ia:
    st.session_state["provedor_ia"] = "gemini"

provedor_selecionado = st.sidebar.selectbox(
    "Inteligência artificial",
    options=list(opcoes_ia),
    format_func=lambda nome: opcoes_ia[nome],
    key="provedor_ia"
)

gerar_resposta = partial(
    gerar_resposta_ia,
    provedor_nome=provedor_selecionado
)

st.sidebar.caption(
    "A IA selecionada será utilizada nas atividades de estudo."
)


pagina = st.sidebar.radio(
    "Menu de estudos",
    [
        "Início",
        "Meus materiais",
        "Sala de aula",
        "Exercícios",
        "Revisão inteligente",
        "Meu desempenho"
    ]
)

# Página inicial
if pagina == "Início":
    st.title("🎓 Professor IA")
    st.caption("Seu ambiente pessoal de aprendizagem inteligente.")

    st.header("Bem-vindo ao seu ambiente de estudos!")

    col1, col2, col3 = st.columns(3)

    materiais = todos_materiais()
    disciplinas_ativas = {arquivo.disciplina for arquivo in materiais}

    col1.metric("Disciplinas", len(disciplinas_ativas))
    col2.metric("Materiais", len(materiais))
    col3.metric("Exercícios respondidos", len(st.session_state.get("resultados_exercicios", [])))

    st.divider()

    st.subheader("O que vamos estudar hoje?")

    disciplina = st.selectbox(
        "Selecione uma disciplina",
        DISCIPLINAS
    )

    if st.button("Iniciar estudos"):
        st.success(f"Disciplina selecionada: {disciplina}")


# Biblioteca privada
elif pagina == "Meus materiais":
    st.title("📚 Minha biblioteca")
    st.caption("Seus materiais privados, disponíveis na sua conta.")
    disciplina = st.selectbox("Disciplina", DISCIPLINAS)
    arquivo = st.file_uploader("Envie seu material em PDF (até 20 MB)", type=["pdf"])

    if arquivo is not None:
        try:
            dados = arquivo.getvalue()
            leitor = validar_pdf(arquivo.name, dados)
            texto = "\n\n".join(p.extract_text() or "" for p in leitor.pages)
            col1, col2 = st.columns(2)
            col1.metric("Páginas", len(leitor.pages))
            col2.metric("Palavras extraídas", len(texto.split()))
            if texto.strip():
                with st.expander("Visualizar texto extraído"):
                    st.text_area("Prévia do conteúdo", texto[:10000], height=300, disabled=True)
            else:
                st.warning("O PDF não possui texto extraível.")
            if st.button("Salvar na biblioteca"):
                try:
                    salvar_material(cliente, usuario_id, disciplina, arquivo.name, dados)
                    st.success("Material salvo com sucesso!")
                except Exception:
                    st.error("Não foi possível salvar. Verifique a conexão e se já existe um arquivo com esse nome.")
        except Exception:
            st.error("Não foi possível ler o PDF. Verifique o formato, tamanho e proteção por senha.")

    st.divider()
    st.subheader("Materiais cadastrados")
    materiais = todos_materiais()
    if not materiais:
        st.info("Sua biblioteca ainda está vazia.")
    for material in materiais:
        with st.expander(f"📄 {material.name} — {material.disciplina}"):
            st.write(f"Disciplina: {material.disciplina}")
            if st.button("Consultar conteúdo", key=f"ler_{material.caminho}"):
                try:
                    texto = ler_material(material)
                    if texto.strip():
                        st.text_area("Conteúdo do material", texto[:20000], height=300,
                                     key=f"texto_{material.caminho}", disabled=True)
                    else:
                        st.warning("Nenhum texto extraível.")
                except Exception:
                    st.error("Não foi possível ler o material.")
            confirmar = st.checkbox("Confirmar exclusão do PDF", key=f"confirmar_{material.caminho}")
            if st.button("Excluir material", key=f"excluir_{material.caminho}", disabled=not confirmar):
                if st.session_state.get("conversa_pendente"):
                    st.warning("Salve a conversa pendente antes de excluir materiais.")
                else:
                    try:
                        excluir_material(cliente, usuario_id, material)
                    except Exception:
                        st.error("Não foi possível excluir o material.")
                    else:
                        st.rerun()


# Sala de aula conversacional
elif pagina == "Sala de aula":
    st.title("🎓 Professor IA")
    st.caption("Seu professor particular de Economia")

    disciplina = st.selectbox(
        "Selecione a disciplina",
        DISCIPLINAS
    )

    arquivos = listar_materiais(disciplina)

    if not arquivos:
        st.warning(
            "Nenhum material cadastrado nesta disciplina."
        )

    else:
        material = st.selectbox(
            "Material de referência",
            arquivos,
            format_func=lambda arquivo: arquivo.name
        )

        modo = st.radio(
            "Modo de aprendizagem",
            [
                "Aula completa",
                "Tirar dúvidas",
                "Resolver exercícios",
                "Revisão para prova"
            ],
            horizontal=True
        )

        sessao_atual = (disciplina, material.name)
        if st.session_state.get("sessao_estudos") != sessao_atual:
            if st.session_state.get("conversa_pendente"):
                st.warning("Volte ao material anterior e salve a conversa pendente antes de trocar.")
                st.stop()
            try:
                registros = carregar_conversas(cliente, usuario_id)
            except Exception:
                st.error("Não foi possível recuperar o histórico. Tente novamente.")
                st.stop()
            registros = [r for r in registros if (r["disciplina"], r["material"]) == sessao_atual]
            st.session_state.conversas_material = registros
            st.session_state.conversa_id = registros[0]["id"] if registros else str(uuid4())
            st.session_state.mensagens = registros[0]["mensagens"] if registros else []
            st.session_state.sessao_estudos = sessao_atual
            st.session_state.conversa_pendente = False

        def persistir_conversa():
            try:
                salvar_conversa(cliente, usuario_id, disciplina, material.name,
                                st.session_state.mensagens, st.session_state.conversa_id)
                st.session_state.conversa_pendente = False
                return True
            except Exception:
                st.session_state.conversa_pendente = True
                st.warning("Conversa mantida nesta sessão, mas não salva no banco.")
                return False

        if st.session_state.get("conversa_pendente"):
            st.warning("Há mensagens ainda não salvas. Não feche a página.")
            if st.button("Tentar salvar novamente"):
                if persistir_conversa():
                    st.rerun()

        if st.button("➕ Nova conversa", disabled=st.session_state.get("conversa_pendente", False)):
            limpar_conversa()
            st.session_state.conversa_id = str(uuid4())
            st.rerun()

        if st.button("Consultar conversas anteriores", disabled=st.session_state.get("conversa_pendente", False)):
            try:
                st.session_state.conversas_material = [r for r in carregar_conversas(cliente, usuario_id)
                    if (r["disciplina"], r["material"]) == sessao_atual]
            except Exception:
                st.warning("Não foi possível consultar as conversas.")
        for registro in st.session_state.get("conversas_material", []):
            if registro["id"] != st.session_state.conversa_id:
                if st.button("Abrir conversa — " + formatar_data_brasilia(registro.get("atualizado_em"), incluir_hora=True), key="abrir_" + registro["id"], disabled=st.session_state.get("conversa_pendente", False)):
                    st.session_state.conversa_id = registro["id"]
                    st.session_state.mensagens = registro["mensagens"]
                    st.rerun()

        st.divider()

        # Mensagem inicial
        if not obter_historico():
            with st.chat_message("assistant"):
                st.markdown(
                    f"""
Olá! Sou seu professor particular de **{disciplina}**.

Vamos estudar utilizando o seguinte material:

📚 **{material.name}**

Você pode pedir explicações, resolver exercícios,
revisar conceitos ou aprofundar um assunto.

**O que vamos aprender hoje?**
"""
                )

        # Mostrar as mensagens anteriores
        exibir_conversa()

        # Campo de conversa
        pergunta = st.chat_input(
            "Digite sua pergunta ao professor..."
        )

        if pergunta and pergunta.strip():

            # Recuperar o histórico anterior
            historico = obter_historico()

            with st.chat_message("user"):
                st.markdown(pergunta)

            with st.chat_message("assistant"):

                try:
                    with st.spinner(
                        "O professor está preparando sua resposta..."
                    ):

                        contexto_original = ler_material(material)

                        fragmentos = dividir_material(
                            contexto_original,
                            material.name
                        )

                        resultados = recuperar_fragmentos(
                            pergunta,
                            fragmentos
                        )

                        contexto = montar_contexto_rag(resultados)



                        # Monitoramento da reducao do contexto
                        print(f"[RAG] Contexto original: {len(contexto_original)} caracteres")
                        print(f"[RAG] Contexto selecionado: {len(contexto)} caracteres")
                        print(f"[RAG] Fragmentos recuperados: {len(resultados)}")

                        if not contexto.strip():
                            st.warning(
                                "Nenhum trecho relevante foi encontrado. "
                                "Tente reformular sua pergunta ou selecionar outro material."
                            )

                        elif len(contexto) > 100000:
                            st.warning(
                                "Material muito extenso para esta versão. "
                                "Selecione um PDF menor."
                            )

                        else:
                            instrucao = f"""
Disciplina: {disciplina}
Modo de aprendizagem: {modo}
Material: {material.name}

Priorize o material fornecido.
Indique as páginas que fundamentam a resposta.
Não invente referências.
Explique os cálculos passo a passo.
Apresente as fórmulas em LaTeX.
Utilize $ para fórmulas em linha.
Utilize $$ para fórmulas em destaque.
Diferencie o material de conhecimentos complementares.
Considere as mensagens anteriores.
Evite repetir conteúdos desnecessariamente.

Solicitação do aluno:
{pergunta}
"""


                            solicitacoes_graficas = []

                            resposta = gerar_resposta(
                                pergunta=instrucao,
                                contexto=contexto,
                                historico=historico,
                                solicitacoes_graficas=solicitacoes_graficas
                            )

                            if resposta and resposta.strip():
                                st.markdown(
                                    normalizar_latex(resposta)
                                )

                                graficos = processar_graficos(
                                    solicitacoes_graficas
                                )

                                for grafico in graficos:
                                    st.image(
                                        grafico["imagem"],
                                        caption=grafico["titulo"],
                                        width="stretch"
                                    )

                                # Salvar a conversa na memória
                                adicionar_mensagem(
                                    "user",
                                    pergunta
                                )

                                adicionar_mensagem(
                                    "assistant",
                                    resposta,
                                    graficos=graficos
                                )
                                persistir_conversa()


                            else:
                                st.warning(
                                    "O professor não retornou uma resposta. "
                                    "Tente novamente."
                                )

                except Exception as erro:
                    st.error(
                        "Não foi possível gerar a resposta. "
                        "Verifique a conexão e a disponibilidade da API."
                    )
                    print(f"[ERRO IA] {type(erro).__name__}")
                    codigo = getattr(erro, "code", None)

                    if codigo == 429:
                        st.warning(
                            "Limite de utilização da API atingido. "
                            "Aguarde e tente novamente."
                        )



# Exercícios
elif pagina == "Exercícios":
    exibir_exercicios(
        DISCIPLINAS,
        listar_materiais,
        ler_material,
        dividir_material,
        recuperar_fragmentos,
        montar_contexto_rag,
        gerar_resposta,
        cliente=cliente,
        usuario_id=usuario_id
    )



# Revisão
elif pagina == "Revisão inteligente":

    st.title("🔄 Revisão inteligente")

    st.caption(
        "Aprenda com seus erros e fortaleça "
        "seus conhecimentos."
    )

    try:
        diagnosticos = carregar_diagnostico(
            cliente,
            usuario_id
        )

        if not diagnosticos:
            st.info(
                "Responda exercícios para receber "
                "seu diagnóstico acadêmico."
            )

        else:
            st.subheader("📊 Diagnóstico acadêmico")

            selecionado = st.selectbox(
                "Selecione o assunto para revisar",
                diagnosticos,
                format_func=lambda item: (
                    f"{item['disciplina']} — "
                    f"{item['assunto']}"
                )
            )

            aproveitamento = selecionado["aproveitamento"]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Aproveitamento",
                f"{aproveitamento:.0%}"
            )

            col2.metric(
                "Respondidas",
                selecionado["respondidas"]
            )

            col3.metric(
                "Acertos",
                selecionado["acertos"]
            )

            st.progress(aproveitamento)

            st.write(
                f"**Classificação:** "
                f"{selecionado['classificacao']}"
            )

            if selecionado["preliminar"]:
                st.info(
                    "Diagnóstico preliminar. Responda "
                    "mais questões para obter uma "
                    "avaliação mais precisa."
                )

            elif aproveitamento < 0.50:
                st.error(
                    "Este assunto precisa de "
                    "atenção prioritária."
                )

            elif aproveitamento < 0.70:
                st.warning(
                    "Recomendamos revisar este assunto."
                )

            else:
                st.success(
                    "Continue consolidando "
                    "seus conhecimentos."
                )

            st.divider()

            st.subheader("📝 Questões para revisar")

            erros = selecionado["questoes_para_revisar"]

            if erros:
                for numero, erro in enumerate(
                    erros, start=1
                ):
                    with st.expander(
                        f"Questão {numero} — "
                        f"Nota: {erro['nota']:.0%}"
                    ):
                        st.markdown(erro["enunciado"])

                        st.markdown("**Sua resposta:**")
                        st.markdown(
                            str(erro["resposta"])
                        )

                        st.markdown("**Gabarito registrado:**")
                        st.markdown(
                            str(erro["gabarito"])
                        )

                        st.markdown("**Feedback:**")
                        st.markdown(
                            str(erro["feedback"])
                        )

            else:
                st.success(
                    "Nenhum erro registrado neste assunto."
                )

            st.divider()

            st.subheader("🎯 Revisão personalizada")

            chave_revisao = (
                usuario_id,
                selecionado["disciplina"],
                selecionado["assunto"],
                provedor_selecionado
            )

            if st.button(
                "Gerar revisão personalizada",
                type="primary"
            ):
                with st.spinner(
                    "Preparando sua revisão..."
                ):
                    prompt = montar_prompt_revisao(
                        selecionado
                    )

                    resposta = gerar_resposta(prompt)

                    if resposta:
                        st.session_state[
                            "revisao_personalizada"
                        ] = {
                            "chave": chave_revisao,
                            "texto": resposta
                        }

                    else:
                        st.warning(
                            "Não foi possível gerar "
                            "a revisão."
                        )

            revisao_salva = st.session_state.get(
                "revisao_personalizada"
            )

            if (
                isinstance(revisao_salva, dict)
                and revisao_salva.get("chave")
                == chave_revisao
            ):
                st.markdown(revisao_salva["texto"])

    except Exception as erro:
        st.error(
            "Não foi possível carregar "
            "a revisão inteligente."
        )

        import traceback
        traceback.print_exc()


# Desempenho
elif pagina == "Meu desempenho":

    st.title("📊 Meu desempenho")

    st.caption(
        "Acompanhe sua evolução acadêmica, "
        "identifique dificuldades e organize seus estudos."
    )

    try:
        painel = carregar_painel(
            cliente,
            usuario_id
        )

        indicadores = painel["indicadores"]
        disciplinas = painel["disciplinas"]
        assuntos = painel["assuntos"]
        evolucao = painel["evolucao"]
        prioridades = painel["prioridades"]

        # ==========================================
        # INDICADORES GERAIS
        # ==========================================

        st.subheader("Visão geral")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Aproveitamento",
            (
                f"{indicadores['aproveitamento']:.0%}"
                if indicadores["respondidas"] > 0
                else "—"
            )
        )

        col2.metric(
            "Questões respondidas",
            indicadores["respondidas"]
        )

        col3.metric(
            "Disciplinas estudadas",
            indicadores["disciplinas_estudadas"]
        )

        col4.metric(
            "Listas praticadas",
            indicadores["listas_praticadas"]
        )

        col5, col6, col7, col8 = st.columns(4)

        col5.metric(
            "Acertos",
            indicadores["acertos"]
        )

        col6.metric(
            "Erros",
            indicadores["erros"]
        )

        col7.metric(
            "Acertos parciais",
            indicadores["acertos_parciais"]
        )

        col8.metric(
            "Assuntos estudados",
            indicadores["assuntos_estudados"]
        )

        st.caption(
            f"Listas geradas: "
            f"{indicadores['listas_geradas']}"
        )

        if indicadores["respondidas"] == 0:

            st.info(
                "Você ainda não possui questões respondidas. "
                "Acesse a página Exercícios para começar "
                "a construir seu histórico acadêmico."
            )

        else:

            st.progress(
                indicadores["aproveitamento"]
            )

            st.markdown(
                f"**Classificação geral:** "
                f"{indicadores['classificacao']}"
            )

            if indicadores["respondidas"] < 5:
                st.info(
                    "Seu diagnóstico ainda é preliminar. "
                    "Responda mais questões para obter "
                    "uma avaliação mais representativa."
                )

            st.divider()

            # ==========================================
            # EVOLUCAO TEMPORAL
            # ==========================================

            st.subheader("📈 Evolução acadêmica")

            if evolucao:

                datas = [
                    item["data"]
                    for item in evolucao
                ]

                medias = [
                    item["aproveitamento_acumulado"] * 100
                    for item in evolucao
                ]

                medias_diarias = [
                    item["aproveitamento_diario"] * 100
                    for item in evolucao
                ]

                fig, ax = plt.subplots(
                    figsize=(10, 4)
                )

                try:
                    ax.plot(
                        datas,
                        medias,
                        marker="o",
                        linewidth=2,
                        color="#2563eb",
                        label="Aproveitamento acumulado"
                    )

                    ax.plot(
                        datas,
                        medias_diarias,
                        marker="s",
                        linestyle="--",
                        alpha=0.65,
                        color="#16a34a",
                        label="Aproveitamento diário"
                    )

                    ax.set_ylim(0, 105)
                    ax.set_ylabel("Aproveitamento (%)")
                    ax.set_xlabel("Data")
                    ax.grid(alpha=0.2)
                    ax.legend()

                    fig.autofmt_xdate()
                    fig.tight_layout()

                    st.pyplot(fig)

                finally:
                    plt.close(fig)

                st.caption(
                    "O aproveitamento acumulado considera "
                    "todas as questões respondidas até cada data. "
                    "As datas são registradas em UTC."
                )

            else:
                st.info(
                    "Ainda não existem datas válidas "
                    "para construir o gráfico."
                )

            st.divider()

            # ==========================================
            # DESEMPENHO POR DISCIPLINA
            # ==========================================

            st.subheader("📚 Desempenho por disciplina")

            for disciplina in disciplinas:

                st.markdown(
                    f"**{disciplina['disciplina']}**"
                )

                col_a, col_b, col_c = st.columns(3)

                col_a.metric(
                    "Aproveitamento",
                    f"{disciplina['aproveitamento']:.0%}"
                )

                col_b.metric(
                    "Respondidas",
                    disciplina["respondidas"]
                )

                col_c.metric(
                    "Acertos",
                    disciplina["acertos"]
                )

                st.progress(
                    disciplina["aproveitamento"]
                )

                st.caption(
                    disciplina["classificacao"]
                )

            st.divider()

            # ==========================================
            # DESEMPENHO POR ASSUNTO
            # ==========================================

            st.subheader("📋 Desempenho por assunto")

            filtro = st.selectbox(
                "Filtrar por disciplina",
                ["Todas"] + [
                    item["disciplina"]
                    for item in disciplinas
                ],
                key="filtro_desempenho_disciplina"
            )

            tabela = []

            for assunto in assuntos:

                if (
                    filtro != "Todas"
                    and assunto["disciplina"] != filtro
                ):
                    continue

                tabela.append({
                    "Disciplina": assunto["disciplina"],
                    "Assunto": assunto["assunto"],
                    "Respondidas": assunto["respondidas"],
                    "Aproveitamento": (
                        f"{assunto['aproveitamento']:.0%}"
                    ),
                    "Classificação": assunto["classificacao"]
                })

            if tabela:
                st.dataframe(
                    tabela,
                    hide_index=True,
                    width="stretch"
                )

            st.divider()

            # ==========================================
            # PRIORIDADES DE ESTUDO
            # ==========================================

            st.subheader("🎯 Prioridades de estudo")

            if prioridades:

                st.caption(
                    "Assuntos com aproveitamento inferior "
                    "a 70%, organizados por prioridade."
                )

                for numero, prioridade in enumerate(
                    prioridades,
                    start=1
                ):

                    with st.container(border=True):

                        st.markdown(
                            f"**{numero}. "
                            f"{prioridade['assunto']}**"
                        )

                        st.caption(
                            prioridade["disciplina"]
                        )

                        col_p1, col_p2 = st.columns(2)

                        col_p1.metric(
                            "Aproveitamento",
                            f"{prioridade['aproveitamento']:.0%}"
                        )

                        col_p2.metric(
                            "Questões respondidas",
                            prioridade["respondidas"]
                        )

                        st.progress(
                            prioridade["aproveitamento"]
                        )

                        if prioridade["preliminar"]:
                            st.info(
                                "Diagnóstico preliminar. "
                                "Pratique mais questões "
                                "sobre este assunto."
                            )

                        elif prioridade["aproveitamento"] < 0.50:
                            st.error(
                                "Dificuldade elevada. "
                                "Priorize este conteúdo."
                            )

                        else:
                            st.warning(
                                "Este assunto precisa "
                                "ser revisado."
                            )

                st.info(
                    "Acesse a página Revisão inteligente "
                    "para gerar uma revisão personalizada "
                    "sobre esses assuntos."
                )

            else:

                st.success(
                    "Nenhum assunto apresenta "
                    "aproveitamento inferior a 70%."
                )

                st.caption(
                    "Continue praticando. Uma amostra "
                    "pequena não comprova domínio do conteúdo."
                )

    except Exception as erro:

        st.error(
            "Não foi possível carregar "
            "seu painel de desempenho."
        )

        print(
            f"[ERRO DESEMPENHO] "
            f"{type(erro).__name__}"
        )

        import traceback
        traceback.print_exc()
