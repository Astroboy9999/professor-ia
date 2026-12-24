import re


# Trechos que nunca devem ser alterados (blocos e codigo em linha)
_CODIGO = re.compile(
    r"(```.*?```|~~~.*?~~~|`[^`\n]*`)",
    re.DOTALL
)

# Trechos matematicos ja delimitados, no formato aceito pelo Streamlit
_MATEMATICA = re.compile(
    r"\$\$.+?\$\$|\$(?!\s)(?:[^$\\]|\\.)+?(?<!\s)\$(?!\d)",
    re.DOTALL
)

# Ambientes LaTeX como align, equation e cases
_AMBIENTE = re.compile(
    r"\\begin\{(?P<ambiente>[A-Za-z*]+)\}"
    r".*?"
    r"\\end\{(?P=ambiente)\}",
    re.DOTALL
)


def normalizar_latex(texto):
    r"""Ajusta a matematica do texto ao formato lido por st.markdown.

    O st.markdown entende apenas $...$ (em linha) e $$...$$ (em bloco,
    cada delimitador em linha propria). Delimitadores \(...\), \[...\]
    e ambientes soltos chegam crus do modelo e nao sao renderizados.
    """

    if not isinstance(texto, str) or not texto:
        return texto

    partes = []

    for trecho in _CODIGO.split(texto):
        if _CODIGO.fullmatch(trecho):
            partes.append(trecho)
        else:
            partes.append(_normalizar_trecho(trecho))

    return "".join(partes)


def _normalizar_trecho(trecho):

    trecho = re.sub(
        r"\\\[(.+?)\\\]",
        lambda achado: "$$" + achado.group(1).strip() + "$$",
        trecho,
        flags=re.DOTALL
    )

    trecho = re.sub(
        r"\\\((.+?)\\\)",
        lambda achado: "$" + achado.group(1).strip() + "$",
        trecho,
        flags=re.DOTALL
    )

    trecho = _envolver_ambientes(trecho)
    trecho = _blocos_em_linhas_proprias(trecho)
    trecho = _ajustar_texto_comum(trecho)

    return trecho


def _blocos_em_linhas_proprias(trecho):

    def formatar(achado):
        return "\n\n$$\n" + achado.group(1).strip() + "\n$$\n\n"

    trecho = re.sub(
        r"[ \t]*\$\$(.+?)\$\$[ \t]*",
        formatar,
        trecho,
        flags=re.DOTALL
    )

    return re.sub(r"\n{3,}", "\n\n", trecho)


def _envolver_ambientes(trecho):

    return _fora_da_matematica(
        trecho,
        lambda texto: _AMBIENTE.sub(
            lambda achado: "$$" + achado.group(0) + "$$",
            texto
        )
    )


def _ajustar_texto_comum(trecho):

    def ajustar(texto):

        # Valores monetarios como R$ 50 nao podem virar delimitador
        texto = re.sub(r"(?<=[A-Za-z])\$", r"\\$", texto)

        # Barras duplicadas em comandos como \\frac
        return re.sub(r"\\\\(?=[A-Za-z])", r"\\", texto)

    return _fora_da_matematica(trecho, ajustar)


def _fora_da_matematica(trecho, transformar):

    partes = []
    ultimo = 0

    for achado in _MATEMATICA.finditer(trecho):
        partes.append(transformar(trecho[ultimo:achado.start()]))
        partes.append(achado.group(0))
        ultimo = achado.end()

    partes.append(transformar(trecho[ultimo:]))

    return "".join(partes)
