
import math
from collections import defaultdict
from datetime import datetime, timezone

from memoria import carregar_exercicios, carregar_resultados
from revisao import analisar_desempenho, classificar_desempenho


# ==========================================
# VALIDACAO DOS RESULTADOS
# ==========================================

def validar_resultados(exercicios, resultados):
    listas = {
        exercicio["id"]: exercicio
        for exercicio in exercicios
    }

    validos = []
    processados = set()

    for resultado in resultados:
        exercicio_id = resultado.get("exercicio_id")
        exercicio = listas.get(exercicio_id)

        if exercicio is None:
            continue

        indice = resultado.get("questao_indice")
        questoes = exercicio.get("questoes", [])

        if type(indice) is not int:
            continue

        if not 0 <= indice < len(questoes):
            continue

        identificador = (exercicio_id, indice)

        if identificador in processados:
            continue

        try:
            nota = float(resultado["nota"])
        except (KeyError, TypeError, ValueError):
            continue

        if not math.isfinite(nota) or not 0 <= nota <= 1:
            continue

        processados.add(identificador)

        validos.append({
            "exercicio_id": exercicio_id,
            "questao_indice": indice,
            "disciplina": exercicio["disciplina"],
            "assunto": exercicio["assunto"].strip(),
            "nivel": exercicio.get("nivel", ""),
            "nota": nota,
            "criado_em": resultado.get("criado_em")
        })

    return validos


# ==========================================
# INDICADORES ESTATISTICOS
# ==========================================

def calcular_indicadores(resultados):
    notas = [
        resultado["nota"]
        for resultado in resultados
    ]

    quantidade = len(notas)

    aproveitamento = (
        sum(notas) / quantidade
        if quantidade > 0
        else 0.0
    )

    return {
        "respondidas": quantidade,
        "aproveitamento": aproveitamento,
        "acertos": sum(nota == 1 for nota in notas),
        "erros": sum(nota == 0 for nota in notas),
        "acertos_parciais": sum(
            0 < nota < 1 for nota in notas
        ),
        "classificacao": (
            classificar_desempenho(
                aproveitamento,
                quantidade
            )
            if quantidade > 0
            else "Sem dados"
        )
    }


# ==========================================
# DESEMPENHO POR DISCIPLINA
# ==========================================

def analisar_disciplinas(resultados):
    grupos = defaultdict(list)

    for resultado in resultados:
        grupos[resultado["disciplina"]].append(
            resultado
        )

    disciplinas = []

    for disciplina, registros in grupos.items():
        indicadores = calcular_indicadores(registros)

        disciplinas.append({
            "disciplina": disciplina,
            **indicadores
        })

    return sorted(
        disciplinas,
        key=lambda item: (
            item["aproveitamento"],
            item["disciplina"]
        )
    )


# ==========================================
# EVOLUCAO TEMPORAL
# ==========================================

def interpretar_data(valor):
    if not isinstance(valor, str):
        return None

    try:
        data = datetime.fromisoformat(
            valor.replace("Z", "+00:00")
        )

        if data.tzinfo is None:
            data = data.replace(tzinfo=timezone.utc)

        return data.astimezone(timezone.utc).date()

    except (ValueError, OverflowError):
        return None


def calcular_evolucao(resultados):
    grupos = defaultdict(list)

    for resultado in resultados:
        data = interpretar_data(
            resultado.get("criado_em")
        )

        if data is None:
            continue

        grupos[data].append(resultado["nota"])

    evolucao = []
    soma_acumulada = 0.0
    quantidade_acumulada = 0

    for data in sorted(grupos):
        notas = grupos[data]

        quantidade = len(notas)
        soma_acumulada += sum(notas)
        quantidade_acumulada += quantidade

        evolucao.append({
            "data": data.isoformat(),
            "respondidas": quantidade,
            "aproveitamento_diario": (
                sum(notas) / quantidade
            ),
            "respondidas_acumuladas": (
                quantidade_acumulada
            ),
            "aproveitamento_acumulado": (
                soma_acumulada / quantidade_acumulada
            )
        })

    return evolucao


# ==========================================
# PRIORIDADES DE ESTUDO
# ==========================================

def identificar_prioridades(diagnosticos):
    prioridades = []

    for diagnostico in diagnosticos:
        if diagnostico["aproveitamento"] >= 0.70:
            continue

        prioridade = {
            "disciplina": diagnostico["disciplina"],
            "assunto": diagnostico["assunto"],
            "aproveitamento": (
                diagnostico["aproveitamento"]
            ),
            "respondidas": diagnostico["respondidas"],
            "classificacao": (
                diagnostico["classificacao"]
            ),
            "preliminar": diagnostico["preliminar"]
        }

        prioridades.append(prioridade)

    return sorted(
        prioridades,
        key=lambda item: (
            item["preliminar"],
            item["aproveitamento"],
            -item["respondidas"]
        )
    )


# ==========================================
# PAINEL ACADEMICO COMPLETO
# ==========================================

def analisar_painel(exercicios, resultados):
    validos = validar_resultados(
        exercicios,
        resultados
    )

    indicadores = calcular_indicadores(validos)

    disciplinas = analisar_disciplinas(validos)

    assuntos = analisar_desempenho(
        exercicios,
        resultados
    )

    evolucao = calcular_evolucao(validos)

    prioridades = identificar_prioridades(assuntos)

    indicadores["disciplinas_estudadas"] = len(
        disciplinas
    )

    indicadores["assuntos_estudados"] = len(
        assuntos
    )

    indicadores["listas_geradas"] = len(
        exercicios
    )

    indicadores["listas_praticadas"] = len({
        resultado["exercicio_id"]
        for resultado in validos
    })

    return {
        "indicadores": indicadores,
        "disciplinas": disciplinas,
        "assuntos": assuntos,
        "evolucao": evolucao,
        "prioridades": prioridades
    }


# ==========================================
# INTEGRACAO COM O SUPABASE
# ==========================================

def carregar_painel(cliente, usuario_id):
    exercicios = carregar_exercicios(
        cliente,
        usuario_id
    )

    resultados = carregar_resultados(
        cliente,
        usuario_id
    )

    return analisar_painel(
        exercicios,
        resultados
    )
