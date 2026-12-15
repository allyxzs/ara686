PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 686 · Atalhos Globais</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: ui-monospace, "DejaVu Sans Mono", monospace;
    color:#2b2620;
    background:
      repeating-linear-gradient(90deg, #4a3826 0 118px, #43321f 118px 122px),
      #4a3826; padding:26px 16px 40px; }
  .mesa { max-width:1060px; margin:0 auto; }
  .placa { display:flex; justify-content:space-between; align-items:flex-end;
    gap:16px; color:#f3ead8; margin-bottom:14px; flex-wrap:wrap; }
  .placa h1 { margin:0; font-size:30px; letter-spacing:.5px; }
  .placa p { margin:4px 0 0; color:#d8c49a; font-size:14px; max-width:640px; }
  .aviso { background:#f3ead8; border:3px solid #171310; border-radius:8px;
    box-shadow:0 5px 0 #171310; padding:10px 14px; font-size:13px;
    font-weight:bold; max-width:330px; }
  .aviso span { color:#b03a2e; }
  /* ---- o teclado mecânico ---- */
  .caixa { position:relative; background:#d8cdb4; border:3px solid #171310;
    border-radius:22px; box-shadow:0 14px 0 #241a10, 0 26px 34px rgba(0,0,0,.45);
    padding:30px 26px 26px; }
  .parafuso { position:absolute; width:16px; height:16px; border-radius:50%;
    background:#8f8570; border:2px solid #171310; }
  .parafuso::after { content:""; position:absolute; left:1px; right:1px;
    top:6px; height:2px; background:#171310; transform:rotate(38deg); }
  .p1{top:10px;left:10px}.p2{top:10px;right:10px}
  .p3{bottom:10px;left:10px}.p4{bottom:10px;right:10px}
  .fileira { display:flex; gap:9px; margin-bottom:11px; }
  .fileira.r2 { padding-left:26px; } .fileira.r3 { padding-left:44px; }
  .fileira.r4 { padding-left:62px; }
  .tecla { flex:1; min-width:0; height:62px; border:2px solid #171310;
    border-radius:10px; background:#f3ead8; color:#2b2620; cursor:pointer;
    font:inherit; font-size:19px; font-weight:bold; position:relative;
    box-shadow:0 7px 0 #a99a78, inset 0 -8px 0 rgba(0,0,0,.08),
      inset 0 3px 0 rgba(255,255,255,.65);
    transition:transform .05s, box-shadow .05s; }
  .tecla small { position:absolute; top:4px; left:7px; font-size:9px;
    font-weight:normal; color:#7a6a4a; }
  .tecla:active, .tecla.pressionada { transform:translateY(5px);
    box-shadow:0 2px 0 #a99a78, inset 0 -3px 0 rgba(0,0,0,.10); }
  .tecla.numero { background:#cdd6b8; box-shadow:0 7px 0 #8b9774,
    inset 0 -8px 0 rgba(0,0,0,.08), inset 0 3px 0 rgba(255,255,255,.6); }
  .tecla.mod { background:#d9a441; font-size:14px; flex:1.5;
    box-shadow:0 7px 0 #96690f, inset 0 -8px 0 rgba(0,0,0,.10),
      inset 0 3px 0 rgba(255,255,255,.55); }
  .tecla.mod.pressionada { background:#b97a1e; color:#fff7e6;
    box-shadow:0 2px 0 #96690f; }
  .tecla.esc { background:#c0392b; color:#fff3ec; flex:.9;
    box-shadow:0 7px 0 #7c2115, inset 0 3px 0 rgba(255,255,255,.4); }
  .tecla.enter { background:#2e7d6b; color:#eafff7; flex:2.1; font-size:15px;
    box-shadow:0 7px 0 #17503f, inset 0 3px 0 rgba(255,255,255,.4); }
  .tecla.espaco { flex:6; background:#e7dcc0; font-size:12px; color:#7a6a4a; }
  .tecla.escolhida { outline:4px solid #2e7d6b; outline-offset:-2px; }
  .tecla.conflito { outline:4px solid #c0392b; outline-offset:-2px; }
  .tecla .uso { position:absolute; bottom:3px; right:7px; font-size:10px;
    color:#96690f; }
  /* ---- painéis abaixo do teclado ---- */
  .embaixo { display:grid; grid-template-columns:1fr 1fr; gap:18px;
    margin-top:22px; }
  @media (max-width:820px){ .embaixo{grid-template-columns:1fr} }
  .cartao { background:#f7f0dc; border:3px solid #171310; border-radius:14px;
    box-shadow:0 8px 0 #241a10; padding:16px 18px; }
  .cartao h2 { margin:0 0 10px; font-size:16px; text-transform:uppercase;
    letter-spacing:1px; }
  .chave-perfil { display:flex; border:2px solid #171310; border-radius:10px;
    overflow:hidden; margin-bottom:12px; }
  .chave-perfil button { flex:1; font:inherit; font-weight:bold; padding:9px 4px;
    background:#d8cdb4; border:0; cursor:pointer; }
  .chave-perfil button.ativo { background:#2b2620; color:#f3ead8; }
  .combo { display:flex; gap:7px; align-items:center; min-height:52px;
    margin:8px 0 12px; flex-wrap:wrap; }
  .cap { background:#2b2620; color:#f3ead8; border:2px solid #171310;
    border-radius:8px; box-shadow:0 5px 0 #000; padding:9px 13px;
    font-weight:bold; font-size:16px; }
  .mais { font-weight:bold; font-size:18px; }
  .dica { font-size:12px; color:#6b5b3a; }
  label { display:block; font-size:12px; font-weight:bold; margin:10px 0 4px;
    text-transform:uppercase; letter-spacing:.6px; }
  input { width:100%; font:inherit; padding:9px 10px; border:2px solid #171310;
    border-radius:8px; background:#fffdf4; }
  .acoes { display:flex; gap:10px; margin-top:14px; flex-wrap:wrap; }
  .botao { font:inherit; font-weight:bold; cursor:pointer; padding:11px 16px;
    border:2px solid #171310; border-radius:10px; background:#d9a441;
    box-shadow:0 6px 0 #96690f; }
  .botao:active { transform:translateY(4px); box-shadow:0 2px 0 #96690f; }
  .botao.verde { background:#2e7d6b; color:#eafff7; box-shadow:0 6px 0 #17503f; }
  .botao.claro { background:#f3ead8; box-shadow:0 6px 0 #a99a78; }
  ul.mapa { list-style:none; margin:0; padding:0; max-height:300px;
    overflow:auto; }
  ul.mapa li { display:flex; gap:8px; align-items:baseline; padding:7px 2px;
    border-bottom:1px dashed #b8a67e; font-size:13px; }
  ul.mapa .c { font-weight:bold; background:#e7dcc0; border:1.5px solid #171310;
    border-radius:6px; padding:2px 7px; white-space:nowrap;
    box-shadow:0 3px 0 #a99a78; }
  ul.mapa .x { margin-left:auto; cursor:pointer; border:0; background:none;
    font:inherit; color:#b03a2e; font-weight:bold; }
  .conflito-item { border-left:6px solid #c0392b; background:#fbe9e4;
    padding:9px 12px; margin-bottom:10px; border-radius:0 8px 8px 0;
    font-size:13px; }
  .conflito-item b.tipo { color:#b03a2e; text-transform:uppercase;
    font-size:11px; letter-spacing:.6px; }
  .sobra { display:inline-block; margin:6px 6px 0 0; cursor:pointer;
    background:#cdd6b8; border:2px solid #171310; border-radius:7px;
    box-shadow:0 4px 0 #8b9774; padding:4px 9px; font-weight:bold;
    font-size:12px; }
  .sobra:active { transform:translateY(3px); box-shadow:0 1px 0 #8b9774; }
  .ok { border-left:6px solid #2e7d6b; background:#e4f2ec; padding:9px 12px;
    border-radius:0 8px 8px 0; font-size:13px; }
  pre { background:#2b2620; color:#f3ead8; border-radius:10px; padding:12px;
    overflow:auto; font-size:12px; max-height:260px; }
</style>
</head>
<body>
<div class="mesa">
  <div class="placa">
    <div>
      <h1>ARA 686 · Atalhos Globais</h1>
      <p>Monte o mapa dos atalhos que disparam seus fluxos inteiros, perfil
      por perfil — e descubra os conflitos antes de configurar qualquer app.</p>
    </div>
    <div class="aviso"><span>Não captura teclado de verdade.</span>
      É um mapa local: clique nas keycaps, cadastre e confira. Nenhuma tecla
      real é ouvida, registrada ou disparada.</div>
  </div>

  <div class="caixa" id="teclado">
    <div class="parafuso p1"></div><div class="parafuso p2"></div>
    <div class="parafuso p3"></div><div class="parafuso p4"></div>
  </div>

  <div class="embaixo">
    <section class="cartao">
      <h2>1 · Montar a combinação</h2>
      <div class="chave-perfil" id="perfis"></div>
      <div class="combo" id="combo"></div>
      <p class="dica">Clique nos modificadores (mostarda) e numa tecla do
      teclado acima. Para acorde em sequência, digite no campo abaixo
      (ex.: <b>ctrl+k ctrl+s</b>).</p>
      <label for="combinacao">Combinação</label>
      <input id="combinacao" value="ctrl+shift+k">
      <label for="app">App</label>
      <input id="app" value="Editor">
      <label for="acao">Ação / fluxo que ela dispara</label>
      <input id="acao" value="paleta de comandos do fluxo de revisão">
      <div class="acoes">
        <button class="botao" id="adicionar">＋ encaixar no mapa</button>
        <button class="botao verde" id="analisar">conferir conflitos</button>
      </div>
      <div class="acoes">
        <button class="botao claro" id="exp-texto">exportar folha de cola</button>
        <button class="botao claro" id="exp-json">exportar JSON</button>
      </div>
      <pre id="saida" hidden></pre>
    </section>

    <section class="cartao">
      <h2>2 · O mapa (<span id="total">0</span> atalhos)</h2>
      <ul class="mapa" id="mapa"></ul>
      <h2 style="margin-top:18px">3 · Conflitos e keycaps sobressalentes</h2>
      <div id="resultado"><p class="dica">Aperte “conferir conflitos”: duplicados,
      brigas entre apps e sombras de prefixo aparecem aqui, com combinações
      livres próximas para trocar.</p></div>
    </section>
  </div>
</div>

<script>
const FILEIRAS = [
  [["esc","esc"],["1","numero"],["2","numero"],["3","numero"],["4","numero"],
   ["5","numero"],["6","numero"],["7","numero"],["8","numero"],["9","numero"],
   ["0","numero"],["backspace","mod"]],
  [["q"],["w"],["e"],["r"],["t"],["y"],["u"],["i"],["o"],["p"],["tab","mod"]],
  [["a"],["s"],["d"],["f"],["g"],["h"],["j"],["k"],["l"],["enter","enter"]],
  [["shift","mod"],["z"],["x"],["c"],["v"],["b"],["n"],["m"],["shift","mod"]],
  [["ctrl","mod"],["alt","mod"],["space","espaco"],["meta","mod"],["alt","mod"]],
];
const MODS = ["ctrl","alt","shift","meta"];
let atalhos = [], perfilAtivo = "trabalho";
let modsAtivos = new Set(["ctrl","shift"]), teclaAtiva = "k";

const teclado = document.getElementById("teclado");
FILEIRAS.forEach((linha, i) => {
  const div = document.createElement("div");
  div.className = "fileira r" + i;
  linha.forEach(([nome, classe]) => {
    const b = document.createElement("button");
    b.className = "tecla " + (classe || "");
    b.dataset.tecla = nome;
    b.innerHTML = (nome.length === 1 ? "<small>" + nome + "</small>" : "")
      + nome.toUpperCase() + '<span class="uso"></span>';
    b.onclick = () => {
      if (MODS.includes(nome)) {
        modsAtivos.has(nome) ? modsAtivos.delete(nome) : modsAtivos.add(nome);
      } else { teclaAtiva = nome; }
      sincronizar();
    };
    div.appendChild(b);
  });
  teclado.appendChild(div);
});

function combinacaoAtual() {
  return [...MODS.filter(m => modsAtivos.has(m)), teclaAtiva].join("+");
}
function sincronizar() {
  document.getElementById("combinacao").value = combinacaoAtual();
  pintarCombo(); pintarTeclado();
}
function pintarCombo() {
  const partes = document.getElementById("combinacao").value
    .trim().split(/\\s+/).filter(Boolean);
  document.getElementById("combo").innerHTML = partes.map(p =>
    p.split("+").map(x => '<span class="cap">' + x + "</span>")
     .join('<span class="mais">+</span>'))
    .join('<span class="mais">→</span>') || '<span class="dica">—</span>';
}
function pintarTeclado(conflitoTeclas) {
  const uso = {};
  atalhos.filter(a => a.perfil === perfilAtivo).forEach(a =>
    a.combinacao.split(" ").forEach(p => {
      const t = p.split("+").pop(); uso[t] = (uso[t] || 0) + 1;
    }));
  document.querySelectorAll(".tecla").forEach(b => {
    const nome = b.dataset.tecla;
    b.classList.toggle("pressionada", modsAtivos.has(nome));
    b.classList.toggle("escolhida", nome === teclaAtiva);
    b.classList.toggle("conflito", !!(conflitoTeclas && conflitoTeclas.has(nome)));
    b.querySelector(".uso").textContent = uso[nome] ? uso[nome] + "×" : "";
  });
}
function pintarPerfis() {
  const perfis = [...new Set([...atalhos.map(a => a.perfil),
    "trabalho", "jogo", "criacao"])];
  document.getElementById("perfis").innerHTML = perfis.map(p =>
    '<button data-perfil="' + p + '" class="' +
    (p === perfilAtivo ? "ativo" : "") + '">' + p + "</button>").join("");
  document.querySelectorAll("#perfis button").forEach(b =>
    b.onclick = () => { perfilAtivo = b.dataset.perfil;
      pintarPerfis(); pintarMapa(); pintarTeclado(); });
}
function pintarMapa() {
  document.getElementById("total").textContent = atalhos.length;
  document.getElementById("mapa").innerHTML = atalhos.map((a, i) =>
    "<li><span class='c'>" + a.combinacao + "</span><span><b>" + a.app +
    "</b> · " + a.acao + " <i>(" + a.perfil + ")</i></span>" +
    "<button class='x' data-i='" + i + "' title='remover'>✕</button></li>"
  ).join("");
  document.querySelectorAll(".mapa .x").forEach(b =>
    b.onclick = () => { atalhos.splice(+b.dataset.i, 1);
      pintarMapa(); pintarTeclado(); });
}
async function post(rota, corpo) {
  const r = await fetch(rota, {method:"POST",
    headers:{"Content-Type":"application/json"}, body:JSON.stringify(corpo)});
  const dados = await r.json();
  if (!r.ok) throw new Error(dados.erro || "erro");
  return dados;
}
document.getElementById("combinacao").oninput = pintarCombo;
document.getElementById("adicionar").onclick = () => {
  atalhos.push({perfil: perfilAtivo,
    app: document.getElementById("app").value || "global",
    combinacao: document.getElementById("combinacao").value,
    acao: document.getElementById("acao").value});
  pintarPerfis(); pintarMapa(); pintarTeclado();
};
document.getElementById("analisar").onclick = async () => {
  const caixa = document.getElementById("resultado");
  try {
    const r = await post("/api/analisar", {atalhos});
    atalhos = r.atalhos; pintarPerfis(); pintarMapa();
    const teclas = new Set();
    r.conflitos.forEach(c => c.combinacao.split(" ")
      .forEach(p => teclas.add(p.split("+").pop())));
    pintarTeclado(teclas);
    caixa.innerHTML = r.total_conflitos === 0
      ? '<div class="ok">Nenhum conflito: o mapa está limpo nos ' +
        r.perfis.length + " perfis (" + r.total_atalhos + " atalhos).</div>"
      : r.conflitos.map(c =>
        '<div class="conflito-item"><b class="tipo">' +
        c.tipo.replace("_", " ") + " · " + c.perfil + "</b><br>" + c.detalhe +
        "<br>" + c.sugestoes.map(s =>
          '<button class="sobra" data-s="' + s + '">' + s + "</button>"
        ).join("") + "</div>").join("");
    caixa.querySelectorAll(".sobra").forEach(b => b.onclick = () => {
      document.getElementById("combinacao").value = b.dataset.s;
      pintarCombo();
    });
  } catch (e) { caixa.innerHTML = '<div class="conflito-item">' + e.message + "</div>"; }
};
async function exportar(formato) {
  const pre = document.getElementById("saida");
  try {
    const r = await post("/api/exportar", {formato, config:{atalhos}});
    pre.hidden = false; pre.textContent = r.conteudo;
  } catch (e) { pre.hidden = false; pre.textContent = "erro: " + e.message; }
}
document.getElementById("exp-texto").onclick = () => exportar("texto");
document.getElementById("exp-json").onclick = () => exportar("json");

fetch("/api/demo").then(r => r.json()).then(d => {
  atalhos = d.atalhos; pintarPerfis(); pintarMapa(); sincronizar();
}).catch(() => { pintarPerfis(); sincronizar(); });
</script>
</body>
</html>
"""
