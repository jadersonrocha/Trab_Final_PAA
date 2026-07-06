class Grafo:
    def __init__(self):
        self._adj = {}

    def adicionar_vertice(self, nome):
        self._adj.setdefault(nome, {})

    def remover_vertice(self, nome):
        self._adj.pop(nome, None)
        for vizinhos in self._adj.values():
            vizinhos.pop(nome, None)

    def vertices(self):
        return list(self._adj.keys())

    def total_vertices(self):
        return len(self._adj)

    def adicionar_aresta(self, origem, destino, peso=1):
        self.adicionar_vertice(origem)
        self.adicionar_vertice(destino)
        self._adj[origem][destino] = peso
        self._adj[destino][origem] = peso

    def remover_aresta(self, origem, destino):
        if origem in self._adj:
            self._adj[origem].pop(destino, None)
        if destino in self._adj:
            self._adj[destino].pop(origem, None)

    def vizinhos(self, nome):
        return self._adj.get(nome, {})

    def peso_aresta(self, origem, destino):
        return self._adj.get(origem, {}).get(destino)

    def arestas(self):
        vistas = set()
        resultado = []

        for origem, vizinhos in self._adj.items():
            for destino, peso in vizinhos.items():
                chave = tuple(sorted((origem, destino)))
                if chave in vistas:
                    continue

                vistas.add(chave)
                resultado.append((origem, destino, peso))

        return resultado

    def grau(self, nome):
        return len(self._adj.get(nome, {}))

    def __str__(self):
        linhas = ["Grafo de cobertura Wi-Fi:"]

        for vertice, vizinhos in self._adj.items():
            if vizinhos:
                cobertos = ", ".join(sorted(vizinhos))
                linhas.append(f"  {vertice} -> cobre: [{cobertos}]")
            else:
                linhas.append(f"  {vertice} -> cobre apenas si mesmo")

        return "\n".join(linhas)
