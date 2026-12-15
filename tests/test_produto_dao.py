import os
import tempfile
import unittest

from Sis_vendas.produto import Produto
from Sis_vendas.produto_dao import ProdutoDAO


class TestProdutoDAO(unittest.TestCase):
    def setUp(self):
        self.dao = ProdutoDAO("sqlite:///:memory:")

    def tearDown(self):
        self.dao.fechar()

    def test_adicionar_gera_codigo_e_pesquisar_encontra(self):
        produto = Produto("Caneta", 2.50, 10)
        self.assertIsNone(produto.codigo)

        self.dao.adicionar(produto)

        self.assertEqual(produto.codigo, "1")
        achado = self.dao.pesquisar("1")
        self.assertEqual(achado.descricao, "Caneta")
        self.assertEqual(achado.preco_unitario, 2.50)
        self.assertEqual(achado.estoque, 10)
        self.assertEqual(achado.codigo, "1")

    def test_pesquisar_inexistente_ou_invalido_retorna_none(self):
        self.assertIsNone(self.dao.pesquisar("99"))
        self.assertIsNone(self.dao.pesquisar("abc"))

    def test_alterar(self):
        produto = self.dao.adicionar(Produto("Caderno", 10.0, 5))
        produto.descricao = "Caderno 10 matérias"
        produto.preco_unitario = 15.0
        produto.incrementar_estoque(3)

        self.assertTrue(self.dao.alterar(produto))

        salvo = self.dao.pesquisar(produto.codigo)
        self.assertEqual(salvo.descricao, "Caderno 10 matérias")
        self.assertEqual(salvo.preco_unitario, 15.0)
        self.assertEqual(salvo.estoque, 8)

    def test_alterar_produto_nao_salvo_retorna_false(self):
        self.assertFalse(self.dao.alterar(Produto("Fantasma", 1.0, 1)))

    def test_remover(self):
        produto = self.dao.adicionar(Produto("Lápis", 1.0, 20))

        self.assertTrue(self.dao.remover(produto))
        self.assertIsNone(self.dao.pesquisar(produto.codigo))
        self.assertFalse(self.dao.remover(produto))

    def test_listar(self):
        self.assertEqual(self.dao.listar(), [])
        self.dao.adicionar(Produto("A", 1.0, 1))
        self.dao.adicionar(Produto("B", 2.0, 2))

        produtos = self.dao.listar()

        self.assertEqual([p.descricao for p in produtos], ["A", "B"])
        self.assertEqual([p.codigo for p in produtos], ["1", "2"])

    def test_dados_persistem_em_arquivo_via_url(self):
        with tempfile.TemporaryDirectory() as pasta:
            url = f"sqlite:///{os.path.join(pasta, 'teste.db')}"

            with ProdutoDAO(url) as dao:
                dao.adicionar(Produto("Borracha", 3.0, 7))

            with ProdutoDAO(url) as dao:
                self.assertEqual(dao.listar()[0].descricao, "Borracha")

    def test_url_invalida(self):
        with self.assertRaises(ValueError):
            ProdutoDAO("mysql://localhost/db")


if __name__ == "__main__":
    unittest.main()
