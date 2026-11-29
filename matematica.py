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