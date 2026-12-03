from collections import deque


class KnowledgeGraph:
    def __init__(self):
        self.nos = {}
        self.adj = {}
        self.adj_rev = {}

    def adicionar_no(self, nome, tipo, propriedades=None):
        if propriedades is None:
            propriedades = {}
        if nome in self.nos:
            raise ValueError(f"O nó {nome} ja existe")

        self.nos[nome] = {"tipo": tipo, "propriedades": propriedades}
        self.adj[nome] = []
        self.adj_rev[nome] = []

    def adicionar_relacao(self, origem, relacao, destino):
        if origem not in self.nos or destino not in self.nos:
            raise KeyError(f"{origem} ou {destino} nao existem")
        if (relacao, destino) in self.adj[origem]:
            return

        self.adj[origem].append((relacao, destino))
        self.adj_rev[destino].append((relacao, origem))

    def remover_relacao(self, origem, relacao, destino):
        if (relacao, destino) not in self.adj[origem]:
            raise KeyError(f"A relação ({origem}, {relacao}, {destino}) não existe")

        self.adj[origem].remove((relacao, destino))
        self.adj_rev[destino].remove((relacao, origem))

    def remover_no(self, nome):
        if nome not in self.nos:
            raise KeyError(f"O nó {nome} nao existe")

        for relacao, destino in self.adj[nome][:]:
            self.adj_rev[destino].remove((relacao, nome))
        for relacao, origem in self.adj_rev[nome][:]:
            self.adj[origem].remove((relacao, nome))

        del self.nos[nome]
        del self.adj[nome]
        del self.adj_rev[nome]

    def consultar_no(self, nome):
        if nome not in self.nos:
            raise KeyError(f"O nó {nome} nao existe")

        return {
            "tipo": self.nos[nome]["tipo"],
            "propriedades": self.nos[nome]["propriedades"],
            "saindo": self.adj[nome],
            "chegando": self.adj_rev[nome],
        }

    def consultar_relacao(self, relacao, destino=None):
        resultado = []

        for origem in self.adj:
            for tipo_relacao, alvo in self.adj[origem]:
                if tipo_relacao == relacao and (destino is None or alvo == destino):
                    resultado.append((origem, tipo_relacao, alvo))

        return resultado

    def caminho(self, origem, destino, dois_sentidos=True, evitar=()):
        if origem not in self.nos or destino not in self.nos:
            raise KeyError(f"{origem} ou {destino} nao existem")

        fila = deque([origem])
        visitados = {origem}
        predecessores = {}

        def pode_passar(no):
            return no == destino or self.nos[no]["tipo"] not in evitar

        while fila:
            atual = fila.popleft()
            if atual == destino:
                break

            for relacao, alvo in self.adj[atual]:
                if alvo not in visitados and pode_passar(alvo):
                    visitados.add(alvo)
                    predecessores[alvo] = (atual, (atual, relacao, alvo))
                    fila.append(alvo)

            if dois_sentidos:
                for relacao, vizinho in self.adj_rev[atual]:
                    if vizinho not in visitados and pode_passar(vizinho):
                        visitados.add(vizinho)
                        predecessores[vizinho] = (atual, (vizinho, relacao, atual))
                        fila.append(vizinho)

        if origem == destino:
            return []
        if destino not in predecessores:
            return None

        resultado = []
        no = destino
        while no != origem:
            anterior, tripla = predecessores[no]
            resultado.append(tripla)
            no = anterior

        resultado.reverse()

        return resultado

    def hubs(self, k=5):
        graus = []

        for nome in self.nos:
            grau = len(self.adj[nome]) + len(self.adj_rev[nome])
            graus.append((nome, grau))

        graus.sort(key=lambda t: t[1], reverse=True)

        return graus[:k]

    def distancias(self, origem):
        if origem not in self.nos:
            raise KeyError(f"O nó {origem} nao existe")

        distancias = {origem: 0}
        fila = deque([origem])

        while fila:
            atual = fila.popleft()

            vizinhos = [destino for _, destino in self.adj[atual]]
            vizinhos += [origem_vizinha for _, origem_vizinha in self.adj_rev[atual]]
            for vizinho in vizinhos:
                if vizinho not in distancias:
                    distancias[vizinho] = distancias[atual] + 1
                    fila.append(vizinho)

        return distancias

    def excentricidade(self, no):
        return max(self.distancias(no).values())

    def metricas_distancia(self):
        if not self.nos:
            raise ValueError("O grafo está vazio")
        if len(self.distancias(next(iter(self.nos)))) != len(self.nos):
            raise ValueError("Grafo desconexo: raio e diâmetro globais não definidos")
        excentricidades = {no: self.excentricidade(no) for no in self.nos}

        diametro = max(excentricidades.values())
        raio = min(excentricidades.values())

        return {
            "diametro": diametro,
            "raio": raio,
            "centro": [no for no in excentricidades if excentricidades[no] == raio],
            "periferia": [no for no in excentricidades if excentricidades[no] == diametro],
        }
