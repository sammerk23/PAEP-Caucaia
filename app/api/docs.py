from flask import Blueprint, jsonify

docs = Blueprint("docs", __name__, url_prefix="/api")


def _ref(nome):
    return {"$ref": f"#/components/schemas/{nome}"}


def _json(schema):
    return {"application/json": {"schema": schema}}


def _resp(desc, schema=None):
    r = {"description": desc}
    if schema:
        r["content"] = _json(schema)
    return r


ERRO = _resp("Erro", _ref("Erro"))
ID = lambda nome: {"name": nome, "in": "path", "required": True, "schema": {"type": "integer"}, "example": 1}

SPEC = {
    "openapi": "3.0.3",
    "info": {
        "title": "PAEP Caucaia - API",
        "version": "1.0.0",
        "description": (
            "API do Painel de Acompanhamento Escolar para Pais/Responsáveis. "
            "Permite cadastrar alunos e disciplinas, lançar notas, consultar o boletim "
            "e gerenciar o calendário de eventos escolares. Os dados ficam em memória "
            "e são reiniciados quando o servidor é reiniciado."
        ),
    },
    "servers": [{"url": "/", "description": "Servidor atual"}],
    "tags": [
        {"name": "Alunos", "description": "Cadastro de alunos"},
        {"name": "Disciplinas", "description": "Cadastro de disciplinas"},
        {"name": "Notas", "description": "Lançamento de notas e boletim"},
        {"name": "Eventos", "description": "Calendário de eventos escolares"},
    ],
    "paths": {
        "/api/alunos": {
            "get": {
                "tags": ["Alunos"], "summary": "Lista alunos",
                "parameters": [{"name": "id_turma", "in": "query", "schema": {"type": "integer"},
                                "description": "Filtra por turma"}],
                "responses": {"200": _resp("Lista de alunos", {"type": "array", "items": _ref("Aluno")})},
            },
            "post": {
                "tags": ["Alunos"], "summary": "Cadastra um aluno",
                "requestBody": {"required": True, "content": _json(_ref("AlunoEntrada"))},
                "responses": {"201": _resp("Aluno criado", _ref("Aluno")),
                              "400": ERRO, "409": ERRO},
            },
        },
        "/api/alunos/{id_aluno}": {
            "parameters": [ID("id_aluno")],
            "get": {"tags": ["Alunos"], "summary": "Busca um aluno",
                    "responses": {"200": _resp("Aluno", _ref("Aluno")), "404": ERRO}},
            "put": {"tags": ["Alunos"], "summary": "Atualiza dados de um aluno",
                    "requestBody": {"required": True, "content": _json(_ref("AlunoEntrada"))},
                    "responses": {"200": _resp("Aluno atualizado", _ref("Aluno")),
                                  "400": ERRO, "404": ERRO}},
            "delete": {"tags": ["Alunos"], "summary": "Remove um aluno e suas notas",
                       "responses": {"204": _resp("Removido"), "404": ERRO}},
        },
        "/api/alunos/{id_aluno}/boletim": {
            "parameters": [ID("id_aluno")],
            "get": {"tags": ["Notas"], "summary": "Boletim do aluno (notas e média por disciplina)",
                    "responses": {"200": _resp("Boletim", _ref("Boletim")), "404": ERRO}},
        },
        "/api/disciplinas": {
            "get": {"tags": ["Disciplinas"], "summary": "Lista disciplinas",
                    "responses": {"200": _resp("Lista", {"type": "array", "items": _ref("Disciplina")})}},
            "post": {"tags": ["Disciplinas"], "summary": "Cadastra uma disciplina",
                     "requestBody": {"required": True, "content": _json(_ref("DisciplinaEntrada"))},
                     "responses": {"201": _resp("Criada", _ref("Disciplina")), "400": ERRO, "409": ERRO}},
        },
        "/api/notas": {
            "post": {"tags": ["Notas"], "summary": "Lança uma nota",
                     "requestBody": {"required": True, "content": _json(_ref("NotaEntrada"))},
                     "responses": {"201": _resp("Nota lançada", _ref("Nota")),
                                   "400": ERRO, "404": ERRO}},
        },
        "/api/eventos": {
            "get": {"tags": ["Eventos"], "summary": "Lista eventos ordenados por data",
                    "responses": {"200": _resp("Lista", {"type": "array", "items": _ref("Evento")})}},
            "post": {"tags": ["Eventos"], "summary": "Cria um evento",
                     "requestBody": {"required": True, "content": _json(_ref("EventoEntrada"))},
                     "responses": {"201": _resp("Criado", _ref("Evento")), "400": ERRO}},
        },
        "/api/eventos/{id_evento}": {
            "parameters": [ID("id_evento")],
            "delete": {"tags": ["Eventos"], "summary": "Remove um evento",
                       "responses": {"204": _resp("Removido"), "404": ERRO}},
        },
    },
    "components": {"schemas": {
        "Erro": {"type": "object", "properties": {"erro": {"type": "string"}},
                 "example": {"erro": "Aluno não encontrado"}},
        "AlunoEntrada": {
            "type": "object", "required": ["nome", "email", "matricula", "data_nascimento"],
            "properties": {
                "nome": {"type": "string", "example": "Maria Silva"},
                "email": {"type": "string", "example": "maria@escola.com"},
                "matricula": {"type": "integer", "example": 20260001},
                "data_nascimento": {"type": "string", "format": "date", "example": "2012-05-14"},
                "id_turma": {"type": "integer", "nullable": True, "example": 1},
            },
        },
        "Aluno": {
            "allOf": [{"type": "object", "properties": {"id_aluno": {"type": "integer", "example": 1}}},
                      _ref("AlunoEntrada")],
        },
        "DisciplinaEntrada": {
            "type": "object", "required": ["nome", "codigo", "carga_horaria"],
            "properties": {
                "nome": {"type": "string", "example": "Matemática"},
                "codigo": {"type": "string", "example": "MAT01"},
                "carga_horaria": {"type": "integer", "example": 80},
                "descricao": {"type": "string", "nullable": True},
            },
        },
        "Disciplina": {
            "allOf": [{"type": "object", "properties": {"id_disciplina": {"type": "integer", "example": 1}}},
                      _ref("DisciplinaEntrada")],
        },
        "NotaEntrada": {
            "type": "object", "required": ["id_aluno", "id_disciplina", "valor", "bimestre"],
            "properties": {
                "id_aluno": {"type": "integer", "example": 1},
                "id_disciplina": {"type": "integer", "example": 1},
                "valor": {"type": "number", "minimum": 0, "maximum": 10, "example": 8.5},
                "bimestre": {"type": "integer", "enum": [1, 2, 3, 4], "example": 1},
            },
        },
        "Nota": {
            "allOf": [{"type": "object", "properties": {
                "id_nota": {"type": "integer", "example": 1},
                "data_lancamento": {"type": "string", "format": "date"}}},
                _ref("NotaEntrada")],
        },
        "Boletim": {
            "type": "object",
            "properties": {
                "aluno": {"type": "string", "example": "Maria Silva"},
                "boletim": {"type": "array", "items": {"type": "object", "properties": {
                    "disciplina": {"type": "string", "example": "Matemática"},
                    "notas": {"type": "array", "items": {"type": "object", "properties": {
                        "bimestre": {"type": "integer"}, "valor": {"type": "number"}}}},
                    "media": {"type": "number", "example": 8.5}}}},
            },
        },
        "EventoEntrada": {
            "type": "object", "required": ["titulo", "data_evento"],
            "properties": {
                "titulo": {"type": "string", "example": "Reunião de pais"},
                "data_evento": {"type": "string", "format": "date", "example": "2026-03-20"},
                "descricao": {"type": "string", "nullable": True},
                "localizacao": {"type": "string", "nullable": True, "example": "Auditório"},
            },
        },
        "Evento": {
            "allOf": [{"type": "object", "properties": {"id_evento": {"type": "integer", "example": 1}}},
                      _ref("EventoEntrada")],
        },
    }},
}

SWAGGER_HTML = """<!DOCTYPE html>
<html lang="pt-br"><head><meta charset="utf-8"><title>PAEP Caucaia - API Docs</title>
<link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css"></head>
<body><div id="swagger-ui"></div>
<script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url: "/api/openapi.json", dom_id: "#swagger-ui"});</script>
</body></html>"""


@docs.get("/openapi.json")
def openapi():
    return jsonify(SPEC)


@docs.get("/docs")
def swagger_ui():
    return SWAGGER_HTML
