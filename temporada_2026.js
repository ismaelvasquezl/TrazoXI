/* =========================================================================
   TEMPORADA 2026 · CIERRE Y PRÓXIMOS COMPROMISOS (editable a mano)
   -------------------------------------------------------------------------
   - tabla: tabla final de Primera División 2026 (CFDB, 30 fechas, consultada 15-12-2026).
   - titulos / copas: resultados verificados en CFDB y en campeonatochileno.cl.
   - proximos: compromisos confirmados. Si aún no hay rival o fecha, se dice.
   Al confirmarse un rival o una fecha, edita "proximos" y la portada se actualiza sola.
   ========================================================================= */
const TEMPORADA = {
  actualizado: "2026-12-15",
  fuente_tabla: "CFDB · Primera División 2026, tabla final (30 fechas)",
  tabla: [
    { pos: 1,  equipo: "Colo-Colo",         pj: 30, g: 20, e: 5,  p: 5,  gf: 64, gc: 33, pts: 65 },
    { pos: 2,  equipo: "U. de Chile",       pj: 30, g: 17, e: 6,  p: 7,  gf: 53, gc: 24, pts: 57 },
    { pos: 3,  equipo: "U. Católica",       pj: 30, g: 17, e: 4,  p: 9,  gf: 61, gc: 41, pts: 55 },
    { pos: 4,  equipo: "Everton",           pj: 30, g: 12, e: 8,  p: 10, gf: 49, gc: 39, pts: 44 },
    { pos: 5,  equipo: "Coquimbo Unido",    pj: 30, g: 13, e: 5,  p: 12, gf: 45, gc: 40, pts: 44 },
    { pos: 6,  equipo: "D. Limache",        pj: 30, g: 13, e: 4,  p: 13, gf: 51, gc: 45, pts: 43 },
    { pos: 7,  equipo: "La Serena",         pj: 30, g: 10, e: 12, p: 8,  gf: 44, gc: 45, pts: 42 },
    { pos: 8,  equipo: "Ñublense",          pj: 30, g: 11, e: 9,  p: 10, gf: 37, gc: 44, pts: 42 },
    { pos: 9,  equipo: "D. Concepción",     pj: 30, g: 11, e: 6,  p: 13, gf: 31, gc: 36, pts: 39 },
    { pos: 10, equipo: "Palestino",         pj: 30, g: 11, e: 5,  p: 14, gf: 40, gc: 44, pts: 38 },
    { pos: 11, equipo: "Huachipato",        pj: 30, g: 10, e: 8,  p: 12, gf: 37, gc: 44, pts: 38 },
    { pos: 12, equipo: "O'Higgins",         pj: 30, g: 10, e: 5,  p: 15, gf: 36, gc: 46, pts: 35 },
    { pos: 13, equipo: "Audax Italiano",    pj: 30, g: 8,  e: 10, p: 12, gf: 32, gc: 40, pts: 34 },
    { pos: 14, equipo: "Cobresal",          pj: 30, g: 9,  e: 6,  p: 15, gf: 43, gc: 54, pts: 33 },
    { pos: 15, equipo: "U. La Calera",      pj: 30, g: 9,  e: 6,  p: 15, gf: 28, gc: 44, pts: 33 },
    { pos: 16, equipo: "U. de Concepción",  pj: 30, g: 7,  e: 5,  p: 18, gf: 25, gc: 57, pts: 26 }
  ],
  titulos: [
    { comp: "Copa de la Liga 2026", logro: "CAMPEÓN", detalle: "Final: Coquimbo Unido 3-0 O'Higgins (sáb 14-11, Santa Laura). Riveros (2) y Vadalá. Primer campeón de la Copa de la Liga.", fuente: "CFDB fixture 144527 · campeonatochileno.cl" }
  ],
  copas: [
    { comp: "Copa Chile 2026", fase: "Semifinal", detalle: "Eliminado por U. de Chile: 0-2 (local, 3-12) y 0-3 (visita, 10-12).", fuente: "CFDB" }
  ],
  // Próximos compromisos. fecha = null cuando aún no está definida.
  proximos: [
    { fecha: "2026-12-17", hora: "12:00", comp: "Libertadores 2027", que: "Sorteo de la fase previa", rival: null,
      detalle: "Coquimbo entra como Chile 3 (premio por ganar la Copa de la Liga). La fase previa se juega desde febrero de 2027, ida y vuelta.",
      fuente: "alairelibre.cl / Conmebol" },
    { fecha: null, hora: null, comp: "Supercopa 2027", que: "Cuadrangular a partido único", rival: null,
      detalle: "Clasificados: Colo-Colo (campeón de Liga), Coquimbo (Copa de la Liga) y U. de Chile; el cuarto depende de la final de Copa Chile. Fecha y cruces por definir.",
      fuente: "campeonatochileno.cl / redgol.cl" }
  ]
};
