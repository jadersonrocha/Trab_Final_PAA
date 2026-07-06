def calcular_cobertura(vertice, grafo):
    cobertos = {vertice}
    cobertos.update(grafo.vizinhos(vertice).keys())
    return cobertos


def centralidade(vertice, grafo):
    total = grafo.total_vertices()
    if total <= 1:
        return 0.0
    return grafo.grau(vertice) / (total - 1)


def score(vertice, grafo):
    return len(calcular_cobertura(vertice, grafo)) + centralidade(vertice, grafo)


def todos_cobertos(conjunto, grafo):
    cobertos = set()
    for vertice in conjunto:
        cobertos.update(calcular_cobertura(vertice, grafo))
    return cobertos == set(grafo.vertices())


def cobertura_detalhada(conjunto, grafo):
    resultado = {}

    for vertice in grafo.vertices():
        if vertice in conjunto:
            resultado[vertice] = "roteador instalado"
            continue

        cobridor = None
        for roteador in conjunto:
            if vertice in grafo.vizinhos(roteador):
                peso = grafo.peso_aresta(roteador, vertice)
                cobridor = f"coberto por {roteador} (peso_efetivo={peso})"
                break

        resultado[vertice] = cobridor or "nao coberto"

    return resultado
