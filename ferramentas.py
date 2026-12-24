
import sympy as sp

from matematica import maximizar_lucro, q

from graficos import (
    grafico_oferta_demanda,
    grafico_custos_producao,
    grafico_maximizacao_lucro
)


def maximizar_lucro_firma(
    custo_fixo: float,
    coeficiente_linear: float,
    coeficiente_quadratico: float,
    preco: float
) -> dict:
    """
    Calcula a quantidade ótima de produção e o lucro
    de uma firma em concorrência perfeita.

    A função de custo total possui o formato:
    C(q) = a + b*q + c*q²

    Args:
        custo_fixo: Custo fixo da empresa.
        coeficiente_linear: Coeficiente de q.
        coeficiente_quadratico: Coeficiente de q².
        preco: Preço unitário de mercado.

    Returns:
        Resultados da maximização do lucro.
    """
    print("[SYMPY] Ferramenta maximizar_lucro_firma executada!", flush=True)
    valores = [
        custo_fixo,
        coeficiente_linear,
        coeficiente_quadratico,
        preco
    ]

    if not all(sp.sympify(v).is_finite is True for v in valores):
        raise ValueError("Os valores devem ser finitos.")

    if custo_fixo < 0:
        raise ValueError("O custo fixo não pode ser negativo.")

    if coeficiente_linear < 0:
        raise ValueError("O coeficiente linear não pode ser negativo.")

    if coeficiente_quadratico <= 0:
        raise ValueError(
            "O coeficiente quadrático deve ser positivo."
        )

    if preco < 0:
        raise ValueError("O preço não pode ser negativo.")

    a, b, c, p = [
        sp.Rational(str(v)) for v in valores
    ]

    custo_total = a + b*q + c*q**2

    resultado = maximizar_lucro(
        custo_total,
        p
    )

    return {
        "funcao_custo_total": str(custo_total),
        "preco": str(p),
        "resultados": {
            chave: str(valor)
            for chave, valor in resultado.items()
        }
    }


# Ferramentas graficas


def gerar_grafico_oferta_demanda(
    a: float,
    b: float,
    c: float,
    d: float
) -> dict:
    """
    Solicita um grafico de equilibrio de mercado.

    Demanda inversa: P = a - b*Q
    Oferta inversa: P = c + d*Q

    Args:
        a: Intercepto da demanda.
        b: Coeficiente positivo da demanda.
        c: Intercepto da oferta.
        d: Coeficiente positivo da oferta.
    """
    return {
        "tipo": "oferta_demanda",
        "parametros": {
            "a": a,
            "b": b,
            "c": c,
            "d": d
        }
    }


def gerar_grafico_custos(
    custo_fixo: float,
    coeficiente_linear: float,
    coeficiente_quadratico: float
) -> dict:
    """
    Solicita um grafico das curvas de custos.

    Funcao de custo total:
    C(q) = a + b*q + c*q**2

    Args:
        custo_fixo: Custo fixo da empresa.
        coeficiente_linear: Coeficiente de q.
        coeficiente_quadratico: Coeficiente de q ao quadrado.
    """
    return {
        "tipo": "custos",
        "parametros": {
            "cf": custo_fixo,
            "b": coeficiente_linear,
            "c": coeficiente_quadratico
        }
    }


def gerar_grafico_lucro(
    custo_fixo: float,
    coeficiente_linear: float,
    coeficiente_quadratico: float,
    preco: float
) -> dict:
    """
    Solicita um grafico de maximizacao de lucro
    em concorrencia perfeita.

    Args:
        custo_fixo: Custo fixo da empresa.
        coeficiente_linear: Coeficiente de q.
        coeficiente_quadratico: Coeficiente de q ao quadrado.
        preco: Preco unitario de mercado.
    """
    return {
        "tipo": "lucro",
        "parametros": {
            "cf": custo_fixo,
            "b": coeficiente_linear,
            "c": coeficiente_quadratico,
            "preco": preco
        }
    }

# Ferramentas autorizadas para uso pela IA
# Ferramentas autorizadas para uso pela IA
FERRAMENTAS = [
    maximizar_lucro_firma,
    gerar_grafico_oferta_demanda,
    gerar_grafico_custos,
    gerar_grafico_lucro
]


from matematica import (
    equilibrio_mercado,
    calcular_excedentes,
    indicadores_custos
)


def calcular_equilibrio_mercado(
    a: float, b: float, c: float, d: float
) -> dict:
    """
    Calcula o equilibrio competitivo de mercado.

    Demanda inversa: P = a - b*Q
    Oferta inversa: P = c + d*Q
    """
    resultado = equilibrio_mercado(a, b, c, d)

    return {
        chave: str(valor)
        for chave, valor in resultado.items()
    }


def calcular_excedentes_mercado(
    a: float, b: float, c: float, d: float
) -> dict:
    """
    Calcula os excedentes do consumidor, produtor e total.

    Demanda inversa: P = a - b*Q
    Oferta inversa: P = c + d*Q
    """
    resultado = calcular_excedentes(a, b, c, d)

    return {
        chave: str(valor)
        for chave, valor in resultado.items()
    }


def calcular_indicadores_custos(
    custo_fixo: float,
    coeficiente_linear: float,
    coeficiente_quadratico: float
) -> dict:
    """
    Calcula custos marginais, medios e variaveis,
    custo medio minimo e limite de suspensao.

    CT(q) = custo_fixo + coeficiente_linear*q
            + coeficiente_quadratico*q**2
    """
    resultado = indicadores_custos(
        custo_fixo,
        coeficiente_linear,
        coeficiente_quadratico
    )

    return {
        chave: str(valor)
        for chave, valor in resultado.items()
    }


FERRAMENTAS.extend([
    calcular_equilibrio_mercado,
    calcular_excedentes_mercado,
    calcular_indicadores_custos
])


def gerar_grafico_excedentes(
    a: float, b: float, c: float, d: float
) -> dict:
    """
    Solicita um grafico dos excedentes do consumidor
    e do produtor.

    Demanda inversa: P = a - b*Q
    Oferta inversa: P = c + d*Q
    """
    calcular_excedentes(a, b, c, d)

    return {
        "tipo": "excedentes",
        "parametros": {
            "a": a,
            "b": b,
            "c": c,
            "d": d
        }
    }


def gerar_grafico_lucro_marginal(
    custo_fixo: float,
    coeficiente_linear: float,
    coeficiente_quadratico: float,
    preco: float
) -> dict:
    """
    Solicita um grafico de maximizacao de lucro
    com preco, CMg, CTMe e CVMe.

    CT(q) = custo_fixo + coeficiente_linear*q
            + coeficiente_quadratico*q**2
    """
    from matematica import numero_economico

    indicadores_custos(
        custo_fixo,
        coeficiente_linear,
        coeficiente_quadratico
    )

    if numero_economico(preco) < 0:
        raise ValueError("Preco invalido.")

    return {
        "tipo": "lucro_marginal",
        "parametros": {
            "cf": custo_fixo,
            "b": coeficiente_linear,
            "c": coeficiente_quadratico,
            "preco": preco
        }
    }


FERRAMENTAS.extend([
    gerar_grafico_excedentes,
    gerar_grafico_lucro_marginal
])
