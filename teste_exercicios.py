import unittest
import json
from exercicios import gerar_questoes, corrigir, validar_questoes, ler_json

Q = dict(tipo='Múltipla escolha', enunciado='Quanto é 2+2?', opcoes=['1','2','3','4'], gabarito='4', explicacao='2+2=4')

class TesteExercicios(unittest.TestCase):
    def test_geracao(self):
        self.assertEqual(gerar_questoes(lambda **kw: json.dumps([Q]), 'Matemática','Soma','Básico',Q['tipo'],1,'Soma'), [Q])
    def test_acerto(self):
        self.assertEqual(corrigir(Q,'4',None,'')['nota'],1)
    def test_erro(self):
        self.assertEqual(corrigir(Q,'3',None,'')['nota'],0)
    def test_vazio(self):
        with self.assertRaises(ValueError): corrigir(Q,' ',None,'')
    def test_gabarito_invalido(self):
        with self.assertRaises(ValueError): validar_questoes([dict(Q,gabarito='5')],1,Q['tipo'])
    def test_duplicada(self):
        with self.assertRaises(ValueError): validar_questoes([Q,Q],2,Q['tipo'])
    def test_quantidade(self):
        with self.assertRaises(ValueError): validar_questoes([Q],3,Q['tipo'])
    def test_json(self):
        self.assertEqual(ler_json('```json\n[]\n```'),[])
    def test_discursiva(self):
        self.assertEqual(corrigir(dict(Q,tipo='Discursiva'),'texto',lambda **kw:'{"nota":0.5,"feedback":"Parcial"}','base')['nota'],0.5)
    def test_nota_invalida(self):
        with self.assertRaises(ValueError): corrigir(dict(Q,tipo='Matemática'),'texto',lambda **kw:'{"nota":2,"feedback":"Erro"}','base')
    def test_tipo_invalido(self):
        with self.assertRaises(ValueError): validar_questoes([Q],1,'Matemática')

if __name__ == '__main__': unittest.main()
