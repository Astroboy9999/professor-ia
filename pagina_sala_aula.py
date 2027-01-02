import streamlit as st

from interface import (
    cabecalho,
    secao,
    estado_vazio,
    mensagem_atencao,
    mensagem_erro,
)

from uuid import uuid4
from datas import formatar_data_brasilia
from memoria import salvar_conversa, carregar_conversas
from conversa import (
    adicionar_mensagem,
    obter_historico,
    limpar_conversa,
    exibir_conversa,
    exibir_conteudo,
    exibir_graficos,
)
from rag import dividir_material, montar_contexto_rag


def exibir_sala_aula(
    cliente,
    usuario_id,
    DISCIPLINAS,
    listar_materiais,
    ler_material,
    recuperar_fragmentos,
    gerar_resposta,
    processar_graficos,
):
    cabecalho(
        "Sala de aula",
        "Seu ambiente de aprendizagem em Economia.",
        icone="school",
    )

    with st.container(border=True, gap="small"):
        secao("Contexto de estudo")

        coluna_disciplina, coluna_material = st.columns(2)

        with coluna_disciplina:
            disciplina = st.selectbox(
                "Disciplina",
                DISCIPLINAS,
            )

        arquivos = listar_materiais(disciplina)

        with coluna_material:
            if arquivos:
                material = st.selectbox(
                    "Material de referência",
                    arquivos,
                    format_func=lambda arquivo: arquivo.name,
                )
            else:
                st.caption("Nenhum material disponível.")

        if arquivos:
            modo = st.segmented_control(
                "Modo de aprendizagem",
                [
                    "Aula completa",
                    "Tirar dúvidas",
                    "Resolver exercícios",
                    "Revisão para prova",
                ],
                default="Aula completa",
                selection_mode="single",
                required=True,
                width="stretch",
            )

    if not arquivos:
        estado_vazio(
            "Nenhum material nesta disciplina",
            "Adicione um material na biblioteca "
            "para iniciar seus estudos.",
        )

    else:
        sessao_atual = (disciplina, material.name)
        if st.session_state.get("sessao_estudos") != sessao_atual:
            if st.session_state.get("conversa_pendente"):
                mensagem_atencao("Volte ao material anterior e salve a conversa pendente antes de trocar.")
                st.stop()
            try:
                registros = carregar_conversas(cliente, usuario_id)
            except Exception:
                mensagem_erro("Não foi possível recuperar o histórico. Tente novamente.")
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
                mensagem_atencao("Conversa mantida nesta sessão, mas não salva no banco.")
                return False

        if st.session_state.get("conversa_pendente"):
            mensagem_atencao("Há mensagens ainda não salvas. Não feche a página.")
            if st.button("Tentar salvar novamente"):
                if persistir_conversa():
                    st.rerun()

        pendente = st.session_state.get(
            "conversa_pendente", False
        )

        with st.container(border=True, gap="small"):
            coluna_titulo, coluna_nova = st.columns([2, 1])

            with coluna_titulo:
                st.markdown("**Conversa de estudo**")
                st.caption(
                    "Continue seus estudos ou inicie uma nova conversa."
                )

            with coluna_nova:
                if st.button(
                    "Nova conversa",
                    icon=":material/add:",
                    disabled=pendente,
                    width="stretch",
                ):
                    limpar_conversa()
                    st.session_state.conversa_id = str(uuid4())
                    st.rerun()

            with st.expander("Histórico de conversas"):
                if st.button(
                    "Atualizar histórico",
                    icon=":material/refresh:",
                    disabled=pendente,
                    width="stretch",
                ):
                    try:
                        st.session_state.conversas_material = [
                            r for r in carregar_conversas(
                                cliente, usuario_id
                            )
                            if (
                                r["disciplina"], r["material"]
                            ) == sessao_atual
                        ]
                    except Exception:
                        mensagem_atencao(
                            "Não foi possível consultar as conversas."
                        )

                anteriores = [
                    r for r in st.session_state.get(
                        "conversas_material", []
                    )
                    if r["id"] != st.session_state.conversa_id
                ]

                if not anteriores:
                    st.caption(
                        "Nenhuma outra conversa no histórico carregado."
                    )

                for registro in anteriores:
                    data = formatar_data_brasilia(
                        registro.get("atualizado_em"),
                        incluir_hora=True,
                    )

                    if st.button(
                        "Abrir conversa — " + data,
                        key="abrir_" + registro["id"],
                        disabled=pendente,
                        width="stretch",
                    ):
                        st.session_state.conversa_id = registro["id"]
                        st.session_state.mensagens = registro["mensagens"]
                        st.rerun()

        if not obter_historico():
            with st.chat_message(
                "assistant", avatar=":material/school:"
            ):
                st.markdown(
                    f"Olá! Vamos estudar **{disciplina}**."
                )
                st.caption(f"Material: {material.name}")
                st.markdown(
                    "Peça uma explicação, resolva exercícios "
                    "ou revise um conceito. "
                    "**O que vamos aprender hoje?**"
                )

        # Mostrar as mensagens anteriores
        exibir_conversa()

        # Campo de conversa
        pergunta = st.chat_input(
            "Digite sua pergunta de Economia...",
            disabled=pendente,
        )

        if pergunta and pergunta.strip() and not pendente:

            # Recuperar o histórico anterior
            historico = obter_historico()

            with st.chat_message("user"):
                st.markdown(pergunta)

            with st.chat_message("assistant", avatar=":material/school:"):

                try:
                    with st.spinner(
                        "Consultando o material e preparando a explicação..."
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
                            mensagem_atencao(
                                "Nenhum trecho relevante foi encontrado. "
                                "Tente reformular sua pergunta ou selecionar outro material."
                            )

                        elif len(contexto) > 100000:
                            mensagem_atencao(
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
                                exibir_conteudo(
                                    "assistant", resposta
                                )

                                graficos = processar_graficos(
                                    solicitacoes_graficas
                                )

                                exibir_graficos(graficos)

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
                                mensagem_atencao(
                                    "O professor não retornou uma resposta. "
                                    "Tente novamente."
                                )

                except Exception as erro:
                    mensagem_erro(
                        "Não foi possível gerar a resposta. "
                        "Verifique a conexão e a disponibilidade da API."
                    )
                    print(f"[ERRO IA] {type(erro).__name__}")
                    codigo = getattr(erro, "code", None)

                    if codigo == 429:
                        mensagem_atencao(
                            "Limite de utilização da API atingido. "
                            "Aguarde e tente novamente."
                        )
