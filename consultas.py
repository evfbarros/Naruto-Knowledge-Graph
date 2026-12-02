"""Consultas semânticas sobre a classe própria de grafo."""
from collections import deque


def consultar_jutsu(kg, jutsu):
    if jutsu not in kg.nos or kg.nos[jutsu]['tipo'] != 'Jutsu':
        raise ValueError('Informe um nó do tipo Jutsu')
    requisitos = {d for r, d in kg.adj[jutsu] if r == 'REQUER'}
    confirmados = {o for r, o in kg.adj_rev[jutsu] if r == 'USA_JUTSU'
                   and kg.nos[o]['tipo'] == 'Personagem'}
    candidatos = []
    for nome, dados in kg.nos.items():
        if dados['tipo'] != 'Personagem' or nome in confirmados:
            continue
        habilidades = {d for r, d in kg.adj[nome] if r in ('POSSUI_KG', 'TEM_NATUREZA')}
        if requisitos and requisitos <= habilidades:
            candidatos.append(nome)
    return sorted(requisitos), sorted(confirmados), sorted(candidatos)


def graus(kg):
    return [(n, len(kg.adj_rev[n]), len(kg.adj[n])) for n in kg.nos]


def similares(kg, nome, k=5):
    if nome not in kg.nos or kg.nos[nome]['tipo'] != 'Personagem':
        raise ValueError('Informe um personagem')
    def vizinhos(n):
        return {d for _, d in kg.adj[n]} | {o for _, o in kg.adj_rev[n]}
    base = vizinhos(nome)
    resultado = []
    for outro, dados in kg.nos.items():
        if outro == nome or dados['tipo'] != 'Personagem':
            continue
        conjunto = vizinhos(outro)
        uniao = base | conjunto
        indice = len(base & conjunto) / len(uniao) if uniao else 0
        resultado.append((outro, indice))
    return sorted(resultado, key=lambda t: (-t[1], t[0]))[:k]


def _pais(kg, nome):
    """Normaliza as direções. Clã é uma ponte de linhagem, não um pai."""
    for r, o in kg.adj_rev[nome]:
        if r in ('PAI_DE', 'MAE_DE'):
            yield o
    for r, d in kg.adj[nome]:
        if r == 'DESCENDE_DE' or r == 'PERTENCE_AO_CLA':
            yield d


def _distancias_ancestrais(kg, nome, reverso=False):
    if nome not in kg.nos or kg.nos[nome]['tipo'] != 'Personagem':
        raise ValueError('Informe um personagem')
    # Constrói uma projeção orientada para os ancestrais.
    adj = {n: [] for n in kg.nos}
    for n in kg.nos:
        for pai in _pais(kg, n):
            if reverso:
                adj[pai].append(n)
            else:
                adj[n].append(pai)
    dist = {nome: 0}
    fila = deque([nome])
    while fila:
        atual = fila.popleft()
        for viz in adj[atual]:
            if viz not in dist:
                dist[viz] = dist[atual] + 1
                fila.append(viz)
    return {n: d for n, d in dist.items() if n != nome and kg.nos[n]['tipo'] == 'Personagem'}


def ancestrais(kg, nome):
    return _distancias_ancestrais(kg, nome)


def descendentes(kg, nome):
    return _distancias_ancestrais(kg, nome, reverso=True)


def ancestral_comum(kg, a, b):
    da, db = ancestrais(kg, a), ancestrais(kg, b)
    comuns = da.keys() & db.keys()
    if not comuns:
        return []
    menor = min(da[n] + db[n] for n in comuns)
    return sorted(n for n in comuns if da[n] + db[n] == menor)
