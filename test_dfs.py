import unittest

from dfs import CicloEncontrado, encontrar_ciclo, ordem_topologica, reprocessamento
from grafo import Grafo, carregar_csv


def grafo_de(*arestas):
    g = Grafo()
    for origem, destino in arestas:
        g.adicionar_aresta(origem, destino)
    return g


class TestOrdemTopologica(unittest.TestCase):
    def assertOrdemValida(self, grafo, ordem):
        """Toda tabela aparece uma vez e antes de todas as tabelas que leem dela."""
        self.assertCountEqual(ordem, grafo.vertices())
        posicao = {tabela: i for i, tabela in enumerate(ordem)}
        for origem in grafo.vertices():
            for destino in grafo.vizinhos(origem):
                self.assertLess(posicao[origem], posicao[destino], f"{origem} -> {destino}")

    def test_grafo_vazio(self):
        self.assertEqual(ordem_topologica(Grafo()), [])

    def test_cadeia(self):
        g = grafo_de(("a", "b"), ("b", "c"))
        self.assertEqual(ordem_topologica(g), ["a", "b", "c"])

    def test_diamante(self):
        g = grafo_de(("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"))
        ordem = ordem_topologica(g)
        self.assertOrdemValida(g, ordem)
        self.assertEqual(ordem[0], "a")
        self.assertEqual(ordem[-1], "d")

    def test_inclui_tabela_isolada(self):
        g = grafo_de(("a", "b"))
        g.adicionar_vertice("isolada")
        self.assertOrdemValida(g, ordem_topologica(g))

    def test_cadeia_longa_nao_estoura_recursao(self):
        g = Grafo()
        for i in range(5000):
            g.adicionar_aresta(i, i + 1)
        self.assertEqual(ordem_topologica(g), list(range(5001)))

    def test_ordem_do_lakehouse(self):
        g = carregar_csv()
        ordem = ordem_topologica(g)
        self.assertOrdemValida(g, ordem)
        self.assertEqual(ordem[-1], "gold.painel_executivo")

    def test_ciclo_impede_a_ordem(self):
        g = grafo_de(("a", "b"), ("b", "a"))
        with self.assertRaises(CicloEncontrado):
            ordem_topologica(g)


class TestEncontrarCiclo(unittest.TestCase):
    def assertCicloValido(self, grafo, ciclo):
        """O ciclo começa e termina na mesma tabela e cada passo é uma aresta do grafo."""
        self.assertEqual(ciclo[0], ciclo[-1])
        for origem, destino in zip(ciclo, ciclo[1:]):
            self.assertIn(destino, grafo.vizinhos(origem))

    def test_sem_ciclo(self):
        self.assertIsNone(encontrar_ciclo(grafo_de(("a", "b"), ("b", "c"))))

    def test_diamante_nao_e_ciclo(self):
        # d é alcançada por dois caminhos, mas sem voltar para trás
        g = grafo_de(("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"))
        self.assertIsNone(encontrar_ciclo(g))

    def test_ciclo_de_duas_tabelas(self):
        g = grafo_de(("a", "b"), ("b", "a"))
        self.assertEqual(encontrar_ciclo(g), ["a", "b", "a"])

    def test_ciclo_no_meio_do_grafo(self):
        g = grafo_de(("x", "a"), ("a", "b"), ("b", "c"), ("c", "a"), ("c", "y"))
        ciclo = encontrar_ciclo(g)
        self.assertCicloValido(g, ciclo)
        self.assertEqual(set(ciclo), {"a", "b", "c"})

    def test_lakehouse_nao_tem_ciclo(self):
        self.assertIsNone(encontrar_ciclo(carregar_csv()))

    def test_ciclo_injetado_no_lakehouse(self):
        # Alguém fez uma tabela silver ler de uma gold
        g = carregar_csv()
        g.adicionar_aresta("gold.painel_executivo", "silver.pedidos")
        ciclo = encontrar_ciclo(g)
        self.assertCicloValido(g, ciclo)
        self.assertIn("gold.painel_executivo", ciclo)
        self.assertIn("silver.pedidos", ciclo)

    def test_mensagem_do_erro_mostra_o_ciclo(self):
        g = grafo_de(("a", "b"), ("b", "a"))
        with self.assertRaises(CicloEncontrado) as contexto:
            ordem_topologica(g)
        self.assertEqual(contexto.exception.ciclo, ["a", "b", "a"])
        self.assertEqual(str(contexto.exception), "Dependência circular: a -> b -> a")


class TestReprocessamento(unittest.TestCase):
    def test_tabela_inexistente(self):
        with self.assertRaises(KeyError):
            reprocessamento(Grafo(), "nao_existe")

    def test_tabela_sem_dependentes_reprocessa_so_ela(self):
        g = grafo_de(("a", "b"))
        self.assertEqual(reprocessamento(g, "b"), ["b"])

    def test_nao_inclui_tabelas_acima_nem_ao_lado(self):
        # x -> a -> b, e y fica de fora porque não depende de a
        g = grafo_de(("x", "a"), ("a", "b"), ("x", "y"))
        self.assertEqual(reprocessamento(g, "a"), ["a", "b"])

    def test_diamante_respeita_as_dependencias(self):
        g = grafo_de(("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"))
        plano = reprocessamento(g, "a")
        self.assertEqual(plano[0], "a")
        self.assertEqual(plano[-1], "d")
        self.assertCountEqual(plano, ["a", "b", "c", "d"])

    def test_plano_de_bronze_pedidos(self):
        g = carregar_csv()
        plano = reprocessamento(g, "bronze.pedidos")
        self.assertEqual(plano[0], "bronze.pedidos")
        self.assertEqual(len(plano), 9)
        self.assertNotIn("gold.inadimplencia", plano)
        posicao = {t: i for i, t in enumerate(plano)}
        for origem in plano:
            for destino in g.vizinhos(origem):
                self.assertLess(posicao[origem], posicao[destino])

    def test_ciclo_impede_o_plano(self):
        g = grafo_de(("a", "b"), ("b", "a"))
        with self.assertRaises(CicloEncontrado):
            reprocessamento(g, "a")


if __name__ == "__main__":
    unittest.main()
