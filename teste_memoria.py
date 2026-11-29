
import unittest
import base64
from unittest.mock import MagicMock
from uuid import UUID

from memoria import (
    serializar_mensagens,
    desserializar_mensagens,
    salvar_conversa,
    carregar_conversas,
    salvar_exercicio,
    carregar_exercicios,
    salvar_resultado,
    carregar_resultados
)


class TesteMemoria(unittest.TestCase):

    def setUp(self):
        self.cliente = MagicMock()
        self.usuario_id = "usuario-teste"
        self.exercicio_id = "exercicio-teste"

    def test_serializacao_texto(self):
        mensagens = [
            {"role": "user", "content": "O que e PIB?"}
        ]

        resultado = serializar_mensagens(mensagens)

        self.assertEqual(resultado, mensagens)

    def test_serializacao_grafico(self):
        mensagens = [{
            "role": "assistant",
            "content": "Grafico economico",
            "graficos": [{"imagem": b"imagem-teste"}]
        }]

        resultado = serializar_mensagens(mensagens)

        esperado = base64.b64encode(
            b"imagem-teste"
        ).decode("ascii")

        self.assertEqual(
            resultado[0]["graficos"][0]["imagem"],
            esperado
        )

    def test_desserializacao_grafico(self):
        imagem = base64.b64encode(
            b"grafico-teste"
        ).decode("ascii")

        mensagens = [{
            "graficos": [{"imagem": imagem}]
        }]

        resultado = desserializar_mensagens(mensagens)

        self.assertEqual(
            resultado[0]["graficos"][0]["imagem"],
            b"grafico-teste"
        )

    def test_preservacao_mensagens(self):
        mensagens = [{
            "role": "assistant",
            "content": "Explicacao",
            "graficos": [{"imagem": b"grafico"}]
        }]

        resultado = desserializar_mensagens(
            serializar_mensagens(mensagens)
        )

        self.assertEqual(resultado, mensagens)

    def test_serializacao_nao_altera_original(self):
        mensagens = [{
            "graficos": [{"imagem": b"original"}]
        }]

        serializar_mensagens(mensagens)

        self.assertEqual(
            mensagens[0]["graficos"][0]["imagem"],
            b"original"
        )

    def test_mensagens_vazias(self):
        self.assertEqual(serializar_mensagens([]), [])
        self.assertEqual(desserializar_mensagens([]), [])

    def test_salvar_conversa(self):
        conversa_id = salvar_conversa(
            self.cliente,
            self.usuario_id,
            "Microeconomia",
            "material.pdf",
            []
        )

        UUID(conversa_id)

        self.cliente.table.assert_called_with("conversas")

        dados = (
            self.cliente.table.return_value
            .upsert.call_args.args[0]
        )

        self.assertEqual(dados["id"], conversa_id)
        self.assertEqual(dados["usuario_id"], self.usuario_id)
        self.assertEqual(dados["disciplina"], "Microeconomia")
        self.assertEqual(dados["material"], "material.pdf")

        self.cliente.table.return_value.upsert \
            .return_value.execute.assert_called_once()

    def test_atualizar_conversa(self):
        conversa_id = salvar_conversa(
            self.cliente,
            self.usuario_id,
            "Microeconomia",
            "material.pdf",
            [],
            conversa_id="conversa-existente"
        )

        self.assertEqual(conversa_id, "conversa-existente")

        dados = (
            self.cliente.table.return_value
            .upsert.call_args.args[0]
        )

        self.assertEqual(dados["id"], "conversa-existente")

    def test_carregar_conversas(self):
        consulta = (
            self.cliente.table.return_value
            .select.return_value
            .eq.return_value
            .order.return_value
        )

        consulta.execute.return_value.data = [{
            "id": "conversa-teste",
            "mensagens": [{
                "graficos": [{
                    "imagem": base64.b64encode(
                        b"grafico"
                    ).decode("ascii")
                }]
            }]
        }]

        resultado = carregar_conversas(
            self.cliente,
            self.usuario_id
        )

        self.assertEqual(
            resultado[0]["id"],
            "conversa-teste"
        )

        self.assertEqual(
            resultado[0]["mensagens"][0]
            ["graficos"][0]["imagem"],
            b"grafico"
        )

        self.cliente.table.return_value.select \
            .return_value.eq.assert_called_with(
                "usuario_id", self.usuario_id
            )

    def test_salvar_exercicio(self):
        questoes = [{"enunciado": "Calcule o lucro."}]

        exercicio_id = salvar_exercicio(
            self.cliente,
            self.usuario_id,
            "Microeconomia",
            "Concorrencia perfeita",
            "material.pdf",
            "Intermediario",
            questoes,
            "Contexto de teste"
        )

        UUID(exercicio_id)

        self.cliente.table.assert_called_with("exercicios")

        dados = (
            self.cliente.table.return_value
            .insert.call_args.args[0]
        )

        self.assertEqual(dados["id"], exercicio_id)
        self.assertEqual(dados["usuario_id"], self.usuario_id)
        self.assertEqual(dados["questoes"], questoes)

        self.cliente.table.return_value.insert \
            .return_value.execute.assert_called_once()

    def test_carregar_exercicios(self):
        consulta = (
            self.cliente.table.return_value
            .select.return_value
            .eq.return_value
            .order.return_value
        )

        consulta.execute.return_value.data = [
            {"id": "exercicio-teste"}
        ]

        resultado = carregar_exercicios(
            self.cliente,
            self.usuario_id
        )

        self.assertEqual(
            resultado,
            [{"id": "exercicio-teste"}]
        )

        self.cliente.table.return_value.select \
            .return_value.eq.assert_called_with(
                "usuario_id", self.usuario_id
            )

    def test_salvar_resultado(self):
        resultado_id = salvar_resultado(
            self.cliente,
            self.usuario_id,
            self.exercicio_id,
            0,
            "Resposta correta",
            1,
            "Muito bem"
        )

        UUID(resultado_id)

        self.cliente.table.assert_called_with("resultados")

        dados = (
            self.cliente.table.return_value
            .upsert.call_args.args[0]
        )

        self.assertEqual(dados["id"], resultado_id)
        self.assertEqual(dados["usuario_id"], self.usuario_id)
        self.assertEqual(dados["exercicio_id"], self.exercicio_id)
        self.assertEqual(dados["questao_indice"], 0)
        self.assertEqual(dados["nota"], 1.0)

        self.cliente.table.return_value.upsert \
            .return_value.execute.assert_called_once()

    def test_nota_negativa(self):
        with self.assertRaises(ValueError):
            salvar_resultado(
                self.cliente,
                self.usuario_id,
                self.exercicio_id,
                0,
                "Resposta",
                -0.5,
                "Feedback"
            )

        self.cliente.table.assert_not_called()

    def test_nota_acima_limite(self):
        with self.assertRaises(ValueError):
            salvar_resultado(
                self.cliente,
                self.usuario_id,
                self.exercicio_id,
                0,
                "Resposta",
                1.5,
                "Feedback"
            )

        self.cliente.table.assert_not_called()

    def test_nota_nan(self):
        with self.assertRaises(ValueError):
            salvar_resultado(
                self.cliente,
                self.usuario_id,
                self.exercicio_id,
                0,
                "Resposta",
                float("nan"),
                "Feedback"
            )

    def test_identificador_resultado_deterministico(self):
        id1 = salvar_resultado(
            self.cliente,
            self.usuario_id,
            self.exercicio_id,
            0,
            "Resposta",
            0.5,
            "Feedback"
        )

        id2 = salvar_resultado(
            self.cliente,
            self.usuario_id,
            self.exercicio_id,
            0,
            "Nova resposta",
            1,
            "Novo feedback"
        )

        self.assertEqual(id1, id2)

    def test_resultados_questoes_diferentes(self):
        id1 = salvar_resultado(
            self.cliente,
            self.usuario_id,
            self.exercicio_id,
            0,
            "Resposta",
            1,
            "Feedback"
        )

        id2 = salvar_resultado(
            self.cliente,
            self.usuario_id,
            self.exercicio_id,
            1,
            "Resposta",
            1,
            "Feedback"
        )

        self.assertNotEqual(id1, id2)

    def test_resultados_usuarios_diferentes(self):
        id1 = salvar_resultado(
            self.cliente,
            "usuario-1",
            self.exercicio_id,
            0,
            "Resposta",
            1,
            "Feedback"
        )

        id2 = salvar_resultado(
            self.cliente,
            "usuario-2",
            self.exercicio_id,
            0,
            "Resposta",
            1,
            "Feedback"
        )

        self.assertNotEqual(id1, id2)

    def test_carregar_resultados(self):
        consulta = (
            self.cliente.table.return_value
            .select.return_value
            .eq.return_value
            .order.return_value
        )

        consulta.execute.return_value.data = [
            {"nota": 1.0}
        ]

        resultado = carregar_resultados(
            self.cliente,
            self.usuario_id
        )

        self.assertEqual(resultado, [{"nota": 1.0}])

        self.cliente.table.return_value.select \
            .return_value.eq.assert_called_with(
                "usuario_id", self.usuario_id
            )

    def test_filtrar_resultados_por_exercicio(self):
        consulta = (
            self.cliente.table.return_value
            .select.return_value
            .eq.return_value
        )

        consulta.eq.return_value.order \
            .return_value.execute.return_value.data = []

        resultado = carregar_resultados(
            self.cliente,
            self.usuario_id,
            self.exercicio_id
        )

        consulta.eq.assert_called_with(
            "exercicio_id",
            self.exercicio_id
        )

        self.assertEqual(resultado, [])

    def test_conversas_sem_registros(self):
        self.cliente.table.return_value.select \
            .return_value.eq.return_value.order \
            .return_value.execute.return_value.data = None

        resultado = carregar_conversas(
            self.cliente,
            self.usuario_id
        )

        self.assertEqual(resultado, [])


if __name__ == "__main__":
    unittest.main()
