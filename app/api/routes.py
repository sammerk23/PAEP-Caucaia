from datetime import date

from flask import jsonify, request

from app.models.store import store
from . import api


def erro(mensagem, status=400):
    return jsonify({"erro": mensagem}), status


def corpo_json():
    dados = request.get_json(silent=True)
    return dados if isinstance(dados, dict) else None


def faltando(dados, campos):
    return [c for c in campos if dados.get(c) in (None, "")]


def data_valida(texto):
    try:
        return date.fromisoformat(texto)
    except (TypeError, ValueError):
        return None


@api.get("/alunos")
def listar_alunos():
    alunos = list(store.alunos.values())
    turma = request.args.get("id_turma", type=int)
    if turma is not None:
        alunos = [a for a in alunos if a.get("id_turma") == turma]
    return jsonify(alunos)


@api.get("/alunos/<int:id_aluno>")
def obter_aluno(id_aluno):
    aluno = store.alunos.get(id_aluno)
    return jsonify(aluno) if aluno else erro("Aluno não encontrado", 404)


@api.post("/alunos")
def criar_aluno():
    dados = corpo_json()
    if dados is None:
        return erro("Corpo da requisição deve ser um JSON")
    ausentes = faltando(dados, ["nome", "email", "matricula", "data_nascimento"])
    if ausentes:
        return erro(f"Campos obrigatórios ausentes: {', '.join(ausentes)}")
    nascimento = data_valida(dados["data_nascimento"])
    if nascimento is None or nascimento > date.today():
        return erro("data_nascimento deve estar no formato AAAA-MM-DD e não pode ser futura")
    if not isinstance(dados["matricula"], int) or isinstance(dados["matricula"], bool):
        return erro("matricula deve ser um número inteiro")
    if any(a["matricula"] == dados["matricula"] or a["email"] == dados["email"]
           for a in store.alunos.values()):
        return erro("Matrícula ou e-mail já cadastrado", 409)
    id_aluno = store.novo_id("alunos")
    store.alunos[id_aluno] = {
        "id_aluno": id_aluno,
        "nome": dados["nome"],
        "email": dados["email"],
        "matricula": dados["matricula"],
        "data_nascimento": dados["data_nascimento"],
        "id_turma": dados.get("id_turma"),
    }
    return jsonify(store.alunos[id_aluno]), 201


@api.put("/alunos/<int:id_aluno>")
def atualizar_aluno(id_aluno):
    aluno = store.alunos.get(id_aluno)
    if not aluno:
        return erro("Aluno não encontrado", 404)
    dados = corpo_json()
    if dados is None:
        return erro("Corpo da requisição deve ser um JSON")
    if "data_nascimento" in dados and data_valida(dados["data_nascimento"]) is None:
        return erro("data_nascimento deve estar no formato AAAA-MM-DD")
    for campo in ("nome", "email", "data_nascimento", "id_turma"):
        if campo in dados:
            aluno[campo] = dados[campo]
    return jsonify(aluno)


@api.delete("/alunos/<int:id_aluno>")
def remover_aluno(id_aluno):
    if store.alunos.pop(id_aluno, None) is None:
        return erro("Aluno não encontrado", 404)
    store.notas = {k: n for k, n in store.notas.items() if n["id_aluno"] != id_aluno}
    return "", 204


@api.get("/disciplinas")
def listar_disciplinas():
    return jsonify(list(store.disciplinas.values()))


@api.post("/disciplinas")
def criar_disciplina():
    dados = corpo_json()
    if dados is None:
        return erro("Corpo da requisição deve ser um JSON")
    ausentes = faltando(dados, ["nome", "codigo", "carga_horaria"])
    if ausentes:
        return erro(f"Campos obrigatórios ausentes: {', '.join(ausentes)}")
    if any(d["codigo"] == dados["codigo"] for d in store.disciplinas.values()):
        return erro("Código de disciplina já cadastrado", 409)
    id_disc = store.novo_id("disciplinas")
    store.disciplinas[id_disc] = {
        "id_disciplina": id_disc,
        "nome": dados["nome"],
        "codigo": dados["codigo"],
        "carga_horaria": dados["carga_horaria"],
        "descricao": dados.get("descricao"),
    }
    return jsonify(store.disciplinas[id_disc]), 201


@api.post("/notas")
def lancar_nota():
    dados = corpo_json()
    if dados is None:
        return erro("Corpo da requisição deve ser um JSON")
    ausentes = faltando(dados, ["id_aluno", "id_disciplina", "valor", "bimestre"])
    if ausentes:
        return erro(f"Campos obrigatórios ausentes: {', '.join(ausentes)}")
    if dados["id_aluno"] not in store.alunos:
        return erro("Aluno não encontrado", 404)
    if dados["id_disciplina"] not in store.disciplinas:
        return erro("Disciplina não encontrada", 404)
    valor = dados["valor"]
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not 0 <= valor <= 10:
        return erro("valor deve ser um número entre 0 e 10")
    if dados["bimestre"] not in (1, 2, 3, 4):
        return erro("bimestre deve ser 1, 2, 3 ou 4")
    id_nota = store.novo_id("notas")
    store.notas[id_nota] = {
        "id_nota": id_nota,
        "id_aluno": dados["id_aluno"],
        "id_disciplina": dados["id_disciplina"],
        "valor": valor,
        "bimestre": dados["bimestre"],
        "data_lancamento": date.today().isoformat(),
    }
    return jsonify(store.notas[id_nota]), 201


@api.get("/alunos/<int:id_aluno>/boletim")
def boletim(id_aluno):
    if id_aluno not in store.alunos:
        return erro("Aluno não encontrado", 404)
    por_disciplina = {}
    for n in store.notas.values():
        if n["id_aluno"] == id_aluno:
            por_disciplina.setdefault(n["id_disciplina"], []).append(n)
    itens = []
    for id_disc, notas in por_disciplina.items():
        media = sum(n["valor"] for n in notas) / len(notas)
        itens.append({
            "disciplina": store.disciplinas[id_disc]["nome"],
            "notas": [{"bimestre": n["bimestre"], "valor": n["valor"]}
                      for n in sorted(notas, key=lambda n: n["bimestre"])],
            "media": round(media, 2),
        })
    return jsonify({"aluno": store.alunos[id_aluno]["nome"], "boletim": itens})


@api.get("/eventos")
def listar_eventos():
    eventos = sorted(store.eventos.values(), key=lambda e: e["data_evento"])
    return jsonify(eventos)


@api.post("/eventos")
def criar_evento():
    dados = corpo_json()
    if dados is None:
        return erro("Corpo da requisição deve ser um JSON")
    ausentes = faltando(dados, ["titulo", "data_evento"])
    if ausentes:
        return erro(f"Campos obrigatórios ausentes: {', '.join(ausentes)}")
    if data_valida(dados["data_evento"]) is None:
        return erro("data_evento deve estar no formato AAAA-MM-DD")
    id_evento = store.novo_id("eventos")
    store.eventos[id_evento] = {
        "id_evento": id_evento,
        "titulo": dados["titulo"],
        "data_evento": dados["data_evento"],
        "descricao": dados.get("descricao"),
        "localizacao": dados.get("localizacao"),
    }
    return jsonify(store.eventos[id_evento]), 201


@api.delete("/eventos/<int:id_evento>")
def remover_evento(id_evento):
    if store.eventos.pop(id_evento, None) is None:
        return erro("Evento não encontrado", 404)
    return "", 204
