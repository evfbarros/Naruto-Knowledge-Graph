"""Gera o naruto.html: o grafo desenhado como um mapa do mundo ninja.

Cada nó fica na região da sua vila (pela lore), e as arestas entre regiões
mostram as ligações entre vilas. O Pyvis só desenha; as posições são
calculadas aqui, sem biblioteca de grafos."""
import json
import math
from pathlib import Path

from pyvis.network import Network

# tipo -> (cor, forma, nome na legenda)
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

CSS = """
<style>
  html, body { margin:0; padding:0; background:#F1E7D3; overflow:hidden;
               font-family: "Segoe UI", Arial, sans-serif; color:#2B2118; font-size:13px; }
  .card { border:none !important; background:transparent !important; }
  /* fundo de papel washi: tom de pergaminho, fibras finas e bordas mais escuras */
  #mynetwork { border:none !important; position:fixed !important; top:%BARRA%px; left:0;
               width:100% !important; height:calc(100vh - %BARRA%px) !important;
               background-color:#F1E7D3 !important;
               background-image:
                 radial-gradient(ellipse at center, rgba(255,250,240,.55) 0%, rgba(255,250,240,0) 60%,
                                 rgba(110,70,30,.16) 100%),
                 repeating-linear-gradient(115deg, rgba(150,110,60,.035) 0 2px, transparent 2px 9px),
                 repeating-linear-gradient(25deg, rgba(150,110,60,.03) 0 1px, transparent 1px 13px) !important; }
  /* kanji 忍 (shinobi) bem apagado no canto */
  #marca { position:fixed; right:30px; bottom:-40px; z-index:5; pointer-events:none;
           font-family:"Yu Mincho","MS Mincho",serif; font-size:340px; color:#7A2E1A;
           opacity:.06; line-height:1; }

  /* barra do topo: faixa escura com fio laranja, como a roupa do Naruto */
  #barra { position:fixed; top:0; left:0; right:0; height:%BARRA%px; z-index:30;
           background:#221B17; border-bottom:4px solid #F28C28; display:flex; align-items:center;
           padding:0 18px; gap:16px; box-sizing:border-box; color:#F3E9D8; }
  #selo { width:36px; height:36px; border-radius:50%; background:#F28C28; color:#221B17;
          display:flex; align-items:center; justify-content:center; flex:none;
          font-family:"Yu Mincho","MS Mincho",serif; font-size:22px; font-weight:bold; }
  #barra h1 { font-size:19px; margin:0; font-weight:600; white-space:nowrap;
              font-family:"Yu Mincho","MS Mincho",Georgia,serif; letter-spacing:.5px; }
  #barra .sub { color:#B9A88F; white-space:nowrap; }
  #barra .espaco { flex:1; }
  #busca { border:1px solid #5A4A3E; background:#2F2620; color:#F3E9D8; border-radius:3px;
           padding:7px 10px; width:220px; font-size:13px; font-family:inherit; }
  #busca::placeholder { color:#9C8B75; }
  #busca:focus { outline:none; border-color:#F28C28; }
  .botao { border:none; background:#F28C28; border-radius:3px; padding:7px 12px;
           cursor:pointer; font-family:inherit; font-size:13px; color:#221B17; font-weight:600; }
  .botao:hover { background:#FFA040; }

  /* caixas laterais em forma de pergaminho: papel claro com dois "rolos" de madeira */
  .caixa { position:fixed; z-index:20; background:#FBF4E4; border-left:1px solid #D9C6A3;
           border-right:1px solid #D9C6A3; box-shadow:0 2px 6px rgba(60,35,10,.15); }
  .caixa::before, .caixa::after { content:""; position:absolute; left:-7px; right:-7px; height:9px;
           background:linear-gradient(#8B5A2B, #5C3A1A); border-radius:5px; }
  .caixa::before { top:-9px; }
  .caixa::after { bottom:-9px; }
  .caixa .secao { padding:10px 13px; border-bottom:1px dashed #DCC9A6; }
  .caixa .secao:last-child { border-bottom:none; }
  .caixa .titulo { font-weight:600; margin-bottom:6px; color:#8A2E17;
                   font-family:"Yu Mincho","MS Mincho",Georgia,serif; font-size:14px; }

  #legenda { top:calc(%BARRA%px + 22px); left:18px; width:190px; }
  #legenda label { display:flex; align-items:center; gap:7px; padding:2px 0; cursor:pointer; }
  #legenda label:hover { color:#000; }
  #legenda input { margin:0; }
  #legenda input { accent-color:#E0761A; }
  #legenda .dica { color:#8C7A62; font-size:12px; line-height:1.45; }
  .forma { width:11px; height:11px; display:inline-block; flex:none; }
  .linha { width:18px; height:3px; display:inline-block; flex:none; border-radius:1px; }

  #painel { top:calc(%BARRA%px + 22px); right:18px; width:290px;
            display:none; }
  #painel .rolagem { max-height:calc(100vh - %BARRA%px - 50px); overflow:auto; }
  #painel .cab { padding:12px 13px 10px; border-bottom:1px dashed #DCC9A6; }
  #painel .nome { font-size:19px; font-weight:600; display:flex; align-items:center; gap:8px;
                  font-family:"Yu Mincho","MS Mincho",Georgia,serif; }
  #painel .tipo { color:#8C7A62; margin-top:2px; }
  #painel table { border-collapse:collapse; width:100%; }
  #painel td { padding:2px 0; vertical-align:top; }
  #painel td:first-child { color:#8C7A62; width:38%; }
  .grupo-rel { margin-bottom:7px; }
  .grupo-rel .r { font-size:11px; font-weight:600; letter-spacing:.2px; }
  .grupo-rel .alvos { margin-top:1px; line-height:1.6; }
  .alvo { cursor:pointer; border-bottom:1px dotted #B59B74; }
  .alvo:hover { color:#C2410C; border-bottom-color:#C2410C; }
  .vazio { color:#999; }
  #fechar { margin-left:auto; cursor:pointer; color:#999; font-weight:normal; font-size:15px; }
  #fechar:hover { color:#333; }
</style>
"""


def forma_css(cor, forma):
    """Desenha a forma da legenda em CSS (parecida com a do vis.js)."""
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

    script = """
<script>
const D = %DADOS%;
const nodesDS = network.body.data.nodes, edgesDS = network.body.data.edges;
const painel = document.getElementById("painel");

network.setOptions({nodes: {scaling: {label: {drawThreshold: 2}}}});
const POS = %POS%;
const REGIOES = %REGIOES%;
let livre = false;
setTimeout(() => network.fit(), 50);

// desenha a "ilha" de cada vila atrás do grafo: um círculo de tinta bem clara com o nome
network.on("beforeDrawing", ctx => {
  if (livre) return;
  ctx.save();
  REGIOES.forEach(v => {
    const grad = ctx.createRadialGradient(v.x, v.y, v.r * 0.2, v.x, v.y, v.r);
    grad.addColorStop(0, "rgba(242,140,40,.13)");
    grad.addColorStop(1, "rgba(242,140,40,0)");
    ctx.fillStyle = grad;
    ctx.beginPath(); ctx.arc(v.x, v.y, v.r, 0, 2 * Math.PI); ctx.fill();
    ctx.strokeStyle = "rgba(140,80,30,.30)";
    ctx.lineWidth = 2;
    ctx.setLineDash([8, 10]);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "rgba(122,46,26,.55)";
    ctx.font = "bold 46px 'Yu Mincho', Georgia, serif";
    ctx.textAlign = "center";
    ctx.fillText(v.nome, v.x, v.y - v.r + 60);
  });
  ctx.restore();
});

function alternarLayout() {
  livre = !livre;
  const botao = document.getElementById("botaoLayout");
  if (livre) {
    // embaralha perto do centro e deixa a física espalhar do zero
    nodesDS.update(nodesDS.getIds().map(id => ({id: id, x: (Math.random() - .5) * 400,
                                                 y: (Math.random() - .5) * 400})));
    network.setOptions({physics: {enabled: true, solver: "barnesHut",
      barnesHut: {gravitationalConstant: -9000, centralGravity: 0.25, springLength: 200,
                  springConstant: 0.03, damping: 0.6, avoidOverlap: 0.8}}});
    network.once("stabilized", () => { network.setOptions({physics: false}); network.fit({animation: {duration: 500}}); });
    setTimeout(() => network.setOptions({physics: false}), 8000);
    botao.textContent = "Organizar por vilas";
  } else {
    network.setOptions({physics: false});
    nodesDS.update(Object.entries(POS).map(([id, p]) => ({id: id, x: p[0], y: p[1]})));
    network.fit({animation: {duration: 500}});
    botao.textContent = "Layout livre";
  }
}

// agrupa as arestas pelo nome da relação: {USA_JUTSU: [Rasengan, ...], ...}
function agrupar(arestas, campo) {
  const g = {};
  arestas.forEach(e => (g[e.rel] = g[e.rel] || []).push(e[campo]));
  return g;
}

function blocoRelacoes(titulo, grupos, seta) {
  const chaves = Object.keys(grupos);
  const total = chaves.reduce((s, k) => s + grupos[k].length, 0);
  let html = `<div class="secao"><div class="titulo">${titulo} (${total})</div>`;
  if (!chaves.length) return html + `<div class="vazio">nenhuma</div></div>`;
  chaves.forEach(rel => {
    const cor = D.grupos[D.grupoDaRel[rel]] || "#888";
    const alvos = grupos[rel].map(a => `<span class="alvo" onclick="irPara('${a}')">${a}</span>`).join(", ");
    html += `<div class="grupo-rel"><div class="r" style="color:${cor}">${seta} ${rel}</div>
             <div class="alvos">${alvos}</div></div>`;
  });
  return html + "</div>";
}

function mostrarPainel(id) {
  const n = nodesDS.get(id);
  const t = D.tipos[n.tipo] || {nome: n.tipo, cor: "#999"};
  const props = Object.entries(n.props || {});
  const saindo = edgesDS.get({filter: e => e.from === id});
  const chegando = edgesDS.get({filter: e => e.to === id});
  painel.innerHTML = `<div class="rolagem">
    <div class="cab">
      <div class="nome"><span class="forma" style="background:${t.cor};border-radius:50%"></span>${id}
        <span id="fechar" onclick="fechar()">✕</span></div>
      <div class="tipo">${t.nome} · grau ${saindo.length + chegando.length}</div>
    </div>
    ${props.length ? `<div class="secao"><table>${props.map(([k, v]) =>
        `<tr><td>${k}</td><td>${v}</td></tr>`).join("")}</table></div>` : ""}
    ${blocoRelacoes("Saindo", agrupar(saindo, "to"), "→")}
    ${blocoRelacoes("Chegando", agrupar(chegando, "from"), "←")}</div>`;
  painel.style.display = "block";
}

function fechar() {
  painel.style.display = "none";
  network.unselectAll();
  if (typeof neighbourhoodHighlight === "function") neighbourhoodHighlight({nodes: []});
}

function verTudo() {
  fechar();
  network.fit({animation: {duration: 500}});
}

function irPara(id) {
  if (!nodesDS.get(id)) return;
  network.selectNodes([id]);
  if (typeof neighbourhoodHighlight === "function") neighbourhoodHighlight({nodes: [id]});
  network.focus(id, {scale: 0.6, animation: {duration: 600}});
  mostrarPainel(id);
}

network.on("click", p => { if (p.nodes.length) mostrarPainel(p.nodes[0]); else painel.style.display = "none"; });

const busca = document.getElementById("busca");
busca.addEventListener("change", () => {
  const alvo = busca.value.trim().toLowerCase();
  const id = nodesDS.getIds().find(x => x.toLowerCase() === alvo);
  if (id) { irPara(id); busca.blur(); }
});

document.querySelectorAll("#legenda input[data-tipo]").forEach(cb => cb.addEventListener("change", () => {
  nodesDS.update(nodesDS.get({filter: n => n.tipo === cb.dataset.tipo})
                        .map(n => ({id: n.id, hidden: !cb.checked})));
}));
document.querySelectorAll("#legenda input[data-grupo]").forEach(cb => cb.addEventListener("change", () => {
  edgesDS.update(edgesDS.get({filter: e => D.grupoDaRel[e.rel] === cb.dataset.grupo})
                        .map(e => ({id: e.id, hidden: !cb.checked})));
}));
</script>""".replace("%DADOS%", json.dumps(dados, ensure_ascii=False))
    return barra + legenda + script


# Mapa do mundo ninja (x para a direita, y para baixo, em pixels).
# Iwa a noroeste, Kumo a nordeste, Suna a oeste, Kiri a leste (ilhas),
# Ame entre Fogo/Vento/Terra, Uzushio na costa sudeste do Fogo,
# e a era Ōtsutsuki lá em cima, separada de tudo (é a origem do chakra).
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

# nós que não são personagem de vila: onde eles "moram" na lore
ZONA_FIXA = {
    # era antiga
    "Kaguya": "Otsutsuki", "Hagoromo": "Otsutsuki", "Hamura": "Otsutsuki",
    "Indra": "Otsutsuki", "Ashura": "Otsutsuki", "Otsutsuki": "Otsutsuki",
    "Rinnegan": "Otsutsuki",
    # Akatsuki nasceu em Ame
    "Akatsuki": "Ame", "Shinra Tensei": "Ame",
    # Uzumaki é o clã de Uzushio
    "Uzumaki": "Uzushio",
    # bijuus, naturezas e cargos ficam na vila deles
    "Kurama": "Konoha", "Shukaku": "Suna", "Gyuki": "Kumo",
    "Fogo": "Konoha", "Vento": "Suna", "Raio": "Kumo", "Terra": "Iwa", "Agua": "Kiri",
    "Hokage": "Konoha", "Kazekage": "Suna", "Raikage": "Kumo",
    "Tsuchikage": "Iwa", "Mizukage": "Kiri",
    # Kabuto cresceu no orfanato de Konoha
    "Kabuto": "Konoha",
}


def zona_de(kg, n):
    if n in ZONA_FIXA:
        return ZONA_FIXA[n]
    d = kg.nos[n]
    if d["tipo"] == "Vila":
        return n
    vila = d["propriedades"].get("vila")
    if vila in CENTROS:
        return vila
    return "Konoha"   # clãs, times, jutsus, Sannin etc. são todos de Konoha


def _molas(membros, arestas, pos, fixos, k, iteracoes=12):
    """Algumas rodadas de molas (Fruchterman-Reingold): todo par de nós se repele
    e cada aresta puxa as pontas uma para a outra. Poucas rodadas, para quem é
    ligado se aproximar sem desmanchar o espaçamento inicial."""
    pos = {n: list(p) for n, p in pos.items()}
    temperatura = k
    for _ in range(iteracoes):
        desloc = {n: [0.0, 0.0] for n in membros}
        for i, a in enumerate(membros):
            for b in membros[i + 1:]:
                dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
                d = math.hypot(dx, dy) or 0.01
                f = k * k / d
                desloc[a][0] += dx / d * f; desloc[a][1] += dy / d * f
                desloc[b][0] -= dx / d * f; desloc[b][1] -= dy / d * f
        for a, b in arestas:
            dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
            d = math.hypot(dx, dy) or 0.01
            f = d * d / k
            desloc[a][0] -= dx / d * f; desloc[a][1] -= dy / d * f
            desloc[b][0] += dx / d * f; desloc[b][1] += dy / d * f
        for n in membros:
            if n in fixos:
                continue
            dx, dy = desloc[n]
            d = math.hypot(dx, dy) or 0.01
            passo = min(d, temperatura)
            pos[n][0] += dx / d * passo
            pos[n][1] += dy / d * passo
        temperatura *= 0.8
    return pos


def zonas_do_grafo(kg):
    zonas = {}
    for n in kg.nos:
        zonas.setdefault(zona_de(kg, n), []).append(n)
    return zonas


def calcular_posicoes(kg):
    """Posição (x, y) de cada nó: primeiro espalha os nós da zona numa espiral
    (os de maior grau no meio), depois as molas aproximam quem é ligado."""
    pos = {}
    for zona, membros in zonas_do_grafo(kg).items():
        cx, cy = CENTROS[zona]
        raio = 75 * math.sqrt(len(membros)) + 60

        ordem = sorted(membros, key=lambda n: -(len(kg.adj[n]) + len(kg.adj_rev[n])))
        if zona in kg.nos:                 # a vila fica no centro da própria região
            ordem.remove(zona)
            ordem.insert(0, zona)
        inicial = {}
        for i, n in enumerate(ordem):      # espiral de girassol: espaçamento uniforme
            r = raio * math.sqrt(i / len(ordem))
            a = i * 2.39996
            inicial[n] = (r * math.cos(a), r * math.sin(a))

        dentro = set(membros)
        arestas = [(o, d) for o in membros for _, d in kg.adj[o] if d in dentro and d != o]
        fixos = {zona} if zona in kg.nos else set()
        k = raio / math.sqrt(len(membros)) * 1.4
        p = _molas(ordem, arestas, inicial, fixos, k)

        for n, (x, y) in p.items():
            d = math.hypot(x, y)
            if d > raio:                   # ninguém sai da própria região
                x, y = x / d * raio, y / d * raio
            pos[n] = (cx + x, cy + y)
    return pos


def regioes(kg, pos):
    """Círculo de cada região (centro, raio e nome), desenhado atrás do grafo."""
    lista = []
    for zona, membros in zonas_do_grafo(kg).items():
        cx, cy = CENTROS[zona]
        raio = max(math.dist((cx, cy), pos[m]) for m in membros) + 90
        lista.append({"nome": NOME_REGIAO.get(zona, zona), "x": cx, "y": cy, "r": round(max(raio, 200))})
    return lista


def gerar_html(kg, arquivo="naruto.html"):
    rede = Network(height="100vh", width="100%", directed=True, bgcolor=FUNDO,
                   cdn_resources="in_line", neighborhood_highlight=True)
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

    rede.toggle_physics(False)   # começa parado, nas posições das ilhas

    html = rede.generate_html()
    html = html.replace("</head>", CSS.replace("%BARRA%", str(ALTURA_BARRA)) + "</head>")
    extra = html_extra(kg).replace("%POS%", json.dumps({n: [round(x, 1), round(y, 1)]
                                                         for n, (x, y) in posicoes.items()},
                                                        ensure_ascii=False))
    extra = extra.replace("%REGIOES%", json.dumps(regioes(kg, posicoes), ensure_ascii=False))
    html = html.replace("</body>", extra + "\n</body>")
    Path(arquivo).write_text(html, encoding="utf-8")
    print(f"Grafo salvo em {arquivo}")


if __name__ == "__main__":
    from carregar import carregar_grafo
    gerar_html(carregar_grafo())
