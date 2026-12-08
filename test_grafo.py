import os
import tempfile
import unittest

from grafo import Grafo, carregar_csv


def csv_temporario(conteudo):
    arquivo = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    arquivo.write(conteudo)
    arquivo.close()
    return arquivo.name


class TestGrafo(unittest.TestCase):
    def test_grafo_vazio(self):
        g = Grafo()
        self.assertEqual(len(g), 0)
        self.assertEqual(g.vertices(), [])
        self.assertEqual(g.num_arestas(), 0)

    def test_adicionar_vertice_duas_vezes_nao_apaga_arestas(self):
        g = Grafo()
        g.adicionar_aresta("a", "b")
        g.adicionar_vertice("a")
        self.assertEqual(g.vizinhos("a"), ["b"])

    def test_aresta_cria_os_dois_vertices(self):
        g = Grafo()
        g.adicionar_aresta("a", "b")
        self.assertIn("a", g)
        self.assertIn("b", g)
        self.assertEqual(g.vizinhos("b"), [])

    def test_aresta_e_direcionada(self):
        g = Grafo()
        g.adicionar_aresta("a", "b")
        self.assertEqual(g.vizinhos("a"), ["b"])
        self.assertNotIn("a", g.vizinhos("b"))

    def test_aresta_repetida_e_ignorada(self):
        g = Grafo()
        g.adicionar_aresta("a", "b")
        g.adicionar_aresta("a", "b")
        self.assertEqual(g.num_arestas(), 1)

    def test_laco_e_rejeitado(self):
        with self.assertRaises(ValueError):
            Grafo().adicionar_aresta("a", "a")

    def test_vizinhos_mantem_ordem_de_insercao(self):
        g = Grafo()
        for destino in ["c", "a", "b"]:
            g.adicionar_aresta("x", destino)
        self.assertEqual(g.vizinhos("x"), ["c", "a", "b"])

    def test_vizinhos_retorna_copia(self):
        g = Grafo()
        g.adicionar_aresta("a", "b")
        g.vizinhos("a").append("z")
        self.assertEqual(g.vizinhos("a"), ["b"])

    def test_vizinhos_de_tabela_inexistente(self):
        with self.assertRaises(KeyError):
            Grafo().vizinhos("nao_existe")

    def test_reverso_inverte_as_arestas(self):
        g = Grafo()
        g.adicionar_aresta("a", "c")
        g.adicionar_aresta("b", "c")
        g.adicionar_vertice("isolada")
        rev = g.reverso()
        self.assertEqual(rev.vizinhos("c"), ["a", "b"])
        self.assertEqual(rev.vizinhos("a"), [])
        self.assertIn("isolada", rev)
        self.assertEqual(rev.num_arestas(), g.num_arestas())

    def test_reverso_nao_altera_o_original(self):
        g = Grafo()
        g.adicionar_aresta("a", "b")
        g.reverso()
        self.assertEqual(g.vizinhos("a"), ["b"])
        self.assertEqual(g.vizinhos("b"), [])


class TestCarregarCsv(unittest.TestCase):
    def test_csv_do_lakehouse(self):
        g = carregar_csv()
        self.assertEqual(len(g), 20)
        self.assertEqual(g.num_arestas(), 23)
        self.assertEqual(g.vizinhos("bronze.pedidos"), ["silver.pedidos"])
        self.assertEqual(g.vizinhos("gold.painel_executivo"), [])

    def test_camadas_do_lakehouse(self):
        g = carregar_csv()
        camadas = {v.split(".")[0] for v in g.vertices()}
        self.assertEqual(camadas, {"bronze", "silver", "gold"})

    def test_csv_valido_com_espacos(self):
        caminho = csv_temporario("origem,destino\n a , b \n")
        self.addCleanup(os.remove, caminho)
        self.assertEqual(carregar_csv(caminho).vizinhos("a"), ["b"])

    def test_csv_sem_colunas_certas(self):
        caminho = csv_temporario("de,para\na,b\n")
        self.addCleanup(os.remove, caminho)
        with self.assertRaises(ValueError):
            carregar_csv(caminho)

    def test_csv_vazio(self):
        caminho = csv_temporario("")
        self.addCleanup(os.remove, caminho)
        with self.assertRaises(ValueError):
            carregar_csv(caminho)

    def test_csv_com_destino_em_branco(self):
        caminho = csv_temporario("origem,destino\na,b\nc,\n")
        self.addCleanup(os.remove, caminho)
        with self.assertRaisesRegex(ValueError, "Linha 3"):
            carregar_csv(caminho)

    def test_csv_com_laco(self):
        caminho = csv_temporario("origem,destino\na,a\n")
        self.addCleanup(os.remove, caminho)
        with self.assertRaisesRegex(ValueError, "Linha 2"):
            carregar_csv(caminho)


if __name__ == "__main__":
    unittest.main()
