
from pathlib import Path
from pypdf import PdfReader

PASTA = Path(__file__).resolve().parent / "materiais"


def listar_materiais(disciplina):
    pasta_disciplina = PASTA / disciplina

    if not pasta_disciplina.exists():
        return []

    return sorted(pasta_disciplina.glob("*.pdf"))


def ler_material(caminho):
    leitor = PdfReader(str(caminho))
    textos = []

    for numero, pagina in enumerate(leitor.pages, start=1):
        texto = pagina.extract_text() or ""

        if texto.strip():
            textos.append(
                f"[Pagina {numero}]\n{texto}"
            )

    return "\n\n".join(textos)
