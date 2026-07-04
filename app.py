"""
Sistema de Cadastro de Produtos
Disciplina: Imersao Profissional - Implementacao de uma Aplicacao (UNIASSELVI)
Autor: Gustavo Dos Santos
Tecnologias: Python, Flask e SQLite

Aplicacao web que implementa as operacoes CRUD (Create, Read, Update, Delete)
para o gerenciamento de produtos de um pequeno comercio.
"""
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, g

app = Flask(__name__)
app.config["SECRET_KEY"] = "imersao-profissional-uniasselvi"
DATABASE = "produtos.db"


def get_db():
    """Abre (ou reaproveita) a conexao com o banco de dados SQLite."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    """Encerra a conexao ao final de cada requisicao."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Cria a tabela de produtos caso ela ainda nao exista."""
    db = sqlite3.connect(DATABASE)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS produtos (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            nome      TEXT    NOT NULL,
            categoria TEXT    NOT NULL,
            preco     REAL    NOT NULL,
            estoque   INTEGER NOT NULL
        )
        """
    )
    db.commit()
    db.close()


@app.route("/")
def index():
    """Lista todos os produtos cadastrados (operacao READ)."""
    busca = request.args.get("busca", "").strip()
    db = get_db()
    if busca:
        produtos = db.execute(
            "SELECT * FROM produtos WHERE nome LIKE ? ORDER BY nome",
            ("%" + busca + "%",),
        ).fetchall()
    else:
        produtos = db.execute("SELECT * FROM produtos ORDER BY nome").fetchall()
    total = sum(p["preco"] * p["estoque"] for p in produtos)
    return render_template("index.html", produtos=produtos, busca=busca, total=total)


@app.route("/novo", methods=["GET", "POST"])
def novo():
    """Cadastra um novo produto (operacao CREATE)."""
    if request.method == "POST":
        nome = request.form["nome"].strip()
        categoria = request.form["categoria"].strip()
        preco = request.form["preco"]
        estoque = request.form["estoque"]
        if not nome or not categoria or not preco or not estoque:
            flash("Preencha todos os campos obrigatorios.", "erro")
            return render_template("form.html", produto=request.form, acao="Novo")
        db = get_db()
        db.execute(
            "INSERT INTO produtos (nome, categoria, preco, estoque) VALUES (?, ?, ?, ?)",
            (nome, categoria, float(preco), int(estoque)),
        )
        db.commit()
        flash("Produto cadastrado com sucesso!", "ok")
        return redirect(url_for("index"))
    return render_template("form.html", produto=None, acao="Novo")


@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    """Edita um produto existente (operacao UPDATE)."""
    db = get_db()
    produto = db.execute("SELECT * FROM produtos WHERE id = ?", (id,)).fetchone()
    if produto is None:
        flash("Produto nao encontrado.", "erro")
        return redirect(url_for("index"))
    if request.method == "POST":
        db.execute(
            "UPDATE produtos SET nome = ?, categoria = ?, preco = ?, estoque = ? WHERE id = ?",
            (
                request.form["nome"].strip(),
                request.form["categoria"].strip(),
                float(request.form["preco"]),
                int(request.form["estoque"]),
                id,
            ),
        )
        db.commit()
        flash("Produto atualizado com sucesso!", "ok")
        return redirect(url_for("index"))
    return render_template("form.html", produto=produto, acao="Editar")


@app.route("/excluir/<int:id>", methods=["POST"])
def excluir(id):
    """Remove um produto (operacao DELETE)."""
    db = get_db()
    db.execute("DELETE FROM produtos WHERE id = ?", (id,))
    db.commit()
    flash("Produto excluido com sucesso!", "ok")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
