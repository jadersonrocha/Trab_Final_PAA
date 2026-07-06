class Andar:
    def __init__(self, nome):
        self.nome = nome
        self.areas = []

    def adicionar_area(self, area):
        self.areas.append(area)

    def listar_areas(self):
        return self.areas

    def __str__(self):
        return f"Andar: {self.nome}\nAreas: {len(self.areas)}"
