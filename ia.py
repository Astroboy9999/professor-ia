
import streamlit as st
from google import genai


def criar_cliente():
    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )


def gerar_resposta(pergunta, contexto=""):
    cliente = criar_cliente()

    prompt = f"""
    Você é um professor universitário especializado
    em Ciências Econômicas.

    Suas especialidades incluem:

    - Microeconomia
    - Macroeconomia
    - Estatística
    - Econometria
    - Matemática aplicada à Economia
    - História Econômica
    - Mercado Financeiro

    Diretrizes de ensino:

    1. Explique os conceitos de forma didática.
    2. Apresente exemplos práticos.
    3. Demonstre os cálculos passo a passo.
    4. Explique o significado das variáveis.
    5. Utilize linguagem acadêmica acessível.
    6. Não invente informações ou referências.
    7. Priorize os materiais fornecidos pelo aluno.
    8. Informe quando o material não for suficiente.
    9. Diferencie o conteúdo do material de
       conhecimentos complementares.

    Material de referência:

    {contexto}

    Pergunta do aluno:

    {pergunta}
    """

    resposta = cliente.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    return resposta.text
