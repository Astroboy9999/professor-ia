
import sympy as sp

from matematica import maximizar_lucro, q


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


# Ferramentas autorizadas para uso pela IA
FERRAMENTAS = [
    maximizar_lucro_firma
]
