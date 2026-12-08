# G43_Grafos_EDA2-2026.2 — Linhagem de Dados

Projeto de Estruturas de Dados 2 (EDA2): a linhagem de dados de um lakehouse de e-commerce
representada como um grafo direcionado, para responder perguntas do dia a dia de um engenheiro
de dados com **busca em largura (BFS)** e **busca em profundidade (DFS)**.

## Integrante

| Matrícula | Nome |
| --- | --- |
| 231011097 | André Ricardo Meyer de Melo |

## Vídeo de apresentação

- **Link do vídeo:** [Assistir no YouTube](https://youtu.be/Lqr373XIC9o)

## Objetivo

Em um lakehouse, as tabelas são construídas umas a partir das outras: dados brutos chegam na
camada `bronze`, são limpos na `silver` e viram indicadores na `gold`. Quando algo dá errado em
uma tabela, o engenheiro de dados precisa responder rápido:

| Pergunta | Funcionalidade | Algoritmo |
| --- | --- | --- |
| A tabela X quebrou. Quem é afetado? | Impacto | BFS |
| De onde vêm os dados da tabela X? | Linhagem | BFS no grafo reverso |
| Em que ordem os jobs devem rodar? Existe dependência circular? | Ordem de execução | DFS |
| X chegou com dado errado. O que reprocesso e em que ordem? | Reprocessamento | BFS + DFS |

## Modelagem

- **Vértices:** tabelas do lakehouse, nas camadas `bronze`, `silver` e `gold`.
- **Arestas:** `origem -> destino` significa que `destino` é construída a partir de `origem`.
- **Grafo direcionado e não ponderado:** a seta indica o sentido em que o dado flui; todas as
  dependências têm o mesmo peso.
- **Lista de adjacência:** um `dict` que leva cada tabela à lista de tabelas que leem dela. A lista
  (em vez de `set`) mantém a ordem de inserção, então os resultados são sempre os mesmos. É a
  escolha natural para um grafo esparso como este, em que cada tabela tem poucas dependências
  (E muito menor que V²).

As dependências ficam em `dependencias.csv`, com as colunas `origem,destino`: 20 tabelas e
23 dependências de um e-commerce fictício. A leitura rejeita linhas sem origem ou destino e
tabelas que dependem de si mesmas, indicando o número da linha; dependências repetidas são
ignoradas.

```mermaid
flowchart LR
    subgraph bronze
        b_cli[bronze.clientes]
        b_prod[bronze.produtos]
        b_ped[bronze.pedidos]
        b_itens[bronze.itens_pedido]
        b_pag[bronze.pagamentos]
        b_ent[bronze.entregas]
    end
    subgraph silver
        s_cli[silver.clientes]
        s_prod[silver.produtos]
        s_ped[silver.pedidos]
        s_itens[silver.itens_pedido]
        s_pag[silver.pagamentos]
        s_ent[silver.entregas]
        s_comp[silver.pedidos_completos]
    end
    subgraph gold
        g_vd[gold.vendas_diarias]
        g_vc[gold.vendas_por_categoria]
        g_tm[gold.ticket_medio]
        g_rfm[gold.clientes_rfm]
        g_pz[gold.prazo_entrega]
        g_in[gold.inadimplencia]
        g_pe[gold.painel_executivo]
    end
    b_cli --> s_cli
    b_prod --> s_prod
    b_ped --> s_ped
    b_itens --> s_itens
    b_pag --> s_pag
    b_ent --> s_ent
    s_ped --> s_comp
    s_itens --> s_comp
    s_prod --> s_comp
    s_pag --> s_comp
    s_comp --> g_vd
    s_comp --> g_vc
    s_comp --> g_tm
    s_comp --> g_rfm
    s_cli --> g_rfm
    s_ped --> g_pz
    s_ent --> g_pz
    s_cli --> g_in
    s_pag --> g_in
    g_vd --> g_pe
    g_tm --> g_pe
    g_rfm --> g_pe
    g_pz --> g_pe
```

## Impacto de uma falha (BFS)

Pergunta: *a tabela X quebrou, quem é afetado?* A BFS parte de X e percorre o grafo por níveis
com uma fila. O nível 1 são as tabelas que leem direto de X, o nível 2 as que leem do nível 1, e
assim por diante. Cada tabela é marcada ao ser descoberta, então aparece uma única vez, no menor
nível possível, mesmo quando há vários caminhos até ela ou ciclos no grafo.

Exemplo com `bronze.pedidos`:

```text
Nível 1: silver.pedidos
Nível 2: silver.pedidos_completos, gold.prazo_entrega
Nível 3: gold.vendas_diarias, gold.vendas_por_categoria, gold.ticket_medio, gold.clientes_rfm, gold.painel_executivo
Total: 8 tabelas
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
Total: 11 tabelas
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
explícita, para não estourar o limite de recursão do Python em cadeias longas (os testes usam uma
cadeia de 5.000 tabelas).

Se a busca encontra uma aresta para uma tabela **cinza**, ela voltou para alguém que ainda está na
pilha: é uma **dependência circular**, e nenhuma ordem de execução é possível. Nesse caso o trecho
da pilha a partir dessa tabela é o próprio ciclo, que é mostrado no erro. Exemplo, se alguém fizer
`silver.pedidos` ler de `gold.painel_executivo`:

```text
Dependência circular: gold.painel_executivo -> silver.pedidos -> silver.pedidos_completos -> gold.vendas_diarias -> gold.painel_executivo
```

Uma aresta para uma tabela **preta** não é ciclo: é só uma tabela alcançada por mais de um caminho
(como `silver.pedidos_completos`, que lê de quatro tabelas silver).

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

## Complexidade

`V` é o número de tabelas, `E` o número de dependências e `g` o grau de saída de uma tabela
(quantas tabelas leem dela).

| Operação | Função | Tempo |
| --- | --- | --- |
| Adicionar tabela | `Grafo.adicionar_vertice` | O(1) |
| Adicionar dependência | `Grafo.adicionar_aresta` | O(g), pela checagem de duplicata |
| Consultar vizinhos (cópia) | `Grafo.vizinhos` | O(g) |
| Inverter o grafo | `Grafo.reverso` | O(V + E) |
| Impacto | `bfs.impacto` | O(V + E) |
| Linhagem | `bfs.linhagem` | O(V + E) |
| Ordem de execução | `dfs.ordem_topologica` | O(V + E) |
| Detectar ciclo | `dfs.encontrar_ciclo` | O(V + E) |
| Reprocessamento | `dfs.reprocessamento` | O(V + E) |
| Armazenamento | lista de adjacência | O(V + E) de memória |

BFS e DFS visitam cada tabela uma vez e examinam cada dependência uma vez, daí O(V + E).

## Estrutura do projeto

```text
dependencias.csv   tabelas e dependências do lakehouse
grafo.py           grafo direcionado, grafo reverso e leitura do CSV
bfs.py             BFS: impacto e linhagem
dfs.py             DFS: ordem de execução, dependência circular e reprocessamento
main.py            menu de linha de comando
test_grafo.py      testes do grafo e da leitura do CSV
test_bfs.py        testes do impacto e da linhagem
test_dfs.py        testes da ordem de execução, dos ciclos e do reprocessamento
test_main.py       testes dos fluxos do menu
README.md          documentação do projeto
```

O grafo, a BFS e a DFS são implementados no projeto. A fila usa `collections.deque`, da
biblioteca padrão do Python. Não é usada nenhuma biblioteca pronta de algoritmos de grafos.

## Como executar

Requisito: Python 3.11 ou superior. O projeto usa apenas a biblioteca padrão, então não há
dependências para instalar. Na pasta do projeto:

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

Os nomes das tabelas aceitam letras maiúsculas ou minúsculas e espaços nas pontas. Para ver os
nomes disponíveis, use a opção 1. `Ctrl+C` ou o fim da entrada encerram o programa sem exibir uma
pilha de erro.

## Testes automatizados

A suíte tem **72 testes**, escritos com `unittest`, da biblioteca padrão:

```bash
python -m unittest -v
```

Eles cobrem:

- Grafo vazio, arestas repetidas, laços, ordem de inserção e grafo reverso.
- Leitura do CSV: colunas erradas, arquivo vazio, linhas em branco e laços, com o número da linha.
- BFS: menor distância, ciclos sem visitas repetidas, diamantes e cadeia de 5.000 tabelas.
- Impacto e linhagem com os resultados exatos do lakehouse.
- DFS: ordem válida (toda dependência respeitada), ciclos de duas e três tabelas, ciclo inserido
  no lakehouse e cadeia de 5.000 tabelas sem estourar a recursão.
- Reprocessamento: só as tabelas afetadas, sempre na ordem das dependências.
- Menu: todas as opções, tabela desconhecida, opção inválida, dependência circular, `Ctrl+C` e fim
  da entrada.

## Limitações

O projeto é didático. As tabelas e dependências são fictícias e ficam em um CSV fixo; o grafo não
considera tempo de execução dos jobs, horários de agendamento nem tabelas particionadas. O plano
de reprocessamento assume que toda tabela que depende de X precisa ser reprocessada inteira.
