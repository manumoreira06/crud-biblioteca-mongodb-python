
import os
import requests
from dotenv import load_dotenv

# Carrega a chave do arquivo .env
load_dotenv()

chave_api = os.getenv("GOOGLE_BOOKS_API_KEY")

# Pesquisa um livro
url = "https://www.googleapis.com/books/v1/volumes"

parametros = {
    "q": "intitle:Dom Casmurro inauthor:Machado de Assis",
    "maxResults": 1,
    "key": chave_api
}

resposta = requests.get(url, params=parametros)

print("Status da consulta:", resposta.status_code)

dados = resposta.json()

if dados.get("items"):
    livro = dados["items"][0]["volumeInfo"]

    print("Título:", livro.get("title"))
    print("Autor:", livro.get("authors"))
    print("Capa:", livro.get("imageLinks", {}).get("thumbnail"))
else:
    print("Nenhum livro encontrado.")

from livros import buscar_capa_livro

capa = buscar_capa_livro("Dom Casmurro", "Machado de Assis")

print("Resultado da função:", capa)