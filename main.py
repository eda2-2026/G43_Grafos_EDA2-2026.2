"""Menu de linha de comando da linhagem de dados."""

from bfs import impacto, linhagem
from dfs import CicloEncontrado, ordem_topologica, reprocessamento
from grafo import carregar_csv

MENU = """
=== Linhagem de Dados ===
1 - Listar tabelas
2 - Impacto de uma falha (BFS)
3 - Linhagem de uma tabela (BFS no grafo reverso)
4 - Ordem de execução dos jobs (DFS)
5 - Plano de reprocessamento (BFS + DFS)
0 - Sair"""

CAMADAS = ["bronze", "silver", "gold"]


def listar_tabelas(grafo):
    print(f"{len(grafo)} tabelas e {grafo.num_arestas()} dependências")
    for camada in CAMADAS:
        tabelas = [t for t in grafo.vertices() if t.startswith(camada + ".")]
        print(f"\n{camada.upper()} ({len(tabelas)})")
        for tabela in tabelas:
            print(f"  {tabela}")


def imprimir_niveis(niveis, vazio):
    if not niveis:
        print(vazio)
        return
    for i, tabelas in enumerate(niveis, 1):
        print(f"Nível {i}: {', '.join(tabelas)}")
    print(f"Total: {sum(len(tabelas) for tabelas in niveis)} tabelas")


def imprimir_ordem(ordem):
    for i, tabela in enumerate(ordem, 1):
        print(f"{i:>3}. {tabela}")


def ler_tabela(grafo, ler):
    """Pede o nome de uma tabela. Retorna None se ela não existir."""
    tabela = ler("Tabela: ").strip().lower()
    if tabela not in grafo:
        print(f"Tabela desconhecida: {tabela!r}. Use a opção 1 para ver os nomes.")
        return None
    return tabela


def executar(grafo, ler=None):
    ler = ler or input
    while True:
        print(MENU)
        opcao = ler("Opção: ").strip()

        if opcao == "0":
            print("Até mais!")
            return
        elif opcao == "1":
            listar_tabelas(grafo)
        elif opcao in ("2", "3", "5"):
            tabela = ler_tabela(grafo, ler)
            if tabela is None:
                continue
            if opcao == "2":
                print(f"\nSe {tabela} quebrar, são afetadas:")
                imprimir_niveis(impacto(grafo, tabela), "Nenhuma tabela depende dela.")
            elif opcao == "3":
                print(f"\nOs dados de {tabela} vêm de:")
                imprimir_niveis(linhagem(grafo, tabela), "Nenhuma: é uma tabela de origem.")
            else:
                try:
                    plano = reprocessamento(grafo, tabela)
                except CicloEncontrado as erro:
                    print(erro)
                    continue
                print(f"\nReprocessar {len(plano)} tabelas, nesta ordem:")
                imprimir_ordem(plano)
        elif opcao == "4":
            try:
                ordem = ordem_topologica(grafo)
            except CicloEncontrado as erro:
                print(erro)
                continue
            print("\nOrdem de execução:")
            imprimir_ordem(ordem)
        else:
            print("Opção inválida.")


def main():
    try:
        executar(carregar_csv())
    except (KeyboardInterrupt, EOFError):
        print("\nAté mais!")


if __name__ == "__main__":
    main()
