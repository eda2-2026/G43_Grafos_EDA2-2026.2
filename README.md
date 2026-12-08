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

## Impacto de uma falha (BFS)

Pergunta: *a tabela X quebrou, quem é afetado?* A BFS parte de X e percorre o grafo por níveis
com uma fila. O nível 1 são as tabelas que leem direto de X, o nível 2 as que leem do nível 1, e
assim por diante. Cada tabela é marcada ao ser descoberta, então aparece uma única vez, no menor
nível possível, mesmo quando há vários caminhos até ela.

Exemplo com `bronze.pedidos`:

```text
Nível 1: silver.pedidos
Nível 2: silver.pedidos_completos, gold.prazo_entrega
Nível 3: gold.vendas_diarias, gold.vendas_por_categoria, gold.ticket_medio, gold.clientes_rfm, gold.painel_executivo
```

`gold.painel_executivo` aparece no nível 3 (via `gold.prazo_entrega`), e não no 4 (via
`gold.vendas_diarias`), porque a BFS sempre encontra primeiro o caminho mais curto.

Tempo O(V + E) e memória auxiliar O(V).

## Linhagem de uma tabela (BFS no grafo reverso)

Pergunta: *de onde vêm os dados da tabela X?* É a mesma BFS, mas rodando no **grafo reverso**,
em que todas as arestas são invertidas. Lá, os vizinhos de uma tabela são as tabelas de onde ela
lê, então a busca anda "para trás" até chegar às fontes no bronze.

Exemplo com `gold.clientes_rfm`:

```text
Nível 1: silver.clientes, silver.pedidos_completos
Nível 2: bronze.clientes, silver.produtos, silver.pedidos, silver.itens_pedido, silver.pagamentos
Nível 3: bronze.produtos, bronze.pedidos, bronze.itens_pedido, bronze.pagamentos
```

Montar o reverso custa O(V + E), então a consulta continua O(V + E).

## Ordem de execução e dependência circular (DFS)

Pergunta: *em que ordem os jobs devem rodar?* Cada tabela precisa rodar depois de todas as
tabelas de onde lê. Essa ordem é a **ordenação topológica**, obtida com DFS.

A DFS vai o mais fundo possível antes de voltar e pinta cada tabela de uma cor:

- **branco:** ainda não visitada;
- **cinza:** visitada, mas a busca ainda está explorando o que depende dela;
- **preto:** ela e tudo o que depende dela já foram explorados.

Uma tabela só fica preta depois de todas as suas dependentes. Invertendo a ordem em que as tabelas
ficam pretas, cada tabela aparece antes de todas as que leem dela. A DFS é iterativa, com pilha
explícita, para não estourar o limite de recursão do Python em cadeias longas.

Se a busca encontra uma aresta para uma tabela **cinza**, ela voltou para alguém que ainda está na
pilha: é uma **dependência circular**, e nenhuma ordem de execução é possível. Nesse caso o trecho
da pilha a partir dessa tabela é o próprio ciclo, que é mostrado no erro. Exemplo, se alguém fizer
`silver.pedidos` ler de `gold.painel_executivo`:

```text
Dependência circular: gold.painel_executivo -> silver.pedidos -> silver.pedidos_completos -> gold.vendas_diarias -> gold.painel_executivo
```

Tempo O(V + E) e memória auxiliar O(V).

## Plano de reprocessamento (BFS + DFS)

Pergunta: *a tabela X chegou com dado errado, o que reprocesso e em que ordem?* A resposta junta
as duas buscas:

1. **BFS** a partir de X: quais tabelas precisam ser reprocessadas (X e todas as que dependem dela);
2. **DFS**: a ordem de execução do grafo inteiro, filtrada só para essas tabelas.

Filtrar uma ordem topológica mantém a ordem relativa entre as tabelas que sobram, então o plano
continua respeitando as dependências. Exemplo com `bronze.pedidos`:

```text
Reprocessar 9 tabelas, nesta ordem:
  1. bronze.pedidos
  2. silver.pedidos
  3. gold.prazo_entrega
  4. silver.pedidos_completos
  5. gold.ticket_medio
  6. gold.vendas_por_categoria
  7. gold.vendas_diarias
  8. gold.clientes_rfm
  9. gold.painel_executivo
```

As outras 11 tabelas, como `gold.inadimplencia`, ficam de fora porque não leem nada de
`bronze.pedidos`. Tempo O(V + E).

## Como executar

Requisito: Python 3.11 ou superior. O projeto usa apenas a biblioteca padrão. Na pasta do projeto:

```bash
python main.py
```

```text
=== Linhagem de Dados ===
1 - Listar tabelas
2 - Impacto de uma falha (BFS)
3 - Linhagem de uma tabela (BFS no grafo reverso)
4 - Ordem de execução dos jobs (DFS)
5 - Plano de reprocessamento (BFS + DFS)
0 - Sair
```

Os nomes das tabelas aceitam letras maiúsculas ou minúsculas. `Ctrl+C` ou o fim da entrada
encerram o programa sem exibir uma pilha de erro.

## Testes

```bash
python -m unittest -v
```
