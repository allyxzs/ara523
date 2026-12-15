"""UI-objeto do ARA 523: um fichário de madeira com cartões pautados.

Divisórias por tema saem do topo da caixa, o cartão da frente vira ao
clicar e as notas 0–5 chamam a API local (SM-2 de verdade). Sem CDN,
sem fonte externa: só HTML/CSS/JS embutidos.
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 523 — Estudos · fichário de revisão espaçada</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Georgia,'Times New Roman',serif;
background:radial-gradient(ellipse at 50% 30%,#8a6a44,#5d4429 75%);color:#3d2c18;
min-height:100vh;padding:26px 14px 40px}
h1{color:#f3e9d2;text-align:center;margin:0;font-size:30px;letter-spacing:1px}
.sub{color:#e2d2ae;text-align:center;margin:6px 0 22px;font-style:italic}
.fichario{max-width:860px;margin:0 auto;background:linear-gradient(#a67c4e,#8a6238);
border:3px solid #5d4429;border-radius:10px;padding:18px 20px 14px;
box-shadow:0 18px 40px rgba(0,0,0,.45),inset 0 2px 0 #c49a68}
.plaqueta{background:linear-gradient(#d9b96a,#b8933f);border:1px solid #7a5c1e;
border-radius:4px;text-align:center;padding:5px;font-variant:small-caps;
letter-spacing:3px;font-weight:bold;color:#4a3508;margin-bottom:16px}
.divisorias{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:-2px}
.aba{background:#e8d9b8;border:2px solid #b39b6b;border-bottom:none;
border-radius:9px 9px 0 0;padding:7px 14px 10px;cursor:pointer;font:inherit;
font-size:14px;color:#5d4429}
.aba.ativa{background:#fff8e6;font-weight:bold;transform:translateY(2px)}
.aba .n{background:#b3402e;color:#fff;border-radius:9px;padding:0 7px;
font-size:12px;margin-left:5px}
.caixa{background:#6e5133;border:2px solid #4e3820;border-radius:4px;
padding:20px 18px 16px;box-shadow:inset 0 10px 22px rgba(0,0,0,.4)}
.cartao{background:repeating-linear-gradient(#fff8e6 0 27px,#d8e2ee 27px 28px);
border:1px solid #cbb98d;border-radius:3px;min-height:190px;padding:22px 26px;
cursor:pointer;position:relative;box-shadow:3px 4px 0 rgba(0,0,0,.25);
transition:transform .35s}
.cartao.virado{transform:rotateX(8deg)}
.cartao .tema{position:absolute;top:8px;right:14px;color:#b3402e;
font-variant:small-caps;letter-spacing:2px;font-size:13px}
.cartao .frente{font-size:27px;line-height:28px;margin-top:18px}
.cartao .verso{font-size:23px;line-height:28px;margin-top:18px;color:#2e6f5e;
display:none}
.cartao.virado .frente{display:none}.cartao.virado .verso{display:block}
.dica{text-align:center;color:#e2d2ae;font-style:italic;margin:10px 0 4px;
font-size:14px}
.notas{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:8px}
.notas button{font:inherit;font-size:16px;padding:8px 14px;border-radius:20px;
border:2px solid #4e3820;cursor:pointer;background:#f3e9d2;color:#3d2c18}
.notas button:hover{background:#fff8e6}
.notas .ruim{background:#e5b8ae}.notas .boa{background:#bcd8c8}
#resultado{text-align:center;color:#f3e9d2;min-height:24px;margin-top:12px;
font-size:16px}
.gaveta{max-width:860px;margin:18px auto 0;background:#f3e9d2;border:3px solid
#5d4429;border-radius:10px;padding:16px 22px;box-shadow:0 10px 26px rgba(0,0,0,.35)}
.gaveta h2{margin:2px 0 10px;font-size:19px;font-variant:small-caps;
letter-spacing:2px}
.barra{background:#e0d0a8;border:1px solid #b39b6b;height:20px;border-radius:10px;
overflow:hidden}.barra i{display:block;height:100%;background:#2e6f5e}
.ficha{display:flex;justify-content:space-between;border-bottom:1px dashed
#b39b6b;padding:5px 2px;font-size:15px}
label{font-size:15px}input{font:inherit;width:70px;padding:3px 6px;
border:1px solid #b39b6b;border-radius:4px;background:#fff8e6}
.rodape{text-align:center;color:#d8c69c;margin-top:20px;font-size:13px;
font-style:italic}
</style></head><body>
<h1>ARA 523 — Estudos</h1>
<p class="sub">o fichário que sabe o dia de rever cada cartão · revisão
espaçada SM-2, 100% local</p>

<div class="fichario">
  <div class="plaqueta">Fichário de Revisão · gaveta única</div>
  <div class="divisorias" id="abas"></div>
  <div class="caixa">
    <div class="cartao" id="cartao" title="clique para virar">
      <span class="tema" id="c-tema"></span>
      <div class="frente" id="c-frente">carregando a fila de hoje…</div>
      <div class="verso" id="c-verso"></div>
    </div>
    <p class="dica" id="dica">clique no cartão para ver o verso, depois dê
    sua nota honesta</p>
    <div class="notas" id="notas"></div>
    <p id="resultado"></p>
  </div>
</div>

<div class="gaveta">
  <h2>Trilha em andamento</h2>
  <div id="trilha"></div>
  <p><label>Ritmo (min/dia):
    <input id="ritmo" type="number" value="45" min="5" step="5"></label>
    <span id="previsao"></span></p>
  <h2>Último simulado</h2>
  <div id="pratica"></div>
</div>
<p class="rodape">nenhum cartão sai desta máquina · sem conta, sem nuvem,
sem IA fingida — só o algoritmo SM-2 e os seus dados</p>

<script>
let fila=[], atual=0, temaAtivo="todos", dados=null;
const $=id=>document.getElementById(id);
async function carregar(){
  dados=await (await fetch("/api/demo")).json();
  fila=dados.fila_completa;
  montarAbas(); mostrar(); montarTrilha(45); montarPratica();
}
function montarAbas(){
  const temas=["todos",...new Set(dados.cartoes.map(c=>c.tema))];
  $("abas").innerHTML=temas.map(t=>{
    const n=dados.cartoes.filter(c=>(t==="todos"||c.tema===t)&&
      c.vencimento<=dados.hoje).length;
    return `<button class="aba ${t===temaAtivo?"ativa":""}" data-tema="${t}">${
      t}${n?`<span class="n">${n}</span>`:""}</button>`}).join("");
  document.querySelectorAll(".aba").forEach(b=>b.onclick=()=>{
    temaAtivo=b.dataset.tema;
    fila=dados.fila_completa.filter(c=>temaAtivo==="todos"||c.tema===temaAtivo);
    atual=0; montarAbas(); mostrar();});
}
function mostrar(){
  const c=fila[atual];
  $("cartao").classList.remove("virado");
  if(!c){$("c-frente").textContent="Fila zerada por aqui. 🎉";
    $("c-verso").textContent="";$("c-tema").textContent="";
    $("notas").innerHTML="";$("dica").textContent=
    "volte amanhã — o fichário já sabe o que vence";return;}
  $("c-tema").textContent=c.tema+" · venceu "+c.vencimento;
  $("c-frente").textContent=c.frente;
  $("c-verso").textContent=c.verso;
  $("dica").textContent=`cartão ${atual+1} de ${fila.length} da fila · `+
    `retenção estimada ${Math.round(c.retencao_estimada*100)}% · clique p/ virar`;
  $("notas").innerHTML=[0,1,2,3,4,5].map(n=>
    `<button class="${n<3?"ruim":"boa"}" data-nota="${n}">${n}${
     [" — branco"," — errei"," — quase"," — difícil"," — bom"," — fácil"][n]
    }</button>`).join("");
  document.querySelectorAll("#notas button").forEach(b=>
    b.onclick=()=>revisar(+b.dataset.nota));
}
$("cartao").onclick=()=>$("cartao").classList.toggle("virado");
async function revisar(nota){
  const c=fila[atual];
  const r=await (await fetch("/api/revisar",{method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({cartao:c,nota:nota,hoje:dados.hoje})})).json();
  $("resultado").textContent=`nota ${nota} → próximo encontro em `+
    `${r.intervalo_dias} dia(s), em ${r.vencimento} `+
    `(facilidade ${String(r.facilidade).replace(".",",")})`;
  atual++; mostrar();
}
async function montarTrilha(ritmo){
  const t=await (await fetch("/api/trilha",{method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({ritmo_min_dia:ritmo})})).json();
  $("trilha").innerHTML=
    `<div class="barra"><i style="width:${t.progresso_pct}%"></i></div>`+
    `<div class="ficha"><span>${t.modulos_feitos}/${t.modulos} módulos · `+
    `${t.minutos_feitos} de ${t.minutos_total} min</span>`+
    `<b>${String(t.progresso_pct).replace(".",",")}%</b></div>`+
    `<div class="ficha"><span>próxima ficha</span><span>${
      t.proximo_modulo||"—"}</span></div>`;
  $("previsao").textContent=`→ conclui em ${t.dias_para_concluir} dia(s), `+
    `em ${t.data_prevista} (${t.minutos_restantes} min restantes)`;
}
$("ritmo").onchange=e=>montarTrilha(+e.target.value||45);
function montarPratica(){
  const p=dados.pratica;
  $("pratica").innerHTML=
    `<div class="ficha"><span>${p.acertos}/${p.questoes} acertos</span>`+
    `<b>${String(p.pct).replace(".",",")}%</b></div>`+
    p.por_tema.map(t=>`<div class="ficha"><span>${t.tema}</span><span>${
      t.acertos}/${t.total} · ${String(t.pct).replace(".",",")}%${
      t.pct<70?" · reforçar":""}</span></div>`).join("");
}
carregar();
</script></body></html>
"""
