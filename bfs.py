"""Busca em largura (BFS) sobre o grafo da linhagem."""

from collections import deque


def bfs(grafo, origem):
    """Distância (em número de arestas) da origem até cada tabela alcançável.

    Explora o grafo por níveis usando uma fila. Cada tabela é marcada ao ser
    descoberta, então entra na fila uma única vez e recebe a menor distância,
    mesmo em grafos com ciclos ou com vários caminhos até ela.

    Retorna um dict tabela -> distância, na ordem de descoberta (origem com 0).
    Tempo O(V + E) e memória auxiliar O(V).
    """
    if origem not in grafo:
        raise KeyError(f"Tabela desconhecida: {origem}")

    distancia = {origem: 0}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        for vizinho in grafo.vizinhos(atual):
            if vizinho not in distancia:
                distancia[vizinho] = distancia[atual] + 1
                fila.append(vizinho)
    return distancia


def agrupar_por_nivel(distancia):
    """Transforma o dict de distâncias em [[nível 1], [nível 2], ...], sem a origem."""
    niveis = []
    for tabela, d in distancia.items():
        if d == 0:
            continue
        if d > len(niveis):
            niveis.append([])
        niveis[d - 1].append(tabela)
    return niveis


def impacto(grafo, tabela):
    """Tabelas afetadas se `tabela` quebrar, agrupadas pela distância até ela.

    Nível 1 lê direto de `tabela`, nível 2 lê de alguém do nível 1, e assim por diante.
    """
    return agrupar_por_nivel(bfs(grafo, tabela))


def linhagem(grafo, tabela):
    """Tabelas de onde vêm os dados de `tabela`, agrupadas pela distância até ela.

    É a mesma BFS rodando no grafo reverso: lá, os vizinhos de uma tabela são as
    tabelas de onde ela lê. Nível 1 são as fontes diretas, nível 2 as fontes das
    fontes, e assim por diante. Inverter o grafo custa O(V + E), então o total
    continua O(V + E).
    """
    if tabela not in grafo:
        raise KeyError(f"Tabela desconhecida: {tabela}")
    return agrupar_por_nivel(bfs(grafo.reverso(), tabela))
