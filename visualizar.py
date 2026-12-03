import json
import math
from pathlib import Path

from pyvis.network import Network


TIPOS = {
    "Personagem":    ("#E8833A", "dot",          "Personagem"),
    "Cla":           ("#8E6BBF", "triangle",     "Clã"),
    "Vila":          ("#4C8BC9", "hexagon",      "Vila"),
    "Time":          ("#5AAE61", "square",       "Time"),
    "Organizacao":   ("#8C8C8C", "square",       "Organização"),
    "Kekkei Genkai": ("#D36BA6", "star",         "Kekkei Genkai"),
    "Bijuu":         ("#D9534F", "triangleDown", "Bijuu"),
    "Jutsu":         ("#E0B43A", "diamond",      "Jutsu"),
    "Natureza":      ("#3FB0C0", "dot",          "Natureza"),
    "Cargo":         ("#C9A227", "star",         "Cargo (Kage)"),
}

GRUPOS = {
    "Família":       ("#C0392B", ["PAI_DE", "MAE_DE", "IRMAO_DE", "DESCENDE_DE", "REENCARNACAO_DE"]),
    "Sensei":        ("#2E8B57", ["SENSEI_DE"]),
    "Rivalidade":    ("#E67E22", ["RIVAL_DE"]),
    "Habilidades":   ("#7D5BA6", ["POSSUI_KG", "HERDADO_POR", "USA_JUTSU", "CRIOU", "REQUER",
                                  "TEM_NATUREZA", "COMBINA", "JINCHURIKI_DE"]),
    "Kages":         ("#B8860B", ["OCUPOU_CARGO", "SUCEDEU", "LIDERA"]),
    "Pertencimento": ("#AAAAAA", ["E_DA_VILA", "PERTENCE_AO_CLA", "INTEGRA_TIME", "MEMBRO_DE"]),
}
GRUPO_DA_REL = {rel: g for g, (_, rels) in GRUPOS.items() for rel in rels}

FUNDO = "#F1E7D3"
ALTURA_BARRA = 60

PASTA_TEMPLATES = Path(__file__).resolve().parent / "templates"


def forma_css(cor, forma):
    clip = {
        "triangle": "polygon(50% 0,100% 100%,0 100%)",
        "triangleDown": "polygon(0 0,100% 0,50% 100%)",
        "diamond": "polygon(50% 0,100% 50%,50% 100%,0 50%)",
        "hexagon": "polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%)",
        "star": "polygon(50% 0,61% 35%,98% 35%,68% 57%,79% 91%,50% 70%,21% 91%,32% 57%,2% 35%,39% 35%)",
    }
    estilo = f"background:{cor};"
    if forma == "dot":
        estilo += "border-radius:50%;border:1px solid #444;box-sizing:border-box;"
    elif forma == "square":
        estilo += "border:1px solid #444;box-sizing:border-box;"
    else:
        estilo += f"clip-path:{clip[forma]};"
    return f'<span class="forma" style="{estilo}"></span>'


def html_extra(kg):
    total_arestas = sum(len(l) for l in kg.adj.values())

    tipos_html = "".join(
        f'<label><input type="checkbox" checked data-tipo="{t}">{forma_css(c, f)}{nome}</label>'
        for t, (c, f, nome) in TIPOS.items()
    )
    grupos_html = "".join(
        f'<label><input type="checkbox" checked data-grupo="{g}">'
        f'<span class="linha" style="background:{c}"></span>{g}</label>'
        for g, (c, _) in GRUPOS.items()
    )
    opcoes = "".join(f'<option value="{n}">' for n in sorted(kg.nos))

    barra = f"""
<div id="marca">忍</div>
<div id="barra">
  <div id="selo">忍</div>
  <h1>Knowledge Graph de Naruto</h1>
  <span class="sub">{len(kg.nos)} nós · {total_arestas} relações · Naruto clássico e Shippuden</span>
  <span class="espaco"></span>
  <input id="busca" list="nomes" placeholder="Buscar nó (ex.: Naruto)">
  <datalist id="nomes">{opcoes}</datalist>
  <button class="botao" id="botaoLayout" onclick="alternarLayout()">Layout livre</button>
  <button class="botao" onclick="verTudo()">Ver tudo</button>
</div>"""

    legenda = f"""
<div id="legenda" class="caixa">
  <div class="secao"><div class="titulo">Tipos de nó</div>{tipos_html}</div>
  <div class="secao"><div class="titulo">Relações</div>{grupos_html}</div>
  <div class="secao dica">Clique em um nó para ver as relações.<br>O tamanho do nó é o grau.</div>
</div>
<div id="painel" class="caixa"></div>"""

    dados = {
        "tipos": {t: {"cor": c, "nome": nome} for t, (c, _, nome) in TIPOS.items()},
        "grupos": {g: c for g, (c, _) in GRUPOS.items()},
        "grupoDaRel": GRUPO_DA_REL,
    }

    script = (PASTA_TEMPLATES / "interface.js").read_text(encoding="utf-8")
    script = script.replace("%DADOS%", json.dumps(dados, ensure_ascii=False))
    script = f"\n<script>\n{script}</script>"
    return barra + legenda + script


CENTROS = {
    "Konoha":   (0, 120),
    "Ame":      (-820, -480),
    "Iwa":      (-1350, -900),
    "Kumo":     (1350, -900),
    "Suna":     (-1550, 380),
    "Kiri":     (1650, 300),
    "Uzushio":  (950, 900),
    "Otsutsuki": (0, -1250),
}
NOME_REGIAO = {"Otsutsuki": "Era Ōtsutsuki"}


ZONA_FIXA = {

    "Kaguya": "Otsutsuki", "Hagoromo": "Otsutsuki", "Hamura": "Otsutsuki",
    "Indra": "Otsutsuki", "Ashura": "Otsutsuki", "Otsutsuki": "Otsutsuki",
    "Rinnegan": "Otsutsuki",

    "Akatsuki": "Ame", "Shinra Tensei": "Ame",

    "Uzumaki": "Uzushio",

    "Kurama": "Konoha", "Shukaku": "Suna", "Gyuki": "Kumo",
    "Fogo": "Konoha", "Vento": "Suna", "Raio": "Kumo", "Terra": "Iwa", "Agua": "Kiri",
    "Hokage": "Konoha", "Kazekage": "Suna", "Raikage": "Kumo",
    "Tsuchikage": "Iwa", "Mizukage": "Kiri",

    "Kabuto": "Konoha",
}


def zona_de(kg, n):
    if n in ZONA_FIXA:
        return ZONA_FIXA[n]
    dados = kg.nos[n]
    if dados["tipo"] == "Vila":
        return n
    vila = dados["propriedades"].get("vila")
    if vila in CENTROS:
        return vila
    return "Konoha"


def _molas(membros, arestas, pos, fixos, k, iteracoes=12):
    pos = {nome: list(p) for nome, p in pos.items()}
    temperatura = k
    for _ in range(iteracoes):
        deslocamentos = {nome: [0.0, 0.0] for nome in membros}
        for i, origem in enumerate(membros):
            for destino in membros[i + 1:]:
                dx, dy = pos[origem][0] - pos[destino][0], pos[origem][1] - pos[destino][1]
                distancia = math.hypot(dx, dy) or 0.01
                forca = k * k / distancia
                deslocamentos[origem][0] += dx / distancia * forca
                deslocamentos[origem][1] += dy / distancia * forca
                deslocamentos[destino][0] -= dx / distancia * forca
                deslocamentos[destino][1] -= dy / distancia * forca
        for origem, destino in arestas:
            dx, dy = pos[origem][0] - pos[destino][0], pos[origem][1] - pos[destino][1]
            distancia = math.hypot(dx, dy) or 0.01
            forca = distancia * distancia / k
            deslocamentos[origem][0] -= dx / distancia * forca
            deslocamentos[origem][1] -= dy / distancia * forca
            deslocamentos[destino][0] += dx / distancia * forca
            deslocamentos[destino][1] += dy / distancia * forca
        for nome in membros:
            if nome in fixos:
                continue
            dx, dy = deslocamentos[nome]
            distancia = math.hypot(dx, dy) or 0.01
            passo = min(distancia, temperatura)
            pos[nome][0] += dx / distancia * passo
            pos[nome][1] += dy / distancia * passo
        temperatura *= 0.8
    return pos


def zonas_do_grafo(kg):
    zonas = {}
    for nome in kg.nos:
        zonas.setdefault(zona_de(kg, nome), []).append(nome)
    return zonas


def calcular_posicoes(kg):
    posicoes = {}
    for zona, membros in zonas_do_grafo(kg).items():
        centro_x, centro_y = CENTROS[zona]
        raio = 75 * math.sqrt(len(membros)) + 60

        ordenados = sorted(membros, key=lambda nome: -(len(kg.adj[nome]) + len(kg.adj_rev[nome])))
        if zona in kg.nos:
            ordenados.remove(zona)
            ordenados.insert(0, zona)
        posicoes_iniciais = {}
        for i, nome in enumerate(ordenados):
            distancia_radial = raio * math.sqrt(i / len(ordenados))
            angulo = i * 2.39996
            posicoes_iniciais[nome] = (distancia_radial * math.cos(angulo), distancia_radial * math.sin(angulo))

        membros_zona = set(membros)
        arestas = [(o, d) for o in membros for _, d in kg.adj[o] if d in membros_zona and d != o]
        fixos = {zona} if zona in kg.nos else set()
        k = raio / math.sqrt(len(membros)) * 1.4
        posicoes_ajustadas = _molas(ordenados, arestas, posicoes_iniciais, fixos, k)

        for nome, (x, y) in posicoes_ajustadas.items():
            d = math.hypot(x, y)
            if d > raio:
                x, y = x / d * raio, y / d * raio
            posicoes[nome] = (centro_x + x, centro_y + y)
    return posicoes


def regioes(kg, pos):
    resultado = []
    for zona, membros in zonas_do_grafo(kg).items():
        centro_x, centro_y = CENTROS[zona]
        raio = max(math.dist((centro_x, centro_y), pos[nome]) for nome in membros) + 90
        resultado.append({"nome": NOME_REGIAO.get(zona, zona), "x": centro_x, "y": centro_y, "r": round(max(raio, 200))})
    return resultado


def gerar_html(kg, arquivo="naruto.html"):
    rede = Network(
        height="100vh",
        width="100%",
        directed=True,
        bgcolor=FUNDO,
        cdn_resources="in_line",
        neighborhood_highlight=True,
    )
    posicoes = calcular_posicoes(kg)

    for nome, dados in kg.nos.items():
        tipo = dados["tipo"]
        cor, forma, nome_tipo = TIPOS.get(tipo, ("#999999", "dot", tipo))
        grau = len(kg.adj[nome]) + len(kg.adj_rev[nome])
        x, y = posicoes[nome]
        rede.add_node(
            nome,
            x=x, y=y,
            label=nome,
            shape=forma,
            size=10 + grau * 1.2,
            color={"background": cor, "border": "#444444",
                   "highlight": {"background": cor, "border": "#000000"}},
            borderWidth=1,
            borderWidthSelected=3,
            font={"size": 16 + grau // 2, "color": "#222222", "strokeWidth": 3,
                  "strokeColor": FUNDO, "face": "Segoe UI"},
            title=f"{nome} ({nome_tipo}), grau {grau}",
            tipo=tipo,
            props=dados["propriedades"],
        )

    for origem in kg.adj:
        for relacao, destino in kg.adj[origem]:
            cor = GRUPOS[GRUPO_DA_REL[relacao]][0] if relacao in GRUPO_DA_REL else "#888888"
            rede.add_edge(
                origem, destino,
                title=relacao,
                rel=relacao,
                color={"color": cor, "opacity": 0.7, "highlight": cor},
                width=1,
                selectionWidth=2,
                arrows={"to": {"enabled": True, "scaleFactor": 0.4}},
                smooth={"enabled": True, "type": "continuous", "roundness": 0.2},
            )

    rede.toggle_physics(False)

    html = rede.generate_html()
    estilo = (PASTA_TEMPLATES / "estilo.css").read_text(encoding="utf-8")
    estilo = estilo.replace("%BARRA%", str(ALTURA_BARRA))
    html = html.replace("</head>", f"\n<style>\n{estilo}</style>\n</head>")
    coordenadas = {
        nome: [round(x, 1), round(y, 1)]
        for nome, (x, y) in posicoes.items()
    }
    extra = html_extra(kg).replace(
        "%POS%", json.dumps(coordenadas, ensure_ascii=False)
    )
    extra = extra.replace("%REGIOES%", json.dumps(regioes(kg, posicoes), ensure_ascii=False))
    html = html.replace("</body>", extra + "\n</body>")
    Path(arquivo).write_text(html, encoding="utf-8")
    print(f"Grafo salvo em {arquivo}")


if __name__ == "__main__":
    from carregar import carregar_grafo
    gerar_html(carregar_grafo())
