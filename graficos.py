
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


def grafico_excedentes(a, b, c, d):
    """Representa os excedentes em um mercado competitivo."""
    from matematica import calcular_excedentes

    resultado = calcular_excedentes(a, b, c, d)

    a, b, c, d = map(float, (a, b, c, d))

    qe = float(resultado["quantidade_equilibrio"])
    pe = float(resultado["preco_equilibrio"])
    ec = float(resultado["excedente_consumidor"])
    ep = float(resultado["excedente_produtor"])

    q = np.linspace(0, min(qe * 2, a / b), 300)
    area = np.linspace(0, qe, 200)

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.plot(q, a - b*q, color=COR_DEMANDA,
            linewidth=2.5, label="Demanda")

    ax.plot(q, c + d*q, color=COR_OFERTA,
            linewidth=2.5, label="Oferta")

    ax.fill_between(
        area, pe, a - b*area,
        color=COR_DEMANDA, alpha=0.22,
        label=f"Excedente do consumidor: {ec:.2f}"
    )

    ax.fill_between(
        area, c + d*area, pe,
        color=COR_OFERTA, alpha=0.22,
        label=f"Excedente do produtor: {ep:.2f}"
    )

    ax.scatter(qe, pe, color=COR_EQUILIBRIO,
               s=90, zorder=5)

    ax.vlines(qe, 0, pe, colors="gray",
              linestyles="dashed")

    ax.hlines(pe, 0, qe, colors="gray",
              linestyles="dashed")

    ax.annotate(
        f"E ({qe:.2f}, {pe:.2f})",
        (qe, pe), xytext=(12, 12),
        textcoords="offset points"
    )

    ax.set_title("Excedentes Econômicos",
                 fontsize=16, fontweight="bold")

    ax.set_xlabel("Quantidade (Q)")
    ax.set_ylabel("Preço (P)")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.2)
    ax.legend()
    fig.tight_layout()

    return fig


def grafico_lucro_marginal(cf, b, c, preco):
    """Representa a decisao de producao pela analise marginal."""
    from matematica import indicadores_custos, numero_economico

    resultado = indicadores_custos(cf, b, c)
    preco = numero_economico(preco)

    if preco < 0:
        raise ValueError("O preco nao pode ser negativo.")

    cf, b, c, preco = map(float, (cf, b, c, preco))

    qo = max(0, (preco - b) / (2*c))
    qm = float(resultado["quantidade_ctme_minimo"])

    qmax = max(qo * 1.5, qm * 2.5, 1)
    qmin = min(qm * 0.1, qo * 0.5) if qo > 0 else qm * 0.1

    q = np.linspace(qmin, qmax, 400)
    cmg = b + 2*c*q
    cvme = b + c*q
    ctme = cf/q + cvme

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.plot(q, cmg, color=COR_OFERTA,
            linewidth=2.5, label="CMg")

    ax.plot(q, ctme, color=COR_DEMANDA,
            linewidth=2.5, label="CTMe")

    ax.plot(q, cvme, color="#ea580c",
            linewidth=2.5, label="CVMe")

    ax.axhline(preco, color="#9333ea",
               linewidth=2, label="Preço = RMg")

    if qo > 0:
        custo_medio = cf/qo + b + c*qo
        lucro = (preco - custo_medio)*qo

        ax.scatter(qo, preco, color=COR_EQUILIBRIO,
                   s=90, zorder=5)

        ax.axvline(qo, color="gray", linestyle="--")

        ax.fill_between(
            [0, qo], preco, custo_medio,
            color="#16a34a" if lucro >= 0 else "#dc2626",
            alpha=0.18,
            label=f"Lucro econômico: R$ {lucro:.2f}"
        )

        ax.annotate(
            f"Q* = {qo:.2f}",
            (qo, preco), xytext=(10, 12),
            textcoords="offset points"
        )

    else:
        ax.text(
            0.03, 0.95,
            f"Produção suspensa: Q* = 0\nPrejuízo: R$ {cf:.2f}",
            transform=ax.transAxes,
            verticalalignment="top"
        )

    ax.set_title("Maximização de Lucro — Análise Marginal",
                 fontsize=15, fontweight="bold")

    ax.set_xlabel("Quantidade produzida (Q)")
    ax.set_ylabel("Preço e custo unitário (R$)")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.2)
    ax.legend()
    fig.tight_layout()

    return fig


def aplicar_tema_grafico(fig, tema="light"):
    """Adapta a apresentacao de uma figura ao tema ativo."""
    from matplotlib.colors import to_hex

    escuro = tema == "dark"

    fundo = "#151E30" if escuro else "#FFFFFF"
    texto = "#F8FAFC" if escuro else "#25202A"
    borda = "#64748B" if escuro else "#8B8592"
    grade = "#64748B" if escuro else "#CBD5E1"

    cores = {
        "#2563eb": "#60A5FA",
        "#dc2626": "#F87171",
        "#16a34a": "#34D399",
        "#ea580c": "#FDBA74",
        "#9333ea": "#C4B5FD",
        "#808080": "#94A3B8",
    } if escuro else {
        "#808080": "#64748B",
    }

    def adaptar_cor(cor):
        return cores.get(to_hex(cor).lower(), cor)

    fig.set_facecolor(fundo)

    for ax in fig.axes:
        ax.set_facecolor(fundo)
        ax.title.set_color(texto)
        ax.xaxis.label.set_color(texto)
        ax.yaxis.label.set_color(texto)
        ax.tick_params(colors=texto)

        for spine in ax.spines.values():
            spine.set_color(borda)

        for anotacao in ax.texts:
            anotacao.set_color(texto)

        for linha in ax.lines:
            linha.set_color(adaptar_cor(linha.get_color()))

        for colecao in ax.collections:
            for obter, definir in (
                (colecao.get_facecolors, colecao.set_facecolors),
                (colecao.get_edgecolors, colecao.set_edgecolors),
            ):
                originais = obter()

                if len(originais):
                    from matplotlib.colors import to_rgba
                    novas = [
                        to_rgba(adaptar_cor(cor), alpha=cor[3])
                        for cor in originais
                    ]
                    definir(novas)

        for linha in ax.get_xgridlines() + ax.get_ygridlines():
            linha.set_color(grade)

        legenda = ax.get_legend()

        if legenda is not None:
            legenda.remove()
            legenda = ax.legend()
            legenda.get_frame().set_facecolor(fundo)
            legenda.get_frame().set_edgecolor(borda)

            for item in legenda.get_texts():
                item.set_color(texto)

    fig.tight_layout()
    return fig
