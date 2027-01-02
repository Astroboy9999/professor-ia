"""Página Meus materiais — biblioteca privada de PDFs.

Fase 4 da v1.1: a apresentação saiu do `app.py` para este módulo, que usa
apenas componentes de `interface.py`. As validações de PDF, o limite de 20 MB
e o isolamento por usuário continuam em `biblioteca.py`, sem alteração.
"""

import streamlit as st

from biblioteca import (
    excluir_material,
    salvar_material,
    validar_pdf,
)

from interface import (
    cabecalho,
    cartao,
    estado_vazio,
    linha_indicadores,
    mensagem_atencao,
    mensagem_erro,
    mensagem_informacao,
    mensagem_sucesso,
    secao,
)

CHAVE_AVISO = "materiais_aviso"


def exibir_materiais(
    cliente,
    usuario_id,
    disciplinas,
    listar_materiais,
    ler_material,
):
    cabecalho(
        "Meus materiais",
        "Sua biblioteca privada de PDFs, organizada por disciplina.",
        icone="menu_book",
    )

    aviso = st.session_state.pop(CHAVE_AVISO, None)

    if aviso:
        mensagem_sucesso(aviso)

    grupos = _carregar_grupos(disciplinas, listar_materiais)

    if grupos is not None:
        total = sum(len(materiais) for materiais in grupos.values())

        linha_indicadores([
            {
                "rotulo": "Materiais",
                "valor": total,
                "ajuda": "PDFs salvos na sua conta.",
                "icone": "menu_book",
            },
            {
                "rotulo": "Disciplinas com materiais",
                "valor": sum(
                    1 for materiais in grupos.values() if materiais
                ),
                "icone": "school",
            },
        ])

        if total == 0:
            mensagem_informacao(
                "Sua biblioteca está vazia. "
                "Envie o primeiro PDF abaixo."
            )

    _exibir_envio(cliente, usuario_id, disciplinas)

    secao(
        "Materiais cadastrados",
        "Cada disciplina reúne os seus próprios arquivos.",
        icone="folder",
    )

    if grupos is None:
        return

    if not any(grupos.values()):
        estado_vazio(
            "Nenhum material cadastrado",
            "Envie um PDF para estudar com seus próprios "
            "materiais na sala de aula e nos exercícios.",
        )
        return

    for disciplina, materiais in grupos.items():
        if not materiais:
            continue

        with cartao(
            disciplina,
            (
                "1 material cadastrado"
                if len(materiais) == 1
                else f"{len(materiais)} materiais cadastrados"
            ),
            icone="menu_book",
        ):
            for material in materiais:
                _exibir_material(
                    cliente, usuario_id, material, ler_material
                )


def _carregar_grupos(disciplinas, listar_materiais):
    try:
        with st.spinner("Carregando seus materiais..."):
            return {
                disciplina: listar_materiais(disciplina)
                for disciplina in disciplinas
            }

    except Exception as erro:
        print(f"[ERRO BIBLIOTECA] {type(erro).__name__}")
        mensagem_erro(
            "Não foi possível consultar sua biblioteca. "
            "Verifique a conexão e tente novamente."
        )
        return None


def _exibir_envio(cliente, usuario_id, disciplinas):
    with st.container(border=True):
        secao(
            "Enviar material",
            "Somente PDF, até 20 MB, sem proteção por senha.",
            icone="upload",
        )

        coluna_disciplina, coluna_arquivo = st.columns([1, 2])

        with coluna_disciplina:
            disciplina = st.selectbox(
                "Disciplina",
                disciplinas,
                key="materiais_disciplina",
            )

        with coluna_arquivo:
            arquivo = st.file_uploader(
                "Arquivo PDF",
                type=["pdf"],
                key="materiais_arquivo",
                help="O arquivo fica privado na sua conta.",
            )

        if arquivo is None:
            st.caption(
                "Selecione um PDF para revisar o conteúdo "
                "antes de salvar."
            )
            return

        try:
            dados = arquivo.getvalue()
            leitor = validar_pdf(arquivo.name, dados)

        except Exception as erro:
            print(f"[ERRO BIBLIOTECA] {type(erro).__name__}")
            mensagem_erro(
                "Não foi possível ler o PDF. Verifique o formato, "
                "o tamanho e a proteção por senha."
            )
            return

        texto = "\n\n".join(
            pagina.extract_text() or ""
            for pagina in leitor.pages
        )

        linha_indicadores([
            {
                "rotulo": "Páginas",
                "valor": len(leitor.pages),
                "icone": "description",
            },
            {
                "rotulo": "Palavras extraídas",
                "valor": len(texto.split()),
                "icone": "text_snippet",
            },
        ])

        if texto.strip():
            with st.expander("Visualizar texto extraído"):
                st.text_area(
                    "Prévia do conteúdo",
                    texto[:10000],
                    height=300,
                    disabled=True,
                    key="materiais_previa",
                )
        else:
            mensagem_atencao(
                "O PDF não possui texto extraível. "
                "Ainda é possível salvá-lo, mas ele não servirá "
                "de base para respostas e exercícios."
            )

        if st.button(
            "Salvar na biblioteca",
            type="primary",
            icon=":material/save:",
            width="stretch",
        ):
            _salvar(cliente, usuario_id, disciplina, arquivo.name, dados)


def _salvar(cliente, usuario_id, disciplina, nome, dados):
    try:
        salvar_material(
            cliente, usuario_id, disciplina, nome, dados
        )

    except Exception as erro:
        print(f"[ERRO BIBLIOTECA] {type(erro).__name__}")
        mensagem_erro(
            "Não foi possível salvar. Verifique a conexão e se "
            "já existe um arquivo com esse nome."
        )

    else:
        st.session_state[CHAVE_AVISO] = (
            f"Material salvo com sucesso: {nome}"
        )
        st.rerun()


def _exibir_material(cliente, usuario_id, material, ler_material):
    chave = material.caminho

    with st.expander(f"📄 {material.name}"):
        st.caption(f"Disciplina: {material.disciplina}")

        if st.button(
            "Consultar conteúdo",
            key=f"ler_{chave}",
            icon=":material/description:",
            width="stretch",
        ):
            _consultar_conteudo(material, ler_material)

        st.divider()
        st.caption(
            "A exclusão é permanente e não pode ser desfeita."
        )

        confirmar = st.checkbox(
            "Confirmar exclusão do PDF",
            key=f"confirmar_{chave}",
        )

        if st.button(
            "Excluir material",
            key=f"excluir_{chave}",
            icon=":material/delete:",
            disabled=not confirmar,
            width="stretch",
        ):
            _excluir(cliente, usuario_id, material)


def _consultar_conteudo(material, ler_material):
    try:
        texto = ler_material(material)

    except Exception as erro:
        print(f"[ERRO BIBLIOTECA] {type(erro).__name__}")
        mensagem_erro("Não foi possível ler o material.")
        return

    if not texto.strip():
        mensagem_atencao(
            "Nenhum texto extraível neste material."
        )
        return

    st.text_area(
        "Conteúdo do material",
        texto[:20000],
        height=300,
        key=f"texto_{material.caminho}",
        disabled=True,
    )


def _excluir(cliente, usuario_id, material):
    if st.session_state.get("conversa_pendente"):
        mensagem_atencao(
            "Salve a conversa pendente antes de excluir materiais."
        )
        return

    try:
        excluir_material(cliente, usuario_id, material)

    except Exception as erro:
        print(f"[ERRO BIBLIOTECA] {type(erro).__name__}")
        mensagem_erro("Não foi possível excluir o material.")

    else:
        st.session_state[CHAVE_AVISO] = (
            f"Material excluído: {material.name}"
        )
        st.rerun()
