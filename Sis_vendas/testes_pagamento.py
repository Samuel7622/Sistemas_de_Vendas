import unittest

from Sis_vendas.pagamento import (
    PagamentoCartao,
    PagamentoDebito,
    PagamentoDinheiro,
    PagamentoPix,
)
from Sis_vendas.produto import Produto
from Sis_vendas.venda import Venda


class TestPagamentoVenda(unittest.TestCase):
    def test_valores_finais_das_modalidades(self):
        casos = (
            (PagamentoDebito(), 100.00),
            (PagamentoPix(), 95.00),
            (PagamentoDinheiro(), 97.00),
            (PagamentoCartao(), 105.00),
        )

        for pagamento, valor_esperado in casos:
            with self.subTest(pagamento=type(pagamento).__name__):
                produto = Produto("Produto de teste", 100.00, 1)
                venda = Venda(pagamento)
                self.assertTrue(venda.adicionar_item(produto, 1))
                self.assertAlmostEqual(venda.valor_total, valor_esperado, places=2)

    def test_venda_sem_pagamento_mantem_debito_por_compatibilidade(self):
        produto = Produto("Produto de teste", 100.00, 1)
        venda = Venda()

        self.assertTrue(venda.adicionar_item(produto, 1))
        self.assertEqual(venda.valor_total, 100.00)
        self.assertIsInstance(venda.pagamento, PagamentoDebito)


class TestContadorVendas(unittest.TestCase):
    def test_cada_venda_criada_incrementa_o_contador(self):
        antes = Venda.get_total_vendas()
        v1 = Venda()
        v2 = Venda(PagamentoPix())

        self.assertEqual(Venda.get_total_vendas(), antes + 2)
        # Pode ser chamado pela classe ou por qualquer objeto: o valor é o mesmo.
        self.assertEqual(v1.get_total_vendas(), v2.get_total_vendas())
        self.assertEqual(v2.numero, v1.numero + 1)


if __name__ == "__main__":
    unittest.main()
