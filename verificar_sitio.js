/* ================================================================
   VERIFICADOR INTEGRAL DEL SITIO · TrazoXI / Coquimbo Unido
   Uso:  node verificar_sitio.js
   Revisa TODO el sitio de una pasada para no mirar página por página.
   Bloques:
     1. Integridad de fixtures.js (y récord canónico de liga)
     2. Coherencia del catastro propio (nosotros.js + partidos)
     3. Próximo rival coherente en el sitio
     4. Módulos Wyscout de rivales (montan, secciones, mapas, incluidos)
     5. Globals window expuestos (anti-"pegado" por scoping)
     6. Includes de <script src> existen
     7. Acumulado Wyscout coherente
     8. Arranque de cada página sin errores (que no se pegue)
   ================================================================ */
const fs=require('fs');
const G='\x1b[32m',R='\x1b[31m',Y='\x1b[33m',B='\x1b[1m',X='\x1b[0m';
let FAIL=0,WARN=0;
const ok =s=>console.log(`  ${G}✓${X} ${s}`);
const bad=s=>{console.log(`  ${R}✗ ${s}${X}`);FAIL++;};
const warn=s=>{console.log(`  ${Y}⚠ ${s}${X}`);WARN++;};
const H=s=>console.log(`\n${B}${s}${X}`);
function loadConst(file,cst){ try{ const code=fs.readFileSync(file,'utf8'); const window={};
  (new Function('window',code.replace(new RegExp('const '+cst+'\\s*='),'window.'+cst+'=').replace(/\nif\(typeof window[\s\S]*$/,'')))(window);
  return window[cst]; }catch(e){ return null; } }
const exists=f=>fs.existsSync(f);

console.log(`${B}========== VERIFICADOR INTEGRAL · Coquimbo Unido / TrazoXI ==========${X}`);

/* ===== 1. FIXTURES + RÉCORD CANÓNICO ===== */
H('1) Integridad de fixtures.js y récord canónico de liga');
const FIX=loadConst('fixtures.js','FIXTURES')||[];
let CAN={pj:0,pts:0,rec:'?',gf:0,ga:0};
if(!FIX.length){bad('fixtures.js no carga o está vacío');}
else{
  const venBad=FIX.filter(x=>!['H','A','N'].includes(x.ven));
  venBad.length?bad(`${venBad.length} fixtures con 'ven' inválido (≠H/A/N) — ESTO PEGA LA PÁGINA`):ok(`'ven' válido en los ${FIX.length} fixtures`);
  const resBad=FIX.filter(x=>x.res&&!['W','D','L','S'].includes(x.res));
  resBad.length?bad(`${resBad.length} fixtures con 'res' inválido (≠W/D/L/S)`):ok(`'res' válido`);
  const COMPS=['LIG','COPA','LIB','SUP'];
  const compBad=FIX.filter(x=>!COMPS.includes(x.comp));
  compBad.length?warn(`comp fuera de ${COMPS.join('/')}: ${[...new Set(compBad.map(x=>x.comp))].join(', ')}`):ok(`'comp' válido (${COMPS.join('/')})`);
  const dateBad=FIX.filter(x=>isNaN(new Date(x.date).getTime()));
  dateBad.length?bad(`${dateBad.length} fixtures con fecha no parseable`):ok(`fechas parseables`);
  // duplicados LIG (misma fecha+rival)
  const lig=FIX.filter(x=>x.comp==='LIG');
  const seen={},dups=[];lig.forEach(x=>{const k=x.date+'|'+x.opp;if(seen[k])dups.push(k);seen[k]=1;});
  dups.length?bad(`fixtures LIG duplicados: ${dups.join(', ')}`):ok(`sin duplicados LIG`);
  const w=lig.filter(x=>x.res==='W').length,d=lig.filter(x=>x.res==='D').length,l=lig.filter(x=>x.res==='L').length;
  CAN={pj:lig.length,w,d,l,pts:w*3+d,rec:`${w}-${d}-${l}`,gf:lig.reduce((s,x)=>s+(x.gf||0),0),ga:lig.reduce((s,x)=>s+(x.ga||0),0)};
  ok(`RÉCORD CANÓNICO: ${CAN.pj} PJ · ${CAN.rec} · ${CAN.pts} pts · GF ${CAN.gf} / GC ${CAN.ga}`);
}

/* ===== 2. CATASTRO PROPIO ===== */
H('2) Coherencia del catastro propio (nosotros.js + nosotros_partidos.js)');
const N=loadConst('nosotros.js','NOSOTROS');
const PM=loadConst('nosotros_partidos.js','NOSOTROS_PM');
if(!N) bad('nosotros.js no carga');
else{
  const t=N.temporada||{};
  t.pts===CAN.pts?ok(`temporada.pts = ${t.pts} (coincide con canónico)`):bad(`temporada.pts = ${t.pts} ≠ canónico ${CAN.pts}`);
  t.pj===CAN.pj?ok(`temporada.pj = ${t.pj} (coincide)`):bad(`temporada.pj = ${t.pj} ≠ canónico ${CAN.pj}`);
  t.pos!=null?ok(`temporada.pos = ${t.pos}º`):warn('temporada.pos sin definir');
  // sin NaN en jugadores
  const nanP=N.players.filter(p=>['min','g','xg','a','pj'].some(k=>typeof p[k]==='number'&&isNaN(p[k])));
  nanP.length?bad(`${nanP.length} jugadores con NaN`):ok(`sin NaN en agregados de jugadores`);
  // goleadores
  const gol=N.players.filter(p=>p.g>0).sort((a,b)=>b.g-a.g);
  ok(`goleador: ${gol[0].n} (${gol[0].g}) · ${gol.length} goleadores · ${N.players.length} jugadores`);
}
if(N&&PM){
  const L=PM.partidos.length;
  const lens=[...new Set(Object.values(PM.jug).map(a=>a.length))];
  (lens.length===1&&lens[0]===L)?ok(`series por jugador = ${lens[0]} = ${L} partidos (alineadas)`):bad(`series con largos ${lens.join('/')} ≠ ${L} partidos`);
  (N.ult5&&N.ult5.pj===L)?ok(`ult5.pj = ${N.ult5.pj} = ${L} partidos`):warn(`ult5.pj = ${N.ult5&&N.ult5.pj} ≠ ${L}`);
  // todo jugador en N.players debe tener serie y viceversa
  const pd=new Set(N.players.map(p=>p.d)), jd=new Set(Object.keys(PM.jug).map(Number));
  const faltaSerie=[...pd].filter(d=>!jd.has(d)), faltaPlayer=[...jd].filter(d=>!pd.has(d));
  (faltaSerie.length||faltaPlayer.length)?warn(`desajuste jugador/serie: sin serie ${faltaSerie.join(',')||'-'} · sin ficha ${faltaPlayer.join(',')||'-'}`):ok(`jugadores y series emparejados (${pd.size})`);
  ok(`último partido del catastro: ${PM.partidos[L-1].rival} (${PM.partidos[L-1].vs||PM.partidos[L-1].res})`);
}

/* ===== 3. PRÓXIMO RIVAL COHERENTE ===== */
H('3) Próximo rival coherente en el sitio');
const RIV=loadConst('rivales_prematch.js','RIVALES');
let next=null;
if(RIV&&RIV.fixture){
  // último partido jugado (cualquier comp con resultado W/D/L)
  const played=FIX.filter(x=>['W','D','L'].includes(x.res)).map(x=>x.date).sort();
  const lastPlayed=played[played.length-1]||'2000-01-01';
  // próximo = el partido futuro MÁS CERCANO de rivales_prematch.fixture (incluye Copa Chile)
  const fut=(RIV.fixture||[]).filter(r=>r.date> lastPlayed).sort((a,b)=>a.date<b.date?-1:1);
  next=fut[0]||null;
}
const TEMP=loadConst('temporada_2026.js','TEMPORADA');
if(!next && TEMP && TEMP.proximos && TEMP.proximos.length){
  // temporada cerrada: la tarjeta debe mostrar el primer compromiso de temporada_2026.js
  const p0=TEMP.proximos[0];
  const idx0=exists('index.html')?fs.readFileSync('index.html','utf8'):'';
  const m0=idx0.match(/id="cmdNextVs"[^>]*>([\s\S]*?)<\/div>/);
  (m0&&m0[1].includes(p0.comp.split(' ')[0]))?ok(`temporada cerrada: la portada muestra el próximo compromiso (${p0.comp})`):bad(`la tarjeta de próximo del index no muestra "${p0.comp}"`);
}
else if(!next) warn('no pude derivar el próximo rival de rivales_prematch');
else{
  const comp = next.comp==='COPA'?'Copa Chile':next.comp==='LIG'?'liga':next.comp;
  ok(`próximo partido derivado: ${next.opp} (${next.date}, ${next.ven==='H'?'local':'visita'}, ${comp})`);
  // ¿lo muestra el dashboard EN EL ELEMENTO del próximo partido (no en cualquier parte)?
  const idx=exists('index.html')?fs.readFileSync('index.html','utf8'):'';
  const norm=s=>(s||'').toLowerCase().normalize('NFD').replace(/[^a-z]/g,'');
  const lastWord=next.opp.trim().split(/\s+/).pop().replace(/[.'`]/g,''); // palabra distintiva: Chile, Limache, Higgins...
  const mNext=idx.match(/id="cmdNextVs"[^>]*>([\s\S]*?)<\/div>/);
  const mMeta=idx.match(/id="cmdNextMeta"[^>]*>([\s\S]*?)<\/div>/);
  const zone=(mNext?mNext[1]:'')+' '+(mMeta?mMeta[1]:'');
  (norm(zone).includes(norm(lastWord)))?ok(`index muestra "${next.opp}" en la tarjeta de próximo partido`):bad(`la tarjeta de próximo partido del index NO coincide con "${next.opp}" (dice: "${zone.replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim().slice(0,60)}")`);
  // ¿tiene módulo Wyscout? (buscar por contenido: qué archivo monta ese rival)
  const modFile=fs.readdirSync('.').filter(f=>/^wyscout_[a-z]+\.js$/.test(f)).find(f=>fs.readFileSync(f,'utf8').includes('WYSCOUT.equipos["'+next.opp+'"]'));
  modFile?ok(`módulo del próximo rival presente (${modFile})`):warn(`sin módulo Wyscout para "${next.opp}" — lectura proxy`);
}

/* ===== 4. MÓDULOS WYSCOUT DE RIVALES ===== */
H('4) Módulos Wyscout de rivales');
const modFiles=fs.readdirSync('.').filter(f=>/^wyscout_[a-z]+\.js$/.test(f)&&f!=='wyscout_acumulado.js'&&f!=='wyscout.js');
const lectHtml=exists('lecturas_rivales.html')?fs.readFileSync('lecturas_rivales.html','utf8'):'';
// montar WYSCOUT con base + módulos en un solo scope
let WY=null;
try{ const window={}; let code='var WYSCOUT={equipos:{}};\n';
  if(exists('wyscout.js')) code=fs.readFileSync('wyscout.js','utf8').replace(/const WYSCOUT\s*=/,'var WYSCOUT=')+'\n';
  else code='var WYSCOUT={equipos:{}};\n';
  for(const f of modFiles) code+='\n;'+fs.readFileSync(f,'utf8');
  WY=(new Function('return (function(){'+code+'\nreturn WYSCOUT;})();'))();
}catch(e){ bad('error montando módulos de rivales: '+e.message); }
if(WY){
  const eq=WY.equipos||{};
  ok(`${Object.keys(eq).length} rivales montados: ${Object.keys(eq).join(', ')}`);
  for(const f of modFiles){
    lectHtml.includes(f)?null:warn(`${f} NO está incluido en lecturas_rivales.html`);
  }
  if(modFiles.every(f=>lectHtml.includes(f))) ok('todos los módulos están incluidos en lecturas_rivales.html');
  for(const [name,w] of Object.entries(eq)){
    const probs=[];
    if(!Array.isArray(w.partidos)||!w.partidos.length) probs.push('sin partidos');
    if(w.zonas&&w.zonas.nodos&&w.zonas.edges){
      const ds=new Set(w.zonas.nodos.map(n=>n.d));
      const be=w.zonas.edges.filter(e=>!ds.has(e[0])||!ds.has(e[1]));
      if(be.length) probs.push(`${be.length} edges del mapa apuntan a nodos inexistentes`);
    }
    if(w.desarrollo){ for(const k of ['golesFavor','golesContra']){ const o=w.desarrollo[k]; if(o&&Object.values(o).some(v=>typeof v!=='number'||isNaN(v))) probs.push(`${k} con valores no numéricos`); } }
    probs.length?bad(`[${name}] ${probs.join(' · ')}`):ok(`[${name}] OK (${w.partidos.length} partidos${w.zonas?', mapa válido':''})`);
  }
}

/* ===== 5. GLOBALS window EXPUESTOS ===== */
H('5) Globals window expuestos (evita que páginas queden "pegadas")');
[['nosotros.js','NOSOTROS'],['nosotros_partidos.js','NOSOTROS_PM'],['wyscout_acumulado.js','WY_ACUM']].forEach(([f,g])=>{
  if(!exists(f)){warn(`${f} no existe`);return;}
  const txt=fs.readFileSync(f,'utf8');
  txt.includes('window.'+g+'=')?ok(`${f} expone window.${g}`):bad(`${f} NO expone window.${g} (riesgo de modal/página en blanco)`);
});

/* ===== 6. INCLUDES EXISTEN ===== */
H('6) Archivos referenciados por <script src> existen');
const pagesAll=fs.readdirSync('.').filter(f=>/\.html$/.test(f)&&!/^_backup|^Informe_/.test(f));
let missing=0;
for(const p of pagesAll){ const html=fs.readFileSync(p,'utf8');
  const srcs=[...html.matchAll(/<script src="([^"]+)"><\/script>/g)].map(m=>m[1]).filter(s=>!/^https?:/.test(s));
  for(const s of srcs){ if(!exists(s)){bad(`${p} incluye ${s} que NO existe`);missing++;} } }
if(!missing) ok('todos los <script src> locales existen');

/* ===== 7. ACUMULADO WYSCOUT ===== */
H('7) Acumulado Wyscout coherente');
const WA=loadConst('wyscout_acumulado.js','WY_ACUM');
if(!WA||!WA.equipos) warn('wyscout_acumulado.js no carga');
else{ const cq=WA.equipos['Coquimbo Unido'];
  if(!cq) bad("WY_ACUM no tiene 'Coquimbo Unido'");
  else{ const T=cq.totales||{};
    (T.pj===cq.partidos.length)?ok(`acumulado Coquimbo: ${cq.partidos.length} partidos = totales.pj`):bad(`totales.pj=${T.pj} ≠ ${cq.partidos.length} partidos`);
    (PM&&cq.partidos.length===PM.partidos.length)?ok(`acumulado alineado con el catastro (${cq.partidos.length})`):warn(`acumulado ${cq.partidos.length} vs catastro ${PM&&PM.partidos.length} partidos`);
  }
}

/* ===== 8. ARRANQUE SIN ERRORES ===== */
H('8) Arranque de cada página (que no se "pegue")');
function initCheck(page){
  const html=fs.readFileSync(page,'utf8');
  const exts=[...html.matchAll(/<script src="([^"]+)"><\/script>/g)].map(m=>m[1]).filter(s=>!/^https?:/.test(s));
  const inlines=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
  const mkEl=()=>{const e={style:{},dataset:{},classList:{add(){},remove(){},toggle(){},contains(){return false}},set innerHTML(v){this._h=v},get innerHTML(){return this._h||''},set textContent(v){},get textContent(){return''},appendChild(c){return c},setAttribute(){},getAttribute(){return null},addEventListener(){},removeEventListener(){},querySelector(){return mkEl()},querySelectorAll(){return []},closest(){return null},getContext(){return{measureText:()=>({width:0}),createLinearGradient:()=>({addColorStop(){}})}},insertBefore(){},remove(){},insertAdjacentHTML(){},focus(){},click(){},getBoundingClientRect(){return{width:300,height:150}}};return e;};
  const document={readyState:'complete',createElement:()=>mkEl(),createElementNS:()=>mkEl(),getElementById:()=>mkEl(),querySelector:()=>mkEl(),querySelectorAll:()=>[],addEventListener:()=>{},body:mkEl(),documentElement:mkEl(),head:mkEl()};
  const window={addEventListener:()=>{},location:{hash:'',search:''},matchMedia:()=>({matches:false,addEventListener(){},addListener(){}}),devicePixelRatio:1,innerWidth:1200,requestAnimationFrame:()=>{},setTimeout:f=>{try{f()}catch(e){}},print(){},localStorage:{getItem:()=>null,setItem(){}}};
  function Chart(){return{destroy(){},update(){},resize(){}}}Chart.register=()=>{};Chart.defaults={color:'',font:{},plugins:{legend:{labels:{}}},scale:{}};
  const localStorage=window.localStorage,navigator={userAgent:'node'};
  const code=exts.filter(f=>exists(f)).map(f=>fs.readFileSync(f,'utf8')).join('\n;\n')+'\n;\n'+inlines.join('\n;\n');
  // .call(window): ata 'this' a la ventana mock para que los módulos UMD (ej. registro_core.js) asignen bien
  try{ new Function('document','window','localStorage','Chart','navigator',code).call(window,document,window,localStorage,Chart,navigator); return null; }catch(e){ return e.message; }
}
const PAGES=['index.html','lectura_de_nosotros.html','lecturas_rivales.html','acumulado_wyscout.html','coquimbo_dashboard.html','formativo.html','glosario.html','registro_en_vivo.html','presentacion.html','identidad.html'].filter(exists);
for(const p of PAGES){ const err=initCheck(p); err?bad(`${p} => ${err}`):ok(`${p}`); }

/* ===== RESUMEN ===== */
console.log(`\n${B}========================= RESUMEN =========================${X}`);
if(FAIL===0&&WARN===0) console.log(`${G}${B}  ✓ TODO EN ORDEN — sitio coherente y sin errores${X}`);
else console.log(`  ${FAIL?R:G}Fallos: ${FAIL}${X}    ${WARN?Y:G}Avisos: ${WARN}${X}`);
console.log(`  ${B}Fallos${X} = roto/incoherente (arreglar) · ${B}Avisos${X} = revisar a mano`);
process.exit(FAIL?1:0);
