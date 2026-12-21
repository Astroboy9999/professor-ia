import unittest
import json
from unittest.mock import Mock

from exercicios import (
    gerar_questoes,
    ErroGeracaoExercicios
)

Q = {
    "tipo": "Múltipla escolha",
    "enunciado": "Quanto é 2+2?",
    "opcoes": ["1", "2", "3", "4"],
    "gabarito": "4",
    "explicacao": "2+2=4"
}


class TesteGeracaoRobusta(unittest.TestCase):

    def gerar(self, gerador, contexto="Soma"):
        return gerar_questoes(
            gerador,
            "Matemática",
            "Soma",
            "Básico",
            Q["tipo"],
            1,
            contexto
        )

    def test_sucesso_primeira_tentativa(self):
        gerador = Mock(return_value=json.dumps([Q]))
        self.assertEqual(self.gerar(gerador), [Q])
        self.assertEqual(gerador.call_count, 1)

    def test_recuperacao_json_invalido(self):
        gerador = Mock(side_effect=[
            "JSON invalido",
            json.dumps([Q])
        ])
        self.assertEqual(self.gerar(gerador), [Q])
        self.assertEqual(gerador.call_count, 2)

    def test_recuperacao_gabarito_invalido(self):
        gerador = Mock(side_effect=[
            json.dumps([dict(Q, gabarito="5")]),
            json.dumps([Q])
        ])
        self.assertEqual(self.gerar(gerador), [Q])
        self.assertEqual(gerador.call_count, 2)

    def test_limite_de_tentativas(self):
        gerador = Mock(return_value="[]")

        with self.assertRaises(ErroGeracaoExercicios):
            self.gerar(gerador)

        self.assertEqual(gerador.call_count, 2)

    def test_contexto_vazio_sem_chamada(self):
        gerador = Mock()

        with self.assertRaises(ValueError):
            self.gerar(gerador, contexto="")

        gerador.assert_not_called()

    def test_erro_api_sem_repeticao(self):
        gerador = Mock(
            side_effect=RuntimeError("API indisponivel")
        )

        with self.assertRaises(RuntimeError):
            self.gerar(gerador)

        self.assertEqual(gerador.call_count, 1)


if __name__ == "__main__":
    unittest.main()
