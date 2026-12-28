import unittest
from unittest.mock import Mock

from ia_contratos import (
    ChamadaFerramenta,
    RespostaRodada,
    UsoTokens,
    ErroLimite,
    ErroTemporario,
    ErroPermanente,
    ErroOrquestracao
)

from ia_orquestrador import (
    OrquestradorIA,
    OrcamentoGeracao,
    MAX_CHAMADAS,
    MAX_EXECUCOES,
    MAX_RODADAS
)

from ferramentas_esquema import (
    RegistroFerramentas,
    ErroFerramenta
)


class TesteRegistroFerramentas(unittest.TestCase):

    def setUp(self):
        self.registro = RegistroFerramentas()
        self.nome = "calcular_equilibrio_mercado"
        self.args = {"a": 100, "b": 2, "c": 20, "d": 2}

    def test_nove_ferramentas(self):
        self.assertEqual(len(self.registro.listar()), 9)
        self.assertEqual(len(self.registro.esquemas()), 9)

    def test_equilibrio(self):
        resultado = self.registro.executar(
            self.nome, self.args
        )
        self.assertEqual(
            resultado["quantidade_equilibrio"], "20"
        )
        self.assertEqual(
            resultado["preco_equilibrio"], "60"
        )

    def test_ferramenta_desconhecida(self):
        with self.assertRaises(ErroFerramenta):
            self.registro.executar("inexistente", {})

    def test_argumento_ausente(self):
        args = dict(self.args)
        del args["a"]

        with self.assertRaises(ErroFerramenta):
            self.registro.validar(self.nome, args)

    def test_argumento_extra(self):
        with self.assertRaises(ErroFerramenta):
            self.registro.validar(
                self.nome,
                dict(self.args, extra=1)
            )

    def test_valores_invalidos(self):
        for valor in (
            True, "2", None,
            float("nan"), float("inf")
        ):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroFerramenta):
                    self.registro.validar(
                        self.nome,
                        dict(self.args, b=valor)
                    )


class TesteOrquestrador(unittest.TestCase):

    def setUp(self):
        self.registro = RegistroFerramentas()
        self.esperar = Mock()
        self.orquestrador = OrquestradorIA(
            self.registro,
            esperar=self.esperar
        )
        self.orcamento = OrcamentoGeracao()

    def sessao(self, *respostas):
        sessao = Mock()
        sessao.gerar.side_effect = respostas
        return sessao

    def chamada(self, b=2, identificador=None):
        return ChamadaFerramenta(
            nome="calcular_equilibrio_mercado",
            argumentos={
                "a": 100, "b": b, "c": 20, "d": 2
            },
            identificador=identificador
        )

    def test_resposta_direta(self):
        sessao = self.sessao(
            RespostaRodada(texto="Resposta final")
        )

        resultado = self.orquestrador.executar(
            sessao, self.orcamento
        )

        self.assertEqual(resultado, "Resposta final")
        self.assertEqual(self.orcamento.chamadas, 1)
        self.assertEqual(self.orcamento.execucoes, 0)

    def test_deduplicacao_numerica(self):
        sessao = self.sessao(
            RespostaRodada(chamadas=(
                self.chamada(2, "a"),
                self.chamada(2.0, "b")
            )),
            RespostaRodada(texto="Concluido")
        )

        self.orquestrador.executar(
            sessao, self.orcamento
        )

        self.assertEqual(self.orcamento.execucoes, 1)

        resultados = (
            sessao.adicionar_resultados.call_args.args[0]
        )

        self.assertEqual(len(resultados), 2)
        self.assertEqual(resultados[0].identificador, "a")
        self.assertEqual(resultados[1].identificador, "b")

    def test_ferramenta_invalida(self):
        sessao = self.sessao(
            RespostaRodada(chamadas=(
                ChamadaFerramenta("inexistente", {}),
            )),
            RespostaRodada(texto="Concluido")
        )

        self.orquestrador.executar(
            sessao, self.orcamento
        )

        resultado = (
            sessao.adicionar_resultados.call_args.args[0][0]
        )

        self.assertFalse(resultado.sucesso)
        self.assertEqual(self.orcamento.execucoes, 0)

    def test_limite_global_de_chamadas(self):
        self.orcamento.chamadas = MAX_CHAMADAS

        sessao = self.sessao(
            RespostaRodada(texto="Resposta")
        )

        with self.assertRaises(ErroOrquestracao):
            self.orquestrador.executar(
                sessao, self.orcamento
            )

        sessao.gerar.assert_not_called()

    def test_limite_de_execucoes(self):
        self.orcamento.execucoes = MAX_EXECUCOES

        sessao = self.sessao(
            RespostaRodada(chamadas=(self.chamada(),))
        )

        with self.assertRaises(ErroOrquestracao):
            self.orquestrador.executar(
                sessao, self.orcamento
            )

    def test_limite_de_rodadas(self):
        sessao = self.sessao(*[
            RespostaRodada(chamadas=(self.chamada(),))
            for _ in range(MAX_RODADAS + 1)
        ])

        with self.assertRaises(ErroOrquestracao):
            self.orquestrador.executar(
                sessao, self.orcamento
            )

        self.assertEqual(
            sessao.gerar.call_count, MAX_RODADAS + 1
        )

        self.assertEqual(
            sessao.gerar.call_args.args, (False,)
        )

    def test_resposta_vazia(self):
        sessao = self.sessao(RespostaRodada())

        with self.assertRaises(ErroOrquestracao):
            self.orquestrador.executar(sessao)

    def test_erro_permanente_sem_retry(self):
        sessao = self.sessao(
            ErroPermanente("Falha", 400)
        )

        with self.assertRaises(ErroPermanente):
            self.orquestrador.executar(sessao)

        self.assertEqual(sessao.gerar.call_count, 1)
        self.esperar.assert_not_called()

    def test_retry_temporario(self):
        sessao = self.sessao(
            ErroTemporario("Falha", 503),
            ErroTemporario("Falha", 503),
            RespostaRodada(texto="Sucesso")
        )

        self.assertEqual(
            self.orquestrador.executar(
                sessao, self.orcamento
            ),
            "Sucesso"
        )

        self.assertEqual(self.orcamento.chamadas, 3)
        self.assertEqual(
            [c.args for c in self.esperar.call_args_list],
            [(2,), (4,)]
        )

    def test_tokens_acumulados(self):
        self.orcamento.usos = [
            UsoTokens(entrada=100, saida=20, total=120),
            UsoTokens(entrada=150, saida=30, total=180)
        ]

        uso = self.orcamento.uso_acumulado()

        self.assertEqual(uso.entrada, 250)
        self.assertEqual(uso.saida, 50)
        self.assertEqual(uso.total, 300)
        self.assertIsNone(uso.raciocinio)

    def test_tokens_parcialmente_indisponiveis(self):
        self.orcamento.usos = [
            UsoTokens(total=120),
            UsoTokens()
        ]

        self.assertIsNone(
            self.orcamento.uso_acumulado().total
        )

    def test_fallback_isola_graficos(self):
        grafico = ChamadaFerramenta(
            "gerar_grafico_excedentes",
            {"a": 100, "b": 2, "c": 20, "d": 2}
        )

        principal = self.sessao(
            RespostaRodada(chamadas=(grafico,)),
            ErroLimite("Limite", 429)
        )

        secundario = self.sessao(
            RespostaRodada(texto="Resposta alternativa")
        )

        resultado = self.orquestrador.executar_com_fallback(
            [lambda: principal, lambda: secundario],
            self.orcamento
        )

        self.assertEqual(resultado, "Resposta alternativa")
        self.assertEqual(self.orcamento.chamadas, 3)
        self.assertEqual(self.orcamento.execucoes, 1)
        self.assertEqual(
            self.orcamento.resultados_sessao, []
        )

    def test_fallback_reutiliza_resultados(self):
        principal = self.sessao(
            RespostaRodada(chamadas=(self.chamada(),)),
            ErroLimite("Limite", 429)
        )

        secundario = self.sessao(
            RespostaRodada(chamadas=(self.chamada(2.0),)),
            RespostaRodada(texto="Sucesso")
        )

        self.orquestrador.executar_com_fallback(
            [lambda: principal, lambda: secundario],
            self.orcamento
        )

        self.assertEqual(self.orcamento.chamadas, 4)
        self.assertEqual(self.orcamento.execucoes, 1)
        self.assertEqual(
            len(self.orcamento.resultados_sessao), 1
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
