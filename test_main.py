import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from grafo import Grafo, carregar_csv
from main import executar, main


def rodar(entradas, grafo=None):
    """Executa o menu com as entradas dadas e devolve tudo o que foi impresso."""
    respostas = iter(entradas)
    saida = io.StringIO()
    with redirect_stdout(saida):
        executar(grafo or carregar_csv(), ler=lambda _: next(respostas))
    return saida.getvalue()


class TestMenu(unittest.TestCase):
    def test_sair(self):
        self.assertIn("Até mais!", rodar(["0"]))

    def test_opcao_invalida_volta_ao_menu(self):
        saida = rodar(["9", "0"])
        self.assertIn("Opção inválida.", saida)
        self.assertEqual(saida.count("=== Linhagem de Dados ==="), 2)

    def test_listar_tabelas(self):
        saida = rodar(["1", "0"])
        self.assertIn("20 tabelas e 23 dependências", saida)
        self.assertIn("BRONZE (6)", saida)
        self.assertIn("SILVER (7)", saida)
        self.assertIn("GOLD (7)", saida)

    def test_impacto(self):
        saida = rodar(["2", "bronze.pedidos", "0"])
        self.assertIn("Nível 1: silver.pedidos", saida)
        self.assertIn("Total: 8 tabelas", saida)

    def test_impacto_sem_dependentes(self):
        self.assertIn("Nenhuma tabela depende dela.", rodar(["2", "gold.painel_executivo", "0"]))

    def test_nome_com_espacos_e_maiusculas(self):
        self.assertIn("Nível 1: silver.pedidos", rodar(["2", "  Bronze.Pedidos ", "0"]))

    def test_tabela_desconhecida(self):
        saida = rodar(["2", "bronze.nao_existe", "0"])
        self.assertIn("Tabela desconhecida", saida)
        self.assertNotIn("Nível 1", saida)

    def test_linhagem(self):
        saida = rodar(["3", "gold.clientes_rfm", "0"])
        self.assertIn("Nível 1: silver.clientes, silver.pedidos_completos", saida)

    def test_linhagem_de_tabela_de_origem(self):
        self.assertIn("é uma tabela de origem", rodar(["3", "bronze.clientes", "0"]))

    def test_ordem_de_execucao(self):
        saida = rodar(["4", "0"])
        self.assertIn("Ordem de execução:", saida)
        self.assertIn(" 20. gold.painel_executivo", saida)

    def test_reprocessamento(self):
        saida = rodar(["5", "silver.clientes", "0"])
        self.assertIn("Reprocessar 4 tabelas", saida)
        self.assertIn("  1. silver.clientes", saida)
        self.assertIn("  4. gold.painel_executivo", saida)

    def test_ciclo_na_ordem_e_no_reprocessamento(self):
        g = Grafo()
        g.adicionar_aresta("a", "b")
        g.adicionar_aresta("b", "a")
        saida = rodar(["4", "5", "a", "0"], grafo=g)
        self.assertEqual(saida.count("Dependência circular: a -> b -> a"), 2)


class TestMain(unittest.TestCase):
    def test_ctrl_c_encerra_sem_erro(self):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=KeyboardInterrupt), redirect_stdout(saida):
            main()
        self.assertIn("Até mais!", saida.getvalue())

    def test_fim_da_entrada_encerra_sem_erro(self):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=EOFError), redirect_stdout(saida):
            main()
        self.assertIn("Até mais!", saida.getvalue())


if __name__ == "__main__":
    unittest.main()
