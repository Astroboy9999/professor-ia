import re


# Protege codigo, URLs e caminhos UNC.
_PROTEGIDO = re.compile(
    r"(```.*?```|~~~.*?~~~|`+[^`\n]+`+"
    r"|https?://[^\s<>]+"
    r"|\\\\[A-Za-z0-9_.-]+\\[^\s]+)",
    re.DOTALL
)

# Valores monetarios nao devem iniciar formulas.
_MOEDA = re.compile(
    r"(?<!\\)(?:R|US|CA|AU|NZ|HK|S)\$(?=\s*\d)"
)

_AMBIENTE = (
    r"\\begin\{(?P<ambiente>"
    r"align\*?|aligned|equation\*?|gather\*?|"
    r"cases|matrix|pmatrix|bmatrix"
    r")\}.*?\\end\{(?P=ambiente)\}"
)

_MATEMATICA = re.compile(
    r"(?P<bloco>\\\[.+?\\\]|(?<!\\)\$\$.+?\$\$)"
    r"|(?P<linha>\\\(.+?\\\))"
    r"|(?P<amb>" + _AMBIENTE + r")"
    r"|(?P<cifrao>(?<![\\$])\$(?!\$)"
    r"(?:[^$\\\n]|\\.)+?(?<!\\)\$(?!\$|\d))",
    re.DOTALL
)

_COMANDOS = (
    "frac|dfrac|tfrac|sqrt|alpha|beta|gamma|delta|"
    "theta|lambda|mu|sigma|pi|rho|epsilon|"
    "cdot|times|div|leq|geq|neq|approx|"
    "sum|prod|int|lim|partial|infty|"
    "left|right|text|mathrm|mathbf|"
    "ln|log|exp|sin|cos|tan|begin|end"
)

_BARRAS = re.compile(
    r"(?<!\\)\\\\(?=(?:" + _COMANDOS + r")\b)"
)


def _normalizar_formula(formula):
    # Preserva quebras de linha em ambientes matematicos.
    if r"\begin{" in formula:
        return formula.strip()

    return _BARRAS.sub(lambda _: "\\", formula).strip()


def _parece_formula(conteudo):
    conteudo = conteudo.strip()

    return bool(
        re.search(r"[=^_{}+*/<>\\]", conteudo)
        or re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", conteudo)
        or re.fullmatch(r"-?\d+(?:[.,]\d+)?", conteudo)
    )


def _normalizar_trecho(trecho):
    trecho = _MOEDA.sub(
        lambda m: m.group(0).replace("$", r"\$"),
        trecho
    )

    partes = []
    ultimo = 0

    for achado in _MATEMATICA.finditer(trecho):
        inicio, fim = achado.span()
        original = achado.group(0)
        partes.append(trecho[ultimo:inicio])

        if achado.group("cifrao"):
            conteudo = original[1:-1]

            if (
                conteudo != conteudo.strip()
                and not _parece_formula(conteudo)
            ):
                partes.append(original)
            else:
                partes.append(
                    "$" + _normalizar_formula(conteudo) + "$"
                )

        elif achado.group("linha"):
            partes.append(
                "$" + _normalizar_formula(original[2:-2]) + "$"
            )

        else:
            conteudo = (
                original if achado.group("amb")
                else original[2:-2]
            )

            conteudo = _normalizar_formula(conteudo)

            antes = "".join(partes)
            depois = trecho[fim:]

            # Ajusta apenas as bordas do bloco matematico.
            antes = antes.rstrip(" \t")
            depois_sem_espacos = depois.lstrip(" \t")
            fim += len(depois) - len(depois_sem_espacos)

            prefixo = (
                "\n" * max(
                    0, 2 - (len(antes) - len(antes.rstrip("\n")))
                )
                if antes else ""
            )

            sufixo = "\n" * max(
                0,
                2 - (
                    len(depois_sem_espacos)
                    - len(depois_sem_espacos.lstrip("\n"))
                )
            )

            partes = [
                antes,
                prefixo,
                "$$\n",
                conteudo,
                "\n$$",
                sufixo
            ]

        ultimo = fim

    partes.append(trecho[ultimo:])
    return "".join(partes)


def normalizar_latex(texto):
    """Normaliza delimitadores matematicos para o Streamlit."""

    if not isinstance(texto, str) or not texto:
        return texto

    return "".join(
        trecho if _PROTEGIDO.fullmatch(trecho)
        else _normalizar_trecho(trecho)
        for trecho in _PROTEGIDO.split(texto)
    )
