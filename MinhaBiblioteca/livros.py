from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
import os
import requests


db = MongoClient("mongodb://localhost:27017/") #cria a variavel db para associar ao banco de dados

biblioteca = db["biblioteca"] #conecta a variavel biblioteca com a variavel db 

if "livros" not in biblioteca.list_collection_names(): #verifica se já existe a coleção
    biblioteca.create_collection("livros") #se não existir, cria a coleção "livros"

if "usuarios" not in biblioteca.list_collection_names():
    biblioteca.create_collection("usuarios") #se não existir, cria a coleção "usuarios"

if "livros" not in biblioteca.list_collection_names():
    biblioteca.create_collection("livros")

colecao_usuarios = biblioteca["usuarios"]
colecao_livros = biblioteca["livros"]


def buscar_capa_livro(titulo, autor):

    chave_api = os.getenv("GOOGLE_BOOKS_API_KEY")

    url = "https://www.googleapis.com/books/v1/volumes"

    parametros = {
        "q": f"intitle:{titulo} inauthor:{autor}",
        "maxResults": 1,
        "key": chave_api
    }

    try:
        resposta = requests.get(url, params=parametros, timeout=10)

        if resposta.status_code != 200:
            return None

        dados = resposta.json()

        if not dados.get("items"):
            return None

        informacoes = dados["items"][0]["volumeInfo"]

        capa = informacoes.get("imageLinks", {}).get("thumbnail")

        return capa

    except requests.RequestException:
        return None


# CADASTRO DE USUÁRIOS PELA INTERFACE WEB

def cadastrar_usuario_web(usuario, senha):

    # Verifica se o usuário já existe
    resultado = colecao_usuarios.find_one({
        "usuario": usuario
    })

    if resultado:
        return False

    # Gera o hash da senha
    senha_hash = generate_password_hash(senha)

    # Cria o documento do usuário
    novo_usuario = {
        "usuario": usuario,
        "senha": senha_hash
    }

    colecao_usuarios.insert_one(novo_usuario)

    return True


# LOGIN DE USUÁRIOS PELA INTERFACE WEB

def autenticar_usuario_web(usuario, senha):

    # Busca o usuário no MongoDB
    resultado = colecao_usuarios.find_one({
        "usuario": usuario
    })

    if not resultado:
        return None

    senha_armazenada = resultado["senha"]

    # Verifica se a senha já está armazenada como hash
    if senha_armazenada.startswith(("scrypt:", "pbkdf2:")):

        senha_correta = check_password_hash(
            senha_armazenada,
            senha
        )

    else:
        # Compatibilidade com contas antigas
        senha_correta = senha_armazenada == senha

        if senha_correta:
            novo_hash = generate_password_hash(senha)

            colecao_usuarios.update_one(
                {"_id": resultado["_id"]},
                {"$set": {"senha": novo_hash}}
            )

    if not senha_correta:
        return None

    # Não precisamos devolver a senha para o Flask
    resultado.pop("senha")

    return resultado


def cadastro_livros():
    print("\n========== Cadastre seu livro ==========\n")
    nomelivro = input("Nome: ")
    autor = input("Autor: ")
    genero = input("Genero: ")
    cat = input("Categoria (lido, lendo ou desejo): ")


    livros = {
        "nomelivro": nomelivro,
        "autor": autor,
        "genero": genero,
        "cat": cat,
        "usuario_id": usuario_logado["_id"]
    }
    colecao_livros.insert_one(livros)


def listar_livros():
    print("\nComo deseja listar seus livros: ")
    listagem = input("1-Lido\n2-Lendo\n3-Desejo\n4-Genero\n5-Todos\n6-Sair\nEscolha: ")

    if listagem == "1":
        list_lido = colecao_livros.find(
            {"cat": "lido"},
            {
                "_id": 0,
                "nomelivro": 1,
                "autor": 1,
                "cat": 1,
                "genero": 1
            }
        )
        print("\n========== Livros listados ==========\n")
        for livro in list_lido:
                    print(livro)

    elif listagem == "2":
        list_lendo = colecao_livros.find(
            {"cat": "lendo"},
            {
                "_id": 0,
                "nomelivro": 1,
                "autor": 1,
                "cat": 1,
                "genero": 1
            }
        )
        print("\n========== Livros listados ==========\n")
        for livro in list_lendo:
                    print(livro)

    elif listagem == "3":
        list_desejo = colecao_livros.find(
            {"cat": "desejo"},
            {
                "_id": 0,
                "nomelivro": 1,
                "autor": 1,
                "cat": 1,
                "genero": 1
            }
        )
        print("\n========== Livros lidos ==========\n")
        for livro in list_desejo:
                    print(livro)

    elif listagem == "4":

        generolista = input("Digite qual genero deseja listar: ")
        list_gen = colecao_livros.find(
            {"genero": generolista},
            {
                "_id": 0,
                "nomelivro": 1,
                "autor": 1,
                "cat": 1,
                "genero": 1
            }
        )
        print("\n========== Livros encontrados ==========\n")
        for livro in list_gen:
            print(livro)

    elif listagem == "5":
        livros = colecao_livros.find(
            {"usuario_id": usuario_logado["_id"]},
            {
                "_id": 0,
                "nomelivro": 1,
                "autor": 1,
                "cat": 1,
                "genero": 1
            })
        print("\n========== Livros encontrados ==========\n")
        for livro in livros:
             print(livro)
         

    elif listagem == "6":
        print("Voltando ao menu principal...")
        return

    else:
        print("Opção inválida!")
        for livro in list_gen:
             print(livro)

def alterar_livros():
    livros = list(colecao_livros.find(
            {"usuario_id": usuario_logado["_id"]}
    ))
    for numero, livro in enumerate(livros, start=1):
        print(f"{numero} - {livro['nomelivro']}")
    alteracao = int(input("Qual livro você deseja alterar?"))
    novacat = int(input("Nova categoria?\n1- Lido\n2- Lendo\n3- Desejo\nEscolha: "))
    livroescolhido = livros[alteracao -1]

    id_livro = livroescolhido["_id"]
    if novacat == 1:
            colecao_livros.update_one(
                {
                "_id": id_livro,
                "usuario_id": usuario_logado["_id"]
                },
                {"$set": {"cat": "Lido"}}
            )
    
    elif novacat == 2:
        colecao_livros.update_one(
            {
            "_id": id_livro,
            "usuario_id": usuario_logado["_id"],
            },
            {"$set": {"cat": "Lendo"}}
    )
    
    elif novacat == 3:
        colecao_livros.update_one(
            {
            "_id": id_livro,
            "usuario_id": usuario_logado["_id"]
            },
            {"$set": {"cat": "Desejo"}}
    )
    else:
        print("Opção inválida!")
    print("Livro alterado")

def excluir_livros():
    livros = list(colecao_livros.find(
            {"usuario_id": usuario_logado["_id"]}
        ))
    for numero, livro in enumerate(livros, start=1):
        print(f"{numero} - {livro['nomelivro']}")
    alteracao = int(input("Qual livro você deseja alterar?"))
    livroescolhido = livros[alteracao -1]
    id_livro = livroescolhido["_id"]
    colecao_livros.delete_one(
               {
                "_id": id_livro,
                "usuario_id": usuario_logado["_id"]
                },
        )
        

if __name__ == "__main__":

    print("\n========== Bem vindo(a) a sua biblioteca ==========\n")
    escolha = input("1-login\n2-cadastro\nEscolha:")

    if escolha == "1":
        def login():
            usuario = input("Digite seu usuário: ")
            senha = input("Digite sua senha: ")

            resultado = colecao_usuarios.find_one({
                "$and": [
                    {"usuario": usuario},
                    {"senha": senha},
                ]
            })
            if resultado:
                print("Usuario encontrado")
                return resultado
            else:
                print("Usuario e/ou senha inválidos")
                return None
        usuario_logado = login()

    else:
        def cadastro():
            usuario = input("Digite seu usuário: ")
            senha = input("Digite sua senha: ")
                
            usuarios = {
                "usuario": usuario,
                "senha": senha
            }
            resultado = colecao_usuarios.find_one({
                        "usuario": usuario
                    })
            if resultado:
                print("Usuario ja cadastrado, realize login")
            else:
                colecao_usuarios.insert_one(usuarios)
                print("Cadastro realizado com sucesso")
        cadastro()

    print("\n========== Minha biblioteca ==========\n")

    acao = input("1-Cadastrar livro\n2-Listar livros\n3-Alterar livros\n4-Excluir livro\n5-Sair:")

    if acao == "1":
        cadastro_livros()
    elif acao == "2":
        listar_livros()
    elif acao == "3":
        alterar_livros()
    elif acao == "4":
        excluir_livros()