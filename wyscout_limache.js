// Deportes Limache — lectura del PRÓXIMO RIVAL (liga, fecha 29 · sáb 29-11, Estadio Sánchez Rumoroso, LOCAL).
// 5 informes Hudl Wyscout «Informe Partido»: Limache 2-0 Audax (L,W) · Limache 1-2 La Serena (L,L) · Limache 2-2 Palestino (L,D) · U.Concepción 0-1 Limache (V,W) · U.Católica 3-0 Limache (V,L).
// Etiquetas: [DATO Wyscout] evento 5 partidos · [DATO CFDB] oficial · [INFERENCIA] lectura táctica · [HIPÓTESIS] a confirmar.
// NO editar a mano salvo al cargar nuevos informes. Se monta sobre WYSCOUT (wyscout.js debe cargarse antes).
(function(){
if (typeof WYSCOUT === 'undefined') return;

WYSCOUT.equipos["Deportes Limache"] = {
  dt: "—",
  formacionBase: "4-4-2 / 4-2-3-1 directo; no es equipo de posesión (46% de media). Dos puntas de referencia (Castro, Sosa).",
  nPartidos: 5,
  informe: "5 «Informe Partido» Wyscout (Audax, La Serena, Palestino, U. Concepción, U. Católica) con xG, posesión, PPDA, duelos, centros [DATO Wyscout]. Complementado con CFDB (6º, 1,88 GF/PJ, 1,54 GC/PJ).",
  resumen: "EQUIPO DE ATAQUE DIRECTO Y DEFENSA MUY FRÁGIL — el rival que MÁS concede de los que hemos leído. En los 5 informes genera 1,42 xG por partido pero CONCEDE 2,20 xGA: una diferencia negativa grande que lo deja siempre expuesto. Gana por EFICACIA, no por control: venció 2-0 a Audax siendo superado en xG (1,56 vs 1,87) y robó un 1-0 a U. de Concepción siendo APLASTADO en el juego (1,25 vs 3,30 xG). Cuando el rival aprieta de verdad, lo golean (0-3 en U. Católica con 0,21 xG). No domina el balón (46% de posesión media) ni el duelo (gana ~45%), y es MUY DÉBIL EN EL JUEGO AÉREO (~36% de aéreos ganados) — su gran agujero. Su producción de gol depende casi por completo de sus dos referencias: Diego Castro (13 goles en la temporada, 3º de la liga) y Gonzalo Sosa (8). Es, en síntesis, un rival que concede mucho y define bien: peligroso si le regalamos transiciones, pero muy atacable si somos serios atrás y clínicos arriba — sobre todo por aire y balón parado.",
  hallazgoClave: "Limache es el reverso de un equipo sólido: CREA POCO-MEDIO y CONCEDE MUCHÍSIMO (2,20 xGA), y encima pierde el duelo y el juego aéreo. Para Coquimbo es el escenario para imponer su pegada: atacar su defensa frágil por AIRE y BALÓN PARADO (su punto más débil, 36% de aéreos), ser clínicos (ellos conceden ocasiones claras) y, a la vez, NO relajarse atrás — porque Castro y Sosa son finalizadores eficaces que ya ganaron partidos siendo muy superados. El plan: dominar sin exponerse, castigar su fragilidad aérea y cuidar la transición de sus dos puntas.",
  partidos: [
    { j: 25, fecha: "2026-10-18", rival: "Audax Italiano", loc: "L", gf: 2, ga: 0, xi: null, xg: 1.56, xgRival: 1.87, pos: 42, ppda: 26.8, duelos: 45, golesContra: [] },
    { j: 26, fecha: "2026-10-25", rival: "La Serena",      loc: "L", gf: 1, ga: 2, xi: null, xg: 2.84, xgRival: 1.60, pos: 50, ppda: 12.2, duelos: 48, golesContra: ["46' D. Rubio","67' J. Vargas"] },
    { j: 27, fecha: "2026-11-02", rival: "Palestino",      loc: "L", gf: 2, ga: 2, xi: null, xg: 1.26, xgRival: 1.30, pos: 48, ppda: 15.2, duelos: 43, golesContra: ["53' S. Gallegos","73' R. Fernández"] },
    { j: 23, fecha: "2026-09-27", rival: "U. Concepción",  loc: "V", gf: 1, ga: 0, xi: null, xg: 1.25, xgRival: 3.30, pos: 38, ppda: 9.7,  duelos: 47, golesContra: [] },
    { j: 24, fecha: "2026-10-04", rival: "U. Católica",    loc: "V", gf: 0, ga: 3, xi: null, xg: 0.21, xgRival: 2.92, pos: 52, ppda: 10.4, duelos: 43, golesContra: ["23' F. Zampedri","31' T. Asta-Buruaga","45+4' F. Zampedri"] }
  ],
  desarrollo: {
    nota: "Goles por tramo de 15' de los 5 informes [DATO Wyscout] + timing de los goleadores. Dirección: concede en oleadas a lo largo del partido; sus goles dependen de Castro y Sosa.",
    porTiempo: [],
    resumenTiempo: "No hay un patrón de 'arranque fuerte' o 'desinfle' claro: Limache no controla el partido, vive de rachas de eficacia. Donde sí hay señal es en su FRAGILIDAD sostenida: concede ocasiones de alto valor en todos los tramos (2,20 xGA de media), con dos goleadas en contra (0-3 y los dos goles de Serena y Palestino) cuando el rival es serio.",
    golesFavor:   { "0-15":1, "16-30":1, "31-45":1, "46-60":2, "61-75":0, "76-90":1 },
    golesContra:  { "0-15":0, "16-30":1, "31-45":2, "46-60":2, "61-75":2, "76-90":0 },
    golesNota: "[DATO Wyscout] A FAVOR (6 goles): repartidos, con pico en 46-60' (Castro 53', Sosa 55') — aparecen tras el descanso. Los marcan sus dos referencias (Castro 13, Sosa 8 en la temporada). EN CONTRA (7 goles): concede a lo largo de todo el partido, con acumulación en el cierre del 1T (31-45', 2) y en todo el 2º tiempo (46-75', 4). No se cierra: su defensa es una grieta permanente.",
    insightDesarrollo: "[INFERENCIA] Guion esperable: Limache no tendrá el balón (46% de media, menos aún de visita) y buscará el golpe directo a Castro/Sosa y la segunda pelota. Su defensa concederá ocasiones si insistimos — sobre todo por aire. Plan: paciencia y pegada; su mejor momento ofensivo es el 46-60', ahí máxima concentración."
  },
  redPases: {
    carriles: { izq: 34, centro: 40, der: 26 },
    carrilesNota: "[INFERENCIA] Juego directo hacia las dos puntas; no construye con posesión (46%). El balón llega rápido a Castro y Sosa.",
    enlaceTop: "Diego Castro (13 goles, 3º de la liga) y Gonzalo Sosa (8) concentran la producción de gol. [DATO CFDB + Wyscout: Castro marcó vs Serena y U.Concepción; Sosa doblete vs Palestino]",
    centralidad: [
      { n: "D. Castro", d: 19, c: 24 }, { n: "G. Sosa", d: 9, c: 22 }, { n: "C. Meneses", d: 16, c: 18 },
      { n: "I. Fuentes", d: 6, c: 17 }, { n: "B. Aguirre", d: 2, c: 16 }, { n: "J. Rojas", d: 11, c: 16 },
      { n: "A. Parot", d: 24, c: 15 }, { n: "T. Galletto", d: 27, c: 14 }, { n: "D. Escobar (GK)", d: 33, c: 9 }
    ],
    centralidadNota: "[INFERENCIA] Estimada por rol, minutos y goles. Castro y Sosa son los nodos; el resto alimenta el juego directo hacia ellos."
  },
  // perdProp = balones perdidos en PROPIA MITAD por partido (promedio Hudl de la muestra) — métrica de dónde se les puede robar [DATO Wyscout]
  jugadores: [
    { n: "Diego Castro", d: 19, rol: "Delantero · goleador (3º de la liga)", perdProp: 13.8, metr: "[DATO] 13 goles en la temporada; marcó vs La Serena (53') y el 1-0 ganador en U. de Concepción (18'). Finalizador eficaz que convierte lo poco que le llega. MARCA DE REFERENCIA obligatoria. Pierde mucho en campo propio (13,8/partido): si baja a recibir, es una zona de robo." },
    { n: "Gonzalo Sosa", d: 9, rol: "Delantero/segunda punta · goleador", perdProp: 11.4, metr: "[DATO] 8 goles; DOBLETE vs Palestino (45+3', 55'). Aparece en el área y define; la otra vía de gol. Vigilarlo en el cierre del 1T y en el 46-60'." },
    { n: "Cristián Meneses", d: 16, rol: "Mediocampo / enlace", perdProp: 13.1, metr: "[DATO] El que más toca en el medio, pero PIERDE MUCHO EN PROPIA MITAD (13,1/partido): objetivo de presión — robarle a él activa nuestra transición en zona peligrosa." },
    { n: "Benjamín Aguirre", d: 2, rol: "Zaga / llegada de ABP", perdProp: 9.0, metr: "[DATO] Gol vs Audax (15'). Aporta en balón parado ofensivo; también es parte de una defensa que concede mucho." },
    { n: "M. Arturia", d: 26, rol: "Revulsivo", perdProp: 4.4, metr: "[DATO] Gol al 90+9' vs Audax entrando desde el banco: amenaza de cierre." },
    { n: "Dylan Escobar", d: 33, rol: "Arquero", perdProp: 11.2, metr: "[INFERENCIA] Muy exigido (2,20 xGA de media delante suyo): su equipo le genera mucho trabajo. Probarlo con volumen de remate y centros." },
    { n: "I. Fuentes / A. Parot / J. Rojas", d: 6, rol: "Mediocampo y zaga / salida", perdProp: 9.8, metr: "[INFERENCIA] Sostienen el juego directo hacia las puntas; no son un bloque de control (46% de posesión). Salida imprecisa: presión alta rentable." }
  ],
  bajas: [
    "[HIPÓTESIS] Sin parte médico confirmado al cierre de esta lectura. Actualizar con la convocatoria de Limache de la fecha 29.",
    "[INFERENCIA] Cualquier ausencia de Castro o Sosa reduce drásticamente su producción de gol: dependen casi por completo de sus dos referencias."
  ],
  fortalezas: [
    "Eficacia de sus referencias: Castro (13) y Sosa (8) convierten lo poco que les llega — ganó 2 partidos siendo superado en xG.",
    "Golpe directo y segunda pelota: no necesita el balón para hacer daño (ganó con 42% y con 38% de posesión).",
    "Amenaza en el tramo 46-60' (sus dos goles de Castro y Sosa aparecen ahí) y en el cierre con revulsivos (Arturia 90+9').",
    "Competitividad para robar partidos: el 1-0 a U. de Concepción siendo superado 1,25-3,30 en xG lo retrata."
  ],
  vulnerabilidades: [
    "CONCEDE MUCHÍSIMO: 2,20 xGA de media, la peor cobertura defensiva de los rivales leídos. Regala ocasiones claras.",
    "MUY DÉBIL EN EL AÉREO: ~36% de duelos aéreos ganados — su mayor agujero ante centros, córners y balón largo.",
    "Pierde el duelo en general (~45%): no domina el choque ni el balón dividido.",
    "Frágil cuando el rival es serio: 0-3 en U. Católica (0,21 xG) y dos goles encajados ante Serena y Palestino.",
    "No controla el balón (46%): si le quitamos las transiciones a sus puntas, su juego se apaga.",
    "Dependencia total de Castro y Sosa: sin su eficacia, no genera volumen de ocasiones."
  ],
  recomendaciones: [
    "ATACAR POR AIRE Y BALÓN PARADO: su punto más débil es el aéreo (36%). Cargar el área con Pratto (188), Pons (186) y Gazzolo; córners y centros al segundo palo son oro.",
    "SER CLÍNICOS: concede 2,20 xGA — la primera clara hay que convertirla. Insistir en el remate dentro del área.",
    "MARCA DE REFERENCIA sobre Castro (9) y vigilancia de Sosa (11): son el 100% de su amenaza. Que reciban de espaldas y sin espacio.",
    "NO REGALAR TRANSICIONES: su única forma de ganar es el golpe directo a sus puntas. Orden tras pérdida y cobertura de la espalda de los carrileros.",
    "DOMINAR SIN EXPONERSE: podemos tener el balón sin complejos (ellos no lo quieren), pero con equilibrio: Cordero/Camargo tapando el centro ante el contragolpe.",
    "MÁXIMA CONCENTRACIÓN 46-60': es su ventana de gol (Castro y Sosa aparecen ahí). No conceder en ese tramo.",
    "GANAR EL DUELO: ellos lo pierden (~45%); intensidad en la disputa y en la segunda pelota para sostener el dominio."
  ],
  insights: [
    { t: "Concede muchísimo: la defensa más frágil que enfrentamos", nivel: "ALTA", capa: "desprotegidas",
      evidencia: "[DATO] 2,20 xGA de media en los 5 informes (vs 1,42 xGF). Recibió 3 en U. Católica y 2 ante Serena y Palestino; U. de Concepción le generó 3,30 xG.",
      interpretacion: "[INFERENCIA] Su defensa regala ocasiones de alto valor con regularidad; no se cierra en ningún tramo.",
      riesgo: "OPORTUNIDAD mayúscula para Coquimbo: es el rival ideal para imponer pegada. RIESGO: ser imprecisos y no castigar.",
      respuesta: "Insistir en el remate dentro del área y ser clínicos; confiar en que las ocasiones van a llegar." },
    { t: "Muy débil en el aéreo: nuestra palanca nº1", nivel: "ALTA", capa: "desprotegidas",
      evidencia: "[DATO] ~36% de duelos aéreos ganados (33% vs Audax, 37% vs Serena, 36% vs Palestino, 33% vs U. Católica). Pierde el duelo aéreo de forma sistemática.",
      interpretacion: "[INFERENCIA] Su zaga no manda por arriba: centros, córners y balón largo son una vía directa de gol.",
      riesgo: "OPORTUNIDAD: cargar el área por aire con Pratto/Pons/Gazzolo y en balón parado. Somos 4º de la liga en córners generados.",
      respuesta: "Rutina de ABP ofensivo al segundo palo; cut-back y centro con amenaza aérea fija." },
    { t: "Gana por eficacia, no por control: Castro y Sosa", nivel: "ALTA", capa: "ataque",
      evidencia: "[DATO] Venció 2-0 a Audax (1,56 vs 1,87 xG) y 1-0 a U. de Concepción (1,25 vs 3,30) siendo SUPERADO. Castro 13 goles, Sosa 8.",
      interpretacion: "[INFERENCIA] Su producción depende de dos finalizadores que convierten lo poco que les llega; puede robar un partido sin merecerlo.",
      riesgo: "RIESGO: si les regalamos transiciones o una pelota parada, pueden marcar sin dominar. No confiarse por tener el balón.",
      respuesta: "Marca de referencia sobre Castro, vigilancia de Sosa, y defensa seria del área pese a dominar el juego." },
    { t: "No quiere el balón: 46% de posesión", nivel: "MEDIA", capa: "ataque",
      evidencia: "[DATO] Posesión media 46% (42, 50, 48, 38, 52). Juego directo a las puntas, no construcción.",
      interpretacion: "[INFERENCIA] Cederle el balón no lo incomoda —no lo quiere—; su daño viene del golpe directo y la segunda pelota.",
      riesgo: "OPORTUNIDAD: podemos tener la pelota sin que nos castiguen por ello, si mantenemos el equilibrio defensivo.",
      respuesta: "Dominar con control del contragolpe: doble pivote tapando el centro y cobertura de la espalda." }
  ],
  cruce: {
    nuestrasVirtudesVsSusDefectos: [
      { nuestra: "Juego aéreo y balón parado: Pratto (188), Pons (186), Gazzolo; 4º de la liga en córners generados.",
        suya: "MUY débil en el aéreo (~36%) y concede mucho (2,20 xGA).",
        palanca: "Cargar el área por aire y en córners: es literalmente su mayor agujero.", fuerza: "ALTA" },
      { nuestra: "Eficacia y campeones en racha: Riveros goleador (6), definimos lo que generamos.",
        suya: "Defensa frágil que regala ocasiones claras en todos los tramos.",
        palanca: "Ser clínicos: la primera clara hay que convertirla; las ocasiones van a llegar.", fuerza: "ALTA" },
      { nuestra: "Podemos dominar el balón cuando el rival lo cede (lo hicimos ante Everton, 60%).",
        suya: "No quiere la pelota (46%) ni gana el duelo (~45%).",
        palanca: "Imponer el juego y el duelo sin exponernos; sostener la presión sobre su defensa.", fuerza: "MEDIA" },
      { nuestra: "Transición letal (Vadalá, Chandía, Riveros) y disparo de media distancia.",
        suya: "Defensa que concede y arquero muy exigido.",
        palanca: "Atacar el espacio y probar al arquero con volumen de remate.", fuerza: "MEDIA" }
    ],
    nuestrosDefectosVsSusVirtudes: [
      { nuestro: "Si nos relajamos atrás por dominar, Castro y Sosa son finalizadores que castigan cualquier transición.",
        suya: "Dos goleadores eficaces (13 y 8) que ganan partidos siendo superados.",
        mitigacion: "Marca de referencia sobre Castro, vigilancia de Sosa, equilibrio del doble pivote y cobertura tras pérdida.", riesgo: "MEDIO" },
      { nuestro: "Nuestra transición defensiva (deuda del año) puede ser buscada por su juego directo.",
        suya: "Golpe directo y segunda pelota a las puntas.",
        mitigacion: "No regalar la transición: orden tras pérdida y no quedar en duelo aislado atrás.", riesgo: "MEDIO" }
    ]
  },
  cross: {
    wyscout: { xgProm: 1.42, golProm: 1.2, posProm: 46, ppdaProm: 14.9, duelosProm: 45 },
    cfdb: { gfpg: 1.88, gapg: 1.54, pts: 34, pos: 6 },
    datalabs2025: { posesion: null, tiros: null, pases: null },
    ligaWy: null,
    veredicto: "La muestra (5 informes) retrata a un equipo de ATAQUE DIRECTO y DEFENSA MUY FRÁGIL: xGF 1,42 pero xGA 2,20 — la peor diferencia de los rivales leídos. Gana por eficacia de Castro (13) y Sosa (8), no por control (46% de posesión, ~45% de duelos, ~36% de aéreos). CFDB confirma el perfil de temporada: 6º con 34 pts, 1,88 GF/PJ y 1,54 GC/PJ (ataque productivo + defensa que concede). Confianza ALTA en los patrones. Clave del partido: castigar su fragilidad aérea y su defensa, ser clínicos, y no regalar transiciones a sus dos puntas."
  },
  zonas: {
    nota: "Ataque ↑ (Limache). Capas sobre el modelo de 18 zonas [DATO de magnitud · INFERENCIA de ubicación]. La red es [INFERENCIA] de roles y goles.",
    capas: [
      { id: "desprotegidas", label: "Dónde concede (aéreo y área)", tipo: "red",
        grid: [[0.12,0.12,0.12],[0.35,0.45,0.35],[0.55,0.70,0.55],[0.72,0.85,0.74],[0.78,0.90,0.80],[0.60,0.80,0.62]],
        interp: "Concede mucho y por todas partes (2,20 xGA), con su mayor debilidad en el AÉREO dentro del área (36% de aéreos ganados). Plan Coquimbo: cargar el área por aire y balón parado, y rematar dentro del área — las ocasiones llegan." },
      { id: "ataque", label: "Ataque y finalización (Castro + Sosa)", tipo: "heat", color: "gold",
        grid: [[0,0,0],[0.08,0.12,0.08],[0.15,0.25,0.15],[0.25,0.45,0.25],[0.35,0.62,0.35],[0.40,0.78,0.42]],
        interp: "Su ataque es DIRECTO al área, concentrado en las dos puntas (Castro, Sosa) que finalizan lo poco que les llega. Poca construcción (46% de posesión). Secar a Castro y vigilar a Sosa apaga su producción." },
      { id: "creacion", label: "Red de juego directo (inferida)", tipo: "net",
        interp: "[INFERENCIA] El balón salta rápido del mediocampo (Meneses, Fuentes) a las dos referencias. No hay circulación paciente: vive del golpe directo y la segunda pelota. Cortar el servicio a Castro/Sosa reduce su amenaza al balón parado." }
    ],
    nodos: [
      { d: 33, n: "Escobar (GK)", x: 150, y: 432, c: 9 },
      { d: 24, n: "Parot",        x: 95,  y: 360, c: 15 },
      { d: 2,  n: "Aguirre",      x: 150, y: 372, c: 16 },
      { d: 11, n: "Rojas",        x: 205, y: 360, c: 16 },
      { d: 6,  n: "Fuentes",      x: 120, y: 285, c: 17 },
      { d: 16, n: "Meneses",      x: 180, y: 285, c: 18 },
      { d: 27, n: "Galletto",     x: 235, y: 230, c: 14 },
      { d: 10, n: "Valencia",     x: 80,  y: 215, c: 13 },
      { d: 19, n: "Castro",       x: 135, y: 110, c: 24 },
      { d: 9,  n: "Sosa",         x: 185, y: 120, c: 22 }
    ],
    edges: [[2,6,1],[2,16,1],[24,6,1],[11,16,1],[6,16,2],[16,19,2],[16,9,2],[6,19,1],[27,9,1],[19,9,2],[10,19,1]]
  },
  reflexiones: {
    contexto: "[DATO+INFERENCIA] Liga, fecha 29 · sábado 29-11, Estadio Bicentenario Francisco Sánchez Rumoroso — LOCAL. Coquimbo llega de GANAR 2-1 a Everton (gol de Pratto al 90+7') y es campeón de la Copa de la Liga. Deportes Limache es 6º (34 pts): ataque productivo (Castro 13, Sosa 8) pero la DEFENSA MÁS FRÁGIL que enfrentamos (2,20 xGA de media) y muy débil en el aéreo (~36%). Partido para imponer pegada en casa, sin regalar transiciones a sus dos puntas.",
    puntos: [
      { t: "Su defensa es una invitación: ser clínicos", nivel: "DATO", txt: "Limache concede 2,20 xGA de media — regala ocasiones claras en todos los tramos. Reflexión: insistir en el remate dentro del área y convertir la primera clara; las ocasiones van a llegar si somos pacientes y precisos." },
      { t: "Atacar por aire y balón parado: su mayor agujero", nivel: "DATO", txt: "Gana solo ~36% de los duelos aéreos. Reflexión: cargar el área con Pratto (188), Pons (186) y Gazzolo; córners y centros al segundo palo son una vía directa de gol. Somos 4º de la liga en córners generados: hay que aprovecharlo por fin." },
      { t: "Respeto a Castro y Sosa: ganan sin merecer", nivel: "DATO", txt: "Venció 2-0 a Audax y 1-0 a U. de Concepción siendo SUPERADO en xG. Reflexión: marca de referencia sobre Castro (13 goles), vigilancia de Sosa (8), y defensa seria del área pese a dominar. No confiarse por tener el balón." },
      { t: "Podemos dominar sin exponernos", nivel: "INFERENCIA", txt: "No quiere la pelota (46%) ni gana el duelo (~45%). Reflexión: imponer el juego y el duelo como ante Everton (60% de balón), pero con el doble pivote (Cordero/Camargo) tapando el centro y cubriendo la espalda ante su golpe directo." },
      { t: "Máxima concentración en el 46-60'", nivel: "HIPÓTESIS", txt: "Sus goles de Castro y Sosa en la muestra aparecen tras el descanso (46-60'). Reflexión: no conceder en ese tramo; sostener la intensidad defensiva al inicio del 2º tiempo." }
    ]
  }
};
})();
