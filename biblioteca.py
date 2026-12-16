
from pathlib import PurePosixPath
from io import BytesIO
from dataclasses import dataclass
import unicodedata

from pypdf import PdfReader


BUCKET = "materiais-privados"
LIMITE_BYTES = 20 * 1024 * 1024


@dataclass(frozen=True)
class Material:
    name: str
    disciplina: str
    caminho: str

    def __str__(self):
        return self.name


def validar_segmento(valor):
    valor = unicodedata.normalize("NFC", str(valor)).strip()

    if (
        not valor
        or valor in (".", "..")
        or "/" in valor
        or "\\" in valor
        or any(ord(c) < 32 for c in valor)
    ):
        raise ValueError("Nome de arquivo ou pasta inválido.")

    return valor


def pasta_usuario(usuario_id, disciplina):
    usuario_id = validar_segmento(usuario_id)
    disciplina = validar_segmento(disciplina)

    return f"{usuario_id}/{disciplina}"


def validar_pdf(nome, dados):
    nome = validar_segmento(nome)

    if not nome.lower().endswith(".pdf"):
        raise ValueError("Somente arquivos PDF são permitidos.")

    if not dados:
        raise ValueError("O arquivo está vazio.")

    if len(dados) > LIMITE_BYTES:
        raise ValueError("O PDF excede o limite de 20 MB.")

    if not dados.startswith(b"%PDF-"):
        raise ValueError("O arquivo não possui um cabeçalho PDF válido.")

    leitor = PdfReader(BytesIO(dados))

    if leitor.is_encrypted:
        raise ValueError("PDFs protegidos por senha não são permitidos.")

    if len(leitor.pages) == 0:
        raise ValueError("O PDF não possui páginas.")

    return leitor


def salvar_material(cliente, usuario_id, disciplina, nome, dados):
    nome = validar_segmento(nome)
    validar_pdf(nome, dados)

    pasta = pasta_usuario(usuario_id, disciplina)
    caminho = f"{pasta}/{nome}"

    cliente.storage.from_(BUCKET).upload(
        path=caminho,
        file=dados,
        file_options={
            "content-type": "application/pdf",
            "upsert": "false"
        }
    )

    return Material(
        name=nome,
        disciplina=disciplina,
        caminho=caminho
    )


def listar_materiais(cliente, usuario_id, disciplina):
    pasta = pasta_usuario(usuario_id, disciplina)
    storage = cliente.storage.from_(BUCKET)

    materiais = []
    limite = 100
    offset = 0

    while True:
        registros = storage.list(
            pasta,
            {
                "limit": limite,
                "offset": offset,
                "sortBy": {
                    "column": "name",
                    "order": "asc"
                }
            }
        )

        for registro in registros:
            nome = registro.get("name", "")

            if (
                registro.get("id")
                and nome.lower().endswith(".pdf")
            ):
                materiais.append(
                    Material(
                        name=nome,
                        disciplina=disciplina,
                        caminho=f"{pasta}/{nome}"
                    )
                )

        if len(registros) < limite:
            break

        offset += limite

    return sorted(
        materiais,
        key=lambda material: material.name.lower()
    )


def listar_todos_materiais(cliente, usuario_id, disciplinas):
    materiais = []

    for disciplina in disciplinas:
        materiais.extend(
            listar_materiais(
                cliente,
                usuario_id,
                disciplina
            )
        )

    return materiais


def validar_acesso(usuario_id, material):
    caminho_esperado = (
        f"{pasta_usuario(usuario_id, material.disciplina)}"
        f"/{validar_segmento(material.name)}"
    )

    if material.caminho != caminho_esperado:
        raise PermissionError("Acesso ao material não permitido.")


def baixar_material(cliente, usuario_id, material):
    validar_acesso(usuario_id, material)

    return cliente.storage.from_(BUCKET).download(
        material.caminho
    )


def ler_material(cliente, usuario_id, material):
    dados = baixar_material(
        cliente,
        usuario_id,
        material
    )

    leitor = validar_pdf(material.name, dados)
    textos = []

    for numero, pagina in enumerate(leitor.pages, start=1):
        texto = pagina.extract_text() or ""

        if texto.strip():
            textos.append(
                f"[Pagina {numero}]\n{texto}"
            )

    return "\n\n".join(textos)


def excluir_material(cliente, usuario_id, material):
    validar_acesso(usuario_id, material)

    return cliente.storage.from_(BUCKET).remove(
        [material.caminho]
    )