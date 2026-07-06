class Area:
    def __init__(self, nome, tipo, x, y, largura, altura):
        self.nome = nome
        self.tipo = tipo
        self.x = x
        self.y = y
        self.largura = largura
        self.altura = altura
        self.roteador = None

    def possui_roteador(self):
        return self.roteador is not None

    def adicionar_roteador(self, roteador):
        self.roteador = roteador

    def area_total(self):
        return self.largura * self.altura

    def __str__(self):
        return f"{self.nome} ({self.tipo})"
