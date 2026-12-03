const D = %DADOS%;
const nodesDS = network.body.data.nodes, edgesDS = network.body.data.edges;
const painel = document.getElementById("painel");

network.setOptions({nodes: {scaling: {label: {drawThreshold: 2}}}});
const POS = %POS%;
const REGIOES = %REGIOES%;
let livre = false;
setTimeout(() => network.fit(), 50);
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
