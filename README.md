# G44_Grafos_EDA2-2026.2 — Linhagem de Dados

Projeto de Estruturas de Dados 2 (EDA2): a linhagem de dados de um lakehouse de e-commerce
representada como um grafo direcionado, para responder perguntas do dia a dia de um engenheiro
de dados com busca em largura (BFS) e busca em profundidade (DFS).

## Integrante

| Matrícula | Nome |
| --- | --- |
| 231011097 | André Ricardo Meyer de Melo |

## Modelagem

- **Vértices:** tabelas do lakehouse, nas camadas `bronze`, `silver` e `gold`.
- **Arestas:** `origem -> destino` significa que `destino` é construída a partir de `origem`.
- **Grafo direcionado e não ponderado**, guardado como lista de adjacência.

As dependências ficam em `dependencias.csv` (20 tabelas e 23 dependências).

## Testes

Requisito: Python 3.11 ou superior. O projeto usa apenas a biblioteca padrão.

```bash
python -m unittest -v
```
