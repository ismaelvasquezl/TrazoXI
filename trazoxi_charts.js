/* ===================================================================
   TrazoXI · Tema común para gráficos Chart.js
   Cargar JUSTO DESPUÉS de chart.umd.min.js y antes de crear gráficos:
     <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
     <script src="trazoxi_charts.js"></script>

   Qué hace (sin tocar los datos ni los colores que cada página elige):
   - Tipografía Inter / Barlow Condensed, texto apagado y rejilla casi invisible.
   - Tooltip oscuro legible: valor destacado, marcas de serie, más relleno.
   - Barras con esquinas de 4px y grosor máximo; líneas de 2px con puntos
     que crecen al pasar el cursor; zonas de clic más grandes que la marca.
   - Línea vertical guía (crosshair) en gráficos de línea al pasar el cursor.
   - Leyendas con marcador redondeado; se ocultan solas si hay una sola serie.
   - Respeta "reducir movimiento" del sistema (sin animaciones).
   - Accesibilidad: cada <canvas> recibe role="img" y una descripción.
   Si algo falla aquí, los gráficos siguen funcionando con el estilo de Chart.js.
   =================================================================== */
(function () {
  'use strict';
  if (!window.Chart || window.__TRAZO_CHARTS) return;
  window.__TRAZO_CHARTS = true;
  var C = window.Chart, D = C.defaults;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var T = window.TrazoCharts = {
    // paleta validada (contraste ≥3:1 y separación para daltonismo sobre #151b22)
    marca: '#ffd21f', pos: '#2bb3a8', neg: '#f0704f', extra: '#8f7dff',
    neutro: 'rgba(170,184,196,.55)', texto: '#aab8c4', fuerte: '#f4f7fa',
    rejilla: 'rgba(255,255,255,.06)', fuente: "Inter,'Segoe UI',system-ui,sans-serif",
    titulo: "'Barlow Condensed','Oswald',Inter,sans-serif"
  };
  try {
    D.font.family = T.fuente;
    D.font.size = 12;
    D.color = T.texto;
    D.borderColor = T.rejilla;
    D.maintainAspectRatio = D.maintainAspectRatio; // sin cambios: cada página decide
    D.layout = D.layout || {};
    D.layout.padding = 4;
    D.animation = reduce ? false : { duration: 380, easing: 'easeOutQuart' };
    if (D.transitions && D.transitions.active) D.transitions.active.animation = { duration: reduce ? 0 : 150 };

    // ejes: sin borde, rejilla tenue, ticks con aire
    var esc = D.scale;
    esc.grid.color = T.rejilla;
    esc.grid.tickColor = 'transparent';
    esc.border = esc.border || {};
    esc.border.display = false;
    esc.ticks.padding = 6;
    esc.ticks.color = T.texto;

    // marcas
    var el = D.elements;
    el.bar.borderRadius = 4;
    el.bar.borderSkipped = 'start';
    el.line.borderWidth = 2;
    el.line.tension = 0.25;
    el.line.borderCapStyle = 'round';
    el.point.radius = 2.5;
    el.point.hoverRadius = 6;
    el.point.hitRadius = 12;
    el.point.borderWidth = 0;
    el.point.hoverBorderWidth = 2;
    el.point.hoverBorderColor = '#151b22';
    el.arc.borderWidth = 2;
    el.arc.borderColor = '#151b22';
    D.datasets.bar.maxBarThickness = 64;
    D.datasets.bar.categoryPercentage = 0.78;
    D.datasets.bar.barPercentage = 0.86;

    // leyenda
    var lg = D.plugins.legend;
    lg.labels.usePointStyle = true;
    lg.labels.pointStyle = 'rectRounded';
    lg.labels.boxWidth = 10;
    lg.labels.boxHeight = 10;
    lg.labels.padding = 14;
    lg.labels.color = T.texto;

    // tooltip
    var tt = D.plugins.tooltip;
    tt.backgroundColor = 'rgba(11,16,21,.96)';
    tt.borderColor = 'rgba(255,255,255,.14)';
    tt.borderWidth = 1;
    tt.padding = { x: 12, y: 10 };
    tt.cornerRadius = 10;
    tt.caretSize = 6;
    tt.titleColor = T.fuerte;
    tt.titleFont = { family: T.titulo, size: 15, weight: '700' };
    tt.titleMarginBottom = 6;
    tt.bodyColor = '#dfe6ec';
    tt.bodyFont = { family: T.fuente, size: 12.5 };
    tt.bodySpacing = 5;
    tt.footerColor = T.texto;
    tt.usePointStyle = true;
    tt.boxPadding = 5;
    tt.displayColors = true;
  } catch (e) { if (window.console) console.warn('trazoxi_charts: defaults', e); }

  // línea: el tooltip sigue al eje X (no hay que acertarle a la línea); la página puede cambiarlo
  try { C.overrides.line.interaction = { mode: 'index', intersect: false }; } catch (e) {}

  // ---- plugin: ajustes por gráfico (sin pisar lo que la página fijó a mano)
  var tema = {
    id: 'trazoxiTema',
    beforeUpdate: function (chart) {
      try {
        // una sola serie (y la página no pidió leyenda): la leyenda sobra, el título del panel ya la nombra
        var cfg = chart.config, uo = (cfg && cfg._config && cfg._config.options) || {};
        var sets = (cfg.data && cfg.data.datasets) || [], tipo = cfg.type;
        var pedida = uo.plugins && uo.plugins.legend && uo.plugins.legend.display !== undefined;
        if (!pedida && sets.length === 1 && ['doughnut', 'pie', 'polarArea'].indexOf(tipo) < 0 &&
            chart.options.plugins && chart.options.plugins.legend) chart.options.plugins.legend.display = false;
      } catch (e) {}
    },
    beforeInit: function (chart) {
      try {
        var o = chart.options || {}, cfg = chart.config || {};
        var tipo = cfg.type, sets = (cfg.data && cfg.data.datasets) || [];
        // accesibilidad del canvas
        var cv = chart.canvas;
        if (cv && !cv.getAttribute('role')) {
          cv.setAttribute('role', 'img');
          if (!cv.getAttribute('aria-label')) {
            var h = cv.closest && cv.closest('section,article,.card,.panel,div');
            var tit = h && h.querySelector && h.querySelector('h2,h3,h4,.card-title,.ttl');
            var nombres = sets.map(function (s) { return s.label; }).filter(Boolean).join(', ');
            cv.setAttribute('aria-label', 'Gráfico' + (tit ? ': ' + tit.textContent.trim() : '') + (nombres ? '. Series: ' + nombres : ''));
          }
        }
      } catch (e) {}
    },
    // crosshair: línea guía vertical en gráficos de línea
    afterDatasetsDraw: function (chart) {
      try {
        if (chart.config.type !== 'line') return;
        var act = chart.tooltip && chart.tooltip.getActiveElements && chart.tooltip.getActiveElements();
        if (!act || !act.length) return;
        var x = act[0].element.x, a = chart.chartArea, ctx = chart.ctx;
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(x, a.top);
        ctx.lineTo(x, a.bottom);
        ctx.lineWidth = 1;
        ctx.strokeStyle = 'rgba(255,255,255,.28)';
        ctx.setLineDash([3, 3]);
        ctx.stroke();
        ctx.restore();
      } catch (e) {}
    }
  };
  try { C.register(tema); } catch (e) {}
})();
