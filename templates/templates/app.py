import os
from dotenv import load_dotenv

load_dotenv()  # carrega as variáveis do .env

app.secret_key = os.getenv("SECRET_KEY")

from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "uma_chave_muito_secreta_que_voce_deve_trocar"

# --- Banco de dados ---
def init_db():
    conn = sqlite3.connect("agenda.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contatos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            email TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# --- Funções CRUD ---
def listar_contatos():
    conn = sqlite3.connect("agenda.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM contatos")
    contatos = cursor.fetchall()
    conn.close()
    return contatos

def inserir_contato(nome, telefone, email):
    conn = sqlite3.connect("agenda.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO contatos (nome, telefone, email) VALUES (?, ?, ?)", (nome, telefone, email))
    conn.commit()
    conn.close()

def atualizar_contato(id, nome, telefone, email):
    conn = sqlite3.connect("agenda.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE contatos SET nome=?, telefone=?, email=? WHERE id=?", (nome, telefone, email, id))
    conn.commit()
    conn.close()

def deletar_contato(id):
    conn = sqlite3.connect("agenda.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM contatos WHERE id=?", (id,))
    conn.commit()
    conn.close()

# --- Funções de usuário ---
def criar_usuario(username, senha):
    conn = sqlite3.connect("agenda.db")
    cursor = conn.cursor()
    hash_senha = generate_password_hash(senha)
    cursor.execute("INSERT INTO usuarios (username, senha) VALUES (?, ?)", (username, hash_senha))
    conn.commit()
    conn.close()

def autenticar(username, senha):
    conn = sqlite3.connect("agenda.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE username=?", (username,))
    user = cursor.fetchone()
    conn.close()
    if user and check_password_hash(user[2], senha):
        return True
    return False

# --- Decorador para rotas protegidas ---
def login_obrigatorio(func):
    def wrapper(*args, **kwargs):
        if "usuario" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

# --- Rotas ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        senha = request.form["senha"]
        if autenticar(username, senha):
            session["usuario"] = username
            return redirect(url_for("index"))
        else:
            return "Usuário ou senha incorretos!"
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect(url_for("login"))

@app.route("/")
@login_obrigatorio
def index():
    contatos = listar_contatos()
    return render_template("index.html", contatos=contatos, contato_editar=None)

@app.route("/add", methods=["POST"])
@login_obrigatorio
def add():
    inserir_contato(request.form["nome"], request.form["telefone"], request.form["email"])
    return redirect(url_for("index"))

@app.route("/delete/<int:id>")
@login_obrigatorio
def delete(id):
    deletar_contato(id)
    return redirect(url_for("index"))

@app.route("/edit/<int:id>")
@login_obrigatorio
def edit(id):
    contatos = listar_contatos()
    contato_editar = next((c for c in contatos if c[0] == id), None)
    return render_template("index.html", contatos=contatos, contato_editar=contato_editar)

@app.route("/update/<int:id>", methods=["POST"])
@login_obrigatorio
def update(id):
    atualizar_contato(id, request.form["nome"], request.form["telefone"], request.form["email"])
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    # criar_usuario("admin", "1234") # Rode uma vez para criar o admin
    app.run(debug=True)
