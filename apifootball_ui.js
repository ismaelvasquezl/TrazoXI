/* ===================================================================
   TrazoXI · Bloques de API-Football para el sitio público
   Requiere: apifootball_liga.js (const APIF) y, para gráficos, Chart.js
   + trazoxi_charts.js. Si falta algo, cada bloque se oculta sin romper
   la página.

   Uso:  APFUI.montar(contenedor, {equipo:'Coquimbo Unido', bloques:[...]})
   Bloques: 'kpis','tramos','localia','calidad','ventajas','tabla',
            'partidos','formaciones','plantel','reparto'
   =================================================================== */
(function () {
  'use strict';
  if (window.APFUI) return;
  var OK = typeof APIF !== 'undefined' && APIF && APIF.equipos;
  var T = window.TrazoCharts || { marca: '#ffd21f', pos: '#2bb3a8', neg: '#f0704f', extra: '#8f7dff', neutro: 'rgba(170,184,196,.55)', texto: '#aab8c4' };
  var COQ = 'Coquimbo Unido';
  var TRAMOS = ["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'"];
  var charts = {};

  // ---------- estilos propios (prefijo apf-) ----------
  var css = '' +
    '.apf{--apf-panel:#151b22;--apf-borde:rgba(255,255,255,.075);--apf-mut:#aab8c4;--apf-txt:#dfe6ec;--apf-fuerte:#f4f7fa;--apf-oro:#ffd21f;color:var(--apf-txt)}' +
    'body.light .apf,html.light .apf{--apf-panel:#fff;--apf-borde:rgba(0,0,0,.1);--apf-mut:#55606b;--apf-txt:#1d242c;--apf-fuerte:#0d131a;--apf-oro:#b88a00}' +
    '.apf-head{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:2px 0 12px}' +
    '.apf-src{font-size:11.5px;color:var(--apf-mut)}' +
    '.apf-badge{display:inline-block;font:700 10px/1 Inter,system-ui,sans-serif;letter-spacing:.6px;padding:4px 7px;border-radius:6px;text-transform:uppercase;vertical-align:middle}' +
    '.apf-dato{background:rgba(43,179,168,.16);color:#3fd0c4}.apf-inf{background:rgba(255,210,31,.14);color:#ffd21f}.apf-hip{background:rgba(143,125,255,.16);color:#b3a6ff}' +
    '.apf-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}' +
    '.apf-kpi{background:var(--apf-panel);border:1px solid var(--apf-borde);border-radius:14px;padding:12px 14px}' +
    '.apf-kpi .v{font:800 28px/1.05 "Barlow Condensed",Oswald,sans-serif;color:var(--apf-fuerte);font-variant-numeric:tabular-nums}' +
    '.apf-kpi .l{font-size:11.5px;color:var(--apf-mut);margin-top:3px;line-height:1.3}' +
    '.apf-kpi .c{font-size:11.5px;margin-top:6px;font-variant-numeric:tabular-nums}' +
    '.apf-up{color:#38d98a}.apf-dn{color:#ff8a6b}.apf-eq{color:var(--apf-mut)}' +
    '.apf-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}' +
    '.apf-card{background:var(--apf-panel);border:1px solid var(--apf-borde);border-radius:14px;padding:14px 16px;min-width:0}' +
    '.apf-card h4{margin:0 0 4px;font:700 17px/1.2 "Barlow Condensed",Oswald,sans-serif;letter-spacing:.3px;color:var(--apf-fuerte)}' +
    '.apf-card .q{font-size:12px;color:var(--apf-mut);margin:0 0 8px;line-height:1.4}' +
    '.apf-card .lec{font-size:12.5px;line-height:1.5;margin-top:8px}' +
    '.apf-cw{position:relative;height:260px}.apf-cw.t{height:340px}.apf-cw.xl{height:460px}' +
    '.apf-sx{overflow-x:auto}' +
    '.apf-tbl{width:100%;border-collapse:collapse;font-size:12.5px}' +
    '.apf-tbl th{position:sticky;top:0;background:var(--apf-panel);text-align:right;font-weight:600;color:var(--apf-mut);padding:7px 8px;border-bottom:1px solid var(--apf-borde);cursor:pointer;white-space:nowrap;user-select:none}' +
    '.apf-tbl th:first-child,.apf-tbl td:first-child{text-align:left}' +
    '.apf-tbl td{padding:7px 8px;border-bottom:1px solid var(--apf-borde);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}' +
    '.apf-tbl tr:hover td{background:rgba(255,255,255,.03)}' +
    '.apf-tbl tr.me td{background:rgba(255,210,31,.08);font-weight:600}.apf-tbl tr.me td:first-child{box-shadow:inset 3px 0 0 var(--apf-oro)}' +
    '.apf-tbl th:focus-visible{outline:2px solid var(--apf-oro);outline-offset:-2px}' +
    '.apf-bar{display:inline-block;height:6px;border-radius:3px;background:#2bb3a8;vertical-align:middle;margin-left:6px;opacity:.8}' +
    '.apf-note{font-size:11.5px;color:var(--apf-mut);line-height:1.5;margin-top:10px}' +
    '.apf-mini{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px}' +
    '.apf-mini div{background:rgba(255,255,255,.03);border:1px solid var(--apf-borde);border-radius:10px;padding:8px 10px}' +
    '.apf-mini b{display:block;font:800 22px/1.1 "Barlow Condensed",Oswald,sans-serif;color:var(--apf-fuerte);font-variant-numeric:tabular-nums}' +
    '.apf-mini span{font-size:11px;color:var(--apf-mut);line-height:1.3;display:block}' +
    '.apf-seg{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px}' +
    '.apf-seg button{background:transparent;border:1px solid var(--apf-borde);color:var(--apf-mut);border-radius:999px;padding:5px 11px;font:600 12px Inter,system-ui,sans-serif;cursor:pointer;transition:all .15s}' +
    '.apf-seg button.on{background:var(--apf-oro);border-color:var(--apf-oro);color:#111}' +
    '.apf-seg button:focus-visible{outline:2px solid var(--apf-oro);outline-offset:2px}' +
    '.apf-hm td{padding:0;border:1px solid rgba(0,0,0,.25);width:22px;min-width:22px;height:20px;text-align:center;font-size:9.5px;font-variant-numeric:tabular-nums}' +
    '.apf-hm th{font-size:10px;font-weight:600;color:var(--apf-mut);padding:2px 4px;white-space:nowrap}' +
    '.apf-hm th.r{writing-mode:vertical-rl;transform:rotate(180deg);height:92px;text-align:left}' +
    '.apf-hm td.n{text-align:left;padding:0 8px 0 0;border:none;width:auto;font-size:12px;color:var(--apf-txt);white-space:nowrap}' +
    '.apf-tl{position:relative;height:16px;background:rgba(255,255,255,.04);border-radius:8px;min-width:160px}' +
    '.apf-tl i{position:absolute;top:3px;width:10px;height:10px;border-radius:50%;background:#ffd21f;margin-left:-5px}' +
    '.apf-tl i.p{background:#2bb3a8}' +
    '@media(max-width:900px){.apf-grid{grid-template-columns:1fr}.apf-cw.t{height:300px}}';
  function injectCss() {
    if (document.getElementById('apf-css')) return;
    var s = document.createElement('style'); s.id = 'apf-css'; s.textContent = css; document.head.appendChild(s);
  }

  // ---------- utilidades ----------
  function fmt(v, d) { if (v == null || isNaN(v)) return '—'; return Number(v).toLocaleString('es-CL', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function eq(nombre) { return OK ? APIF.equipos.filter(function (e) { return e.equipo === nombre; })[0] : null; }
  function rank(k, nombre, menorMejor) {
    var arr = APIF.equipos.filter(function (e) { return e[k] != null; }).slice().sort(function (a, b) { return menorMejor ? a[k] - b[k] : b[k] - a[k]; });
    for (var i = 0; i < arr.length; i++) if (arr[i].equipo === nombre) return i + 1;
    return null;
  }
  function badge(t) { var c = t === 'DATO' ? 'apf-dato' : t === 'INFERENCIA' ? 'apf-inf' : 'apf-hip'; return '<span class="apf-badge ' + c + '">' + t + '</span>'; }
  function chart(id, cfg) {
    if (!window.Chart) return null;
    var cv = document.getElementById(id); if (!cv) return null;
    if (charts[id]) charts[id].destroy();
    charts[id] = new Chart(cv, cfg); return charts[id];
  }
  function colorEq(nombre, sel) { return nombre === sel ? T.marca : (nombre === COQ ? 'rgba(255,210,31,.45)' : T.neutro); }
  function card(id, titulo, pregunta, alto, extra) {
    return '<div class="apf-card"><h4>' + titulo + '</h4><p class="q">' + pregunta + '</p>' +
      (id ? '<div class="apf-cw' + (alto === 'xl' ? ' xl' : alto ? ' t' : '') + '"><canvas id="' + id + '"></canvas></div>' : '') +
      '<div class="lec" id="' + (id || 'x') + 'Lec">' + (extra || '') + '</div></div>';
  }
  var uid = 0;

  // ---------- bloques ----------
  var B = {};

  B.kpis = function (sel) {
    var e = eq(sel), L = APIF.liga; if (!e) return '';
    function k(v, lbl, key, ref, d, menorMejor, suf) {
      var r = rank(key, sel, menorMejor), dif = (v != null && ref != null) ? v - ref : null;
      var cls = dif == null || Math.abs(dif) < 0.05 ? 'apf-eq' : ((dif > 0) !== !!menorMejor ? 'apf-up' : 'apf-dn');
      var flecha = dif == null || Math.abs(dif) < 0.05 ? '＝' : (dif > 0 ? '▲' : '▼');
      return '<div class="apf-kpi"><div class="v">' + fmt(v, d) + (suf || '') + '</div><div class="l">' + lbl + '</div>' +
        '<div class="c ' + cls + '">' + flecha + ' liga ' + fmt(ref, d) + (suf || '') + (r ? ' · ' + r + 'º de 16' : '') + '</div></div>';
    }
    return '<div class="apf-kpis">' +
      k(e.area_pct_f, '% de sus remates desde dentro del área', 'area_pct_f', L.area_pct_f, 1, false, '%') +
      k(e.cuota_rem, 'Cuota de remates del partido (suyos ÷ total)', 'cuota_rem', 50, 1, false, '%') +
      k(e.arco_f, 'Remates al arco por partido', 'arco_f', L.arco_f, 1) +
      k(e.posesion, 'Posesión media', 'posesion', L.posesion, 1, false, '%') +
      k(e.pts_perdidos_ganando, 'Puntos perdidos estando en ventaja', 'pts_perdidos_ganando', L.pts_perdidos_ganando, 0, true) +
      k(e.xi_pct, 'Estabilidad del XI (% de minutos de los 11 más usados)', 'xi_pct', L.xi_pct, 1, false, '%') +
      '</div>';
  };

  B.tramos = function (sel) {
    var id = 'apfTr' + (++uid), e = eq(sel); if (!e) return '';
    setTimeout(function () {
      chart(id, {
        type: 'bar',
        data: { labels: TRAMOS, datasets: [
          { label: 'Goles a favor', data: e.tramos_f, backgroundColor: T.pos },
          { label: 'Goles en contra', data: e.tramos_c, backgroundColor: T.neg },
          { type: 'line', label: 'En contra · promedio liga', data: APIF.liga.tramos_c, borderColor: T.neutro, borderDash: [5, 4], pointRadius: 0, fill: false }
        ] },
        options: { maintainAspectRatio: false, scales: { y: { beginAtZero: true, title: { display: true, text: 'Goles' } } } }
      });
      var max = Math.max.apply(null, e.tramos_c), i = e.tramos_c.indexOf(max);
      var pt = e.tramos_f.slice(0, 3).reduce(function (a, b) { return a + b; }, 0), pc = e.tramos_c.slice(0, 3).reduce(function (a, b) { return a + b; }, 0);
      var st = e.tramos_f.slice(3).reduce(function (a, b) { return a + b; }, 0), sc = e.tramos_c.slice(3).reduce(function (a, b) { return a + b; }, 0);
      var el = document.getElementById(id + 'Lec');
      if (el) el.innerHTML = badge('DATO') + ' Donde más le marcan es en el tramo <b>' + TRAMOS[i] + '</b> (' + max + ' goles; la liga promedia ' + fmt(APIF.liga.tramos_c[i], 1) + '). Primer tiempo: ' + pt + ' a favor y ' + pc + ' en contra. Segundo tiempo: ' + st + ' a favor y ' + sc + ' en contra.';
    }, 0);
    return card(id, 'Goles por tramo de 15 minutos', '¿En qué momento del partido marca y en cuál le marcan? Es como el horario de mayor tráfico de una calle: dice cuándo hay que reforzar.', false);
  };

  B.localia = function (sel) {
    var id = 'apfLv' + (++uid);
    var arr = APIF.equipos.slice().sort(function (a, b) { return (b.ppj_local - b.ppj_visita) - (a.ppj_local - a.ppj_visita); });
    setTimeout(function () {
      chart(id, {
        type: 'bar',
        data: { labels: arr.map(function (e) { return e.equipo; }), datasets: [
          { label: 'Local', data: arr.map(function (e) { return e.ppj_local; }), backgroundColor: arr.map(function (e) { return e.equipo === sel ? T.marca : T.pos; }) },
          { label: 'Visita', data: arr.map(function (e) { return e.ppj_visita; }), backgroundColor: arr.map(function (e) { return e.equipo === sel ? 'rgba(255,210,31,.45)' : T.neg; }) }
        ] },
        options: { indexAxis: 'y', maintainAspectRatio: false, scales: { y: { ticks: { autoSkip: false, font: { size: 11 } } }, x: { beginAtZero: true, max: 3, title: { display: true, text: 'Puntos por partido' } } } }
      });
      var e = eq(sel), el = document.getElementById(id + 'Lec'), pos = arr.findIndex(function (x) { return x.equipo === sel; }) + 1;
      if (el && e) el.innerHTML = badge('DATO') + ' ' + esc(sel) + ' hace <b>' + fmt(e.ppj_local, 2) + '</b> pts/PJ de local y <b>' + fmt(e.ppj_visita, 2) + '</b> de visita: es la ' + pos + 'ª brecha más grande de la liga. ' + badge('INFERENCIA') + ' La ventaja de local de cada equipo se repite poco de un año a otro (r ≈ 0,27): sirve para preparar el partido, no como rasgo fijo.';
    }, 0);
    return card(id, 'Local vs. visita · puntos por partido', 'Ordenado por la diferencia entre jugar en casa y afuera. Arriba, los que más dependen de su estadio.', 'xl');
  };

  B.calidad = function (sel) {
    var id = 'apfCa' + (++uid);
    setTimeout(function () {
      var pts = APIF.equipos.map(function (e) { return { x: e.area_pct_f, y: e.area_pct_c, eq: e.equipo }; });
      chart(id, {
        type: 'scatter',
        data: { datasets: [{ label: 'Equipos', data: pts, pointRadius: pts.map(function (p) { return p.eq === sel ? 8 : 5; }),
          pointBackgroundColor: pts.map(function (p) { return colorEq(p.eq, sel); }), pointBorderColor: 'transparent' }] },
        options: { maintainAspectRatio: false,
          plugins: { tooltip: { callbacks: { label: function (c) { var p = c.raw; return p.eq + ': ' + fmt(p.x, 1) + '% a favor · ' + fmt(p.y, 1) + '% en contra'; } } } },
          scales: { x: { title: { display: true, text: '% propio dentro del área' } }, y: { reverse: true, title: { display: true, text: '% rival dentro del área (arriba = mejor)' } } } }
      });
      var e = eq(sel), el = document.getElementById(id + 'Lec');
      if (el && e) el.innerHTML = badge('DATO') + ' ' + esc(sel) + ': ' + fmt(e.area_pct_f, 1) + '% de sus remates son dentro del área (' + rank('area_pct_f', sel) + 'º de 16) y concede ' + fmt(e.area_pct_c, 1) + '% (' + rank('area_pct_c', sel, true) + 'º que menos concede). ' + badge('INFERENCIA') + ' Sin xG completo, rematar dentro del área es la mejor señal de tiros de calidad.';
    }, 0);
    return card(id, 'Calidad del remate · dentro del área', 'Arriba a la derecha: patea de cerca y no deja patear de cerca. Es como medir si un equipo busca el tiro fácil o se conforma con el de lejos.', true);
  };

  B.ventajas = function (sel) {
    var id = 'apfVe' + (++uid);
    var arr = APIF.equipos.slice().sort(function (a, b) { return b.pts_perdidos_ganando - a.pts_perdidos_ganando; });
    setTimeout(function () {
      chart(id, {
        type: 'bar',
        data: { labels: arr.map(function (e) { return e.equipo; }), datasets: [
          { label: 'Puntos perdidos estando en ventaja', data: arr.map(function (e) { return e.pts_perdidos_ganando; }), backgroundColor: arr.map(function (e) { return e.equipo === sel ? T.marca : T.neg; }) },
          { label: 'Puntos rescatados estando abajo', data: arr.map(function (e) { return e.pts_recuperados; }), backgroundColor: arr.map(function (e) { return e.equipo === sel ? 'rgba(255,210,31,.45)' : T.pos; }) }
        ] },
        options: { indexAxis: 'y', maintainAspectRatio: false, scales: { y: { ticks: { autoSkip: false, font: { size: 11 } } }, x: { beginAtZero: true, title: { display: true, text: 'Puntos' } } } }
      });
      var e = eq(sel), el = document.getElementById(id + 'Lec'), r = arr.findIndex(function (x) { return x.equipo === sel; }) + 1;
      if (el && e) el.innerHTML = badge('DATO') + ' Estuvo en ventaja en ' + e.en_ventaja + ' partidos y dejó escapar <b>' + e.pts_perdidos_ganando + ' puntos</b> desde esa posición (' + r + 'º que más pierde; liga ' + fmt(APIF.liga.pts_perdidos_ganando, 1) + '). Rescató ' + e.pts_recuperados + ' puntos en ' + e.en_desventaja + ' partidos en que estuvo abajo. ' + badge('HIPÓTESIS') + ' Si se junta con goles recibidos al final, apunta al cierre de partidos (físico, cambios o repliegue): revisarlo en video.';
    }, 0);
    return card(id, 'Ventajas: puntos que se escapan y que se rescatan', 'Reconstruimos el marcador minuto a minuto con los goles. Es como un vendedor que tiene la venta hecha y la pierde al final.', 'xl');
  };

  B.partidos = function () {
    var id = 'apfPa' + (++uid), P = (APIF.coquimbo && APIF.coquimbo.partidos) || [];
    if (!P.length) return '';
    function mm(k) { var out = []; for (var i = 0; i < P.length; i++) { var w = P.slice(Math.max(0, i - 4), i + 1).filter(function (p) { return p[k] != null; }); out.push(w.length ? w.reduce(function (s, p) { return s + p[k]; }, 0) / w.length : null); } return out; }
    setTimeout(function () {
      var colRes = P.map(function (p) { return p.res === 'W' ? '#38d98a' : p.res === 'D' ? '#aab8c4' : '#ff5f5f'; });
      chart(id, {
        type: 'line',
        data: { labels: P.map(function (p) { return (p.fecha_n ? 'F' + p.fecha_n + ' ' : '') + p.rival; }), datasets: [
          { label: 'Remates en el área a favor (media 5)', data: mm('area_f'), borderColor: T.marca, backgroundColor: T.marca, pointBackgroundColor: colRes, pointRadius: 4 },
          { label: 'Remates en el área en contra (media 5)', data: mm('area_c'), borderColor: T.pos, backgroundColor: T.pos, pointRadius: 0 }
        ] },
        options: { maintainAspectRatio: false, scales: { x: { ticks: { maxRotation: 70, minRotation: 50, autoSkip: true, font: { size: 10 } } }, y: { beginAtZero: true, title: { display: true, text: 'Remates dentro del área' } } },
          plugins: { tooltip: { callbacks: { afterTitle: function (it) { var p = P[it[0].dataIndex]; return p.ven + ' · ' + p.gf + '-' + p.gc + ' (' + (p.res === 'W' ? 'ganó' : p.res === 'D' ? 'empató' : 'perdió') + ')' + (p.formacion ? ' · ' + p.formacion : ''); } } } } }
      });
      var el = document.getElementById(id + 'Lec');
      if (el) { var a = mm('area_f'), c = mm('area_c'), n = a.length; el.innerHTML = badge('DATO') + ' Puntos: verde ganó, gris empató, rojo perdió. Al cierre (últimos 5 con datos) generó ' + fmt(a[n - 1], 1) + ' remates de área por partido y concedió ' + fmt(c[n - 1], 1) + '. API-Football trae ' + P.length + ' de los 30 partidos de Liga con estadística (falta el 0-1 con Huachipato, que se suspendió y se terminó otro día).'; }
    }, 0);
    return card(id, 'Coquimbo partido a partido · remates dentro del área', 'Media móvil de 5 partidos: suaviza el ruido para ver la tendencia, como mirar el promedio de una semana en vez del día.', true);
  };

  B.formaciones = function () {
    var F = (APIF.coquimbo && APIF.coquimbo.formaciones) || []; if (!F.length) return '';
    var rows = F.map(function (f) { return '<tr><td>' + esc(f.formacion) + '</td><td>' + f.pj + '</td><td>' + fmt(f.ppj, 2) + '</td><td>' + fmt(f.gf, 2) + '</td><td>' + fmt(f.gc, 2) + '</td></tr>'; }).join('');
    return '<div class="apf-card"><h4>Resultado por formación inicial</h4><p class="q">Con qué dibujo arrancó Coquimbo y cuánto rindió. Liga 2026, alineaciones de API-Football.</p>' +
      '<div class="apf-sx"><table class="apf-tbl"><thead><tr><th>Formación</th><th>PJ</th><th>Pts/PJ</th><th>GF/PJ</th><th>GC/PJ</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
      '<div class="lec">' + badge('HIPÓTESIS') + ' Con 4-4-2 sacó más puntos por partido que con 4-2-3-1, pero son pocos partidos y depende del rival: es una pista, no una conclusión.</div></div>';
  };

  B.plantel = function () {
    var J = (APIF.coquimbo && APIF.coquimbo.jugadores) || []; if (!J.length) return '';
    var POS = { Goalkeeper: 'ARQ', Defender: 'DEF', Midfielder: 'VOL', Attacker: 'DEL' };
    var tid = 'apfPl' + (++uid), sid = tid + 'S';
    var base = [['jugador', 'Jugador'], ['pos', 'Línea'], ['min', 'Min']];
    var SETS = {
      'Uso': [['rol', 'Uso'], ['pj', 'PJ'], ['tit', 'Tit.'], ['ent', 'Entró'], ['sal', 'Salió']],
      'Ataque': [['g', 'G'], ['a', 'A'], ['rem90', 'Rem/90'], ['arco90', 'Al arco/90'], ['clave90', 'P. clave/90'], ['reg_int90', 'Regates/90'], ['reg_pct', '% regate'], ['pen_gol', 'Pen. gol'], ['pen_err', 'Pen. err.']],
      'Pase': [['pases90', 'Pases/90'], ['pase_pct', '% pase'], ['clave90', 'P. clave/90'], ['a', 'A']],
      'Defensa y duelos': [['def90', 'Acc. def/90'], ['duelos90', 'Duelos/90'], ['duelos_pct', '% duelos'], ['fr90', 'Faltas recib./90']],
      'Disciplina': [['fc90', 'Faltas com./90'], ['ta', 'Amarillas'], ['tr', 'Rojas'], ['pen_com', 'Pen. cometidos'], ['pen_gan', 'Pen. ganados']],
      'Arqueros': [['atajadas90', 'Atajadas/90'], ['gc90', 'Goles recib./90'], ['pase_pct', '% pase']],
      'Nota': [['nota', 'Nota API-Football']]
    };
    var state = { set: 'Uso', k: 'min', asc: false };
    var pctK = { pase_pct: 1, reg_pct: 1, duelos_pct: 1 }, int = { min: 1, pj: 1, tit: 1, ent: 1, sal: 1, g: 1, a: 1, ta: 1, tr: 1, pen_gol: 1, pen_err: 1, pen_com: 1, pen_gan: 1 };
    function val(j, k) { var v = j[k]; if (k === 'pos') return POS[v] || ''; if (v == null) return '—'; if (typeof v === 'string') return esc(v); if (pctK[k]) return v + '%'; return int[k] ? fmt(v) : fmt(v, 2); }
    function render() {
      var cols = base.concat(SETS[state.set]);
      var arr = J.filter(function (j) { return j.min >= 300 && (state.set !== 'Arqueros' || j.pos === 'Goalkeeper'); }).slice().sort(function (a, b) { var x = a[state.k], y = b[state.k]; if (x == null) return 1; if (y == null) return -1; return (typeof x === 'string' ? x.localeCompare(y) : x - y) * (state.asc ? 1 : -1); });
      var t = document.getElementById(tid); if (!t) return;
      t.innerHTML = '<thead><tr>' + cols.map(function (c) { return '<th tabindex="0" data-k="' + c[0] + '" aria-sort="' + (state.k === c[0] ? (state.asc ? 'ascending' : 'descending') : 'none') + '">' + c[1] + (state.k === c[0] ? (state.asc ? ' ▲' : ' ▼') : '') + '</th>'; }).join('') + '</tr></thead><tbody>' +
        arr.map(function (j) { return '<tr>' + cols.map(function (c) { return '<td>' + val(j, c[0]) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody>';
      [].forEach.call(t.querySelectorAll('th'), function (th) {
        function go() { var k = th.getAttribute('data-k'); if (state.k === k) state.asc = !state.asc; else { state.k = k; state.asc = false; } render(); }
        th.onclick = go; th.onkeydown = function (ev) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); go(); } };
      });
      var sg = document.getElementById(sid);
      if (sg) [].forEach.call(sg.querySelectorAll('button'), function (b) { b.classList.toggle('on', b.getAttribute('data-s') === state.set); b.setAttribute('aria-pressed', b.getAttribute('data-s') === state.set); });
      var nt = document.getElementById(tid + 'N');
      if (nt) nt.innerHTML = state.set === 'Nota' ? badge('INFERENCIA') + ' La nota de API-Football es un resumen automático: cambia mucho de partido a partido (r ≈ 0,22) y de un año a otro (r ≈ 0,25). Úsala como pista, nunca para decidir sola.'
        : state.set === 'Ataque' ? badge('INFERENCIA') + ' % de regate y penales tienen muestras chicas: lee los volúmenes por 90 (remates, pases clave, regates intentados) antes que los porcentajes.'
        : badge('DATO') + ' Volumen por 90 minutos y % de duelos son las cifras de API-Football que más se repiten de un año a otro (r ≈ 0,8–0,9). "Regateado" no se muestra porque API-Football no lo entrega en Chile.';
    }
    setTimeout(function () {
      render();
      var sg = document.getElementById(sid);
      if (sg) [].forEach.call(sg.querySelectorAll('button'), function (b) { b.onclick = function () { state.set = b.getAttribute('data-s'); if (!J[0].hasOwnProperty(state.k) || ['jugador', 'pos', 'min'].indexOf(state.k) < 0) { state.k = 'min'; state.asc = false; } render(); }; });
    }, 0);
    return '<div class="apf-card" style="grid-column:1/-1"><h4>Plantel de Coquimbo · todas las métricas por jugador</h4><p class="q">Jugadores con 300 minutos o más en la Liga 2026 (con menos, las cifras por 90 minutos engañan). Elige un grupo de métricas y haz clic en un encabezado para ordenar. ' +
      '<b>Uso</b>: indiscutido (titular en el 80 % de sus partidos y 75 minutos o más por partido), titular rotativo, revulsivo (la mitad o más de sus partidos entrando desde la banca) o marginal.</p>' +
      '<div class="apf-seg" id="' + sid + '" role="group" aria-label="Grupo de métricas">' + Object.keys(SETS).map(function (k) { return '<button type="button" data-s="' + k + '">' + k + '</button>'; }).join('') + '</div>' +
      '<div class="apf-sx"><table class="apf-tbl" id="' + tid + '"></table></div>' +
      '<div class="apf-note" id="' + tid + 'N"></div></div>';
  };

  B.reparto = function (sel) {
    var id = 'apfRe' + (++uid);
    var arr = APIF.equipos.slice().sort(function (a, b) { return a.top_ga_share - b.top_ga_share; });
    setTimeout(function () {
      chart(id, {
        type: 'bar',
        data: { labels: arr.map(function (e) { return e.equipo; }), datasets: [{ label: '% de G+A del jugador que más aporta', data: arr.map(function (e) { return e.top_ga_share; }), backgroundColor: arr.map(function (e) { return colorEq(e.equipo, sel); }) }] },
        options: { indexAxis: 'y', maintainAspectRatio: false, scales: { y: { ticks: { autoSkip: false, font: { size: 11 } } }, x: { beginAtZero: true, title: { display: true, text: '% de los goles + asistencias del equipo' } } },
          plugins: { tooltip: { callbacks: { afterLabel: function (c) { return arr[c.dataIndex].top_ga_jugador || ''; } } } } }
      });
      var e = eq(sel), el = document.getElementById(id + 'Lec');
      if (el && e) el.innerHTML = badge('DATO') + ' En ' + esc(sel) + ' el que más aporta (' + esc(e.top_ga_jugador) + ') concentra el <b>' + fmt(e.top_ga_share, 1) + '%</b> de los goles más asistencias (liga ' + fmt(APIF.liga.top_ga_share, 1) + '%). Banca: ' + e.ga_banca + ' G+A de suplentes (liga ' + fmt(APIF.liga.ga_banca, 1) + '). ' + badge('INFERENCIA') + ' Un ataque repartido es más difícil de anular marcando a un solo jugador.';
    }, 0);
    return card(id, 'Reparto del ataque', '¿Depende de una figura o reparte? Abajo, los más dependientes de un solo jugador.', 'xl');
  };

  B.tabla = function (sel) {
    var tid = 'apfTb' + (++uid);
    var cols = [['equipo', 'Equipo'], ['pj_stats', 'PJ*'], ['rem_f', 'Rem. a favor'], ['rem_c', 'Rem. en contra'], ['cuota_rem', '% cuota rem.'], ['arco_f', 'Al arco'], ['area_pct_f', '% área a favor'], ['area_pct_c', '% área en contra'], ['posesion', 'Posesión'], ['pase_pct', '% pase'], ['corn_f', 'Córners'], ['faltas', 'Faltas'], ['xi_pct', 'XI estable'], ['pts_perdidos_ganando', 'Pts perdidos ganando'], ['suerte', 'Pts vs esperados']];
    var state = { k: 'cuota_rem', asc: false };
    function render() {
      var arr = APIF.equipos.slice().sort(function (a, b) { var x = a[state.k], y = b[state.k]; if (x == null) return 1; if (y == null) return -1; return (typeof x === 'string' ? x.localeCompare(y) : x - y) * (state.asc ? 1 : -1); });
      var max = Math.max.apply(null, APIF.equipos.map(function (e) { return e.cuota_rem || 0; }));
      var t = document.getElementById(tid); if (!t) return;
      t.innerHTML = '<thead><tr>' + cols.map(function (c) { return '<th tabindex="0" data-k="' + c[0] + '" aria-sort="' + (state.k === c[0] ? (state.asc ? 'ascending' : 'descending') : 'none') + '">' + c[1] + (state.k === c[0] ? (state.asc ? ' ▲' : ' ▼') : '') + '</th>'; }).join('') + '</tr></thead><tbody>' +
        arr.map(function (e) {
          return '<tr class="' + (e.equipo === sel ? 'me' : '') + '"><td>' + esc(e.equipo) + '</td><td>' + e.pj_stats + '</td><td>' + fmt(e.rem_f, 1) + '</td><td>' + fmt(e.rem_c, 1) + '</td><td>' + fmt(e.cuota_rem, 1) + '%<span class="apf-bar" style="width:' + Math.round((e.cuota_rem || 0) / max * 40) + 'px"></span></td><td>' + fmt(e.arco_f, 1) + '</td><td>' + fmt(e.area_pct_f, 1) + '%</td><td>' + fmt(e.area_pct_c, 1) + '%</td><td>' + fmt(e.posesion, 1) + '%</td><td>' + fmt(e.pase_pct, 1) + '%</td><td>' + fmt(e.corn_f, 1) + '</td><td>' + fmt(e.faltas, 1) + '</td><td>' + fmt(e.xi_pct, 1) + '%</td><td>' + e.pts_perdidos_ganando + '</td><td>' + (e.suerte > 0 ? '+' : '') + fmt(e.suerte, 1) + '</td></tr>';
        }).join('') + '</tbody>';
      [].forEach.call(t.querySelectorAll('th'), function (th) {
        function go() { var k = th.getAttribute('data-k'); if (state.k === k) state.asc = !state.asc; else { state.k = k; state.asc = false; } render(); }
        th.onclick = go; th.onkeydown = function (ev) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); go(); } };
      });
    }
    setTimeout(render, 0);
    return '<div class="apf-card" style="grid-column:1/-1"><h4>Tabla de la liga · métricas de API-Football</h4><p class="q">Promedios por partido de la Liga 2026. Haz clic en un encabezado para ordenar. Ordenada por <b>cuota de remates</b>: de cada 100 remates del partido, cuántos son del equipo (sobre 50, domina el área rival más de lo que lo dominan).</p>' +
      '<div class="apf-sx"><table class="apf-tbl" id="' + tid + '"></table></div>' +
      '<div class="apf-note">*PJ con estadística de equipo en API-Football (algunos partidos vienen sin ella). <b>Pts vs esperados</b>: puntos reales menos los que "valía" su diferencia de gol (ajuste lineal con Chile 2025 y 2026). Se parece a la suerte en partidos cerrados y casi no se repite de un año a otro, así que avisa de una vuelta a la media, no de una virtud. ' + badge('DATO') + ' en las cifras, ' + badge('INFERENCIA') + ' en los puntos esperados.</div></div>';
  };


  function X() { return (APIF.coquimbo && APIF.coquimbo.extra) || null; }
  function cmp(v, liga, mejorAlto, d) {
    if (v == null || liga == null) return '';
    var dif = v - liga, ok = Math.abs(dif) < 0.05 ? null : ((dif > 0) === mejorAlto);
    return '<span class="' + (ok == null ? 'apf-eq' : ok ? 'apf-up' : 'apf-dn') + '">' + (ok == null ? '＝' : dif > 0 ? '▲' : '▼') + ' liga ' + fmt(liga, d == null ? 1 : d) + '</span>';
  }

  B.temporada = function () {
    var x = X(); if (!x) return '';
    var t = x.temporada, oc = x.origen_contra;
    function m(v, l, extra) { return '<div><b>' + v + '</b><span>' + l + '</span>' + (extra ? '<span>' + extra + '</span>' : '') + '</div>'; }
    return '<div class="apf-card" style="grid-column:1/-1"><h4>Temporada en cifras</h4><p class="q">Resumen de la Liga 2026 que entrega API-Football (' + t.pj + ' partidos con estadística de equipo). La flecha compara con el promedio de los 16 equipos.</p><div class="apf-mini">' +
      m(t.vallas_invictas.v, 'Vallas invictas', 'local ' + t.vallas_local.v + ' · visita ' + t.vallas_visita.v + ' · ' + cmp(t.vallas_invictas.v, t.vallas_invictas.liga, true)) +
      m(t.sin_marcar.v, 'Partidos sin marcar', cmp(t.sin_marcar.v, t.sin_marcar.liga, false)) +
      m(t.over25_favor.v, 'Partidos con 3+ goles propios', cmp(t.over25_favor.v, t.over25_favor.liga, true)) +
      m(t.over25_contra.v, 'Partidos con 3+ goles recibidos', cmp(t.over25_contra.v, t.over25_contra.liga, false)) +
      m(t.pen_convertidos.v + ' de ' + (t.pen_convertidos.v + t.pen_errados.v), 'Penales a favor convertidos') +
      m(oc.penal, 'Goles de penal recibidos', 'de ' + oc.total + ' goles en contra') +
      m(t.racha_victorias.v, 'Racha más larga de victorias', cmp(t.racha_victorias.v, t.racha_victorias.liga, true)) +
      m(t.racha_derrotas.v, 'Racha más larga de derrotas', cmp(t.racha_derrotas.v, t.racha_derrotas.liga, false)) +
      m(esc(t.biggest_wins_home || '—'), 'Mayor victoria de local') +
      m(esc(t.biggest_wins_away || '—'), 'Mayor victoria de visita (local-visita)') +
      m(esc(t.biggest_loses_away || '—'), 'Peor derrota de visita (local-visita)') +
      m(esc(t.biggest_loses_home || '—'), 'Peor derrota de local') +
      '</div><div class="lec">' + badge('DATO') + ' Marcadores escritos como local-visita, igual que en API-Football.</div></div>';
  };

  B.promedios = function () {
    var x = X(); if (!x) return '';
    var e = eq(COQ), L = APIF.liga;
    var filas = [
      { l: 'Remates', v: e.rem_f, liga: L.rem_f, r: rank('rem_f', COQ) },
      { l: 'Remates al arco', v: e.arco_f, liga: L.arco_f, r: rank('arco_f', COQ) },
      { l: 'Remates concedidos', v: e.rem_c, liga: null, r: rank('rem_c', COQ, true), menor: true },
      { l: 'Posesión (%)', v: e.posesion, liga: L.posesion, r: rank('posesion', COQ) }
    ].concat(x.promedios.map(function (p) { return { l: p.l, v: p.v, liga: p.liga, r: p.rank }; }));
    var menos = { 'Faltas cometidas': 1, 'Amarillas': 1, 'Rojas': 1, 'Remates concedidos': 1 };
    var rows = filas.map(function (f) {
      return '<tr><td>' + f.l + '</td><td>' + fmt(f.v, 1) + '</td><td>' + (f.liga == null ? '—' : fmt(f.liga, 1)) + '</td><td>' + (f.r ? f.r + 'º' : '—') + (menos[f.l] ? ' <span class="apf-src">(1º = menos)</span>' : '') + '</td></tr>';
    }).join('');
    return '<div class="apf-card"><h4>Promedios por partido · Coquimbo vs. liga</h4><p class="q">Todas las estadísticas de equipo que API-Football da por partido. El puesto ordena de mayor a menor entre los 16.</p>' +
      '<div class="apf-sx"><table class="apf-tbl"><thead><tr><th>Métrica</th><th>Coquimbo</th><th>Liga</th><th>Puesto</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
      '<div class="lec">' + badge('DATO') + ' Atajadas altas no siempre es bueno: también dicen que el rival llega al arco.</div></div>';
  };

  B.goleadores = function () {
    var x = X(); if (!x) return '';
    var og = x.origen_goles;
    var rows = x.goleadores.map(function (g) {
      return '<tr><td>' + esc(g.jugador) + '</td><td>' + g.goles + '</td><td>' + (g.penal || '') + '</td><td><div class="apf-tl" title="Minutos de sus goles">' +
        g.min.map(function (m) { return '<i style="left:' + Math.min(100, m / 95 * 100) + '%" title="' + m + '\''+'"></i>'; }).join('') + '</div></td></tr>';
    }).join('');
    var soc = x.sociedades.slice(0, 6).map(function (s) { return '<li>' + esc(s.da) + ' → ' + esc(s.recibe) + ' <b>' + s.n + '</b></li>'; }).join('');
    return '<div class="apf-card" style="grid-column:1/-1"><h4>Quién marca, cuándo y con quién</h4><p class="q">Goles de Liga según los eventos de cada partido. La barra va del minuto 0 al 90: cada punto es un gol.</p>' +
      '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px"><div class="apf-sx"><table class="apf-tbl"><thead><tr><th>Jugador</th><th>Goles</th><th>De penal</th><th style="text-align:left;min-width:180px">Minuto de cada gol (0 → 90)</th></tr></thead><tbody>' + rows + '</tbody></table></div><div>' +
      '<div class="lec">' + badge('DATO') + ' Origen: ' + og.jugada + ' en jugada, ' + og.penal + ' de penal y ' + og.autogol_rival + ' autogoles del rival; ' + og.con_asistencia + ' de los ' + og.total + ' llegaron con asistencia. Penales fallados: ' + x.pen_fallados + '.</div>' +
      '<h4 style="margin-top:12px;font-size:15px">Sociedades: quién asiste a quién</h4><ul style="margin:4px 0 0 18px;padding:0;font-size:12.5px;line-height:1.6">' + soc + '</ul></div></div></div>';
  };

  B.tarjetas = function () {
    var x = X(); if (!x) return '';
    var id = 'apfTj' + (++uid), t = x.temporada;
    var TR = ["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'", "90+'"];
    setTimeout(function () {
      chart(id, { type: 'bar', data: { labels: TR, datasets: [
        { label: 'Amarillas', data: t.amarillas_tramo, backgroundColor: T.marca },
        { label: 'Rojas', data: t.rojas_tramo, backgroundColor: T.neg },
        { type: 'line', label: 'Amarillas · promedio liga', data: t.amarillas_tramo_liga, borderColor: T.neutro, borderDash: [5, 4], pointRadius: 0 }
      ] }, options: { maintainAspectRatio: false, scales: { y: { beginAtZero: true } } } });
    }, 0);
    var MOT = { 'Foul': 'falta', 'Argument': 'protestar', 'Simulation': 'simulación', 'Violent conduct': 'conducta violenta', 'Professional foul last man': 'último hombre', 'Time wasting': 'hacer tiempo', 'Unsportsmanlike conduct': 'antideportiva', 'Dissent': 'desaprobación', 'Sin detalle': 'sin detalle' };
    var mot = Object.keys(x.motivos_tarjeta).map(function (k) { return (MOT[k] || k) + ' ' + x.motivos_tarjeta[k]; }).join(' · ');
    var rows = x.tarjetas.slice(0, 8).map(function (j) { return '<tr><td>' + esc(j.jugador) + '</td><td>' + j.am + '</td><td>' + j.ro + '</td></tr>'; }).join('');
    return '<div class="apf-card"><h4>Disciplina: cuándo y quién</h4><p class="q">Tarjetas por tramo del partido (dato de temporada) y los más amonestados (eventos).</p><div class="apf-cw"><canvas id="' + id + '"></canvas></div>' +
      '<div class="apf-sx" style="margin-top:8px"><table class="apf-tbl"><thead><tr><th>Jugador</th><th>Amarillas</th><th>Rojas</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
      '<div class="lec">' + badge('DATO') + ' Motivos: ' + esc(mot) + '. ' + badge('INFERENCIA') + ' Las faltas explican casi todas las tarjetas; las de protestar son las más fáciles de evitar.</div></div>';
  };

  B.cambios = function () {
    var x = X(); if (!x) return '';
    var c = x.cambios, b = x.banca;
    var l1 = c.mas_sustituidos.map(function (j) { return esc(j.jugador) + ' (' + j.n + ')'; }).join(', ');
    var l2 = c.mas_ingresos.map(function (j) { return esc(j.jugador) + ' (' + j.n + ')'; }).join(', ');
    return '<div class="apf-card"><h4>Cambios y banca</h4><p class="q">Cómo y cuándo mueve el banco el cuerpo técnico. En los eventos de API-Football, en cada cambio "jugador" es el que sale y "asistencia" el que entra.</p><div class="apf-mini">' +
      '<div><b>' + fmt(c.primer_cambio_min) + '\'</b><span>Minuto medio del primer cambio</span><span>' + cmp(c.primer_cambio_min, c.primer_cambio_liga, false, 0) + '</span></div>' +
      '<div><b>' + fmt(c.por_partido, 1) + '</b><span>Cambios por partido</span><span>' + cmp(c.por_partido, c.por_partido_liga, true) + '</span></div>' +
      '<div><b>' + c.antes_60 + '</b><span>Cambios antes del 60\' (de ' + c.total + ')</span></div>' +
      '<div><b>' + b.goles + ' + ' + b.asist + '</b><span>Goles + asistencias de los que entraron</span><span>en ' + fmt(b.min) + ' minutos</span></div>' +
      '</div><div class="lec">' + badge('DATO') + ' Más veces reemplazados: ' + l1 + '. Más veces ingresados: ' + l2 + '.</div></div>';
  };

  B.minutos = function () {
    var x = X(); if (!x) return '';
    var M = x.minutos;
    var head = '<tr><th></th>' + M.partidos.map(function (p) { return '<th class="r">' + esc(p) + '</th>'; }).join('') + '</tr>';
    var rows = M.filas.map(function (f) {
      return '<tr><td class="n">' + esc(f.jugador) + '</td>' + f.m.map(function (v, i) {
        if (v == null) return '<td style="background:rgba(255,255,255,.03)"></td>';
        var a = 0.18 + 0.82 * Math.min(1, v / 90), tit = f.t[i];
        return '<td title="' + v + '\' ' + (tit ? 'titular' : 'entró') + '" style="background:' + (tit ? 'rgba(43,179,168,' + a + ')' : 'rgba(255,210,31,' + a + ')') + ';color:#0d131a">' + v + '</td>';
      }).join('') + '</tr>';
    }).join('');
    return '<div class="apf-card" style="grid-column:1/-1"><h4>Minutos por partido · quién jugó cada fecha</h4><p class="q">Cada fila es un jugador y cada columna un partido de Liga. <span style="color:#3fd0c4">Teal</span> = titular, <span style="color:#ffd21f">dorado</span> = entró desde la banca; más intenso = más minutos. Vacío = no jugó.</p>' +
      '<div class="apf-sx"><table class="apf-hm" style="border-collapse:collapse">' + head + rows + '</table></div>' +
      '<div class="lec">' + badge('DATO') + ' Sirve para ver rotaciones, lesiones o sanciones y cuándo se consolidó un once.</div></div>';
  };

  B.comparativa = function () {
    var C = APIF.coquimbo && APIF.coquimbo.comparativa; if (!C) return '';
    var menos = { gc_pj: 1, rem_c: 1, area_pct_c: 1, faltas: 1, amarillas: 1, pts_perdidos_ganando: 1 };
    var rows = C.filas.map(function (f) {
      var d = (f.a == null || f.b == null) ? null : f.b - f.a, ok = d == null || Math.abs(d) < 0.005 ? null : ((d > 0) !== !!menos[f.k]);
      return '<tr><td>' + f.l + '</td><td>' + fmt(f.a, 2) + '</td><td>' + fmt(f.b, 2) + '</td><td class="' + (ok == null ? 'apf-eq' : ok ? 'apf-up' : 'apf-dn') + '">' + (d == null ? '—' : (d > 0 ? '▲ +' : '▼ ') + fmt(d, 2)) + '</td></tr>';
    }).join('');
    return '<div class="apf-card"><h4>' + C.anios[0] + ' vs. ' + C.anios[1] + ' · mismo cálculo</h4><p class="q">Coquimbo en la Liga de ' + C.anios[0] + ' (campeón) y de ' + C.anios[1] + ', con las mismas fórmulas. Verde = mejoró, rojo = empeoró.</p>' +
      '<div class="apf-sx"><table class="apf-tbl"><thead><tr><th>Métrica</th><th>' + C.anios[0] + '</th><th>' + C.anios[1] + '</th><th>Cambio</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
      '<div class="lec">' + badge('DATO') + ' ' + badge('INFERENCIA') + ' El ataque se mantuvo; lo que cambió fue la defensa: más remates concedidos, más tiros rivales desde el área, más puntos perdidos estando arriba y menos estabilidad del once.</div></div>';
  };

  B.tablas = function () {
    var a = B.comparativa(), b = B.promedios(); if (!a && !b) return '';
    return '<div style="grid-column:1/-1;min-width:0"><div class="apf-grid" style="grid-template-columns:repeat(auto-fit,minmax(380px,1fr))">' + a + b + '</div></div>';
  };

  B.partidosTabla = function () {
    var P = (APIF.coquimbo && APIF.coquimbo.partidos) || []; if (!P.length) return '';
    var cols = [['Fecha', function (p) { return p.fecha.slice(8, 10) + '-' + p.fecha.slice(5, 7); }], ['Rival', function (p) { return esc(p.rival) + ' (' + p.ven + ')'; }],
      ['Res.', function (p) { return '<b style="color:' + (p.res === 'W' ? '#38d98a' : p.res === 'D' ? '#aab8c4' : '#ff8a6b') + '">' + p.gf + '-' + p.gc + '</b>'; }],
      ['Form.', function (p) { return p.formacion || '—'; }], ['Pos.%', function (p) { return fmt(p.posesion); }], ['Rem.', function (p) { return fmt(p.rem_f) + '-' + fmt(p.rem_c); }],
      ['Al arco', function (p) { return fmt(p.arco_f) + '-' + fmt(p.arco_c); }], ['En área', function (p) { return fmt(p.area_f) + '-' + fmt(p.area_c); }],
      ['Pases', function (p) { return fmt(p.pases); }], ['% pase', function (p) { return p.pase_pct == null ? '—' : p.pase_pct + '%'; }], ['Córners', function (p) { return fmt(p.corners); }],
      ['Faltas', function (p) { return fmt(p.faltas); }], ['TA', function (p) { return fmt(p.amarillas); }], ['TR', function (p) { return p.rojas ? p.rojas : '—'; }],
      ['Atajadas', function (p) { return fmt(p.atajadas); }], ['xG', function (p) { return p.xg == null ? '<span class="apf-src">s/d</span>' : fmt(p.xg, 2); }]];
    var rows = P.map(function (p) { return '<tr>' + cols.map(function (c) { return '<td>' + c[1](p) + '</td>'; }).join('') + '</tr>'; }).join('');
    return '<div class="apf-card" style="grid-column:1/-1"><h4>Partido a partido · todas las estadísticas de equipo</h4><p class="q">Pares "a favor-en contra". (L) local, (V) visita. El xG de API-Football solo viene en algunos partidos (s/d = sin dato); el xG de referencia sigue siendo el de Wyscout.</p>' +
      '<div class="apf-sx"><table class="apf-tbl"><thead><tr>' + cols.map(function (c) { return '<th>' + c[0] + '</th>'; }).join('') + '</tr></thead><tbody>' + rows + '</tbody></table></div></div>';
  };

  // ---------- montaje ----------
  function montar(contenedor, opts) {
    var el = typeof contenedor === 'string' ? document.querySelector(contenedor) : contenedor;
    if (!el) return;
    if (!OK) { el.innerHTML = '<p class="apf-src">No se cargaron los datos de API-Football en esta página.</p>'; return; }
    injectCss();
    opts = opts || {};
    var sel = opts.equipo || COQ, bloques = opts.bloques || ['kpis', 'tramos', 'ventajas', 'calidad', 'localia'];
    var m = APIF.meta;
    var head = opts.sinCabecera ? '' : '<div class="apf-head">' + badge('DATO') + '<span class="apf-src">Fuente: ' + esc(m.fuente) + ' · temporada ' + m.temporada + ' · ' + m.partidos + ' partidos de fase regular · generado ' + esc(m.generado) + '. El xG de API-Football viene incompleto en Chile: xG y PPDA siguen saliendo de Wyscout.</span></div>';
    var kp = bloques.indexOf('kpis') >= 0 ? B.kpis(sel) : '';
    var resto = bloques.filter(function (b) { return b !== 'kpis' && B[b]; }).map(function (b) { try { return B[b](sel); } catch (e) { console.error('[APFUI]', b, e); return ''; } }).join('');
    el.classList.add('apf');
    el.innerHTML = head + kp + '<div class="apf-grid">' + resto + '</div>';
  }

  window.APFUI = { montar: montar, equipos: function () { return OK ? APIF.equipos.map(function (e) { return e.equipo; }) : []; }, ok: OK };
})();
