
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Configuracoes do sistema RAG
TAMANHO_FRAGMENTO = 1500
SOBREPOSICAO = 200
TOTAL_FRAGMENTOS = 5


def dividir_material(texto, nome_material=""):
    fragmentos = []

    partes = re.split(r"\[Pagina (\d+)\]", texto)

    for indice in range(1, len(partes), 2):
        pagina = int(partes[indice])
        conteudo = partes[indice + 1].strip()

        if not conteudo:
            continue

        inicio = 0

        while inicio < len(conteudo):
            fim = inicio + TAMANHO_FRAGMENTO

            trecho = conteudo[inicio:fim].strip()

            if trecho:
                fragmentos.append({
                    "material": nome_material,
                    "pagina": pagina,
                    "texto": trecho
                })

            if fim >= len(conteudo):
                break

            inicio = fim - SOBREPOSICAO

    return fragmentos



# Recuperacao dos fragmentos mais relevantes
def recuperar_fragmentos(
    pergunta,
    fragmentos,
    quantidade=TOTAL_FRAGMENTOS
):
    if not fragmentos or not pergunta.strip():
        return []

    if quantidade <= 0:
        return []

    textos = [
        fragmento["texto"]
        for fragmento in fragmentos
    ]

    vetorizador = TfidfVectorizer(
        lowercase=True,
        strip_accents="unicode",
        ngram_range=(1, 2)
    )

    try:
        matriz = vetorizador.fit_transform(textos)
    except ValueError:
        return []

    vetor_pergunta = vetorizador.transform(
        [pergunta]
    )

    similaridades = cosine_similarity(
        vetor_pergunta,
        matriz
    ).flatten()

    indices = similaridades.argsort()[::-1]

    resultados = []

    for indice in indices:
        pontuacao = float(similaridades[indice])

        if pontuacao <= 0:
            continue

        fragmento = fragmentos[indice].copy()
        fragmento["similaridade"] = pontuacao

        resultados.append(fragmento)

        if len(resultados) >= quantidade:
            break

    return resultados

# Montagem do contexto recuperado
def montar_contexto_rag(fragmentos):
    if not fragmentos:
        return ""

    blocos = []

    for fragmento in fragmentos:
        material = fragmento["material"]
        pagina = fragmento["pagina"]
        texto = fragmento["texto"]

        bloco = (
            f"[Material: {material}]\n"
            f"[Pagina {pagina}]\n"
            f"{texto}"
        )

        blocos.append(bloco)

    return "\n\n".join(blocos)
