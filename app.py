import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "troque-esta-chave-antes-de-publicar")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///" + os.path.join(app.instance_path, "quiz.db"))
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    description = db.Column(db.String(240), default="")
    quizzes = db.relationship("Quiz", backref="category", cascade="all, delete-orphan")

class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(240), default="")
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    published = db.Column(db.Boolean, default=True)
    questions = db.relationship("Question", backref="quiz", cascade="all, delete-orphan", order_by="Question.id")

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable=False)
    text = db.Column(db.String(500), nullable=False)
    options = db.relationship("Option", backref="question", cascade="all, delete-orphan", order_by="Option.id")

class Option(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("question.id"), nullable=False)
    text = db.Column(db.String(240), nullable=False)
    correct = db.Column(db.Boolean, default=False)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper

def seed():
    if Category.query.first():
        return
    samples = [
        ("Matemática", "Desafie seu raciocínio com números e operações.", "Desafio de Matemática", [
            ("Quanto é 7 × 8?", ["54", "56", "64", "58"], 1),
            ("Qual é a metade de 90?", ["40", "45", "50", "55"], 1),
            ("Quanto é 125 + 75?", ["180", "190", "200", "210"], 2)]),
        ("Ciências", "Explore a natureza, o corpo humano e o planeta.", "Descobrindo as Ciências", [
            ("Qual planeta é conhecido como Planeta Vermelho?", ["Vênus", "Marte", "Júpiter", "Saturno"], 1),
            ("Qual órgão bombeia o sangue?", ["Pulmão", "Cérebro", "Coração", "Estômago"], 2),
            ("Qual é a principal fonte de energia da Terra?", ["Lua", "Sol", "Vento", "Mar"], 1)]),
        ("Geografia", "Conheça lugares, paisagens e nosso planeta.", "Geografia do Brasil", [
            ("Qual é a capital do Brasil?", ["Rio de Janeiro", "São Paulo", "Brasília", "Salvador"], 2),
            ("Em qual continente fica o Brasil?", ["Europa", "América do Sul", "Ásia", "África"], 1),
            ("Qual oceano banha o litoral brasileiro?", ["Índico", "Pacífico", "Atlântico", "Ártico"], 2)])
    ]
    for cname, desc, qtitle, questions in samples:
        cat = Category(name=cname, description=desc)
        db.session.add(cat); db.session.flush()
        quiz = Quiz(title=qtitle, description="Responda às perguntas e confira seu resultado.", category_id=cat.id)
        db.session.add(quiz); db.session.flush()
        for text, opts, correct in questions:
            q = Question(text=text, quiz_id=quiz.id); db.session.add(q); db.session.flush()
            for i, opt in enumerate(opts):
                db.session.add(Option(text=opt, question_id=q.id, correct=(i == correct)))
    db.session.commit()

with app.app_context():
    os.makedirs(app.instance_path, exist_ok=True)
    db.create_all()
    seed()

@app.route("/")
def index():
    categories = Category.query.order_by(Category.name).all()
    return render_template("index.html", categories=categories)

@app.route("/categoria/<int:category_id>")
def category(category_id):
    cat = Category.query.get_or_404(category_id)
    quizzes = Quiz.query.filter_by(category_id=cat.id, published=True).all()
    return render_template("category.html", category=cat, quizzes=quizzes)

@app.route("/quiz/<int:quiz_id>", methods=["GET", "POST"])
def take_quiz(quiz_id):
    quiz = Quiz.query.filter_by(id=quiz_id, published=True).first_or_404()
    questions = quiz.questions
    if request.method == "POST":
        score = 0
        results = []
        for q in questions:
            selected = request.form.get(str(q.id), type=int)
            correct = next((o for o in q.options if o.correct), None)
            is_correct = bool(correct and selected == correct.id)
            score += int(is_correct)
            results.append({"question": q.text, "correct": is_correct,
                            "chosen": next((o.text for o in q.options if o.id == selected), "Não respondida"),
                            "answer": correct.text if correct else "Gabarito não cadastrado"})
        return render_template("result.html", quiz=quiz, score=score, total=len(questions), results=results)
    return render_template("quiz.html", quiz=quiz, questions=questions)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = os.environ.get("ADMIN_USER", "admin")
        password_hash = os.environ.get("ADMIN_PASSWORD_HASH")
        # Para facilitar o primeiro uso local: senha inicial admin123. Troque antes de publicar.
        valid_password = check_password_hash(password_hash, request.form.get("password", "")) if password_hash else request.form.get("password") == os.environ.get("ADMIN_PASSWORD", "admin123")
        if request.form.get("username") == username and valid_password:
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Usuário ou senha inválidos.", "error")
    return render_template("admin/login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    return render_template("admin/dashboard.html", categories=Category.query.order_by(Category.name).all())

@app.route("/admin/categoria", methods=["POST"])
@admin_required
def add_category():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    if not name:
        flash("Informe o nome da categoria.", "error")
    elif Category.query.filter_by(name=name).first():
        flash("Essa categoria já existe.", "error")
    else:
        db.session.add(Category(name=name, description=description)); db.session.commit()
        flash("Categoria cadastrada!", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/quiz", methods=["POST"])
@admin_required
def add_quiz():
    title = request.form.get("title", "").strip()
    category_id = request.form.get("category_id", type=int)
    if title and Category.query.get(category_id):
        db.session.add(Quiz(title=title, description=request.form.get("description", "").strip(), category_id=category_id))
        db.session.commit(); flash("Quiz cadastrado!", "success")
    else:
        flash("Informe um título e uma categoria válida.", "error")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/pergunta", methods=["POST"])
@admin_required
def add_question():
    quiz = Quiz.query.get(request.form.get("quiz_id", type=int))
    text = request.form.get("text", "").strip()
    opts = [request.form.get(f"option{i}", "").strip() for i in range(1, 5)]
    correct = request.form.get("correct", type=int)
    if not quiz or not text or any(not o for o in opts) or correct not in range(1, 5):
        flash("Preencha a pergunta, as quatro alternativas e marque a correta.", "error")
    else:
        q = Question(text=text, quiz_id=quiz.id); db.session.add(q); db.session.flush()
        for i, value in enumerate(opts, 1):
            db.session.add(Option(text=value, question_id=q.id, correct=(i == correct)))
        db.session.commit(); flash("Pergunta cadastrada!", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/excluir-categoria/<int:item_id>", methods=["POST"])
@admin_required
def delete_category(item_id):
    item = Category.query.get_or_404(item_id)
    db.session.delete(item); db.session.commit()
    flash("Categoria excluída.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/excluir-quiz/<int:item_id>", methods=["POST"])
@admin_required
def delete_quiz(item_id):
    item = Quiz.query.get_or_404(item_id)
    db.session.delete(item); db.session.commit()
    flash("Quiz excluído.", "success")
    return redirect(url_for("admin_dashboard"))

if __name__ == "__main__":
    # Debug desligado por padrão; para desenvolvimento local use FLASK_DEBUG=1.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
