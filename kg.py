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
            for rel, dest in self.adj[origem]:
                if rel == relacao and (destino is None or dest == destino):
                    resultado.append((origem, rel, dest))
                    
        return resultado
    
    def caminho(self, origem, destino, dois_sentidos=True, evitar=()):
        if origem not in self.nos or destino not in self.nos:
            raise KeyError(f"{origem} ou {destino} nao existem")

        fila = deque([origem])
        vistos = {origem}
        pai = {}
        
        # nao passa por nos desses tipos, a nao ser que seja o destino
        def pode_passar(no):
            return no == destino or self.nos[no]["tipo"] not in evitar

        while fila:
            atual = fila.popleft()
            if atual == destino:
                break

            # vai de atual ate o destino
            for rel, dest in self.adj[atual]:
                if dest not in vistos and pode_passar(dest):
                    vistos.add(dest)
                    pai[dest] = (atual, (atual, rel, dest))
                    fila.append(dest)

            # vem ate o atual
            if dois_sentidos:
                for rel, orig in self.adj_rev[atual]:
                    if orig not in vistos and pode_passar(orig):
                        vistos.add(orig)
                        pai[orig] = (atual, (orig, rel, atual))
                        fila.append(orig)

        if origem == destino:
            return []
        if destino not in pai:
            return None

        resultado = []
        no = destino
        while no != origem:
            anterior, tripla = pai[no]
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

        dist = {origem: 0}
        fila = deque([origem])

        while fila:
            atual = fila.popleft()

            # vizinhos pelos dois lados: setas que saem (adj) e que chegam (adj_rev)
            vizinhos = [d for _, d in self.adj[atual]] + [o for _, o in self.adj_rev[atual]]
            for viz in vizinhos:
                if viz not in dist:
                    dist[viz] = dist[atual] + 1
                    fila.append(viz)

        return dist

    def excentricidade(self, no):
        return max(self.distancias(no).values())

    def metricas_distancia(self):
        if not self.nos:
            raise ValueError("O grafo está vazio")
        if len(self.distancias(next(iter(self.nos)))) != len(self.nos):
            raise ValueError("Grafo desconexo: raio e diâmetro globais não definidos")
        ecc = {no: self.excentricidade(no) for no in self.nos}

        diametro = max(ecc.values())
        raio = min(ecc.values())

        return {
            "diametro": diametro,
            "raio": raio,
            "centro": [no for no in ecc if ecc[no] == raio],
            "periferia": [no for no in ecc if ecc[no] == diametro],
        }
