"""Grafo direcionado da linhagem de dados do lakehouse.

Vértice = tabela. Aresta origem -> destino = "destino é construída a partir de origem".
Representação: lista de adjacência (dict de tabela -> lista de tabelas que leem dela).
A lista (em vez de set) mantém a ordem de inserção, então os resultados são sempre os mesmos.
"""

import csv
from pathlib import Path

CAMINHO_CSV = Path(__file__).parent / "dependencias.csv"


class Grafo:
    def __init__(self):
        self._adj = {}

    def adicionar_vertice(self, v):
        """O(1). Não faz nada se o vértice já existir."""
        if v not in self._adj:
            self._adj[v] = []

    def adicionar_aresta(self, origem, destino):
        """O(grau(origem)) por causa da checagem de duplicata. Aresta repetida é ignorada."""
        if origem == destino:
            raise ValueError(f"Uma tabela não pode depender de si mesma: {origem}")
        self.adicionar_vertice(origem)
        self.adicionar_vertice(destino)
        if destino not in self._adj[origem]:
            self._adj[origem].append(destino)

    def vertices(self):
        """Cópia da lista de vértices, na ordem em que foram inseridos."""
        return list(self._adj)

    def vizinhos(self, v):
        """Cópia das tabelas que leem de v. KeyError se v não existir."""
        if v not in self._adj:
            raise KeyError(f"Tabela desconhecida: {v}")
        return list(self._adj[v])

    def num_arestas(self):
        return sum(len(destinos) for destinos in self._adj.values())

    def reverso(self):
        """Novo grafo com todas as arestas invertidas, em O(V + E).

        No reverso, os vizinhos de uma tabela são as tabelas de onde ela lê.
        """
        rev = Grafo()
        for v in self._adj:
            rev.adicionar_vertice(v)
        for origem, destinos in self._adj.items():
            for destino in destinos:
                rev.adicionar_aresta(destino, origem)
        return rev

    def __contains__(self, v):
        return v in self._adj

    def __len__(self):
        return len(self._adj)


def carregar_csv(caminho=CAMINHO_CSV):
    """Lê um CSV com colunas origem,destino e monta o grafo."""
    grafo = Grafo()
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo)
        if leitor.fieldnames is None or {"origem", "destino"} - set(leitor.fieldnames):
            raise ValueError("O CSV precisa ter as colunas origem e destino")
        for linha in leitor:
            origem = (linha["origem"] or "").strip()
            destino = (linha["destino"] or "").strip()
            if not origem or not destino:
                raise ValueError(f"Linha {leitor.line_num}: origem e destino são obrigatórios")
            try:
                grafo.adicionar_aresta(origem, destino)
            except ValueError as erro:
                raise ValueError(f"Linha {leitor.line_num}: {erro}") from None
    return grafo
