"""Registro e validacao de ferramentas independente de provedor."""

import inspect
import math

from ferramentas import FERRAMENTAS


class ErroFerramenta(ValueError):
    """Solicitacao de ferramenta invalida."""


class RegistroFerramentas:

    def __init__(self, ferramentas=None):
        self._funcoes = {}

        if ferramentas is None:
            ferramentas = FERRAMENTAS

        for funcao in ferramentas:
            nome = funcao.__name__

            if nome in self._funcoes:
                raise ErroFerramenta(
                    f"Ferramenta duplicada: {nome}"
                )

            self._funcoes[nome] = funcao

    def listar(self):
        return tuple(self._funcoes)

    def obter(self, nome):
        if nome not in self._funcoes:
            raise ErroFerramenta(
                f"Ferramenta desconhecida: {nome}"
            )

        return self._funcoes[nome]

    def esquemas(self):
        esquemas = []

        for nome, funcao in self._funcoes.items():
            propriedades = {}
            obrigatorios = []

            for parametro in inspect.signature(
                funcao
            ).parameters.values():

                if parametro.annotation is not float:
                    raise ErroFerramenta(
                        "Tipo de parametro nao suportado."
                    )

                propriedades[parametro.name] = {
                    "type": "number"
                }

                if parametro.default is inspect.Parameter.empty:
                    obrigatorios.append(parametro.name)

            esquemas.append({
                "name": nome,
                "description": inspect.getdoc(funcao) or "",
                "parameters": {
                    "type": "object",
                    "properties": propriedades,
                    "required": obrigatorios,
                    "additionalProperties": False
                }
            })

        return esquemas

    def validar(self, nome, argumentos):
        funcao = self.obter(nome)

        if not isinstance(argumentos, dict):
            raise ErroFerramenta(
                "Os argumentos devem ser um objeto."
            )

        try:
            vinculados = inspect.signature(funcao).bind(
                **argumentos
            )
        except TypeError as erro:
            raise ErroFerramenta(str(erro)) from erro

        vinculados.apply_defaults()

        for chave, valor in vinculados.arguments.items():

            if type(valor) not in (int, float):
                raise ErroFerramenta(
                    f"Parametro numerico invalido: {chave}"
                )

            try:
                finito = math.isfinite(valor)
            except (OverflowError, TypeError):
                finito = False

            if not finito:
                raise ErroFerramenta(
                    f"Parametro nao finito: {chave}"
                )

        return dict(vinculados.arguments)

    def executar(self, nome, argumentos):
        validados = self.validar(nome, argumentos)
        return self.obter(nome)(**validados)
