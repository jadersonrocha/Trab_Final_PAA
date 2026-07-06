import math

from grafico.grafo import Grafo
from grafico.pesos import calcular_atenuacao_metros, unidades_para_metros


def _centro_metros(area):
    centro_x = area.x + area.largura / 2
    centro_y = area.y + area.altura / 2
    return unidades_para_metros(centro_x), unidades_para_metros(centro_y)


def _distancia_metros(area1, area2):
    x1, y1 = _centro_metros(area1)
    x2, y2 = _centro_metros(area2)
    return math.hypot(x1 - x2, y1 - y2)


def _distancia_efetiva(area1, area2):
    distancia = _distancia_metros(area1, area2)
    atenuacao = calcular_atenuacao_metros(area1.tipo, area2.tipo)
    return round(distancia + atenuacao, 2)


def converter_ambiente_para_grafo(ambiente, alcance=15.0):
    grafo = Grafo()
    grafo.alcance = alcance

    areas = []
    for andar in ambiente.andares:
        for area in andar.areas:
            grafo.adicionar_vertice(area.nome)
            areas.append((area, andar))

    for indice, (area1, andar1) in enumerate(areas):
        for area2, andar2 in areas[indice + 1:]:
            mesmo_andar = andar1 is andar2
            liga_andares = area1.tipo.lower() in {"escada", "elevador"} and area2.tipo.lower() in {
                "escada",
                "elevador",
            }

            if not mesmo_andar and not liga_andares:
                continue

            distancia = _distancia_efetiva(area1, area2)
            if distancia <= alcance:
                grafo.adicionar_aresta(area1.nome, area2.nome, peso=distancia)

    return grafo
