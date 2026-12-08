"""Busca em profundidade (DFS) sobre o grafo da linhagem.

A DFS é iterativa, com pilha explícita, para não estourar o limite de recursão do
Python em cadeias longas de tabelas.

Cada tabela tem uma cor:
- BRANCO: ainda não visitada;
- CINZA:  visitada, mas a DFS ainda está explorando o que vem depois dela;
- PRETO:  ela e tudo o que vem depois dela já foram explorados.

Encontrar uma aresta para uma tabela CINZA significa voltar para alguém que ainda
está na pilha, ou seja, um ciclo (dependência circular).
"""

from bfs import bfs

BRANCO, CINZA, PRETO = 0, 1, 2


class CicloEncontrado(Exception):
    def __init__(self, ciclo):
        self.ciclo = ciclo
        super().__init__("Dependência circular: " + " -> ".join(str(t) for t in ciclo))


def _dfs(grafo):
    """Percorre o grafo inteiro com DFS.

    Retorna (pos_ordem, None) se não houver ciclo, onde pos_ordem lista as tabelas na
    ordem em que ficaram PRETAS, ou (None, ciclo) assim que encontrar um ciclo.
    Tempo O(V + E) e memória auxiliar O(V).
    """
    cor = {v: BRANCO for v in grafo.vertices()}
    pos_ordem = []

    for inicio in grafo.vertices():
        if cor[inicio] != BRANCO:
            continue
        cor[inicio] = CINZA
        # Cada item da pilha guarda a tabela e um iterador sobre os vizinhos que faltam visitar
        pilha = [(inicio, iter(grafo.vizinhos(inicio)))]

        while pilha:
            atual, vizinhos = pilha[-1]
            proximo = next(vizinhos, None)

            if proximo is None:
                # Todos os vizinhos de `atual` já foram explorados
                pilha.pop()
                cor[atual] = PRETO
                pos_ordem.append(atual)
            elif cor[proximo] == BRANCO:
                cor[proximo] = CINZA
                pilha.append((proximo, iter(grafo.vizinhos(proximo))))
            elif cor[proximo] == CINZA:
                # `proximo` está na pilha: o trecho da pilha a partir dele forma o ciclo
                caminho = [tabela for tabela, _ in pilha]
                return None, caminho[caminho.index(proximo):] + [proximo]
            # PRETO: já explorada por outro caminho, nada a fazer

    return pos_ordem, None


def encontrar_ciclo(grafo):
    """Um ciclo do grafo, como [a, b, c, a], ou None se não houver."""
    return _dfs(grafo)[1]


def ordem_topologica(grafo):
    """Ordem de execução dos jobs: cada tabela aparece depois de todas as tabelas de onde lê.

    É a pós-ordem da DFS invertida: uma tabela só fica PRETA depois de tudo o que
    depende dela, então, invertendo, ela vem antes de todas as suas dependentes.
    Levanta CicloEncontrado se houver dependência circular, porque aí nenhuma ordem
    é possível. Tempo O(V + E).
    """
    pos_ordem, ciclo = _dfs(grafo)
    if ciclo:
        raise CicloEncontrado(ciclo)
    return pos_ordem[::-1]


def reprocessamento(grafo, tabela):
    """Plano de reprocessamento quando `tabela` chega com dado errado.

    Junta as duas buscas:
    1. BFS a partir de `tabela`: quais tabelas precisam ser reprocessadas
       (ela mesma e todas as que dependem dela, direta ou indiretamente);
    2. DFS: a ordem topológica do grafo inteiro, filtrada só para essas tabelas.

    Uma subsequência de uma ordem topológica continua respeitando as dependências,
    então o plano roda cada tabela depois de todas as suas fontes que também foram
    reprocessadas. A própria `tabela` é sempre a primeira. Tempo O(V + E).
    """
    afetadas = bfs(grafo, tabela)
    return [t for t in ordem_topologica(grafo) if t in afetadas]
