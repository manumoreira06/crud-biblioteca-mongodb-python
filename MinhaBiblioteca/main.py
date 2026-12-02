from flask import Flask
import os
from dotenv import load_dotenv

# Carrega as informações do arquivo .env
load_dotenv()

# Recupera a chave da Google Books API
GOOGLE_BOOKS_API_KEY = os.getenv("GOOGLE_BOOKS_API_KEY")


app = Flask(__name__)
app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "chave-temporaria-minha-biblioteca"
)

from views import *

print(app.url_map)

if __name__ == "__main__":
    app.run()