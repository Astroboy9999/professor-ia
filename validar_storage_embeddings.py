
import json
import tomllib

from pathlib import Path
from getpass import getpass
from uuid import uuid4

from supabase import create_client
from storage3.exceptions import StorageApiError


BUCKET = "embeddings-privados"

resultados = []
execucao = uuid4().hex

conteudo = json.dumps({
    "teste": True,
    "execucao": execucao
}).encode("utf-8")

opcoes = {
    "content-type": "application/json",
    "upsert": "false"
}


def autenticar(url, chave, nome):
    print(f"\n=== AUTENTICACAO: {nome} ===")

    email = input("Email: ").strip()
    senha = getpass("Senha: ")

    cliente = create_client(url, chave)

    resposta = cliente.auth.sign_in_with_password({
        "email": email,
        "password": senha
    })

    if not resposta.user:
        raise RuntimeError("Autenticacao falhou.")

    print("Autenticacao OK")

    return cliente, str(resposta.user.id)


def testar(nome, operacao, permitido=True):
    try:
        operacao()
        aprovado = permitido

    except StorageApiError as erro:
        status = str(getattr(erro, "status", ""))
        codigo = str(getattr(erro, "code", ""))

        bloqueado = (
            status in {"401", "403", "404"}
            or codigo in {"401", "403", "404"}
        )

        aprovado = not permitido and bloqueado

        if not aprovado:
            print("Erro Storage:", status, codigo)

    except Exception as erro:
        aprovado = False
        print("Erro inesperado:", type(erro).__name__)

    resultados.append(aprovado)

    estado = "OK" if aprovado else "FALHOU"
    print(f"[{estado}] {nome}")

    return aprovado


def upload(bucket, caminho):
    return bucket.upload(caminho, conteudo, opcoes)


def atualizar(bucket, caminho):
    return bucket.update(caminho, conteudo, {
        "content-type": "application/json"
    })


def verificar_listagem(bucket, pasta, arquivo, esperado):
    itens = bucket.list(pasta)

    encontrado = any(
        item["name"] == arquivo
        for item in itens
    )

    if encontrado != esperado:
        raise AssertionError("Listagem inesperada.")


def verificar_exclusao(bucket, caminho, proprietario):
    try:
        bucket.remove([caminho])
    except StorageApiError as erro:
        status = str(getattr(erro, "status", ""))
        codigo = str(getattr(erro, "code", ""))

        if not (
            status in {"401", "403", "404"}
            or codigo in {"401", "403", "404"}
        ):
            raise

    # O arquivo deve continuar acessivel ao dono.
    proprietario.download(caminho)


def executar():
    with Path(".streamlit/secrets.toml").open("rb") as f:
        secrets = tomllib.load(f)

    url = secrets["SUPABASE_URL"]
    chave = secrets["SUPABASE_KEY"]

    if chave.startswith("sb_secret_"):
        raise RuntimeError("Nao utilize uma chave secreta.")

    cliente_a, id_a = autenticar(url, chave, "CONTA A")
    cliente_b, id_b = autenticar(url, chave, "CONTA B")

    if id_a == id_b:
        raise RuntimeError("Utilize duas contas diferentes.")

    a = cliente_a.storage.from_(BUCKET)
    b = cliente_b.storage.from_(BUCKET)

    anonimo = create_client(url, chave)
    anon = anonimo.storage.from_(BUCKET)

    arquivo = f"teste_isolamento_{execucao}.json"
    invasao = f"teste_invasao_{execucao}.json"

    caminho_a = f"{id_a}/{arquivo}"
    caminho_b = f"{id_b}/{arquivo}"

    invasao_a = f"{id_a}/{invasao}"
    invasao_b = f"{id_b}/{invasao}"

    print("\n=== TESTES DE SEGURANCA ===")

    try:
        criado_a = testar(
            "A cria arquivo proprio",
            lambda: upload(a, caminho_a)
        )

        criado_b = testar(
            "B cria arquivo proprio",
            lambda: upload(b, caminho_b)
        )

        if not (criado_a and criado_b):
            print("Controles iniciais falharam.")
            return

        testar(
            "A le arquivo proprio",
            lambda: a.download(caminho_a)
        )

        testar(
            "B le arquivo proprio",
            lambda: b.download(caminho_b)
        )

        testar(
            "A lista arquivo proprio",
            lambda: verificar_listagem(a, id_a, arquivo, True)
        )

        testar(
            "B lista arquivo proprio",
            lambda: verificar_listagem(b, id_b, arquivo, True)
        )

        testar(
            "A nao le arquivo de B",
            lambda: a.download(caminho_b),
            False
        )

        testar(
            "B nao le arquivo de A",
            lambda: b.download(caminho_a),
            False
        )

        testar(
            "A nao lista arquivo de B",
            lambda: verificar_listagem(a, id_b, arquivo, False)
        )

        testar(
            "B nao lista arquivo de A",
            lambda: verificar_listagem(b, id_a, arquivo, False)
        )

        testar(
            "A nao insere na pasta de B",
            lambda: upload(a, invasao_b),
            False
        )

        testar(
            "B nao insere na pasta de A",
            lambda: upload(b, invasao_a),
            False
        )

        testar(
            "A atualiza arquivo proprio",
            lambda: atualizar(a, caminho_a)
        )

        testar(
            "B atualiza arquivo proprio",
            lambda: atualizar(b, caminho_b)
        )

        testar(
            "A nao atualiza arquivo de B",
            lambda: atualizar(a, caminho_b),
            False
        )

        testar(
            "B nao atualiza arquivo de A",
            lambda: atualizar(b, caminho_a),
            False
        )

        testar(
            "A nao exclui arquivo de B",
            lambda: verificar_exclusao(a, caminho_b, b)
        )

        testar(
            "B nao exclui arquivo de A",
            lambda: verificar_exclusao(b, caminho_a, a)
        )

        testar(
            "Anonimo nao le arquivo de A",
            lambda: anon.download(caminho_a),
            False
        )

        testar(
            "Anonimo nao insere arquivo",
            lambda: upload(anon, invasao_a),
            False
        )

        testar(
            "A exclui arquivo proprio",
            lambda: a.remove([caminho_a])
        )

        testar(
            "B exclui arquivo proprio",
            lambda: b.remove([caminho_b])
        )

        testar(
            "Arquivo A removido",
            lambda: verificar_listagem(a, id_a, arquivo, False)
        )

        testar(
            "Arquivo B removido",
            lambda: verificar_listagem(b, id_b, arquivo, False)
        )

    finally:
        print("\n=== LIMPEZA ===")

        for bucket, caminhos in [
            (a, [caminho_a, invasao_a]),
            (b, [caminho_b, invasao_b])
        ]:
            try:
                bucket.remove(caminhos)
                print("Limpeza solicitada.")
            except Exception:
                print("ATENCAO: verificar limpeza no Supabase.")

        aprovados = sum(resultados)
        total = len(resultados)

        print("\n=== RESULTADO FINAL ===")
        print("Testes executados:", total)
        print("Aprovados:", aprovados)
        print("Falhas:", total - aprovados)
        print("Chamadas Gemini: 0")

        if total == 24 and aprovados == 24:
            print("ISOLAMENTO APROVADO")
        else:
            print("VALIDACAO PENDENTE")


if __name__ == "__main__":
    executar()
