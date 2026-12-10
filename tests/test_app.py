import os
import sys
import tempfile

import pytest

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(_tmp, "test.db")
os.environ["ADMIN_USER"] = "admin"
os.environ["ADMIN_PASSWORD"] = "teste123"
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import app, Category, Quiz, Question  # noqa: E402


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    return app.test_client()


def login(client):
    return client.post("/admin/login", data={"username": "admin", "password": "teste123"})


def test_home_lists_seed_categories(client):
    html = client.get("/").get_data(as_text=True)
    for name in ("Matemática", "Ciências", "Geografia"):
        assert name in html


def test_category_and_quiz_pages(client):
    with app.app_context():
        cat_id = Category.query.first().id
        quiz_id = Quiz.query.first().id
    assert client.get(f"/categoria/{cat_id}").status_code == 200
    assert client.get(f"/quiz/{quiz_id}").status_code == 200
    assert client.get("/quiz/99999").status_code == 404


def test_quiz_scoring_all_correct_and_blank(client):
    with app.app_context():
        quiz = Quiz.query.first()
        answers = {str(q.id): next(o.id for o in q.options if o.correct) for q in quiz.questions}
        total, quiz_id = len(quiz.questions), quiz.id
    ok = client.post(f"/quiz/{quiz_id}", data=answers).get_data(as_text=True)
    assert f"{total}" in ok
    blank = client.post(f"/quiz/{quiz_id}", data={}).get_data(as_text=True)
    assert "Não respondida" in blank


def test_admin_requires_login(client):
    resp = client.get("/admin")
    assert resp.status_code == 302 and "/admin/login" in resp.headers["Location"]


def test_admin_wrong_password(client):
    resp = client.post("/admin/login", data={"username": "admin", "password": "errada"})
    assert resp.status_code == 200
    assert "inválidos" in resp.get_data(as_text=True)


def test_admin_can_create_category_quiz_question(client):
    login(client)
    client.post("/admin/categoria", data={"name": "História", "description": "Passado"})
    with app.app_context():
        cat = Category.query.filter_by(name="História").first()
        assert cat is not None
        cat_id = cat.id
    client.post("/admin/quiz", data={"title": "Brasil Colônia", "category_id": cat_id})
    with app.app_context():
        quiz = Quiz.query.filter_by(title="Brasil Colônia").first()
        assert quiz is not None
        quiz_id = quiz.id
    client.post("/admin/pergunta", data={
        "quiz_id": quiz_id, "text": "Ano do descobrimento?",
        "option1": "1500", "option2": "1822", "option3": "1889", "option4": "1964", "correct": 1})
    with app.app_context():
        assert Question.query.filter_by(quiz_id=quiz_id).count() == 1


def test_question_validation_rejects_incomplete(client):
    login(client)
    with app.app_context():
        quiz_id = Quiz.query.first().id
        before = Question.query.count()
    client.post("/admin/pergunta", data={"quiz_id": quiz_id, "text": "x", "option1": "a", "correct": 1})
    with app.app_context():
        assert Question.query.count() == before


def test_delete_category_cascades(client):
    login(client)
    client.post("/admin/categoria", data={"name": "Temp"})
    with app.app_context():
        cid = Category.query.filter_by(name="Temp").first().id
    client.post(f"/admin/excluir-categoria/{cid}")
    with app.app_context():
        assert Category.query.get(cid) is None
