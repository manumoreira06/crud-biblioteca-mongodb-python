#Nesse arquivo geralmente é onde são criadas as rotas 

from main import app
from livros import colecao_livros, colecao_usuarios, cadastrar_usuario_web, autenticar_usuario_web, buscar_capa_livro
from flask import render_template, request, jsonify, session, redirect, url_for
from bson import ObjectId
from bson.errors import InvalidId


#rota
#cada página do site deve ter uma rota

# PÁGINA INICIAL

@app.route("/")
def homepage():
    if "usuario_id" in session:
        return redirect(url_for("biblioteca_home"))

    return redirect(url_for("login"))


# LOGIN

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        usuario = request.form["usuario"]
        senha = request.form["senha"]

        resultado = autenticar_usuario_web(usuario, senha)

        if resultado:
            session.clear()
            session["usuario_id"] = str(resultado["_id"])
            session["usuario"] = resultado["usuario"]

            return redirect(url_for("biblioteca_home"))

        return render_template("login.html", erro="Usuário ou senha inválidos.")

    return render_template("login.html")


# CADASTRO

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if request.method == "POST":
        usuario = request.form["usuario"]
        senha = request.form["senha"]

        resultado = cadastrar_usuario_web(usuario, senha)

        if resultado:
            return redirect(url_for("login"))

        return render_template("cadastro.html", erro="Esse usuário já está cadastrado.")

    return render_template("cadastro.html")


# PAINEL PRINCIPAL

@app.route("/biblioteca")
def biblioteca_home():

    if "usuario_id" not in session:
        return redirect(url_for("login"))

    return render_template("index.html")


# SAIR DA CONTA

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/teste-banco")
def teste_banco():
    quantidade = colecao_livros.count_documents({})
    return f"Conexão realizada! Existem {quantidade} livros cadastrados."

@app.route("/adicionar-livro", methods=["POST"])
def adicionar_livro():

    if "usuario_id" not in session:
        return jsonify({"erro": "Usuário não autenticado."}), 401

    dados = request.get_json()

    capa = buscar_capa_livro(
    dados["nomelivro"],
    dados["autor"]
    )

    livro = {
        "nomelivro": dados["nomelivro"],
        "autor": dados["autor"],
        "genero": dados["genero"],
        "cat": dados["cat"],
        "capa": capa,
        "usuario_id": ObjectId(session["usuario_id"])
    }

    colecao_livros.insert_one(livro)

    return jsonify({"mensagem": "Livro cadastrado com sucesso!"})

@app.route("/listar-livros")
def listar_livros():

    if "usuario_id" not in session:
        return jsonify({"erro": "Usuário não autenticado."}), 401

    livros = list(colecao_livros.find(
        {"usuario_id": ObjectId(session["usuario_id"])},
        {"usuario_id": 0}
    ))

    for livro in livros:
        livro["_id"] = str(livro["_id"])

    return jsonify(livros)

@app.route("/excluir-livro", methods=["DELETE"])
def excluir_livro():

    if "usuario_id" not in session:
        return jsonify({"erro": "Usuário não autenticado."}), 401

    dados = request.get_json()
    id_livro = dados["id"]

    try:
        resultado = colecao_livros.delete_one({
            "_id": ObjectId(id_livro),
            "usuario_id": ObjectId(session["usuario_id"])
        })

    except (InvalidId, TypeError):
        return jsonify({"erro": "Identificador inválido."}), 400

    if resultado.deleted_count == 0:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify({"mensagem": "Livro excluído com sucesso!"})

@app.route("/editar-livro", methods=["PUT"])
def editar_livro():

    if "usuario_id" not in session:
        return jsonify({"erro": "Usuário não autenticado."}), 401

    dados = request.get_json()
    id_livro = dados["id"]

    try:
        resultado = colecao_livros.update_one(
            {
                "_id": ObjectId(id_livro),
                "usuario_id": ObjectId(session["usuario_id"])
            },
            {
                "$set": {
                    "nomelivro": dados["nomelivro"],
                    "autor": dados["autor"],
                    "genero": dados["genero"],
                    "cat": dados["cat"]
                }
            }
        )

    except (InvalidId, TypeError):
        return jsonify({"erro": "Identificador inválido."}), 400

    if resultado.matched_count == 0:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify({"mensagem": "Livro atualizado com sucesso!"})
