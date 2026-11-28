
import streamlit as st
from pypdf import PdfReader
from pathlib import Path
from io import BytesIO

st.set_page_config(
    page_title="Professor IA",
    page_icon="🎓",
    layout="wide"
)

# Configuração da biblioteca
PASTA = Path(__file__).resolve().parent / "materiais"
PASTA.mkdir(exist_ok=True)

DISCIPLINAS = [
    "Microeconomia",
    "Macroeconomia",
    "Estatística",
    "Econometria",
    "Matemática",
    "Mercado Financeiro",
    "Outras"
]

materiais = sorted(PASTA.glob("*/*.pdf"))

# Menu lateral
st.sidebar.title("🎓 Professor IA")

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

    disciplinas_ativas = {
        arquivo.parent.name for arquivo in materiais
    }

    col1.metric("Disciplinas", len(disciplinas_ativas))
    col2.metric("Materiais", len(materiais))
    col3.metric("Exercícios", 0)

    st.divider()

    st.subheader("O que vamos estudar hoje?")

    disciplina = st.selectbox(
        "Selecione uma disciplina",
        DISCIPLINAS
    )

    if st.button("Iniciar estudos"):
        st.success(f"Disciplina selecionada: {disciplina}")

# Biblioteca
elif pagina == "Meus materiais":
    st.title("📚 Minha biblioteca")

    st.subheader("Adicionar novo material")

    disciplina = st.selectbox(
        "Disciplina",
        DISCIPLINAS
    )

    arquivo = st.file_uploader(
        "Envie seu material em PDF",
        type=["pdf"]
    )

    if arquivo is not None:
        try:
            leitor = PdfReader(BytesIO(arquivo.getvalue()))

            textos = [
                pagina_pdf.extract_text() or ""
                for pagina_pdf in leitor.pages
            ]

            texto = "\n\n".join(textos)

            col1, col2 = st.columns(2)

            col1.metric("Páginas", len(leitor.pages))
            col2.metric("Palavras extraídas", len(texto.split()))

            if texto.strip():
                st.success("Conteúdo extraído com sucesso!")

                with st.expander("Visualizar texto extraído"):
                    st.text_area(
                        "Prévia do conteúdo",
                        texto[:10000],
                        height=300,
                        disabled=True
                    )
            else:
                st.warning(
                    "O PDF não possui texto extraível. "
                    "Pode ser um documento digitalizado."
                )

            if st.button("Salvar na biblioteca"):
                destino = PASTA / disciplina
                destino.mkdir(exist_ok=True)

                nome = Path(arquivo.name).name
                caminho = destino / nome

                if caminho.exists():
                    st.warning("Já existe um material com esse nome.")
                else:
                    caminho.write_bytes(arquivo.getvalue())
                    st.success("Material salvo com sucesso!")

        except Exception as erro:
            st.error(f"Não foi possível ler o PDF: {erro}")

    st.divider()
    st.subheader("Materiais cadastrados")

    materiais = sorted(PASTA.glob("*/*.pdf"))

    if not materiais:
        st.info("Sua biblioteca ainda está vazia.")

    for material in materiais:
        with st.expander(
            f"📄 {material.name} — {material.parent.name}"
        ):
            try:
                leitor = PdfReader(str(material))

                st.write(f"Páginas: {len(leitor.pages)}")
                st.write(f"Disciplina: {material.parent.name}")

                if st.button(
                    "Consultar conteúdo",
                    key=f"ler_{material}"
                ):
                    texto = "\n\n".join(
                        p.extract_text() or ""
                        for p in leitor.pages
                    )

                    if texto.strip():
                        st.text_area(
                            "Conteúdo do material",
                            texto[:20000],
                            height=300,
                            key=f"texto_{material}"
                        )
                    else:
                        st.warning("Nenhum texto extraível.")

            except Exception as erro:
                st.error(f"Erro ao ler material: {erro}")

# Sala de aula
elif pagina == "Sala de aula":
    st.title("🧠 Sala de aula")
    st.info("A inteligência artificial será integrada na próxima etapa.")

# Exercícios
elif pagina == "Exercícios":
    st.title("📝 Exercícios")
    st.info("Aqui serão gerados exercícios personalizados.")

# Revisão
elif pagina == "Revisão inteligente":
    st.title("🔄 Revisão inteligente")
    st.info("Aqui você poderá revisar suas dificuldades.")

# Desempenho
elif pagina == "Meu desempenho":
    st.title("📊 Meu desempenho")
    st.info("Aqui você acompanhará sua evolução.")
