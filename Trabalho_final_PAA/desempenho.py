from algoritmos.baseline.dominante_guloso import dominante_guloso
from algoritmos.heuristica.busca_local import busca_local
from algoritmos.metaheuristica.grasp import grasp

def comparar_algoritmos(grafo):
    resultados = {}

    # Baseline 
    sol_guloso, met_guloso = dominante_guloso(grafo, return_metricas=True)
    resultados["Baseline"] = {
        "solucao": sol_guloso,
        "tamanho": len(sol_guloso),
        "tempo": met_guloso["tempo"],
        "execucoes": met_guloso["execucoes"],
        "comparacoes": met_guloso["comparacoes"],
    }

    # Busca local (usando solução gulosa como inicial)
    sol_local, met_local = busca_local(grafo, sol_guloso, return_metricas=True)
    resultados["Busca Local"] = {
        "solucao": sol_local,
        "tamanho": len(sol_local),
        "tempo": met_local["tempo"],
        "execucoes": met_local["execucoes"],
        "comparacoes": met_local["comparacoes"],
    }

    # GRASP
    sol_grasp, met_grasp = grasp(grafo, return_metricas=True)
    resultados["GRASP"] = {
        "solucao": sol_grasp,
        "tamanho": len(sol_grasp),
        "tempo": met_grasp["tempo"],
        "execucoes": met_grasp["execucoes"],
        "comparacoes": met_grasp["comparacoes"],
    }

    return resultados