import sqlite3

if __package__:
    from .produto import Produto
else:
    from produto import Produto

URL_PADRAO = "sqlite:///vendas.db"


def _abrir_conexao(url):
    """Abre uma conexão SQLite a partir de uma URL.

    Formatos aceitos:
        sqlite:///vendas.db          arquivo relativo à pasta atual
        sqlite:////home/user/v.db    caminho absoluto (4 barras)
        sqlite:///:memory:           banco em memória (some ao fechar)
        file:vendas.db?mode=rwc      URI nativa do SQLite
    """
    if url.startswith("file:"):
        return sqlite3.connect(url, uri=True)

    prefixo = "sqlite:///"
    if not url.startswith(prefixo):
        raise ValueError(
            f"URL inválida: {url!r}. Use o formato 'sqlite:///arquivo.db'."
        )

    caminho = url[len(prefixo):] or ":memory:"
    return sqlite3.connect(caminho)


class ProdutoDAO:
    """DAO (Data Access Object): guarda os produtos em um banco SQLite.

    Todo o SQL fica aqui; o resto do sistema só usa objetos Produto.
    """

    def __init__(self, url=URL_PADRAO):
        self.__url = url
        self.__conn = _abrir_conexao(url)
        self.__conn.execute(
            """
            CREATE TABLE IF NOT EXISTS produto (
                codigo         INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao      TEXT    NOT NULL,
                preco_unitario REAL    NOT NULL,
                estoque        INTEGER NOT NULL
            )
            """
        )
        self.__conn.commit()

    @property
    def url(self):
        """Retorna a URL de conexão usada por este DAO."""
        return self.__url

    @staticmethod
    def __para_produto(linha):
        """Converte uma linha do banco em um objeto Produto."""
        codigo, descricao, preco, estoque = linha
        return Produto(descricao, preco, estoque, str(codigo))

    @staticmethod
    def __para_id(codigo):
        """Converte o código (str) para o id inteiro do banco, ou None."""
        try:
            return int(codigo)
        except (TypeError, ValueError):
            return None

    def adicionar(self, produto: Produto) -> Produto:
        """Salva o produto no banco e preenche o seu código."""
        with self.__conn:
            cursor = self.__conn.execute(
                "INSERT INTO produto (descricao, preco_unitario, estoque) "
                "VALUES (?, ?, ?)",
                (produto.descricao, produto.preco_unitario, produto.estoque),
            )
        produto.codigo = cursor.lastrowid
        return produto

    def alterar(self, produto: Produto) -> bool:
        """Atualiza no banco o produto de mesmo código.

        Returns:
            bool: True se o produto existia e foi atualizado
        """
        id_ = self.__para_id(produto.codigo)
        if id_ is None:
            return False

        with self.__conn:
            cursor = self.__conn.execute(
                "UPDATE produto SET descricao = ?, preco_unitario = ?, estoque = ? "
                "WHERE codigo = ?",
                (produto.descricao, produto.preco_unitario, produto.estoque, id_),
            )
        return cursor.rowcount > 0

    def remover(self, produto: Produto) -> bool:
        """Apaga o produto do banco.

        Returns:
            bool: True se o produto existia e foi removido
        """
        id_ = self.__para_id(produto.codigo)
        if id_ is None:
            return False

        with self.__conn:
            cursor = self.__conn.execute(
                "DELETE FROM produto WHERE codigo = ?", (id_,)
            )
        return cursor.rowcount > 0

    def pesquisar(self, codigo: str) -> Produto:
        """Busca um produto pelo código. Retorna None se não existir."""
        id_ = self.__para_id(codigo)
        if id_ is None:
            return None

        linha = self.__conn.execute(
            "SELECT codigo, descricao, preco_unitario, estoque "
            "FROM produto WHERE codigo = ?",
            (id_,),
        ).fetchone()
        return self.__para_produto(linha) if linha else None

    def listar(self) -> list:
        """Retorna todos os produtos, ordenados pelo código."""
        linhas = self.__conn.execute(
            "SELECT codigo, descricao, preco_unitario, estoque "
            "FROM produto ORDER BY codigo"
        ).fetchall()
        return [self.__para_produto(linha) for linha in linhas]

    def fechar(self):
        """Fecha a conexão com o banco."""
        self.__conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.fechar()
