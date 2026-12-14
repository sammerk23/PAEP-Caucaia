import pytest

from app import create_app
from app.models.store import store


@pytest.fixture
def client():
    store.reset()
    return create_app().test_client()


ALUNO = {"nome": "Maria Silva", "email": "maria@escola.com",
         "matricula": 1, "data_nascimento": "2012-05-14"}


def test_crud_aluno(client):
    r = client.post("/api/alunos", json=ALUNO)
    assert r.status_code == 201 and r.json["id_aluno"] == 1
    assert client.get("/api/alunos").json[0]["nome"] == "Maria Silva"
    assert client.put("/api/alunos/1", json={"nome": "Maria S."}).json["nome"] == "Maria S."
    assert client.delete("/api/alunos/1").status_code == 204
    assert client.get("/api/alunos/1").status_code == 404


def test_validacoes_aluno(client):
    assert client.post("/api/alunos", json={"nome": "x"}).status_code == 400
    assert client.post("/api/alunos", json={**ALUNO, "data_nascimento": "2999-01-01"}).status_code == 400
    client.post("/api/alunos", json=ALUNO)
    assert client.post("/api/alunos", json=ALUNO).status_code == 409


def test_boletim(client):
    client.post("/api/alunos", json=ALUNO)
    client.post("/api/disciplinas", json={"nome": "Matemática", "codigo": "MAT", "carga_horaria": 80})
    for bim, v in ((1, 8), (2, 9)):
        r = client.post("/api/notas", json={"id_aluno": 1, "id_disciplina": 1, "valor": v, "bimestre": bim})
        assert r.status_code == 201
    b = client.get("/api/alunos/1/boletim").json
    assert b["boletim"][0]["media"] == 8.5
    assert client.post("/api/notas", json={"id_aluno": 1, "id_disciplina": 1,
                                           "valor": 11, "bimestre": 1}).status_code == 400
    assert client.post("/api/notas", json={"id_aluno": 9, "id_disciplina": 1,
                                           "valor": 5, "bimestre": 1}).status_code == 404


def test_eventos_ordenados(client):
    client.post("/api/eventos", json={"titulo": "B", "data_evento": "2026-05-01"})
    client.post("/api/eventos", json={"titulo": "A", "data_evento": "2026-03-01"})
    assert [e["titulo"] for e in client.get("/api/eventos").json] == ["A", "B"]
    assert client.delete("/api/eventos/1").status_code == 204
    assert client.delete("/api/eventos/1").status_code == 404


def test_docs(client):
    assert "/api/alunos" in client.get("/api/openapi.json").json["paths"]
    assert client.get("/api/docs").status_code == 200
