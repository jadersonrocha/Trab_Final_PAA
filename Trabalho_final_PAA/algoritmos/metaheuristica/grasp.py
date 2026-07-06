import random
from time import perf_counter

from algoritmos.utils.cobertura import calcular_cobertura, score, todos_cobertos

from algoritmos.heuristica.busca_local import busca_local



def fase_construcao(grafo, alpha=0.3, seed=None, metricas=None):
    rng = random.Random(seed)
    vertices = grafo.vertices()
    nao_cobertos = set(vertices)
    conjunto = set()

    while nao_cobertos:
        candidatos = [vertice for vertice in vertices if vertice not in conjunto]
        if not candidatos:
            break

        notas = {}
        for vertice in candidatos:
            notas[vertice] = (
                len(calcular_cobertura(vertice, grafo) & nao_cobertos),
                score(vertice, grafo),
            )
            if metricas is not None:
                metricas["comparacoes"] += 1

        maior = max(notas.values())
        menor = min(notas.values())
        limite_cobertura = maior[0] - alpha * (maior[0] - menor[0])

        lista_restrita = []
        for vertice in candidatos:
            if metricas is not None:
                metricas["comparacoes"] += 1
            if notas[vertice][0] >= limite_cobertura:
                lista_restrita.append(vertice)

        escolhido = rng.choice(lista_restrita or candidatos)
        conjunto.add(escolhido)
        nao_cobertos -= calcular_cobertura(escolhido, grafo)

    return conjunto


def fase_busca_local(grafo, solucao, metricas=None):
    solucao = set(solucao)
    houve_melhoria = True

    while houve_melhoria:
        houve_melhoria = False
        candidatos = sorted(solucao, key=grafo.grau)

        for roteador in candidatos:
            tentativa = solucao - {roteador}
            if metricas is not None:
                metricas["comparacoes"] += 1

            if todos_cobertos(tentativa, grafo):
                solucao = tentativa
                houve_melhoria = True
                break

    return solucao


def grasp(grafo, iteracoes=20, alpha=0.3, seed=42, return_metricas=False):
    inicio = perf_counter()
    metricas = {
        "execucoes": 0,
        "comparacoes": 0,
        "tempo": 0.0,
    }
    melhor = None

    for indice in range(iteracoes):
        metricas["execucoes"] += 1
        seed_iteracao = seed + indice if seed is not None else None
        candidata = fase_construcao(
            grafo,
            alpha=alpha,
            seed=seed_iteracao,
            metricas=metricas,
        )
        candidata = fase_busca_local(grafo, candidata, metricas=metricas)

        metricas["comparacoes"] += 1
        if melhor is None or len(candidata) < len(melhor):
            melhor = candidata

    resultado = melhor if melhor is not None else set(grafo.vertices())
    metricas["tempo"] = perf_counter() - inicio

    if return_metricas:
        return resultado, metricas
    return resultado
