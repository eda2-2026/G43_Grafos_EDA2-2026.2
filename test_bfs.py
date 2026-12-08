import unittest

from bfs import agrupar_por_nivel, bfs, impacto, linhagem
from grafo import Grafo, carregar_csv


def grafo_de(*arestas):
    g = Grafo()
    for origem, destino in arestas:
        g.adicionar_aresta(origem, destino)
    return g


class TestBfs(unittest.TestCase):
    def test_origem_inexistente(self):
        with self.assertRaises(KeyError):
            bfs(Grafo(), "nao_existe")

    def test_origem_tem_distancia_zero(self):
        g = grafo_de(("a", "b"))
        self.assertEqual(bfs(g, "a"), {"a": 0, "b": 1})

    def test_nao_alcanca_tabelas_acima_da_origem(self):
        g = grafo_de(("a", "b"), ("b", "c"))
        self.assertEqual(bfs(g, "b"), {"b": 0, "c": 1})

    def test_guarda_a_menor_distancia(self):
        # c é alcançável em 2 passos (a->b->c) e em 1 passo (a->c)
        g = grafo_de(("a", "b"), ("b", "c"), ("a", "c"))
        self.assertEqual(bfs(g, "a")["c"], 1)

    def test_ciclo_nao_trava_a_busca(self):
        g = grafo_de(("a", "b"), ("b", "c"), ("c", "a"))
        self.assertEqual(bfs(g, "a"), {"a": 0, "b": 1, "c": 2})

    def test_cadeia_longa(self):
        g = Grafo()
        for i in range(5000):
            g.adicionar_aresta(i, i + 1)
        self.assertEqual(bfs(g, 0)[5000], 5000)


class TestAgruparPorNivel(unittest.TestCase):
    def test_sem_vizinhos(self):
        self.assertEqual(agrupar_por_nivel({"a": 0}), [])

    def test_agrupa_na_ordem_de_descoberta(self):
        distancia = {"a": 0, "b": 1, "c": 1, "d": 2}
        self.assertEqual(agrupar_por_nivel(distancia), [["b", "c"], ["d"]])


class TestImpacto(unittest.TestCase):
    def test_tabela_sem_dependentes(self):
        g = grafo_de(("a", "b"))
        self.assertEqual(impacto(g, "b"), [])

    def test_diamante_conta_cada_tabela_uma_vez(self):
        g = grafo_de(("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"))
        self.assertEqual(impacto(g, "a"), [["b", "c"], ["d"]])

    def test_impacto_de_bronze_pedidos(self):
        niveis = impacto(carregar_csv(), "bronze.pedidos")
        self.assertEqual(niveis, [
            ["silver.pedidos"],
            ["silver.pedidos_completos", "gold.prazo_entrega"],
            ["gold.vendas_diarias", "gold.vendas_por_categoria", "gold.ticket_medio",
             "gold.clientes_rfm", "gold.painel_executivo"],
        ])

    def test_painel_executivo_nao_afeta_ninguem(self):
        self.assertEqual(impacto(carregar_csv(), "gold.painel_executivo"), [])

    def test_bronze_clientes_chega_ao_painel(self):
        afetadas = [t for nivel in impacto(carregar_csv(), "bronze.clientes") for t in nivel]
        self.assertIn("gold.painel_executivo", afetadas)
        self.assertNotIn("gold.vendas_diarias", afetadas)


class TestLinhagem(unittest.TestCase):
    def test_tabela_inexistente(self):
        with self.assertRaises(KeyError):
            linhagem(Grafo(), "nao_existe")

    def test_cadeia_percorrida_de_tras_para_frente(self):
        g = grafo_de(("a", "b"), ("b", "c"))
        self.assertEqual(linhagem(g, "c"), [["b"], ["a"]])

    def test_tabela_sem_fontes(self):
        g = grafo_de(("a", "b"))
        self.assertEqual(linhagem(g, "a"), [])

    def test_nao_altera_o_grafo_original(self):
        g = grafo_de(("a", "b"))
        linhagem(g, "b")
        self.assertEqual(g.vizinhos("a"), ["b"])
        self.assertEqual(g.vizinhos("b"), [])

    def test_linhagem_de_gold_clientes_rfm(self):
        niveis = linhagem(carregar_csv(), "gold.clientes_rfm")
        self.assertEqual(niveis, [
            ["silver.clientes", "silver.pedidos_completos"],
            ["bronze.clientes", "silver.produtos", "silver.pedidos",
             "silver.itens_pedido", "silver.pagamentos"],
            ["bronze.produtos", "bronze.pedidos", "bronze.itens_pedido", "bronze.pagamentos"],
        ])

    def test_bronze_nao_tem_linhagem(self):
        g = carregar_csv()
        for tabela in g.vertices():
            if tabela.startswith("bronze."):
                self.assertEqual(linhagem(g, tabela), [])

    def test_painel_executivo_vem_de_todo_o_bronze(self):
        g = carregar_csv()
        fontes = [t for nivel in linhagem(g, "gold.painel_executivo") for t in nivel]
        bronze = [t for t in g.vertices() if t.startswith("bronze.")]
        self.assertTrue(set(bronze) <= set(fontes))
        self.assertNotIn("gold.inadimplencia", fontes)
        self.assertNotIn("gold.vendas_por_categoria", fontes)


if __name__ == "__main__":
    unittest.main()
