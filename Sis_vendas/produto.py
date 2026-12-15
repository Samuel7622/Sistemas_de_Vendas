class Produto:
    """Classe que representa um produto no estoque."""
    
    def __init__(self, descricao, preco_unitario, estoque, codigo=None):
        # O código é gerado pelo banco (ProdutoDAO.adicionar). Enquanto o
        # produto não for salvo, ele fica como None.
        self.__codigo = codigo
        self.__descricao = descricao
        self.__preco_unitario = preco_unitario
        self.__estoque = estoque
    
    @property
    def codigo(self):
        """Retorna o código do produto no banco (None se ainda não foi salvo)."""
        return self.__codigo

    @codigo.setter
    def codigo(self, codigo):
        """Define o código (usado pelo ProdutoDAO ao salvar o produto)."""
        self.__codigo = None if codigo is None else str(codigo)

    @property
    def descricao(self):
        """Retorna a descrição do produto."""
        return self.__descricao

    @descricao.setter
    def descricao(self, descricao):
        """Altera a descrição, desde que não seja vazia."""
        if descricao.strip() == "":
            print("Descrição não pode ser vazia.")
        else:
            self.__descricao = descricao.strip()
    
    @property
    def preco_unitario(self):
        """Retorna o preço unitário do produto."""
        return self.__preco_unitario

    @preco_unitario.setter
    def preco_unitario(self, preco):
        """Altera o preço, desde que seja maior que zero."""
        if preco <= 0:
            print("Preço deve ser maior que zero.")
        else:
            self.__preco_unitario = preco
    
    @property
    def estoque(self):
        """Retorna a quantidade em estoque."""
        return self.__estoque
    
    def decrementar_estoque(self, quant):
        """Diminui o estoque do produto.
        
        Args:
            quant (int): quantidade a decrementar
            
        Returns:
            bool: True se conseguiu decrementar, False caso contrário
        """
        if quant <= 0:
            return False
        
        if quant > self.__estoque:
            return False
        
        self.__estoque -= quant
        return True
    
    def incrementar_estoque(self, quant):
        """Aumenta o estoque do produto.
        
        Args:
            quant (int): quantidade a incrementar
        """
        if quant > 0:
            self.__estoque += quant
