from itertools import combinations
from time import perf_counter

from algoritmos.utils.cobertura import calcular_cobertura, score, todos_cobertos


from algoritmos.metaheuristica.grasp import grasp

def dominante_guloso(grafo, return_metricas=False):
    inicio = perf_counter()
    metricas = {
        "execucoes": 0,
        "comparacoes": 0,
        "tempo": 0.0,
    }

    vertices = grafo.vertices()
    if not vertices:
        if return_metricas:
            metricas["tempo"] = perf_counter() - inicio
            return set(), metricas
        return set()

    nao_cobertos = set(vertices)
    conjunto = set()

    while nao_cobertos:
        metricas["execucoes"] += 1
        candidatos = [vertice for vertice in vertices if vertice not in conjunto]
        if not candidatos:
            break

        melhor = None
        melhor_nota = None

        for vertice in candidatos:
            nota = (
                len(calcular_cobertura(vertice, grafo) & nao_cobertos),
                score(vertice, grafo),
            )
            metricas["comparacoes"] += 1

            if melhor_nota is None or nota > melhor_nota:
                melhor = vertice
                melhor_nota = nota

        conjunto.add(melhor)
        nao_cobertos -= calcular_cobertura(melhor, grafo)

    metricas["tempo"] = perf_counter() - inicio
    if return_metricas:
        return conjunto, metricas
    return conjunto


def dominante_forca_bruta(grafo):
    vertices = grafo.vertices()

    for tamanho in range(1, len(vertices) + 1):
        for grupo in combinations(vertices, tamanho):
            if todos_cobertos(set(grupo), grafo):
                return set(grupo)

    return set(vertices)
