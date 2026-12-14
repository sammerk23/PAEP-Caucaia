from itertools import count


class Store:
    def __init__(self):
        self.reset()

    def reset(self):
        self.alunos, self.disciplinas, self.notas, self.eventos = {}, {}, {}, {}
        self._ids = {k: count(1) for k in ("alunos", "disciplinas", "notas", "eventos")}

    def novo_id(self, colecao):
        return next(self._ids[colecao])


store = Store()
