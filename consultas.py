from collections import deque


def consultar_jutsu(kg, jutsu):
    if jutsu not in kg.nos or kg.nos[jutsu]["tipo"] != "Jutsu":
        raise ValueError("Informe um nó do tipo Jutsu")

    requisitos = {
        destino for relacao, destino in kg.adj[jutsu] if relacao == "REQUER"
    }
    confirmados = {
        origem
        for relacao, origem in kg.adj_rev[jutsu]
        if relacao == "USA_JUTSU" and kg.nos[origem]["tipo"] == "Personagem"
    }

    candidatos = []
    for nome, dados in kg.nos.items():
        if dados["tipo"] != "Personagem" or nome in confirmados:
            continue

        habilidades = {
            destino
            for relacao, destino in kg.adj[nome]
            if relacao in ("POSSUI_KG", "TEM_NATUREZA")
        }
        if requisitos and requisitos <= habilidades:
            candidatos.append(nome)

    return sorted(requisitos), sorted(confirmados), sorted(candidatos)


def graus(kg):
    return [
        (nome, len(kg.adj_rev[nome]), len(kg.adj[nome]))
        for nome in kg.nos
    ]


def _pais(kg, nome):
    for relacao, origem in kg.adj_rev[nome]:
        if relacao in ("PAI_DE", "MAE_DE"):
            yield origem

    for relacao, destino in kg.adj[nome]:
        if relacao in ("DESCENDE_DE", "PERTENCE_AO_CLA"):
            yield destino


def _distancias_ancestrais(kg, nome, reverso=False):
    if nome not in kg.nos or kg.nos[nome]["tipo"] != "Personagem":
        raise ValueError("Informe um personagem")

    linhagem = {no: [] for no in kg.nos}
    for no in kg.nos:
        for ancestral in _pais(kg, no):
            if reverso:
                linhagem[ancestral].append(no)
            else:
                linhagem[no].append(ancestral)

    distancias = {nome: 0}
    fila = deque([nome])

    while fila:
        atual = fila.popleft()
        for vizinho in linhagem[atual]:
            if vizinho not in distancias:
                distancias[vizinho] = distancias[atual] + 1
                fila.append(vizinho)

    return {
        no: distancia
        for no, distancia in distancias.items()
        if no != nome and kg.nos[no]["tipo"] == "Personagem"
    }


def ancestrais(kg, nome):
    return _distancias_ancestrais(kg, nome)


def descendentes(kg, nome):
    return _distancias_ancestrais(kg, nome, reverso=True)


def ancestral_comum(kg, a, b):
    distancias_a = ancestrais(kg, a)
    distancias_b = ancestrais(kg, b)
    comuns = distancias_a.keys() & distancias_b.keys()

    if not comuns:
        return []

    menor_distancia = min(distancias_a[no] + distancias_b[no] for no in comuns)
    return sorted(
        no for no in comuns
        if distancias_a[no] + distancias_b[no] == menor_distancia
    )
