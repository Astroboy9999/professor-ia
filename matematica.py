import sympy as sp


# Variáveis matemáticas e econômicas
q, Q, P = sp.symbols("q Q P")
x, y, z = sp.symbols("x y z")
K, L = sp.symbols("K L")


# Derivadas simples
def derivar(expressao, variavel, ordem=1):
    return sp.diff(expressao, variavel, ordem)


# Derivadas parciais
def derivada_parcial(expressao, variavel, ordem=1):
    return sp.diff(expressao, variavel, ordem)


# Integrais indefinidas
def integrar(expressao, variavel):
    return sp.integrate(expressao, variavel)


# Integrais definidas
def integral_definida(expressao, variavel, inferior, superior):
    return sp.integrate(
        expressao,
        (variavel, inferior, superior)
    )


# Resolução de equações
def resolver_equacao(equacao, variavel):
    return sp.solve(equacao, variavel)


# Simplificação de expressões
def simplificar(expressao):
    return sp.simplify(expressao)


# Substituição de valores
def calcular_valor(expressao, variavel, valor):
    return expressao.subs(variavel, valor)


# Conversão para LaTeX
def converter_latex(expressao):
    return sp.latex(expressao)
# Otimizacao do lucro em concorrencia perfeita
# Para funcoes de custo quadraticas convexas
def maximizar_lucro(custo_total, preco, variavel=q):

    custo_total = sp.sympify(custo_total)
    preco = sp.sympify(preco)

    polinomio = sp.Poly(custo_total, variavel)

    if polinomio.degree() != 2:
        raise ValueError(
            "A funcao de custo deve ser quadratica."
        )

    if custo_total.free_symbols - {variavel}:
        raise ValueError(
            "A funcao deve possuir coeficientes numericos."
        )

    if preco.is_nonnegative is not True:
        raise ValueError("Preco invalido.")

    if polinomio.nth(2).is_positive is not True:
        raise ValueError(
            "O custo deve ser estritamente convexo."
        )

    receita_total = preco * variavel

    lucro = receita_total - custo_total

    custo_marginal = sp.diff(
        custo_total, variavel
    )

    receita_marginal = sp.diff(
        receita_total, variavel
    )

    candidatos = sp.solve(
        sp.diff(lucro, variavel),
        variavel
    )

    # Inclui a possibilidade de nao produzir
    quantidades = [sp.Integer(0)]

    for candidato in candidatos:
        if candidato.is_real and candidato.is_nonnegative:
            quantidades.append(candidato)

    quantidade_otima = max(
        quantidades,
        key=lambda valor: lucro.subs(variavel, valor)
    )

    return {
        "quantidade_otima": quantidade_otima,
        "receita_total": receita_total.subs(
            variavel, quantidade_otima
        ),
        "custo_total": custo_total.subs(
            variavel, quantidade_otima
        ),
        "lucro_maximo": lucro.subs(
            variavel, quantidade_otima
        ),
        "custo_marginal": custo_marginal,
        "receita_marginal": receita_marginal,
        "funcao_lucro": lucro,
        "decisao": (
            "Produzir"
            if quantidade_otima > 0
            else "Suspender a producao"
        )
    }

def numero_economico(valor):
    """Converte um numero finito em valor exato."""
    if isinstance(valor, bool):
        raise ValueError("Valor numerico invalido.")

    try:
        numero = sp.Rational(str(valor))
    except (ValueError, TypeError, ZeroDivisionError):
        raise ValueError("Valor numerico invalido.") from None

    if numero.is_finite is not True:
        raise ValueError("O valor deve ser finito.")

    return numero


def equilibrio_mercado(a, b, c, d):
    """Equilibrio com demanda e oferta inversas lineares."""
    a, b, c, d = map(numero_economico, (a, b, c, d))

    if a <= 0 or b <= 0 or c < 0 or d <= 0:
        raise ValueError("Parametros de mercado invalidos.")

    quantidade = (a - c) / (b + d)
    preco = a - b * quantidade

    if quantidade <= 0 or preco <= 0:
        raise ValueError("Nao existe equilibrio interior positivo.")

    return {
        "quantidade_equilibrio": quantidade,
        "preco_equilibrio": preco
    }


def calcular_excedentes(a, b, c, d):
    """Excedentes em um mercado competitivo linear."""
    a, b, c, d = map(numero_economico, (a, b, c, d))

    resultado = equilibrio_mercado(a, b, c, d)

    quantidade = resultado["quantidade_equilibrio"]
    preco = resultado["preco_equilibrio"]

    consumidor = (a - preco) * quantidade / 2
    produtor = (preco - c) * quantidade / 2

    return {
        **resultado,
        "excedente_consumidor": consumidor,
        "excedente_produtor": produtor,
        "excedente_total": consumidor + produtor
    }


def indicadores_custos(cf, b, c):
    """Indicadores para uma funcao de custo quadratica."""
    cf, b, c = map(numero_economico, (cf, b, c))

    if cf <= 0 or b < 0 or c <= 0:
        raise ValueError("Parametros de custo invalidos.")

    quantidade_minima = sp.sqrt(cf / c)

    return {
        "custo_total": cf + b*q + c*q**2,
        "custo_fixo": cf,
        "custo_variavel": b*q + c*q**2,
        "custo_marginal": b + 2*c*q,
        "custo_fixo_medio": cf/q,
        "custo_variavel_medio": b + c*q,
        "custo_total_medio": cf/q + b + c*q,
        "quantidade_ctme_minimo": quantidade_minima,
        "ctme_minimo": b + 2*sp.sqrt(cf*c),
        "preco_limite_suspensao": b
    }
