
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


# Configuracoes visuais dos graficos
COR_DEMANDA = "#2563eb"
COR_OFERTA = "#dc2626"
COR_EQUILIBRIO = "#16a34a"


def grafico_oferta_demanda(a, b, c, d):
    """
    Gera um grafico de oferta e demanda.

    Demanda: P = a - bQ
    Oferta: P = c + dQ
    """

    if b <= 0 or d <= 0:
        raise ValueError(
            "Os coeficientes b e d devem ser positivos."
        )

    # Calculo do equilibrio
    q_equilibrio = (a - c) / (b + d)
    p_equilibrio = a - b * q_equilibrio

    if q_equilibrio <= 0 or p_equilibrio <= 0:
        raise ValueError(
            "Nao existe equilibrio economicamente valido."
        )

    # Intervalo de quantidades
    q_max = min(
        q_equilibrio * 2,
        a / b
    )

    q = np.linspace(0, q_max, 300)

    demanda = a - b * q
    oferta = c + d * q

    # Criacao da figura
    fig, ax = plt.subplots(figsize=(9, 6))

    ax.plot(
        q,
        demanda,
        color=COR_DEMANDA,
        linewidth=2.5,
        label="Demanda"
    )

    ax.plot(
        q,
        oferta,
        color=COR_OFERTA,
        linewidth=2.5,
        label="Oferta"
    )

    # Ponto de equilibrio
    ax.scatter(
        q_equilibrio,
        p_equilibrio,
        color=COR_EQUILIBRIO,
        s=90,
        zorder=5,
        label="Equilibrio"
    )

    # Linhas auxiliares
    ax.vlines(
        q_equilibrio,
        0,
        p_equilibrio,
        linestyles="dashed",
        colors="gray"
    )

    ax.hlines(
        p_equilibrio,
        0,
        q_equilibrio,
        linestyles="dashed",
        colors="gray"
    )

    # Identificacao do equilibrio
    ax.annotate(
        f"E ({q_equilibrio:.2f}, {p_equilibrio:.2f})",
        (q_equilibrio, p_equilibrio),
        xytext=(12, 12),
        textcoords="offset points"
    )

    ax.set_title(
        "Equilíbrio de Mercado",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Quantidade (Q)")
    ax.set_ylabel("Preço (P)")

    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)

    ax.grid(alpha=0.2)
    ax.legend()

    fig.tight_layout()

    return fig



def grafico_custos_producao(cf, b, c):
    """
    Gera as curvas de custos de producao.

    Custo total: C(q) = cf + b*q + c*q**2
    """

    if cf <= 0:
        raise ValueError(
            "O custo fixo deve ser positivo."
        )

    if b < 0 or c <= 0:
        raise ValueError(
            "Coeficientes de custo invalidos."
        )

    # Quantidade de custo total medio minimo
    q_minimo = np.sqrt(cf / c)

    # Intervalo de producao
    q = np.linspace(
        q_minimo * 0.1,
        q_minimo * 2.5,
        300
    )

    # Funcoes de custo
    custo_marginal = b + 2 * c * q

    custo_variavel_medio = b + c * q

    custo_fixo_medio = cf / q

    custo_total_medio = (
        custo_fixo_medio
        + custo_variavel_medio
    )

    # Valor minimo do custo total medio
    ctme_minimo = (
        cf / q_minimo
        + b
        + c * q_minimo
    )

    # Criacao da figura
    fig, ax = plt.subplots(figsize=(9, 6))

    ax.plot(
        q,
        custo_marginal,
        color="#dc2626",
        linewidth=2.5,
        label="Custo Marginal (CMg)"
    )

    ax.plot(
        q,
        custo_total_medio,
        color="#2563eb",
        linewidth=2.5,
        label="Custo Total Médio (CTMe)"
    )

    ax.plot(
        q,
        custo_variavel_medio,
        color="#ea580c",
        linewidth=2.5,
        label="Custo Variável Médio (CVMe)"
    )

    ax.plot(
        q,
        custo_fixo_medio,
        color="#9333ea",
        linewidth=2,
        linestyle="--",
        label="Custo Fixo Médio (CFMe)"
    )

    # Ponto de custo total medio minimo
    ax.scatter(
        q_minimo,
        ctme_minimo,
        color=COR_EQUILIBRIO,
        s=90,
        zorder=5,
        label="CTMe mínimo"
    )

    ax.vlines(
        q_minimo,
        0,
        ctme_minimo,
        colors="gray",
        linestyles="dashed"
    )

    ax.hlines(
        ctme_minimo,
        0,
        q_minimo,
        colors="gray",
        linestyles="dashed"
    )

    ax.annotate(
        f"Mínimo ({q_minimo:.2f}, {ctme_minimo:.2f})",
        (q_minimo, ctme_minimo),
        xytext=(12, 12),
        textcoords="offset points"
    )

    ax.set_title(
        "Curvas de Custos de Produção",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Quantidade produzida (Q)")
    ax.set_ylabel("Custo por unidade (R$)")

    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)

    ax.grid(alpha=0.2)
    ax.legend()

    fig.tight_layout()

    return fig



def grafico_maximizacao_lucro(cf, b, c, preco):
    """
    Gera o grafico de maximizacao de lucro
    em concorrencia perfeita.

    C(q) = cf + b*q + c*q**2
    R(q) = preco*q
    """

    if cf < 0 or b < 0 or c <= 0 or preco < 0:
        raise ValueError(
            "Parametros economicos invalidos."
        )

    # Quantidade otima de producao
    q_otimo = max(0, (preco - b) / (2 * c))

    # Intervalo de producao
    q_maximo = max(q_otimo * 2, 10)

    q = np.linspace(0, q_maximo, 400)

    # Funcoes economicas
    receita = preco * q

    custo = cf + b * q + c * q**2

    lucro = receita - custo

    # Resultados no ponto otimo
    receita_otima = preco * q_otimo

    custo_otimo = (
        cf
        + b * q_otimo
        + c * q_otimo**2
    )

    lucro_maximo = receita_otima - custo_otimo

    # Criacao da figura
    fig, ax = plt.subplots(figsize=(9, 6))

    ax.plot(
        q,
        receita,
        color="#2563eb",
        linewidth=2.5,
        label="Receita Total (RT)"
    )

    ax.plot(
        q,
        custo,
        color="#dc2626",
        linewidth=2.5,
        label="Custo Total (CT)"
    )

    ax.plot(
        q,
        lucro,
        color="#16a34a",
        linewidth=2.5,
        label="Lucro Econômico"
    )

    # Regiao de lucro positivo
    ax.fill_between(
        q,
        receita,
        custo,
        where=(receita > custo),
        color="#16a34a",
        alpha=0.12,
        interpolate=True,
        label="Região de lucro positivo"
    )

    # Quantidade otima
    ax.axvline(
        q_otimo,
        color="gray",
        linestyle="--",
        label=f"Quantidade ótima: {q_otimo:.2f}"
    )

    # Linha de lucro zero
    ax.axhline(
        0,
        color="gray",
        linewidth=1
    )

    # Ponto de lucro maximo
    ax.scatter(
        q_otimo,
        lucro_maximo,
        color=COR_EQUILIBRIO,
        s=90,
        zorder=5
    )

    ax.annotate(
        f"Lucro máximo: R$ {lucro_maximo:.2f}",
        (q_otimo, lucro_maximo),
        xytext=(10, 15),
        textcoords="offset points"
    )

    ax.set_title(
        "Maximização de Lucro",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Quantidade produzida (Q)")
    ax.set_ylabel("Valor monetário (R$)")

    ax.set_xlim(left=0)

    ax.grid(alpha=0.2)
    ax.legend()

    fig.tight_layout()

    return fig
