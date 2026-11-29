import base64
from datetime import datetime, timezone
from uuid import uuid4, uuid5, NAMESPACE_URL


def serializar_mensagens(mensagens):
    resultado = []
    for mensagem in mensagens:
        copia = dict(mensagem)
        if 'graficos' in copia:
            copia['graficos'] = [
                {**grafico, 'imagem': base64.b64encode(grafico['imagem']).decode('ascii')}
                for grafico in copia['graficos']
            ]
        resultado.append(copia)
    return resultado


def desserializar_mensagens(mensagens):
    resultado = []
    for mensagem in mensagens:
        copia = dict(mensagem)
        if 'graficos' in copia:
            copia['graficos'] = [
                {**grafico, 'imagem': base64.b64decode(grafico['imagem'])}
                for grafico in copia['graficos']
            ]
        resultado.append(copia)
    return resultado


def salvar_conversa(cliente, usuario_id, disciplina, material, mensagens, conversa_id=None):
    conversa_id = conversa_id or str(uuid4())
    dados = {
        'id': conversa_id, 'usuario_id': usuario_id,
        'disciplina': disciplina, 'material': material,
        'mensagens': serializar_mensagens(mensagens),
        'atualizado_em': datetime.now(timezone.utc).isoformat()
    }
    cliente.table('conversas').upsert(dados).execute()
    return conversa_id


def carregar_conversas(cliente, usuario_id):
    resposta = (cliente.table('conversas').select('*')
                .eq('usuario_id', usuario_id)
                .order('atualizado_em', desc=True).execute())
    conversas = resposta.data or []
    for conversa in conversas:
        conversa['mensagens'] = desserializar_mensagens(conversa['mensagens'])
    return conversas


def salvar_exercicio(cliente, usuario_id, disciplina, assunto, material, nivel, questoes, contexto):
    exercicio_id = str(uuid4())
    dados = {
        'id': exercicio_id, 'usuario_id': usuario_id,
        'disciplina': disciplina, 'assunto': assunto,
        'material': material, 'nivel': nivel,
        'questoes': questoes, 'contexto': contexto
    }
    cliente.table('exercicios').insert(dados).execute()
    return exercicio_id


def carregar_exercicios(cliente, usuario_id):
    resposta = (cliente.table('exercicios').select('*')
                .eq('usuario_id', usuario_id)
                .order('criado_em', desc=True).execute())
    return resposta.data or []


def salvar_resultado(cliente, usuario_id, exercicio_id, questao_indice, resposta, nota, feedback, resultado_id=None):
    nota = float(nota)
    if not 0 <= nota <= 1:
        raise ValueError('A nota deve estar entre 0 e 1.')
    resultado_id = resultado_id or str(uuid5(NAMESPACE_URL, f'professor-ia:{usuario_id}:{exercicio_id}:{questao_indice}'))
    dados = {
        'id': resultado_id, 'usuario_id': usuario_id,
        'exercicio_id': exercicio_id, 'questao_indice': questao_indice,
        'resposta': resposta, 'nota': nota, 'feedback': feedback
    }
    cliente.table('resultados').upsert(dados).execute()
    return resultado_id


def carregar_resultados(cliente, usuario_id, exercicio_id=None):
    consulta = cliente.table('resultados').select('*').eq('usuario_id', usuario_id)
    if exercicio_id is not None:
        consulta = consulta.eq('exercicio_id', exercicio_id)
    resposta = consulta.order('criado_em', desc=True).execute()
    return resposta.data or []
