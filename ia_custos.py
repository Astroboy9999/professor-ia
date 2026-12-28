"""Estimativas financeiras de consumo de IA em USD."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

MILHAO = Decimal("1000000")


@dataclass(frozen=True)
class TarifaModelo:

    entrada: Decimal
    saida: Decimal
    cache_leitura: Optional[Decimal] = None
    cache_criacao: Optional[Decimal] = None

    def __post_init__(self):

        for campo in (
            "entrada",
            "saida",
            "cache_leitura",
            "cache_criacao"
        ):
            valor = getattr(self, campo)

            if valor is None:
                if campo in ("entrada", "saida"):
                    raise ValueError("Tarifa obrigatoria.")
                continue

            valor = Decimal(str(valor))

            if not valor.is_finite() or valor < 0:
                raise ValueError("Tarifa invalida.")

            object.__setattr__(self, campo, valor)


def estimar_chamada(chamada, tarifa):

    if tarifa is None:
        return None

    if chamada.status != "sucesso":
        return None

    uso = chamada.uso
    provedor = chamada.provedor

    if provedor not in ("gemini", "openai", "claude"):
        return None

    entrada = uso.entrada
    saida = uso.saida
    leitura = uso.cache
    criacao = 0

    if provedor == "claude":
        criacao = uso.cache_criacao

    if any(
        type(valor) is not int or valor < 0
        for valor in (entrada, saida, leitura, criacao)
    ):
        return None

    if provedor == "gemini":

        adicionais = (
            uso.raciocinio,
            uso.ferramentas
        )

        if any(
            valor is not None
            and (type(valor) is not int or valor < 0)
            for valor in adicionais
        ):
            return None

        if type(uso.total) is not int:
            return None

        raciocinio = uso.raciocinio or 0
        ferramentas = uso.ferramentas or 0

        if uso.total != (
            entrada + saida + raciocinio + ferramentas
        ):
            return None

        entrada += ferramentas
        saida += raciocinio

    if leitura + criacao > entrada:
        return None

    entrada_normal = entrada - leitura - criacao

    if leitura and tarifa.cache_leitura is None:
        return None

    if criacao and tarifa.cache_criacao is None:
        return None

    custo = (
        Decimal(entrada_normal) * tarifa.entrada
        + Decimal(saida) * tarifa.saida
        + Decimal(leitura) * (
            tarifa.cache_leitura or Decimal("0")
        )
        + Decimal(criacao) * (
            tarifa.cache_criacao or Decimal("0")
        )
    )

    return custo / MILHAO


def estimar_consumo(registro, tarifas):

    conhecido = Decimal("0")
    calculadas = 0
    indeterminadas = 0
    detalhes = []

    for chamada in registro.chamadas:

        chave = (
            chamada.provedor,
            chamada.modelo
        )

        custo = estimar_chamada(
            chamada,
            tarifas.get(chave)
        )

        if custo is None:
            indeterminadas += 1
        else:
            conhecido += custo
            calculadas += 1

        detalhes.append({
            "chamada": chamada.numero,
            "provedor": chamada.provedor,
            "modelo": chamada.modelo,
            "custo_usd": (
                str(custo)
                if custo is not None else None
            )
        })

    return {
        "moeda": "USD",
        "custo_conhecido": (
            str(conhecido)
            if calculadas else None
        ),
        "completo": (
            calculadas > 0 and indeterminadas == 0
        ),
        "chamadas_calculadas": calculadas,
        "chamadas_indeterminadas": indeterminadas,
        "detalhes": detalhes
    }


def carregar_tarifas(configuracao):
    """Carrega tarifas por provedor e modelo."""

    tarifas = {}

    if not hasattr(configuracao, "get"):
        print("[CUSTOS] Configuracao invalida.")
        return tarifas

    for provedor in ("gemini", "openai", "claude"):

        modelos = configuracao.get(provedor, {})

        if not hasattr(modelos, "items"):
            print("[CUSTOS] Configuracao de provedor invalida.")
            continue

        for modelo, valores in modelos.items():

            try:
                tarifa = TarifaModelo(
                    entrada=valores["entrada"],
                    saida=valores["saida"],
                    cache_leitura=valores.get(
                        "cache_leitura"
                    ),
                    cache_criacao=valores.get(
                        "cache_criacao"
                    )
                )

                tarifas[(provedor, modelo)] = tarifa

            except (KeyError, TypeError, ValueError,
                    ArithmeticError, AttributeError):

                print(
                    "[CUSTOS] Configuracao de tarifa invalida."
                )

    return tarifas
