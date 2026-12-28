"""Contabilidade estruturada de consumo de IA."""

from dataclasses import dataclass, asdict, field
from typing import Optional
from uuid import uuid4
import json

from ia_contratos import UsoTokens


@dataclass(frozen=True)
class RegistroChamada:

    numero: int
    provedor: str
    modelo: str
    duracao_ms: float
    status: str
    uso: UsoTokens = field(default_factory=UsoTokens)
    erro: Optional[str] = None


@dataclass
class RegistroConsumo:

    identificador: str = field(
        default_factory=lambda: uuid4().hex
    )

    chamadas: list[RegistroChamada] = field(
        default_factory=list
    )

    def registrar(self, chamada):
        self.chamadas.append(chamada)

    def resumo(self):

        modelos = {}

        for chamada in self.chamadas:

            chave = (
                chamada.provedor,
                chamada.modelo
            )

            modelos.setdefault(chave, []).append(
                chamada
            )

        grupos = []

        for (provedor, modelo), chamadas in modelos.items():

            uso = {}

            for campo in UsoTokens.__dataclass_fields__:

                valores = [
                    getattr(chamada.uso, campo)
                    for chamada in chamadas
                ]

                conhecidos = [
                    valor for valor in valores
                    if valor is not None
                ]

                uso[campo] = {
                    "conhecido": (
                        sum(conhecidos)
                        if conhecidos else None
                    ),
                    "completo": (
                        len(conhecidos) == len(valores)
                    )
                }

            grupos.append({
                "provedor": provedor,
                "modelo": modelo,
                "chamadas": len(chamadas),
                "sucessos": sum(
                    c.status == "sucesso"
                    for c in chamadas
                ),
                "falhas": sum(
                    c.status == "erro"
                    for c in chamadas
                ),
                "uso": uso
            })

        return {
            "geracao_id": self.identificador,
            "chamadas": len(self.chamadas),
            "duracao_ms": round(
                sum(c.duracao_ms for c in self.chamadas),
                3
            ),
            "modelos": grupos
        }

    def emitir_logs(self):

        for chamada in self.chamadas:

            dados = {
                "geracao_id": self.identificador,
                **asdict(chamada)
            }

            print(
                "[CONSUMO_CHAMADA]",
                json.dumps(dados, ensure_ascii=False)
            )

        print(
            "[CONSUMO_RESUMO]",
            json.dumps(
                self.resumo(),
                ensure_ascii=False
            )
        )
