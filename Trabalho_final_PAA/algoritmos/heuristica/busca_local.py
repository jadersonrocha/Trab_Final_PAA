from time import perf_counter

from algoritmos.utils.cobertura import todos_cobertos


def busca_local(grafo, solucao_inicial, return_metricas=False):
    inicio = perf_counter()
    metricas = {
        "execucoes": 0,
        "comparacoes": 0,
        "tempo": 0.0,
    }

    solucao = set(solucao_inicial)
    houve_melhoria = True

    while houve_melhoria:
        metricas["execucoes"] += 1
        houve_melhoria = False
        candidatos = sorted(solucao, key=grafo.grau)

        for roteador in candidatos:
            tentativa = solucao - {roteador}
            metricas["comparacoes"] += 1

            if todos_cobertos(tentativa, grafo):
                solucao = tentativa
                houve_melhoria = True
                break

    metricas["tempo"] = perf_counter() - inicio
    if return_metricas:
        return solucao, metricas
    return solucao
