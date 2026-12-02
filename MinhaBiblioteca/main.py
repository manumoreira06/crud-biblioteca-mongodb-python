from flask import Flask
import os
from dotenv import load_dotenv

# Carrega as informações do arquivo .env
load_dotenv()

# Recupera a chave da Google Books API
GOOGLE_BOOKS_API_KEY = os.getenv("GOOGLE_BOOKS_API_KEY")

print("Chave carregada:", bool(GOOGLE_BOOKS_API_KEY)) #temporário

app = Flask(__name__)
app.secret_key = "chave-temporaria-minha-biblioteca"

from views import *

print(app.url_map)

if __name__ == "__main__":
    app.run()