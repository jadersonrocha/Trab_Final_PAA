class Ambiente:
    def __init__(self, nome):
        self.nome = nome
        self.andares = []

    def adicionar_andar(self, andar):
        self.andares.append(andar)

    def listar_andares(self):
        return self.andares

    def total_areas(self):
        return sum(len(andar.areas) for andar in self.andares)

    def __str__(self):
        return f"Ambiente: {self.nome}\nAndares: {len(self.andares)}"
