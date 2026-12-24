import unittest

from formatacao_matematica import normalizar_latex


class TesteFormatacaoMatematica(unittest.TestCase):

    def test_formula_em_linha_parenteses(self):
        entrada = (
            "A demanda é \\(Q = 10 - P\\) "
            "no curto prazo."
        )

        self.assertEqual(
            normalizar_latex(entrada),
            "A demanda é $Q = 10 - P$ "
            "no curto prazo."
        )

    def test_formula_em_bloco_colchetes(self):
        entrada = "Custo total:\n\n\\[ CT = 2Q \\]\n\nfim."

        self.assertEqual(
            normalizar_latex(entrada),
            "Custo total:\n\n$$\nCT = 2Q\n$$\n\nfim."
        )

    def test_bloco_com_cifroes_na_mesma_linha(self):
        entrada = (
            "Receita: $$ RT = P \\cdot Q $$ e lucro."
        )

        self.assertEqual(
            normalizar_latex(entrada),
            "Receita:\n\n$$\nRT = P \\cdot Q\n$$\n\ne lucro."
        )

    def test_ambiente_align_sem_delimitador(self):
        entrada = (
            "Sistema:\n\n"
            "\\begin{align}\n"
            "P &= 10 - Q \\\\\n"
            "Q &= 10 - P\n"
            "\\end{align}"
        )

        self.assertEqual(
            normalizar_latex(entrada),
            "Sistema:\n\n$$\n"
            "\\begin{align}\n"
            "P &= 10 - Q \\\\\n"
            "Q &= 10 - P\n\\end{align}\n$$\n\n"
        )

    def test_barra_duplicada_em_comando(self):
        entrada = r"Derivada: \\frac{dQ}{dP} fora da fórmula."

        self.assertEqual(
            normalizar_latex(entrada),
            entrada
        )

    def test_cifrao_monetario_nao_vira_delimitador(self):
        entrada = (
            r"O preço é R$ 50 e a demanda "
            r"$Q = 10 - P$ no período."
        )

        self.assertEqual(
            normalizar_latex(entrada),
            r"O preço é R\$ 50 e a demanda "
            r"$Q = 10 - P$ no período."
        )

    def test_bloco_de_codigo_preservado(self):
        entrada = (
            "```python\n"
            "custo = $\\frac{1}{2}$\n"
            "```\n\n"
            "Fórmula $y = 2$."
        )

        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_codigo_em_linha_preservado(self):
        entrada = r"Use `\(x\)` no texto e \(y\) fora."

        self.assertEqual(
            normalizar_latex(entrada),
            r"Use `\(x\)` no texto e $y$ fora."
        )

    def test_markdown_comum_preservado(self):
        entrada = (
            "- **Oferta**: aumenta\n"
            "- *Demanda*: cai\n\n"
            "| Bem | Preço |\n"
            "|---|---|\n"
            "| A | 10 |\n\n"
            "### Título\n"
        )

        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_referencia_academica_preservada(self):
        entrada = (
            "Segundo Varian (2014, p. 123), o excedente "
            "do consumidor aumenta."
        )

        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_matematica_ja_correta_preservada(self):
        entrada = r"$\alpha_1 \times \beta_2$"

        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_enfase_sem_matematica_preservada(self):
        entrada = "*ênfase* e **forte** sem fórmula."

        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_normalizacao_idempotente(self):
        entrada = (
            "Demanda: \\(Q = 10 - P\\).\n\n"
            "\\[ RT = P \\cdot Q \\]\n\n"
            "Preço de R$ 50.\n\n"
            "```\n$x$\n```\n"
        )

        primeira = normalizar_latex(entrada)

        self.assertEqual(normalizar_latex(primeira), primeira)

    def test_texto_vazio(self):
        self.assertEqual(normalizar_latex(""), "")
        self.assertIsNone(normalizar_latex(None))



    def test_barras_duplicadas_dentro_da_formula(self):
        self.assertEqual(
            normalizar_latex(r"$\\frac{1}{2}$"),
            r"$\frac{1}{2}$"
        )

    def test_caminho_windows_preservado(self):
        entrada = r"C:\Users\matheus\documentos"
        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_caminho_unc_preservado(self):
        entrada = r"\\servidor\pasta\arquivo.pdf"
        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_url_preservada(self):
        entrada = "https://example.com/preco?q=R$50"
        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_precos_consecutivos(self):
        self.assertEqual(
            normalizar_latex("R$50 e R$100"),
            r"R\$50 e R\$100"
        )

    def test_precos_com_formula(self):
        self.assertEqual(
            normalizar_latex("R$50 e R$100; $Q=10-P$."),
            r"R\$50 e R\$100; $Q=10-P$."
        )

    def test_formula_com_espacos(self):
        self.assertEqual(
            normalizar_latex("$ Q = 10 - P $"),
            "$Q = 10 - P$"
        )

    def test_linhas_em_branco_preservadas(self):
        entrada = "Introducao\n\n\n\nConclusao"
        self.assertEqual(normalizar_latex(entrada), entrada)

    def test_moeda_idempotente(self):
        entrada = "Preco: R$50 e US$100."
        resultado = normalizar_latex(entrada)
        self.assertEqual(normalizar_latex(resultado), resultado)


if __name__ == "__main__":
    unittest.main()
