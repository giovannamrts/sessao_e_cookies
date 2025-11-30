from flask import Flask, render_template, request, redirect, url_for, session, make_response, abort
from datetime import timedelta
import functools

app = Flask(__name__)
app.secret_key = "troque_essa_chave_para_algo_secreto"  
app.permanent_session_lifetime = timedelta(minutes=30)

VALID_USER = {"username": "aluno", "password": "senha123"}
NOTICIAS = [
    {"id": 1, "titulo": "Time A vence campeonato", "categoria": "Esportes", "conteudo": "Resumo da partida..."},
    {"id": 2, "titulo": "Atleta quebra recorde", "categoria": "Esportes", "conteudo": "Detalhes do recorde..."},
    {"id": 3, "titulo": "Treinamento inovador", "categoria": "Esportes", "conteudo": "Novas técnicas..."},
    {"id": 4, "titulo": "Filme X estreia", "categoria": "Entretenimento", "conteudo": "Sinopse do filme..."},
    {"id": 5, "titulo": "Show Y anuncia turnê", "categoria": "Entretenimento", "conteudo": "Datas e locais..."},
    {"id": 6, "titulo": "Entrevista com celebridade", "categoria": "Entretenimento", "conteudo": "Trechos da entrevista..."},
    {"id": 7, "titulo": "Parque Z reabre", "categoria": "Lazer", "conteudo": "Horários e atrações..."},
    {"id": 8, "titulo": "Roteiro para fim de semana", "categoria": "Lazer", "conteudo": "Sugestões de programas..."},
    {"id": 9, "titulo": "Receita fácil de domingo", "categoria": "Lazer", "conteudo": "Ingredientes e modo..."},
]

CATEGORIES = ["Esportes", "Entretenimento", "Lazer"]

def login_required(route):
    @functools.wraps(route)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return route(*args, **kwargs)
    return wrapped

@app.context_processor
def inject_user_theme():
    username = session.get("username")
    theme = request.cookies.get("theme", "claro")  
    views = session.get("views", 0)
    return dict(current_user=username, current_theme=theme, views=views)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nome = request.form.get("username", "").strip()
        senha = request.form.get("password", "")
        if nome == VALID_USER["username"] and senha == VALID_USER["password"]:
            session.clear()
            session["username"] = nome
            session["views"] = 0  
            session.permanent = True  
            resp = make_response(redirect(url_for("index")))
            return resp
        else:
            return render_template("login.html", error="Usuário ou senha incorretos.")
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    resp = make_response(redirect(url_for("login")))
    resp.set_cookie("theme", "", expires=0)
    resp.set_cookie("last_category", "", expires=0)
    return resp

@app.route("/set_theme/<string:theme>")
@login_required
def set_theme(theme):
    if theme not in ("claro", "escuro"):
        abort(400)
    resp = make_response(redirect(request.referrer or url_for("index")))
    resp.set_cookie("theme", theme, max_age=1800, httponly=False)
    return resp

@app.route("/")
@login_required
def index():
   
    session["views"] = session.get("views", 0) + 1

    categoria = request.args.get("categoria")
    if categoria and categoria in CATEGORIES:
        resp = make_response(render_template("index.html",
                                             noticias=[n for n in NOTICIAS if n["categoria"] == categoria],
                                             categorias=CATEGORIES,
                                             selected=categoria))
        resp.set_cookie("last_category", categoria, max_age=1800, httponly=False)
        return resp


    last_cat = request.cookies.get("last_category")
    if last_cat and last_cat in CATEGORIES:
        noticias = [n for n in NOTICIAS if n["categoria"] == last_cat]
        return render_template("index.html", noticias=noticias, categorias=CATEGORIES, selected=last_cat)


    return render_template("index.html", noticias=NOTICIAS, categorias=CATEGORIES, selected="Todas")


@app.route("/noticia/<int:noticia_id>")
@login_required
def noticia(noticia_id):
    noticia = next((n for n in NOTICIAS if n["id"] == noticia_id), None)
    if not noticia:
        abort(404)
    return render_template("noticia.html", noticia=noticia)

if __name__ == "__main__":
    app.run(debug=True)
