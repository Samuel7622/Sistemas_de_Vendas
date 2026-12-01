from Sis_vendas.pagamento import (
    PagamentoCartao,
    PagamentoDebito,
    PagamentoDinheiro,
    PagamentoPix,
)
from Sis_vendas.produto import Produto
from Sis_vendas.venda import Venda

# Os objetos criados pelo menu ficam guardados nestas listas.
produtos = []
vendas = []


# ---------- Funções auxiliares ----------

def formatar_moeda(valor):
    """Formata um valor para o padrão brasileiro de moeda."""
    return f"R$ {valor:.2f}"


def ler_inteiro(mensagem):
    """Lê um número inteiro, repetindo a pergunta se o valor for inválido."""
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("Digite um número inteiro válido.")


def ler_decimal(mensagem):
    """Lê um número decimal (aceita vírgula ou ponto)."""
    while True:
        try:
            return float(input(mensagem).replace(",", "."))
        except ValueError:
            print("Digite um número válido.")


def mostrar_produtos():
    """Mostra os produtos numerados. Retorna False se não houver nenhum."""
    if not produtos:
        print("Nenhum produto cadastrado.")
        return False

    for i, produto in enumerate(produtos, start=1):
        print(
            f"{i}. {produto.descricao} | {formatar_moeda(produto.preco_unitario)} "
            f"| Estoque: {produto.estoque}"
        )
    return True


def escolher_produto():
    """Pede o número de um produto da lista e devolve o objeto (ou None)."""
    if not mostrar_produtos():
        return None

    numero = ler_inteiro("Número do produto: ")
    if numero < 1 or numero > len(produtos):
        print("Produto inválido.")
        return None
    return produtos[numero - 1]


def escolher_pagamento():
    """Mostra as formas de pagamento e devolve o objeto escolhido."""
    print("\nForma de pagamento:")
    print("1. Débito (sem desconto)")
    print("2. PIX (5% de desconto)")
    print("3. Dinheiro (3% de desconto)")
    print("4. Cartão de crédito (5% de acréscimo)")

    while True:
        opcao = input("Opção: ")
        if opcao == "1":
            return PagamentoDebito()
        if opcao == "2":
            return PagamentoPix()
        if opcao == "3":
            return PagamentoDinheiro()
        if opcao == "4":
            return PagamentoCartao()
        print("Opção inválida.")


def nome_pagamento(pagamento):
    """Devolve um nome legível para a forma de pagamento."""
    nomes = {
        PagamentoDebito: "Débito",
        PagamentoPix: "PIX",
        PagamentoDinheiro: "Dinheiro",
        PagamentoCartao: "Cartão",
    }
    return nomes.get(type(pagamento), "Desconhecido")


# ---------- Opções do menu ----------

def cadastrar_produto():
    print("\n===== CADASTRAR PRODUTO =====")
    descricao = input("Descrição: ").strip()
    if descricao == "":
        print("Descrição não pode ser vazia.")
        return

    preco = ler_decimal("Preço unitário: R$ ")
    if preco <= 0:
        print("Preço deve ser maior que zero.")
        return

    estoque = ler_inteiro("Quantidade em estoque: ")
    if estoque < 0:
        print("Estoque não pode ser negativo.")
        return

    produtos.append(Produto(descricao, preco, estoque))
    print(f"Produto '{descricao}' cadastrado com sucesso!")


def alterar_produto():
    print("\n===== ALTERAR PRODUTO =====")
    produto = escolher_produto()
    if produto is None:
        return

    print(f"\nAlterando: {produto.descricao}")
    print("1. Descrição")
    print("2. Preço")
    print("3. Adicionar ao estoque")
    opcao = input("O que deseja alterar? ")

    if opcao == "1":
        # Usa o setter (property) da classe Produto, que já valida o valor.
        produto.descricao = input("Nova descrição: ")
    elif opcao == "2":
        produto.preco_unitario = ler_decimal("Novo preço: R$ ")
    elif opcao == "3":
        quantidade = ler_inteiro("Quantidade a adicionar: ")
        if quantidade > 0:
            produto.incrementar_estoque(quantidade)
        else:
            print("Quantidade deve ser maior que zero.")
    else:
        print("Opção inválida.")
        return

    print(
        f"Produto atual: {produto.descricao} | "
        f"{formatar_moeda(produto.preco_unitario)} | Estoque: {produto.estoque}"
    )


def listar_produtos():
    print("\n===== PRODUTOS =====")
    mostrar_produtos()


def realizar_venda():
    print("\n===== REALIZAR VENDA =====")
    if not produtos:
        print("Cadastre um produto antes de vender.")
        return

    # Primeiro escolhemos os itens num "carrinho" (lista de tuplas).
    # O objeto Venda só é criado no final, se houver itens, para que o
    # contador de vendas da classe não conte vendas canceladas.
    carrinho = []
    while True:
        print()
        produto = escolher_produto()
        if produto is not None:
            # Soma o que já está no carrinho desse produto para não passar do estoque.
            ja_no_carrinho = sum(q for p, q in carrinho if p is produto)
            quantidade = ler_inteiro("Quantidade: ")
            if quantidade <= 0:
                print("Quantidade deve ser maior que zero.")
            elif quantidade + ja_no_carrinho > produto.estoque:
                print(f"Estoque insuficiente. Disponível: {produto.estoque - ja_no_carrinho}")
            else:
                carrinho.append((produto, quantidade))
                print("Item adicionado.")

        if input("Adicionar outro produto? (s/n) ").strip().lower() != "s":
            break

    if not carrinho:
        print("Venda cancelada: nenhum item adicionado.")
        return

    venda = Venda(escolher_pagamento())
    for produto, quantidade in carrinho:
        venda.adicionar_item(produto, quantidade)
    vendas.append(venda)

    print(f"\nVenda nº {venda.numero} realizada com sucesso!")
    mostrar_venda(venda)


def mostrar_venda(venda):
    """Mostra os dados de uma venda."""
    print(f"\nVenda nº {venda.numero} - {venda.data.strftime('%d/%m/%Y %H:%M')}")
    for item in venda.itens:
        print(
            f"  {item.produto.descricao} | {item.quantidade} x "
            f"{formatar_moeda(item.valor_item)} = {formatar_moeda(item.calcular_subtotal())}"
        )
    print(f"  Pagamento: {nome_pagamento(venda.pagamento)}")
    print(f"  Total: {formatar_moeda(venda.valor_total)}")


def relatorio_vendas():
    print("\n===== RELATÓRIO DE VENDAS =====")
    if not vendas:
        print("Nenhuma venda realizada.")
        return

    for venda in vendas:
        mostrar_venda(venda)

    total_geral = sum(venda.valor_total for venda in vendas)
    print("\n-----------------------------")
    # Método estático chamado direto pela classe, sem precisar de um objeto.
    print(f"Quantidade de vendas: {Venda.get_total_vendas()}")
    print(f"Valor total vendido: {formatar_moeda(total_geral)}")


# ---------- Menu principal ----------

def main():
    while True:
        print("\n" + "=" * 30)
        print("      SISTEMA DE VENDAS")
        print("=" * 30)
        print("1. Cadastrar produto")
        print("2. Alterar produto")
        print("3. Listar produtos")
        print("4. Realizar venda")
        print("5. Relatório de vendas")
        print("0. Sair")
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_produto()
        elif opcao == "2":
            alterar_produto()
        elif opcao == "3":
            listar_produtos()
        elif opcao == "4":
            realizar_venda()
        elif opcao == "5":
            relatorio_vendas()
        elif opcao == "0":
            print("Até logo!")
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
