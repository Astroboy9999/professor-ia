"""Página de exercícios — configuração, resolução, correção e resultados.

Fase 4 da v1.1: reorganização visual. As regras de geração, validação e
correção continuam em `exercicios.py`; a persistência continua em `memoria.py`.
Este módulo apenas apresenta e conduz as interações.
"""

import streamlit as st

from datas import formatar_data_brasilia
from exercicios import (
    TIPOS,
    ErroGeracaoExercicios,
    corrigir,
    gerar_questoes,
    recuperar_lista,
)
from formatacao_matematica import normalizar_latex
from interface import (
    barra_progresso,
    cabecalho,
    cartao,
    estado_vazio,
    linha_indicadores,
    mensagem_atencao,
    mensagem_erro,
    mensagem_informacao,
    mensagem_sucesso,
    secao,
    selo,
)
from memoria import (
    carregar_exercicios,
    carregar_resultados,
    salvar_exercicio,
    salvar_resultado,
)

NIVEIS = ("Básico", "Intermediário", "Avançado")
QUANTIDADES = (1, 3, 5, 10)
RESPOSTAS_OBJETIVAS = TIPOS[:2]

CHAVE_AVISO = "exercicios_aviso"


def classificar_nota(nota):
    """Toma a nota já calculada pela correção e escolhe o tom visual.

    Não define critérios acadêmicos novos: 1 é acerto, 0 é erro e os valores
    intermediários são acertos parciais, exatamente como em `desempenho.py`.
    """
    if nota >= 1:
        return "sucesso", "Acerto"

    if nota <= 0:
        return "erro", "Erro"

    return "atencao", "Acerto parcial"


def exibir_exercicios(
    disciplinas,
    listar_materiais,
    ler_material,
    dividir_material,
    recuperar_fragmentos,
    montar_contexto_rag,
    gerador,
    cliente,
    usuario_id,
):
    cabecalho(
        "Exercícios",
        "Pratique com seus materiais e acompanhe seu histórico.",
        icone="assignment",
    )

    aviso = st.session_state.pop(CHAVE_AVISO, None)

    if aviso:
        mensagem_sucesso(aviso)

    if not _recuperar_memoria(cliente, usuario_id):
        return

    pendente = st.session_state.get("correcao_pendente")

    if pendente:
        _exibir_correcao_pendente(
            pendente, cliente, usuario_id
        )
        return

    _exibir_configuracao(
        disciplinas,
        listar_materiais,
        ler_material,
        dividir_material,
        recuperar_fragmentos,
        montar_contexto_rag,
        gerador,
        cliente,
        usuario_id,
    )

    lista = st.session_state.get("lista_exercicios")

    if lista:
        _exibir_lista_atual(
            lista, cliente, usuario_id, gerador
        )
    else:
        estado_vazio(
            "Nenhuma lista em andamento",
            "Configure os campos acima e gere uma nova lista "
            "para começar a praticar.",
        )

    _exibir_historico(cliente, usuario_id)


def _recuperar_memoria(cliente, usuario_id):
    if st.session_state.get("exercicios_usuario") == usuario_id:
        return True

    for chave in (
        "lista_exercicios",
        "resultados_exercicios",
        "historico_exercicios",
        "correcao_pendente",
    ):
        st.session_state.pop(chave, None)

    try:
        historico = carregar_exercicios(cliente, usuario_id)
        resultados = carregar_resultados(cliente, usuario_id)

    except Exception as erro:
        print(f"[ERRO MEMORIA] {type(erro).__name__}")
        mensagem_erro(
            "Não foi possível recuperar os exercícios. "
            "Verifique a conexão e tente novamente."
        )
        return False

    st.session_state["historico_exercicios"] = historico
    st.session_state["resultados_exercicios"] = resultados

    if historico:
        st.session_state["lista_exercicios"] = recuperar_lista(
            cliente, usuario_id, historico[0]
        )

    st.session_state["exercicios_usuario"] = usuario_id
    return True


def _exibir_correcao_pendente(pendente, cliente, usuario_id):
    mensagem_atencao(
        "Existe uma correção ainda não salva. "
        "Não encerre a sessão antes de tentar novamente."
    )

    if not st.button(
        "Tentar salvar correção novamente",
        type="primary",
        icon=":material/sync:",
    ):
        return

    try:
        salvar_resultado(
            cliente,
            usuario_id,
            pendente["exercicio_id"],
            pendente["indice"],
            pendente["resposta"],
            pendente["nota"],
            pendente["feedback"],
        )

    except Exception as erro:
        print(f"[ERRO MEMORIA] {type(erro).__name__}")
        mensagem_erro("Não foi possível salvar a correção.")
        return

    lista = st.session_state["lista_exercicios"]

    lista["correcoes"][pendente["indice"]] = {
        "resposta": pendente["resposta"],
        "nota": pendente["nota"],
        "feedback": pendente["feedback"],
    }

    st.session_state.pop("correcao_pendente", None)
    st.rerun()


def _exibir_configuracao(
    disciplinas,
    listar_materiais,
    ler_material,
    dividir_material,
    recuperar_fragmentos,
    montar_contexto_rag,
    gerador,
    cliente,
    usuario_id,
):
    with st.container(border=True):
        secao(
            "Configurar nova lista",
            "O conteúdo é gerado a partir do material escolhido.",
            icone="tune",
        )

        coluna_disciplina, coluna_material = st.columns(2)

        with coluna_disciplina:
            disciplina = st.selectbox(
                "Disciplina",
                disciplinas,
                key="exercicios_disciplina",
            )

        arquivos = listar_materiais(disciplina)

        with coluna_material:
            if arquivos:
                material = st.selectbox(
                    "Material",
                    arquivos,
                    format_func=lambda arquivo: arquivo.name,
                    key="exercicios_material",
                )
            else:
                material = None
                st.caption("Nenhum material nesta disciplina.")

        if not arquivos:
            estado_vazio(
                "Nenhum material disponível",
                "Adicione um PDF na página Meus materiais "
                "para gerar exercícios.",
            )
            return

        coluna_assunto, coluna_nivel = st.columns(2)

        with coluna_assunto:
            assunto = st.text_input(
                "Assunto",
                key="exercicios_assunto",
                placeholder="Ex.: elasticidade-preço da demanda",
            )

        with coluna_nivel:
            nivel = st.selectbox(
                "Dificuldade",
                NIVEIS,
                key="exercicios_nivel",
            )

        coluna_tipo, coluna_quantidade = st.columns(2)

        with coluna_tipo:
            tipo = st.selectbox(
                "Tipo de questão",
                [*TIPOS, "Mista"],
                key="exercicios_tipo",
            )

        with coluna_quantidade:
            quantidade = st.selectbox(
                "Quantidade",
                list(QUANTIDADES),
                index=1,
                key="exercicios_quantidade",
            )

        if st.button(
            "Gerar nova lista",
            type="primary",
            icon=":material/auto_awesome:",
            disabled=not assunto.strip(),
            width="stretch",
        ):
            _gerar_lista(
                disciplina=disciplina,
                material=material,
                assunto=assunto,
                nivel=nivel,
                tipo=tipo,
                quantidade=quantidade,
                ler_material=ler_material,
                dividir_material=dividir_material,
                recuperar_fragmentos=recuperar_fragmentos,
                montar_contexto_rag=montar_contexto_rag,
                gerador=gerador,
                cliente=cliente,
                usuario_id=usuario_id,
            )


def _gerar_lista(
    disciplina,
    material,
    assunto,
    nivel,
    tipo,
    quantidade,
    ler_material,
    dividir_material,
    recuperar_fragmentos,
    montar_contexto_rag,
    gerador,
    cliente,
    usuario_id,
):
    try:
        with st.spinner("Preparando exercícios..."):
            original = ler_material(material)

            fragmentos = dividir_material(
                original, material.name
            )

            contexto = montar_contexto_rag(
                recuperar_fragmentos(assunto, fragmentos)
            )

            if not contexto.strip():
                mensagem_atencao(
                    "Nenhum trecho relacionado ao assunto foi "
                    "encontrado. Tente reformular o assunto ou "
                    "selecionar outro material."
                )
                return

            questoes = gerar_questoes(
                gerador,
                disciplina,
                assunto,
                nivel,
                tipo,
                quantidade,
                contexto,
            )

    except ErroGeracaoExercicios:
        mensagem_atencao(
            "A inteligência artificial não conseguiu gerar "
            "questões válidas. Tente novamente ou reduza a "
            "quantidade."
        )

    except Exception as erro:
        print(f"[ERRO EXERCICIOS] {type(erro).__name__}")
        mensagem_erro(
            "Não foi possível gerar a lista. "
            "Tente novamente mais tarde."
        )

    else:
        _salvar_lista(
            questoes,
            contexto,
            disciplina,
            assunto,
            material,
            nivel,
            cliente,
            usuario_id,
        )


def _salvar_lista(
    questoes,
    contexto,
    disciplina,
    assunto,
    material,
    nivel,
    cliente,
    usuario_id,
):
    try:
        exercicio_id = salvar_exercicio(
            cliente,
            usuario_id,
            disciplina,
            assunto,
            material.name,
            nivel,
            questoes,
            contexto,
        )

    except Exception as erro:
        print(f"[ERRO MEMORIA] {type(erro).__name__}")
        mensagem_erro(
            "A lista foi gerada, mas não foi salva no banco de dados."
        )
        return

    st.session_state["lista_exercicios"] = dict(
        id=exercicio_id,
        questoes=questoes,
        contexto=contexto,
        disciplina=disciplina,
        assunto=assunto,
        material=material.name,
        nivel=nivel,
        correcoes={},
    )

    try:
        st.session_state["historico_exercicios"] = (
            carregar_exercicios(cliente, usuario_id)
        )

    except Exception:
        mensagem_atencao(
            "Lista salva. Atualize o histórico manualmente "
            "se necessário."
        )

    st.session_state[CHAVE_AVISO] = (
        "Lista gerada e salva com sucesso!"
    )
    st.rerun()


def _exibir_lista_atual(lista, cliente, usuario_id, gerador):
    secao(
        "Lista atual",
        f"{lista['disciplina']} — {lista['assunto']}",
        icone="assignment",
    )

    st.caption(f"{lista['material']} | {lista['nivel']}")

    for indice, questao in enumerate(lista["questoes"]):
        _exibir_questao(
            lista, indice, questao, cliente, usuario_id, gerador
        )

    _exibir_resultados(lista)


def _exibir_questao(
    lista, indice, questao, cliente, usuario_id, gerador
):
    chave = f"ex_{lista['id']}_{indice}"
    anterior = lista["correcoes"].get(indice)

    with cartao(
        f"Questão {indice + 1} — {questao['tipo']}",
        icone="quiz",
    ):
        st.markdown(
            normalizar_latex(str(questao["enunciado"]))
        )

        if anterior is None:
            _exibir_resolucao(
                lista, indice, questao, chave, cliente,
                usuario_id, gerador,
            )
        else:
            _exibir_correcao(questao, anterior)


def _exibir_resolucao(
    lista, indice, questao, chave, cliente, usuario_id, gerador
):
    with st.form(chave):
        if questao["tipo"] in RESPOSTAS_OBJETIVAS:
            resposta = st.radio(
                "Sua resposta",
                questao["opcoes"],
                index=None,
                key=chave + "_r",
            )
        else:
            resposta = st.text_area(
                "Sua resposta e raciocínio",
                key=chave + "_r",
                height=160,
            )

        enviar = st.form_submit_button(
            "Corrigir", type="primary"
        )

    if not enviar:
        return

    if not resposta or not resposta.strip():
        mensagem_atencao("Informe sua resposta.")
        return

    try:
        with st.spinner("Corrigindo..."):
            correcao = corrigir(
                questao,
                resposta,
                gerador,
                lista["contexto"],
            )

    except Exception as erro:
        mensagem_erro(
            f"Correção indisponível ({type(erro).__name__})."
        )
        return

    _registrar_correcao(
        lista,
        indice,
        questao,
        resposta,
        correcao,
        cliente,
        usuario_id,
    )


def _registrar_correcao(
    lista, indice, questao, resposta, correcao, cliente, usuario_id
):
    try:
        resultado_id = salvar_resultado(
            cliente,
            usuario_id,
            lista["id"],
            indice,
            resposta,
            correcao["nota"],
            correcao["feedback"],
        )

    except Exception as erro:
        print(f"[ERRO MEMORIA] {type(erro).__name__}")

        st.session_state["correcao_pendente"] = {
            "exercicio_id": lista["id"],
            "indice": indice,
            "resposta": resposta,
            "nota": correcao["nota"],
            "feedback": correcao["feedback"],
        }

        st.rerun()

    else:
        registro = dict(
            correcao,
            resposta=resposta,
            disciplina=lista["disciplina"],
            assunto=lista["assunto"],
            material=lista["material"],
            tipo=questao["tipo"],
            id=resultado_id,
            exercicio_id=lista["id"],
            questao_indice=indice,
        )

        lista["correcoes"][indice] = registro

        st.session_state.setdefault(
            "resultados_exercicios", []
        ).append(registro)

        st.rerun()


def _exibir_correcao(questao, anterior):
    tipo, rotulo = classificar_nota(anterior["nota"])

    st.markdown("**Sua resposta:**")
    st.markdown(normalizar_latex(str(anterior["resposta"])))

    st.markdown("**Resultado:**")
    selo(
        f"{rotulo} — {anterior['nota']:.0%}",
        tipo=tipo,
        icone=tipo,
    )

    st.markdown(normalizar_latex(str(anterior["feedback"])))

    with st.expander("Gabarito e resolução comentada"):
        st.markdown("**Gabarito:**")
        st.markdown(normalizar_latex(str(questao["gabarito"])))

        st.markdown("**Resolução comentada:**")
        st.markdown(
            normalizar_latex(str(questao["explicacao"]))
        )


def _exibir_resultados(lista):
    secao(
        "Resultados da lista",
        "Aproveitamento calculado sobre as questões corrigidas.",
        icone="insights",
    )

    notas = [
        correcao["nota"]
        for correcao in lista["correcoes"].values()
    ]

    total = len(lista["questoes"])
    aproveitamento = (
        sum(notas) / len(notas) if notas else None
    )

    linha_indicadores([
        {
            "rotulo": "Respondidas",
            "valor": f"{len(notas)}/{total}",
            "icone": "assignment",
        },
        {
            "rotulo": "Aproveitamento",
            "valor": (
                f"{aproveitamento:.0%}"
                if aproveitamento is not None
                else None
            ),
            "icone": "monitoring",
        },
    ])

    if notas:
        barra_progresso(
            aproveitamento,
            f"{len(notas)} de {total} questões corrigidas",
        )

    st.caption(
        "Gabaritos e correções por IA podem conter erros. "
        "Listas e respostas salvas ficam disponíveis "
        "em seu histórico acadêmico."
    )


def _exibir_historico(cliente, usuario_id):
    with st.expander(
        "Histórico de listas",
        icon=":material/history:",
    ):
        if st.button(
            "Atualizar histórico",
            icon=":material/refresh:",
        ):
            try:
                st.session_state["historico_exercicios"] = (
                    carregar_exercicios(cliente, usuario_id)
                )

            except Exception as erro:
                print(f"[ERRO MEMORIA] {type(erro).__name__}")
                mensagem_erro(
                    "Não foi possível atualizar o histórico."
                )

        historico = st.session_state.get(
            "historico_exercicios", []
        )

        if not historico:
            mensagem_informacao(
                "Nenhuma lista salva até o momento."
            )
            return

        for registro in historico:
            with st.container(border=True):
                st.markdown(
                    f"**{registro['disciplina']} — "
                    f"{registro['assunto']}**"
                )

                st.caption(
                    f"{registro['nivel']} | "
                    f"{len(registro['questoes'])} questões | "
                    f"{formatar_data_brasilia(registro.get('criado_em'))}"
                )

                if st.button(
                    "Abrir lista",
                    key=f"abrir_lista_{registro['id']}",
                    width="stretch",
                ):
                    _abrir_lista(
                        registro, cliente, usuario_id
                    )


def _abrir_lista(registro, cliente, usuario_id):
    try:
        st.session_state["lista_exercicios"] = (
            recuperar_lista(cliente, usuario_id, registro)
        )

    except Exception as erro:
        print(f"[ERRO MEMORIA] {type(erro).__name__}")
        mensagem_erro("Não foi possível abrir a lista.")

    else:
        st.rerun()
