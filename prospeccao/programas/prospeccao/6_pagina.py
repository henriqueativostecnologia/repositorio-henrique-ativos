# Passo 6: página para o celular (mapa, filtros e cartões com alertas e botões "Ver no Maps").
# Lojas visitadas: ficam em cinza com ✓ (pela planilha, passo 4, ou pelo botão "Marcar visitada", salvo no aparelho).
# Uso: python3 6_pagina.py dados/roteiro.json dados/Roteiro_CIDADE_DATA.html --leaflet dados/leaflet
# Tem dados reais: o arquivo gerado nunca entra no repositório.
# Funciona offline, aberta como arquivo no celular: o Leaflet vai embutido (pasta com leaflet.js e leaflet.css da versão 1.9.4)
# e o fundo do mapa é uma imagem embutida (fundo_mapa e limites_fundo na configuração; ver LEIA-ME, "gerar o fundo do mapa").
# Sem fundo_mapa na configuração, a página usa os quadradinhos do OpenStreetMap, que só carregam com a página publicada na internet.
import json, sys, html, math, base64, os, argparse, re
ap = argparse.ArgumentParser(); ap.add_argument('roteiro'); ap.add_argument('saida'); ap.add_argument('--leaflet', required=True, help='pasta com leaflet.js e leaflet.css (Leaflet 1.9.4)')
a = ap.parse_args(); sys.argv = [sys.argv[0], a.roteiro, a.saida]
R = json.load(open(sys.argv[1])); L = R['L']; O = R['O']; OUT = sys.argv[2]; CF = R['config']
E = html.escape
def fmt(v): return format(v, '.1f').replace('.', ',')
def mil(v): return format(v, ',').replace(',', '.')
def canal(u):
    if not u: return None
    ul = u.lower()
    if 'instagram.com' in ul: return 'Instagram'
    if 'facebook.com' in ul or 'fb.com' in ul: return 'Facebook'
    if 'wa.me' in ul or 'whatsapp' in ul: return 'WhatsApp'
    if 'ifood' in ul: return 'iFood'
    return 'Site' if '://' in ul and not any(k in ul for k in ('linkme.bio', 'canva.site', 'pedir.to', 'neemo', 'menudino', 'jotaja', 'yooga', 'appbarber', 'trinks', 'lojalocal', 'inforempresa', 'reclameaqui', 'keepo', 'smartpos', 'linktr', 'beacons')) else 'Página'
D = []
for l in L:
    D.append(dict(p=l['parada'], b=l['bloco'], n=l['nome'], s=l['seg'], ba=l['bairro'], br=l['bairro'].replace(' (borda)', ''), g=l['grupo2'], pl=1 if l['plan'] else 0,
                  sd=1 if l['sem_dono'] else 0, nt=l['nota'], av=l['aval'], al=l['alertas'], sit=l['sit'], w=l['site'], wc=canal(l['site']),
                  t=l['tel'], e=l['end'], m=l['link'], la=l['gps']['latitude'], lo=l['gps']['longitude'],
                  id=l['pid'], vr=(l.get('visita') or {}).get('r', ''), vd=(l.get('visita') or {}).get('d', ''),
                  fg=l.get('forca'), ff=l.get('forca_faixa', ''), ce=l.get('cenario', ''), si=l.get('sinais', ''), of=l.get('oferta', ''), cs=l.get('case', '')))
ROT = [dict(k=r['k'], nome=r['nome'], links=r['links'], km=round(r['km'], 1), n=r['n'], nop=r['nop']) for r in R['rotas']]
segs = sorted({d['s'] for d in D})
from collections import Counter as _C
bairros = [b for b, _ in _C(d['br'] for d in D).most_common()]
npl = sum(d['pl'] for d in D)
page = '''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Roteiro __TITULO__</title>
<style>__LEAFLET_CSS__</style>
<style>
:root{--vis:#7B3FA8;--bg:#F3F5F2;--papel:#fff;--tinta:#1D2B27;--suave:#5A6B66;--linha:#D3DCD8;--com:#2B5F8A;--sem:#2F7A4F;--op:#9AA19E;--alerta-bg:#FFF4DE;--alerta:#7A4B00;--sd:#C2662D}
@media (prefers-color-scheme:dark){:root{--vis:#C79BEA;--bg:#141B19;--papel:#1C2522;--tinta:#E6EEEA;--suave:#9AACA6;--linha:#33423D;--com:#7DB3E0;--sem:#72C495;--op:#6E7774;--alerta-bg:#3A2E14;--alerta:#F2C979;--sd:#E8955E;color-scheme:dark}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--tinta);font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{background:var(--tinta);color:var(--bg);padding:16px max(16px,env(safe-area-inset-right)) 14px max(16px,env(safe-area-inset-left))}
header h1{margin:0;font-size:1.3rem}header p{margin:4px 0 0;font-size:.85rem;opacity:.8}
main{max-width:1400px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-right)) 48px max(16px,env(safe-area-inset-left))}
.layout{display:grid;gap:16px}.col-lista{min-width:0;max-width:720px}
@media (min-width:900px){.layout{grid-template-columns:minmax(0,1.25fr) minmax(360px,1fr)}.col-mapa{position:sticky;top:58px;align-self:start}#mapa{height:calc(100vh - 110px)!important}}
.barra{position:sticky;top:0;z-index:1200;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--linha);display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.barra .resumo{flex-basis:100%;font-size:.8rem}@media (min-width:900px){.barra .resumo{flex-basis:auto}}
.barra .abre{border:1px solid var(--tinta);background:var(--tinta);color:var(--bg);border-radius:999px;padding:7px 14px;font:700 .88rem system-ui,sans-serif;cursor:pointer;min-height:44px}
.blwrap{position:relative}.blbtn{font:600 .9rem system-ui,sans-serif;padding:7px 26px 7px 12px;border:1px solid var(--tinta);border-radius:999px;background:var(--papel);color:var(--tinta);min-height:44px;max-width:40vw;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer;position:relative}.blbtn::after{content:"";position:absolute;right:11px;top:50%;margin-top:-3px;border:5px solid transparent;border-top-color:currentColor}.blmenu{position:fixed;top:120px;left:12px;right:12px;margin:0 auto;z-index:1100;background:var(--papel);color:var(--tinta);border:1px solid var(--linha);border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.18);max-width:420px;max-height:60vh;overflow:auto;padding:6px 0}.blitem{display:flex;align-items:center;gap:10px;padding:10px 14px;min-height:44px;font:500 .92rem system-ui,sans-serif;cursor:pointer;border-bottom:1px solid var(--linha)}.blitem input{width:20px;height:20px;flex:none;accent-color:var(--tinta)}.bltodos{font-weight:700}.blpronto{position:sticky;bottom:0;display:block;width:calc(100% - 20px);margin:8px 10px 4px;min-height:44px;border:0;border-radius:999px;background:var(--tinta);color:var(--bg);font:700 .92rem system-ui,sans-serif;cursor:pointer}.bloco-sel{display:inline-flex;align-items:center;gap:6px;font:700 .88rem system-ui,sans-serif}.bloco-sel select{font:600 .9rem system-ui,sans-serif;padding:7px 8px;border:1px solid var(--tinta);border-radius:999px;background:var(--papel);color:var(--tinta);min-height:44px;max-width:34vw}
@media (max-width:899px){.bloco-sel .rot{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.barra{gap:6px}.bloco-sel select{font-size:.82rem;padding:7px 4px}.barra .abre{padding:7px 11px}.blbtn{font-size:.82rem;padding:7px 22px 7px 10px;max-width:30vw}}
#guia{padding:10px 0;border-bottom:1px solid var(--linha);max-height:65vh;overflow:auto;font-size:.9rem}.guia-l{margin:4px 0 8px;padding-left:20px}.guia-l li{margin:3px 0}.guia-p{margin:4px 0 8px}.pt{display:inline-block;width:11px;height:11px;border-radius:50%;margin:0 4px 0 2px;vertical-align:-1px}
.topo{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}.guia-bt{flex:none;min-height:44px;padding:8px 16px;border-radius:999px;border:1px solid var(--bg);background:transparent;color:var(--bg);font:700 .9rem system-ui,sans-serif;cursor:pointer}
#painel{padding:10px 0;border-bottom:1px solid var(--linha);max-height:60vh;overflow:auto}#painel .titulo,#guia .titulo{font-size:.78rem;font-weight:700;color:var(--suave);margin:6px 0 4px;text-transform:uppercase;letter-spacing:.04em}
.linha{display:flex;gap:6px;overflow-x:auto;padding-bottom:6px;scrollbar-width:none}.linha::-webkit-scrollbar{display:none}
@media (min-width:700px),(pointer:fine){.linha{flex-wrap:wrap;overflow-x:visible}}
.chip{flex:none;border:1px solid var(--linha);background:var(--papel);color:var(--tinta);border-radius:999px;padding:7px 12px;font:600 .85rem system-ui,sans-serif;min-height:44px;cursor:pointer;white-space:nowrap}
.chip[aria-pressed="true"]{background:var(--tinta);color:var(--bg);border-color:var(--tinta)}
.chip i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:0}
.resumo{font-size:.82rem;color:var(--suave)}
#mapa{height:55vh;min-height:320px;border:1px solid var(--linha);border-radius:12px;margin-top:12px;background:var(--linha)}
.leg{display:flex;flex-wrap:wrap;gap:12px;font-size:.8rem;color:var(--suave);margin-top:6px}.leg span{display:inline-flex;align-items:center;gap:5px}
.leg i{width:12px;height:12px;border-radius:50%;display:inline-block}
.dica{background:var(--papel);border-left:4px solid var(--com);border-radius:8px;padding:10px 12px;margin-top:12px;font-size:.9rem}
h2{font-size:1.05rem;margin:26px 0 2px}.meta{margin:2px 0 0;color:var(--suave);font-size:.83rem}
.rota{display:inline-flex;align-items:center;min-height:44px;background:var(--com);color:#fff;padding:9px 12px;border-radius:9px;text-decoration:none;font-weight:700;font-size:.88rem;margin:8px 6px 8px 0}
article{background:var(--papel);border:1px solid var(--linha);border-radius:12px;padding:12px 14px;margin-bottom:9px;scroll-margin-top:130px}
article.op{background:transparent;border-style:dashed;color:var(--suave)}
.top{display:flex;gap:10px;align-items:flex-start}.n{flex:none;min-width:30px;height:30px;padding:0 6px;border-radius:15px;color:#fff;display:grid;place-items:center;font-weight:700;font-size:.82rem}
.n.com{background:var(--com)}.n.sem{background:var(--sem)}.n.op{background:var(--op)}
h3{margin:0;font-size:1rem;color:var(--tinta)}.tag{display:inline-block;font-size:.72rem;font-weight:700;border-radius:999px;padding:1px 7px;margin-left:4px;vertical-align:1px;border:1px solid currentColor}
.alertas{margin:8px 0 0;padding:8px 10px;background:var(--alerta-bg);color:var(--alerta);border-radius:8px;font-size:.86rem;font-weight:600;list-style:none}
.alertas li+li{margin-top:3px}.tel{user-select:all;font-variant-numeric:tabular-nums}
.btns{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}.btns a,.btns button{flex:1 1 30%;min-height:44px;display:inline-flex;align-items:center;justify-content:center;text-align:center;border:1px solid var(--com);color:var(--com);background:transparent;padding:9px 4px;border-radius:8px;text-decoration:none;font:600 .88rem system-ui,sans-serif;cursor:pointer}
.pin{width:24px;height:24px;border-radius:50%;color:#fff;display:grid;place-items:center;font:700 10px system-ui,sans-serif;border:2px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.4)}
.pin.sd{outline:2px solid var(--sd);outline-offset:1px}.pin.op{width:18px;height:18px;font-size:8px;opacity:.85}
.casa{background:#1D2B27;color:#fff;border-radius:6px;padding:2px 6px;font:700 11px system-ui,sans-serif;white-space:nowrap;border:2px solid #fff}
article.vis{opacity:.8;border-left:5px solid var(--vis)}article.vis h3::after{content:" ✓";color:var(--vis)}.visita .selo{color:var(--vis)!important}
.visita{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:10px;padding-top:10px;border-top:1px dashed var(--linha)}
.visita select{font:inherit;padding:7px;border:1px solid var(--linha);border-radius:8px;background:var(--papel);color:var(--tinta);flex:1 1 160px;min-height:44px}
.visita .marcar{border:1px solid var(--sem);color:var(--sem);background:transparent;padding:8px 12px;border-radius:8px;font:600 .88rem system-ui,sans-serif;cursor:pointer;min-height:44px}
.visita .selo{font-size:.82rem;font-weight:700;color:var(--sem)}
.pin.vis{background:var(--vis)!important;opacity:1;position:relative}.pin.vis::after{content:"✓";position:absolute;top:-6px;right:-6px;background:#fff;color:var(--vis);border-radius:50%;width:14px;height:14px;font-size:9px;display:grid;place-items:center}
#copiado{white-space:pre-wrap;font:12px ui-monospace,monospace;background:var(--papel);border:1px solid var(--linha);border-radius:8px;padding:8px;margin-top:8px;max-height:160px;overflow:auto}
.oferta{margin:8px 0 0;font-size:.88rem}.oferta .cen{display:inline-block;font-weight:700;font-size:.78rem;border-radius:6px;padding:1px 7px;background:var(--tinta);color:var(--bg);margin-right:4px}.oferta a{color:var(--com);font-weight:600}
section.bloco{scroll-margin-top:70px}
.leaflet-touch .leaflet-bar a{width:40px;height:40px;line-height:40px;font-size:20px}
#painel .linha{flex-wrap:wrap;overflow:visible}
.btns a.case{flex-basis:100%;background:var(--com);color:var(--papel);border-color:var(--com)}
#vazio{display:none}button:focus-visible,a:focus-visible{outline:3px solid var(--sd);outline-offset:2px}
</style></head><body>
<header><div class="topo"><h1>Roteiro de visitas · __TITULO__</h1><button type="button" class="guia-bt" id="abreguia" aria-expanded="false" aria-controls="guia">Guia</button></div><p>__NPL__ planejadas · __NOP__ opcionais · __NB__ blocos · saída: __SAIDA__</p></header>
<main>
<div class="barra"><label class="bloco-sel"><span class="rot">Grupo</span> <select id="gr" aria-label="Grupo"><option value="todos">Site: todos</option><option value="com site">Com site</option><option value="sem site">Sem site</option></select></label><div class="bloco-sel blwrap"><button type="button" id="bl" class="blbtn" aria-haspopup="true" aria-expanded="false" aria-controls="blmenu">Blocos</button><div id="blmenu" class="blmenu" role="group" aria-label="Escolher blocos" hidden><label class="blitem bltodos"><input type="checkbox" data-bm="0"> Todos os blocos</label>__BLOPT__<button type="button" class="blpronto" id="blpronto">Pronto</button></div></div><div class="bloco-sel blwrap"><button type="button" id="bb" class="blbtn" aria-haspopup="true" aria-expanded="false" aria-controls="bbmenu">Bairros</button><div id="bbmenu" class="blmenu" role="group" aria-label="Escolher bairros" hidden><label class="blitem bltodos"><input type="checkbox" data-bbm=""> Todos os bairros</label>__BBOPT__<button type="button" class="blpronto" id="bbpronto">Pronto</button></div></div><button type="button" class="abre" id="abre" aria-expanded="false" aria-controls="painel">Filtros <span id="nf"></span></button><span class="resumo"><b id="blv"></b> Mostrando <b id="tot"></b> lojas · <b id="nvis">0</b> de __NPL__ planejadas visitadas</span></div>
<div id="guia" hidden>
<div class="titulo">Cenários: o que oferecer</div>
<ul class="guia-l">
<li><b>A · Sem site.</b> Só Instagram, WhatsApp ou nada. Oferta: Google Meu Negócio + site novo.</li>
<li><b>B · Site com falha.</b> Fora do ar, sem cadeado (HTTPS) ou ruim no celular. Oferta: Google Meu Negócio + reforma do site.</li>
<li><b>C · Google fraco.</b> Site ok, mas Força no Google fraca ou média, nota baixa, poucas avaliações, ficha sem dono ou sem horário. Oferta: Google Meu Negócio (+ ajuste leve no site).</li>
<li><b>D · Tudo ok.</b> Baixa prioridade: visite só se der tempo (fica como opcional).</li>
<li><b>Site sem teste.</b> Confira o site na visita para saber se é B, C ou D.</li>
</ul>
<div class="titulo">Força no Google (0 a 100)</div>
<p class="guia-p">Nota superficial da ficha: dono verificado, avaliações perto da média do segmento, nota, posição na busca, categorias, horário, telefone e site. <b>Fraco</b> (abaixo de 40) e <b>Médio</b> (40 a 69) contam como Google fraco; <b>Forte</b> é 70 ou mais. Não mede fotos e postagens: para isso, use o GBP Check.</p>
<div class="titulo">Cores do mapa</div>
<p class="guia-p"><span class="pt" style="background:var(--com)"></span>Azul: com site · <span class="pt" style="background:var(--sem)"></span>Verde: sem site · <span class="pt" style="background:var(--op)"></span>Cinza: opcional · <span class="pt" style="background:var(--vis)"></span>Roxo com ✓: visitada · <span class="pt" style="background:transparent;outline:2px solid var(--sd)"></span>Contorno laranja: ficha sem dono</p>
<div class="titulo">Alertas</div>
<ul class="guia-l">
<li><b>Ficha sem dono:</b> mostre no celular que ninguém controla a ficha do Google.</li>
<li><b>Poucas avaliações:</b> confirme que a loja está aberta.</li>
<li><b>Nota baixa:</b> comece pela reputação.</li>
<li><b>Rede:</b> pergunte quem decide o marketing.</li>
</ul>
<div class="titulo">Na rota</div>
<p class="guia-p">Escolha o bloco do momento em "Blocos" e siga os números. As opcionais (cinza, ex.: 12a) ficam perto da parada de mesmo número: entre se der tempo.</p>
<div class="titulo">Depois de cada visita</div>
<ol class="guia-l"><li>No cartão, escolha o <b>Resultado da visita</b> (a loja fica roxa com ✓).</li><li>Mande o <b>áudio</b> no chat do Claude com a checklist, dizendo o resultado. O que você marca aqui fica só neste aparelho; o registro oficial é a planilha.</li></ol>
</div>
<div id="painel" hidden>
<div class="titulo">Mostrar</div>
 <div class="linha" role="group" aria-label="Mostrar"><button class="chip" id="sd" aria-pressed="false"><i style="background:var(--sd)"></i>Só ficha sem dono</button><button class="chip" id="op" aria-pressed="true">Mostrar opcionais</button><button class="chip" id="ev" aria-pressed="false">Esconder visitadas</button><button class="chip" id="cp" type="button">Copiar visitas</button></div>
<div class="titulo">Força no Google</div>
 <div class="linha" role="group" aria-label="Força no Google"><button class="chip" data-fg="" aria-pressed="true">Todas</button><button class="chip" data-fg="Fraco" aria-pressed="false">Fraco</button><button class="chip" data-fg="Médio" aria-pressed="false">Médio</button><button class="chip" data-fg="Forte" aria-pressed="false">Forte</button></div>
<div class="titulo">Segmentos (toque em mais de um para juntar)</div>
 <div class="linha" role="group" aria-label="Segmento"><button class="chip" data-sg="" aria-pressed="true">Todos os segmentos</button>__SEGS__</div>
<div class="titulo">Blocos (toque em mais de um para juntar)</div>
 <div class="linha" role="group" aria-label="Bloco"><button class="chip" data-bk="" aria-pressed="true">Todos os blocos</button>__BLCHIPS__</div>
<div class="titulo">Bairros (toque em mais de um para juntar)</div>
 <div class="linha" role="group" aria-label="Bairro"><button class="chip" data-br="" aria-pressed="true">Todos os bairros</button>__BAIRROS__</div>
<div id="copiado" hidden></div>
</div>
<div class="layout"><div class="col-mapa"><div id="mapa" role="region" aria-label="Mapa das paradas"></div>
<div class="leg"><span><i style="background:var(--vis)"></i>Visitada ✓</span><span><i style="background:var(--com)"></i>Com site</span><span><i style="background:var(--sem)"></i>Sem site</span><span><i style="background:var(--op)"></i>Opcional</span><span><i style="background:transparent;outline:3px solid var(--sd)"></i>Sem dono</span></div></div><div class="col-lista">
<p id="vazio" class="dica">Nenhuma loja com esses filtros. Toque em "Todos".</p>
__BLOCOS__
</div></div>
<p class="meta" style="margin-top:20px">Fonte: __FONTE__. Distâncias em linha reta; de carro o caminho é maior. Mapa © colaboradores do OpenStreetMap.</p>
</main>
<script>__LEAFLET_JS__</script>
<script>
const D=__DADOS__, O=__O__;
const ROTN=__ROTN__;
const st={gr:'todos',fg:new Set(),sg:new Set(),br:new Set(),sd:false,op:true,ev:false,bl:new Set()};
const CHB='ativos-bloco-'+document.title; try{const v=JSON.parse(localStorage.getItem(CHB)||'[]'); st.bl=new Set((Array.isArray(v)?v:(v?[v]:[])).map(Number).filter(Boolean))}catch(e){}
function guardaBl(){try{localStorage.setItem(CHB,JSON.stringify([...st.bl]))}catch(_){}}
// filtros guardados no aparelho (bairros, segmentos, força, grupo e botões), para continuarem ao reabrir a página
const CHF='ativos-filtros-'+document.title;
try{const f=JSON.parse(localStorage.getItem(CHF)||'null'); if(f){ if(typeof f.gr==='string') st.gr=f.gr; ['fg','sg','br'].forEach(k=>{if(Array.isArray(f[k])) st[k]=new Set(f[k])}); ['sd','op','ev'].forEach(k=>{if(typeof f[k]==='boolean') st[k]=f[k]}) }}catch(e){}
function guardaF(){try{localStorage.setItem(CHF,JSON.stringify({gr:st.gr,fg:[...st.fg],sg:[...st.sg],br:[...st.br],sd:st.sd,op:st.op,ev:st.ev}))}catch(_){}}
const CHAVE='ativos-visitas-'+document.title;
let VL={}; try{VL=JSON.parse(localStorage.getItem(CHAVE)||'{}')||{}}catch(e){VL={}}
function salvar(){try{localStorage.setItem(CHAVE,JSON.stringify(VL))}catch(e){}}
function visita(d){const x=VL[d.id]; if(x) return x; return d.vr?{r:d.vr,d:d.vd,planilha:1}:null}
let map=null, mk={}, linha=null;
try{
 map=L.map('mapa',{tap:true}).setView(O,14);
 __FUNDO__
 L.marker(O,{icon:L.divIcon({className:'',html:'<div class="casa">Saída</div>',iconSize:[50,20],iconAnchor:[25,10]})}).addTo(map);
 linha=L.polyline([],{color:'#1D2B27',weight:2,opacity:.45,dashArray:'5 6'}).addTo(map);
 D.forEach(d=>{
  const cls=d.pl?(d.g==='com site'?'com':'sem'):'op';
  const cor=getComputedStyle(document.documentElement).getPropertyValue('--'+cls);
  d.cor=cor; const m=L.marker([d.la,d.lo],{icon:icone(d)});
  m.bindPopup(`<b>${d.p}. ${esc(d.n)}</b><br>${esc(d.s)} · ${d.g}<br><a href="${d.m}" target="_blank" rel="noopener">Ver no Maps</a> · <a href="#c${d.p}">Ver cartão</a>`);
  mk[d.p]=m;
 });
}catch(e){ map=null; document.getElementById('mapa').innerHTML='<p class="dica" style="margin:12px">O mapa precisa de internet para carregar. Os cartões abaixo funcionam sem ele.</p>'; }
function icone(d){return L.divIcon({className:'',html:`<div class="pin ${d.pl?'':'op'} ${d.sd?'sd':''} ${visita(d)?'vis':''}" style="background:${d.cor}">${d.p}</div>`,iconSize:d.pl?[24,24]:[18,18],iconAnchor:d.pl?[12,12]:[9,9]})}
function esc(t){return String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function vis(d){return (st.gr==='todos'||d.g===st.gr)&&(st.sg.size===0||st.sg.has(d.s))&&(st.br.size===0||st.br.has(d.br))&&(st.fg.size===0||st.fg.has(d.ff))&&(!st.sd||d.sd)&&(st.op||d.pl)&&!(st.ev&&visita(d))&&(st.bl.size===0||st.bl.has(d.b))}
function pintar(d){const v=visita(d), el=document.getElementById('c'+d.p); el.classList.toggle('vis',!!v);
 const s=el.querySelector('.selo'), b=el.querySelector('.marcar'), sel=el.querySelector('select');
 s.textContent=v?('✓ Visitada'+(v.d?' em '+v.d:'')+(v.planilha?' (planilha)':'')):''; b.hidden=!(v&&!v.planilha); sel.value=v?(v.r||''):sel.value;
 if(map&&mk[d.p]) mk[d.p].setIcon(icone(d));}
function aplicar(){ guardaF();
 const pts=[O]; let n=0;
 D.forEach(d=>{const v=vis(d); document.getElementById('c'+d.p).hidden=!v; n+=v;
  if(map){ if(v){mk[d.p].addTo(map); if(d.pl) pts.push([d.la,d.lo]);} else map.removeLayer(mk[d.p]); }});
 document.querySelectorAll('section.bloco').forEach(s=>{s.hidden=!s.querySelector('article:not([hidden])')});
 document.getElementById('tot').textContent=n; document.getElementById('nvis').textContent=D.filter(d=>d.pl&&visita(d)).length; document.getElementById('vazio').style.display=n?'none':'block';
 if(map){ linha.setLatLngs(pts); const b=D.filter(vis).map(d=>[d.la,d.lo]); if(!st.bl.size&&!st.br.size) b.push(O); if(b.length>1) map.fitBounds(b,{padding:[20,20],maxZoom:15,animate:false}); }
 document.getElementById('gr').value=st.gr;
 document.querySelectorAll('[data-sg]').forEach(c=>c.setAttribute('aria-pressed',c.dataset.sg===''?st.sg.size===0:st.sg.has(c.dataset.sg)));
 document.querySelectorAll('[data-br]').forEach(c=>c.setAttribute('aria-pressed',c.dataset.br===''?st.br.size===0:st.br.has(c.dataset.br)));
 document.querySelectorAll('[data-fg]').forEach(c=>c.setAttribute('aria-pressed',c.dataset.fg===''?st.fg.size===0:st.fg.has(c.dataset.fg)));
 document.querySelectorAll('[data-bk]').forEach(c=>c.setAttribute('aria-pressed',c.dataset.bk===''?st.bl.size===0:st.bl.has(+c.dataset.bk)));
 document.getElementById('bl').textContent=st.bl.size===0?'Blocos':(st.bl.size===1?(ROTN[[...st.bl][0]]||'1 bloco'):st.bl.size+' blocos');
 document.getElementById('bb').textContent=st.br.size===0?'Bairros':(st.br.size===1?[...st.br][0]:st.br.size+' bairros');
 document.querySelectorAll('[data-bbm]').forEach(c=>{const k=c.dataset.bbm; c.checked=k?st.br.has(k):st.br.size===0});
 document.querySelectorAll('[data-bm]').forEach(c=>{const k=+c.dataset.bm; c.checked=k?st.bl.has(k):st.bl.size===0});
 document.getElementById('blv').textContent=(st.bl.size>1?st.bl.size+' blocos escolhidos · ':'')+(st.br.size>1?'Bairros: '+[...st.br].join(', ')+' · ':'');
 const nf=(st.sg.size>0?st.sg.size:0)+(st.bl.size>1?st.bl.size:0)+st.br.size+st.fg.size+st.sd+(!st.op)+st.ev; document.getElementById('nf').textContent=nf?'('+nf+')':'';
 document.getElementById('sd').setAttribute('aria-pressed',st.sd); document.getElementById('op').setAttribute('aria-pressed',st.op); document.getElementById('ev').setAttribute('aria-pressed',st.ev);
}
document.getElementById('gr').onchange=e=>{st.gr=e.target.value;aplicar()};
document.querySelectorAll('[data-sg]').forEach(c=>c.onclick=()=>{const s=c.dataset.sg; if(!s) st.sg.clear(); else st.sg.has(s)?st.sg.delete(s):st.sg.add(s); aplicar()});
document.querySelectorAll('[data-fg]').forEach(c=>c.onclick=()=>{const s=c.dataset.fg; if(!s) st.fg.clear(); else st.fg.has(s)?st.fg.delete(s):st.fg.add(s); aplicar()});
document.querySelectorAll('[data-br]').forEach(c=>c.onclick=()=>{const s=c.dataset.br; if(!s) st.br.clear(); else st.br.has(s)?st.br.delete(s):st.br.add(s); aplicar()});
document.getElementById('sd').onclick=()=>{st.sd=!st.sd;aplicar()};
document.getElementById('op').onclick=()=>{st.op=!st.op;aplicar()};
document.getElementById('ev').onclick=()=>{st.ev=!st.ev;aplicar()};
const MENUS=[['bl','blmenu','blpronto'],['bb','bbmenu','bbpronto']].map(([b,m,p])=>({b:document.getElementById(b),m:document.getElementById(m),p:document.getElementById(p)}));
function menuAbre(x,v){MENUS.forEach(o=>{if(o!==x){o.m.hidden=true;o.b.setAttribute('aria-expanded',false)}}); if(v){const r=x.b.getBoundingClientRect(); x.m.style.top=(r.bottom+6)+'px'; x.m.style.maxHeight=Math.max(220,innerHeight-r.bottom-20)+'px'} x.m.hidden=!v; x.b.setAttribute('aria-expanded',v)}
MENUS.forEach(x=>{x.b.onclick=e=>{e.stopPropagation(); menuAbre(x,x.m.hidden)}; x.m.onclick=e=>e.stopPropagation(); x.p.onclick=()=>{menuAbre(x,false); if(map) setTimeout(()=>{map.invalidateSize(); aplicar()},30)}});
document.addEventListener('click',()=>MENUS.forEach(x=>{if(!x.m.hidden) menuAbre(x,false)}));
document.querySelectorAll('[data-bbm]').forEach(c=>c.onchange=()=>{const k=c.dataset.bbm; if(!k) st.br.clear(); else c.checked?st.br.add(k):st.br.delete(k); aplicar()});
document.querySelectorAll('[data-bm]').forEach(c=>c.onchange=()=>{const k=+c.dataset.bm; if(!k) st.bl.clear(); else c.checked?st.bl.add(k):st.bl.delete(k); guardaBl(); aplicar()});
document.querySelectorAll('[data-bk]').forEach(c=>c.onclick=()=>{const k=+c.dataset.bk; if(!k) st.bl.clear(); else st.bl.has(k)?st.bl.delete(k):st.bl.add(k); guardaBl(); aplicar()});
const ab=document.getElementById('abre'), pn=document.getElementById('painel'), ag=document.getElementById('abreguia'), gu=document.getElementById('guia');
ab.onclick=()=>{pn.hidden=!pn.hidden; gu.hidden=true; ab.setAttribute('aria-expanded',!pn.hidden); ag.setAttribute('aria-expanded',false); if(map) setTimeout(()=>{map.invalidateSize(); aplicar()},60)};
ag.onclick=()=>{gu.hidden=!gu.hidden; pn.hidden=true; ag.setAttribute('aria-expanded',!gu.hidden); ab.setAttribute('aria-expanded',false); if(!gu.hidden) document.querySelector('.barra').scrollIntoView({block:'start'})};
addEventListener('resize',()=>{ if(map) map.invalidateSize() });
const hoje=()=>new Date().toLocaleDateString('pt-BR');
D.forEach(d=>{const el=document.getElementById('c'+d.p), b=el.querySelector('.marcar'), sel=el.querySelector('select');
 b.onclick=()=>{ delete VL[d.id]; sel.value=''; salvar(); pintar(d); aplicar(); };
 sel.onchange=()=>{ if(!sel.value){ delete VL[d.id]; } else if(VL[d.id]){VL[d.id].r=sel.value;} else {VL[d.id]={r:sel.value,d:hoje()};} salvar(); pintar(d); aplicar(); };
 pintar(d);});
document.getElementById('cp').onclick=()=>{
 const linhas=D.filter(d=>VL[d.id]).map(d=>[d.p,d.n,VL[d.id].r||'(sem resultado)',VL[d.id].d,d.m].join(' | '));
 const txt=linhas.length?('Parada | Loja | Resultado | Data | Link do Maps\\n'+linhas.join('\\n')):'Nenhuma visita marcada neste aparelho.';
 const box=document.getElementById('copiado'); box.hidden=false; box.textContent=txt;
 const ok=()=>{box.textContent='Copiado ('+linhas.length+' visitas). Cole na planilha ou mande para o Claude.\\n\\n'+txt};
 try{navigator.clipboard.writeText(txt).then(ok,()=>{})}catch(e){}
 const r=document.createRange(); r.selectNodeContents(box); const s=getSelection(); s.removeAllRanges(); s.addRange(r);};
document.querySelectorAll('.vermapa').forEach(b=>b.onclick=()=>{ if(!map) return; const m=mk[b.dataset.p]; document.getElementById('mapa').scrollIntoView({behavior:'smooth',block:'center'}); setTimeout(()=>{map.setView(m.getLatLng(),17);m.openPopup()},350)});
aplicar();
</script></body></html>'''
RES = ['Não falei com quem decide', 'Sem interesse', 'Talvez', 'Interessado', 'Fechou']
OPCOES = '<option value="">Resultado da visita…</option>' + ''.join(f'<option>{E(x)}</option>' for x in RES)
def oferta_html(d):
    if not d['ce']: return ''
    m = re.search(r'https?://\S+', d['cs'] or ''); nome = (d['cs'] or '').split(' - http')[0].strip()
    case = (f'<a href="{E(m.group(0))}" target="_blank" rel="noopener">{E(nome)}</a>' if m else E(nome)) if d['cs'] else ''
    rot = {'A': 'A · Sem site', 'B': 'B · Site com falha', 'C': 'C · Google fraco', 'D': 'D · Tudo ok',
           'B ou C': 'Site sem teste · Google fraco', 'B ou D': 'Site sem teste'}.get(d['ce'], d['ce'])
    return (f'<div class="oferta"><span class="cen">{E(rot)}</span> Oferta: {E(d["of"])}'
            + (f'<br><span class="meta">Sinais: {E(d["si"])}</span>' if d['si'] else '')
            + (f'<br><span class="meta">Case a levar: {case}</span>' if case else '') + '</div>')
def case_btn(d):  # o case é o que se mostra ao cliente: vira botão de destaque no cartão
    m = re.search(r'https?://\S+', d['cs'] or '')
    return f'<a class="case" href="{E(m.group(0))}" target="_blank" rel="noopener">Mostrar case: {E(d["cs"].split(" - http")[0].strip())}</a>' if m else ''
cards = []
for r in ROT:
    bl = [d for d in D if d['b'] == r['k']]
    links = ''.join(f'<a class="rota" href="{E(u)}" target="_blank" rel="noopener">Abrir rota do bloco no Maps (a partir de onde você está)</a>' for i, u in enumerate(r['links']))
    cards.append(f'<section class="bloco" id="b{r["k"]}"><h2>{E(r["nome"])}</h2><p class="meta">{r["n"]} planejadas · {r["nop"]} opcionais · cerca de {fmt(r["km"])} km em linha reta</p>{links}')
    for d in bl:
        cls = ('com' if d['g'] == 'com site' else 'sem') if d['pl'] else 'op'
        nota = f'nota {fmt(d["nt"])} ({mil(d["av"] or 0)} aval.)' if d['nt'] is not None else 'sem nota'
        al = ''.join(f'<li>{E(a)}</li>' for a in d['al'])
        canal = f'<a href="{E(d["w"])}" target="_blank" rel="noopener">{E(d["wc"])}</a>' if d['w'] else ''
        cards.append(f'''<article id="c{E(d["p"])}" class="{'op' if not d['pl'] else ''}"><div class="top"><span class="n {cls}">{E(d["p"])}</span><div><h3>{E(d["n"])}{' <span class="tag">opcional</span>' if not d['pl'] else ''}</h3>
<p class="meta">{E(d["s"])} · {E(d["ba"])} · {nota}</p>{f'<p class="meta">Google: <b>{E(d["ff"])}</b> · {d["fg"]} de 100</p>' if d['ff'] else ''}<p class="meta">{'Com site' if d['g'] == 'com site' else ('Sem site' if d['sit'] == 'sem site' else 'Sem site · ' + E(d['sit']))}</p>{f'<p class="meta">Tel.: <span class="tel">{E(d["t"])}</span></p>' if d['t'] else ''}</div></div>
{oferta_html(d)}{f'<ul class="alertas">{al}</ul>' if al else ''}<div class="btns">{case_btn(d)}<a href="{E(d["m"])}" target="_blank" rel="noopener">Ver no Maps</a>{canal}{f'<a href="tel:+55{re.sub(chr(92)+"D","",d["t"])}">Ligar</a>' if d['t'] else ''}<button type="button" class="vermapa" data-p="{E(d["p"])}">No mapa</button></div>
<div class="visita"><select aria-label="Resultado da visita">{OPCOES}</select><button type="button" class="marcar" hidden>Desfazer</button><span class="selo"></span></div></article>''')
    cards.append('</section>')
segchips = ''.join(f'<button class="chip" data-sg="{E(s)}" aria-pressed="false">{E(s)}</button>' for s in segs)
if CF.get('fundo_mapa'):
    lim = CF['limites_fundo']; FB = [lim['sudoeste'], lim['nordeste']]
    ext = os.path.splitext(CF['fundo_mapa'])[1].lower().lstrip('.').replace('jpg', 'jpeg')
    img = base64.b64encode(open(CF['fundo_mapa'], 'rb').read()).decode()
    fundo = (f"const FB={json.dumps(FB)};L.imageOverlay('data:image/{ext};base64,{img}',FB,{{attribution:'&copy; colaboradores do OpenStreetMap'}}).addTo(map);"
             "map.setMaxBounds(FB);map.setMinZoom(Math.max(12,map.getBoundsZoom(FB,true)));map.setMaxZoom(16);")
else:
    fundo = "L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap'}).addTo(map);"
page = (page.replace('__TITULO__', E(CF['titulo'])).replace('__SAIDA__', E(CF['ponto_saida']['nome'])).replace('__FONTE__', E(CF['fonte'])).replace('__NPL__', str(npl)).replace('__NOP__', str(len(D) - npl)).replace('__NB__', str(len(ROT))).replace('__SEGS__', segchips).replace('__BAIRROS__', ''.join(f'<button class="chip" data-br="{E(b)}" aria-pressed="false">{E(b)}</button>' for b in bairros)).replace('__BLCHIPS__', ''.join(f'<button class="chip" data-bk="{r["k"]}" aria-pressed="false">{E(r["nome"])}</button>' for r in ROT)).replace('__BBOPT__', ''.join(f'<label class="blitem"><input type="checkbox" data-bbm="{E(b)}"> {E(b)}</label>' for b in sorted(bairros, key=lambda x: ("fora da área" in x, x)))).replace('__ROTN__', json.dumps({r['k']: r['nome'].split(':')[0] for r in ROT}, ensure_ascii=False)).replace('__BLOPT__', '' + ''.join(f'<label class="blitem"><input type="checkbox" data-bm="{r["k"]}"> {E(r["nome"])}</label>' for r in ROT))
        .replace('__BLOCOS__', '\n'.join(cards)).replace('__DADOS__', json.dumps(D, ensure_ascii=False)).replace('__O__', json.dumps(list(O))))
page = page.replace('__FUNDO__', fundo)
page = page.replace('__LEAFLET_CSS__', open(os.path.join(a.leaflet, 'leaflet.css')).read()).replace('__LEAFLET_JS__', open(os.path.join(a.leaflet, 'leaflet.js')).read())
open(OUT, 'w').write(page); print('ok', len(D), len(page) // 1024, 'KB')
