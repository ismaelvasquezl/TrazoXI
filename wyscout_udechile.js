// Universidad de Chile — lectura del PRÓXIMO RIVAL: SEMIFINAL (IDA) Copa Chile Coca-Cola Zero, 03-12, LOCAL en el Rumoroso.
// 9 informes Hudl Wyscout «Informe Partido» + perfil de lanzadores de penales (Hudl). Óptica U de Chile.
// LOCAL (4): 4-0 Antofagasta · 2-1 Cobresal · 4-1 Everton · 6-0 Ñublense.  VISITA (5): 0-2 Antofagasta (L) · 5-1 Concepción · 1-0 Everton · 1-0 O'Higgins · 0-1 U.Católica (L).
// Etiquetas: [DATO Wyscout] evento · [DATO CFDB] oficial · [INFERENCIA] lectura · [HIPÓTESIS] a confirmar con video.
(function(){
if (typeof WYSCOUT === 'undefined') return;

WYSCOUT.equipos["Universidad de Chile"] = {
  dt: "—",
  formacionBase: "4-2-3-1 / 4-3-3 de posesión y presión. Plantel de jerarquía (Aránguiz, Vargas). Domina el balón (≈60%).",
  nPartidos: 9,
  informe: "9 «Informe Partido» Wyscout (4 de local, 5 de visita) + perfil de penales. Permite separar LOCAL vs VISITA, que en la U es la clave del partido. [DATO Wyscout]",
  resumen: "RIVAL DE MÁXIMA JERARQUÍA Y EL MÁS FUERTE QUE ENFRENTAMOS, pero con una GRIETA decisiva para nosotros: es OTRO equipo de local que de visita. DE LOCAL es demoledora — 4-0, 2-1, 4-1, 6-0, promediando 3,09 xG a favor y 0,94 en contra, con presión intensa (PPDA ~7) y 50-71% de posesión. DE VISITA (su contexto mañana, porque juega en NUESTRO Rumoroso) baja a menos de la mitad: 1,64 xG a favor, presiona mucho menos (PPDA ~14) y PIERDE (0-2 en Antofagasta y 0-1 en U. Católica, SIN MARCAR en ninguna). El patrón de sus derrotas de visita es revelador: ante U. Católica tuvo el 69% de la posesión y remató 11 veces con 0 AL ARCO — dominó el balón y fue completamente estéril. Ante Antofagasta generó más (1,29 vs 1,07) y perdió 0-2 por eficacia rival. Su gol depende de Eduardo Vargas (5 g en la muestra), Agustín Arce (3 g + 4 a) y la pausa de Charles Aránguiz. Es batible exactamente como la batieron de visita: bloque compacto, negarle el remate claro, y ser clínicos nosotros.",
  hallazgoClave: "La U de visita CONSERVA el balón pero NO CREA: en sus dos derrotas fuera tuvo mucha posesión (63% y 69%) y marcó CERO, con una estadística demoledora — 0 tiros al arco en 11 remates ante U. Católica. Su presión también cae fuera de casa (PPDA 7 local → 14 visita). Para Coquimbo, de local y con nuestra identidad reactiva, es el escenario ideal: cederle la pelota sin complejos, bloque medio-bajo muy compacto por el centro, negar la llegada clara, y castigar en transición y en BALÓN PARADO (su defensa concede de visita y su aéreo es irregular, 43-48% en varios partidos). No es un rival a perseguir: es un rival a quien dejar tener el balón estéril y golpear con eficacia.",
  split: {
    local:  { pj:4, rec:"4-0-0", gf:16, ga:2, xgF:3.09, xgA:0.94, pos:62, ppda:7.3, aer:57 },
    visita: { pj:5, rec:"3-0-2", gf:7,  ga:6, xgF:1.64, xgA:1.26, pos:59, ppda:14.0, aer:53 },
    nota:"[DATO Wyscout] La diferencia local/visita es ENORME y es la tesis del partido: de visita la U crea la mitad (3,09→1,64 xG), presiona la mitad (PPDA 7→14) y PIERDE sin marcar. Mañana juega de visita en el Rumoroso."
  },
  partidos: [
    { j: 0, fecha: "local", rival: "Antofagasta",   loc: "L", gf: 4, ga: 0, xi: null, xg: 4.60, xgRival: 0.35, pos: 59, ppda: 4.9,  duelos: 53, golesContra: [] },
    { j: 0, fecha: "local", rival: "Cobresal",      loc: "L", gf: 2, ga: 1, xi: null, xg: 2.08, xgRival: 1.37, pos: 67, ppda: 6.1,  duelos: 53, golesContra: ["1 gol encajado en casa"] },
    { j: 0, fecha: "local", rival: "Everton",       loc: "L", gf: 4, ga: 1, xi: null, xg: 3.41, xgRival: 1.53, pos: 50, ppda: 10.8, duelos: 53, golesContra: ["1 gol encajado en casa"] },
    { j: 0, fecha: "local", rival: "Ñublense",      loc: "L", gf: 6, ga: 0, xi: null, xg: 2.25, xgRival: 0.51, pos: 71, ppda: 7.3,  duelos: 50, golesContra: [] },
    { j: 0, fecha: "visita", rival: "Antofagasta",  loc: "V", gf: 0, ga: 2, xi: null, xg: 1.29, xgRival: 1.07, pos: 63, ppda: 10.2, duelos: 50, golesContra: ["DERROTA 0-2: outcreó (1,29 vs 1,07) y perdió por eficacia rival"] },
    { j: 0, fecha: "visita", rival: "U. Concepción",loc: "V", gf: 5, ga: 1, xi: null, xg: 3.09, xgRival: 1.41, pos: 52, ppda: 19.3, duelos: 53, golesContra: ["1 gol encajado"] },
    { j: 0, fecha: "visita", rival: "Everton",      loc: "V", gf: 1, ga: 0, xi: null, xg: 2.27, xgRival: 1.57, pos: 57, ppda: 12.1, duelos: 52, golesContra: [] },
    { j: 0, fecha: "visita", rival: "O'Higgins",    loc: "V", gf: 1, ga: 0, xi: null, xg: 0.90, xgRival: 1.28, pos: 53, ppda: 10.3, duelos: 44, golesContra: ["ganó 1-0 siendo OUTxG'd (0,90 vs 1,28): robó el partido"] },
    { j: 0, fecha: "visita", rival: "U. Católica",  loc: "V", gf: 0, ga: 1, xi: null, xg: 0.63, xgRival: 0.97, pos: 69, ppda: 18.3, duelos: 53, golesContra: ["DERROTA 0-1: 69% de posesión, 11 remates, 0 AL ARCO — estéril total"] }
  ],
  desarrollo: {
    nota: "Separación LOCAL/VISITA [DATO Wyscout]. No hay feed de tramos de 15' agregado; el patrón decisivo es el contraste de contexto.",
    porTiempo: [],
    resumenTiempo: "De LOCAL arranca y mantiene dominio aplastante (3,09 xG, presión alta). De VISITA conserva el balón pero su xG se derrumba a 1,64 y, en los partidos que pierde, a 0,6-1,3 con cero goles. Su presión alta (PPDA) se relaja de 7 (local) a 14 (visita): fuera de casa aprieta menos y crea menos.",
    golesFavor:   { "0-15":2, "16-30":3, "31-45":4, "46-60":5, "61-75":4, "76-90":5 },
    golesContra:  { "0-15":1, "16-30":1, "31-45":1, "46-60":2, "61-75":1, "76-90":2 },
    golesNota: "[DATO Wyscout, muestra 9] A FAVOR 23 goles (16 de local, 7 de visita): de local marca a lo largo de todo el partido; de visita, mucho menos. EN CONTRA 8 goles (2 de local, 6 de visita): concede casi todo FUERA de casa — justo donde juega mañana.",
    insightDesarrollo: "[INFERENCIA] Guion esperable: la U tendrá el balón y buscará asfixiarnos, pero de visita su presión y su creación bajan. Si somos compactos y le negamos el remate claro (como U. Católica, que la dejó en 0 al arco), su posesión se vuelve estéril y aparece nuestra transición y el balón parado."
  },
  redPases: {
    carriles: { izq: 34, centro: 38, der: 28 },
    carrilesNota: "[INFERENCIA] Construcción de posesión con Aránguiz bajando a recibir; ataque por dentro hacia Vargas/Arce y por izquierda (Guerrero).",
    enlaceTop: "Charles Aránguiz (20) es el metrónomo: baja a recibir, da el tempo y filtra. Eduardo Vargas (11) finaliza; Agustín Arce (28) crea y define (3 g + 4 a). [DATO Wyscout]",
    centralidad: [
      { n: "C. Aránguiz", d: 20, c: 26 }, { n: "E. Vargas", d: 11, c: 22 }, { n: "A. Arce", d: 28, c: 21 },
      { n: "M. Guerrero", d: 7, c: 18 }, { n: "M. Zaldivia", d: 22, c: 17 }, { n: "I. Lichnovsky", d: 3, c: 17 },
      { n: "N. Ramírez", d: 5, c: 16 }, { n: "F. Hormazábal", d: 17, c: 15 }, { n: "GK I. González", d: 1, c: 9 }
    ],
    centralidadNota: "[INFERENCIA] Estimada por rol, minutos y goles/asistencias de la muestra (4 partidos de local). Aránguiz es el nodo; Vargas y Arce la amenaza."
  },
  jugadores: [
    { n: "Eduardo Vargas", d: 11, rol: "Delantero · goleador y jerarquía", metr: "[DATO] 5 goles y 4,1 xG en 4 partidos de local; 14 remates. La referencia de gol. Marca de central permanente; de visita su influencia baja. Penales: 64% (7 atajados de 22) — ATAJABLE." },
    { n: "Agustín Arce", d: 28, rol: "Extremo/mediapunta · crea y define", metr: "[DATO] 3 goles + 4 asistencias, 16 remates: el más desequilibrante en la muestra. Cortar su conexión con Vargas reduce su ataque." },
    { n: "Charles Aránguiz", d: 20, rol: "Volante · el cerebro", metr: "[DATO] Baja a recibir y ordena el juego; 285' de control. Negarle el tiempo entre líneas rompe su circulación. Penales: 84% (el MÁS fiable, 19 lanzados)." },
    { n: "Marcelo Guerrero", d: 7, rol: "Extremo izquierdo · llegada", metr: "[DATO] 2 goles + 4 asistencias. Arranca por izquierda. Penales: 0% (falló los 2 que lanzó: 1 atajado, 1 al palo) — si lanza él, es una oportunidad." },
    { n: "O. Rivero", d: 9, rol: "Delantero alternativo", metr: "[DATO] 2 goles. Penales: 73% (fiable, 15 lanzados; marcó a Diego Sánchez antes)." },
    { n: "Lichnovsky / Zaldivia", d: 3, rol: "Centrales · peso de ABP", metr: "[DATO] Lichnovsky con gol (ABP). Zaldivia lanza penales (80%). Centrales de jerarquía, pero el aéreo DEFENSIVO del equipo es irregular (43-48% en varios partidos)." },
    { n: "Ignacio González", d: 1, rol: "Arquero", metr: "[INFERENCIA] Pocas atajadas exigidas de local (0,94 xGA). De visita su defensa concede más: probarlo con volumen y balón parado." }
  ],
  penales: {
    nota: "Perfil Hudl de lanzadores de penales de la U — material para Diego Sánchez por si la eliminatoria se define en los doce pasos o si concedemos un penal. [DATO Hudl]",
    lanzadores: [
      { n: "C. Aránguiz", d: 20, pct: 84, tomados: 19, perfil: "EL DESIGNADO. Interior del pie, potencia BAJA (colocado), foco en el balón. Mezcla ambos palos abajo. El más fiable." },
      { n: "M. Zaldivia", d: 22, pct: 80, tomados: 5, perfil: "Interior del pie, potencia baja/media. Mezcla palos; el arquero suele irse al lado equivocado." },
      { n: "O. Rivero", d: 9, pct: 73, tomados: 15, perfil: "Interior del pie, potencia baja. Tiende al palo derecho del arquero. Marcó a Diego Sánchez (estirada equivocada)." },
      { n: "J. Lucero", d: null, pct: 69, tomados: 26, perfil: "Interior del pie, potencia baja/media. 6 atajados de 26: ATAJABLE si adivina el lado." },
      { n: "E. Vargas", d: 11, pct: 64, tomados: 22, perfil: "Interior/empeine. 7 ATAJADOS de 22: el goleador NO es fiable desde los doce pasos. Potencia baja." },
      { n: "M. Guerrero", d: 7, pct: 0, tomados: 2, perfil: "Falló los 2 (1 atajado, 1 al palo), siempre a su izquierda. El más débil: si lanza, hay que ir a su izquierda." }
    ],
    recoGK: "[INFERENCIA] Jerarquía de riesgo: fiables (Aránguiz, Zaldivia, Rivero) de potencia baja y colocada — adivinar el palo es clave, no hay potencia que sorprenda. Atajables: Vargas (64%, 7 fallados), Lucero (69%), y sobre todo Guerrero (0%, siempre a su izquierda). Preparar a Sánchez con esta lista."
  },
  bajas: [
    "[HIPÓTESIS] Sin parte médico/sanciones confirmado al cierre. La U suele ROTAR en Copa Chile — vigilar si guarda piezas para la liga: un XI rotado baja su nivel (ver §4 de la metodología: XI titular vs rotado).",
    "[DATO] Es IDA de semifinal: pueden priorizar no encajar de visita más que ganar; esperar un planteamiento algo más contenido de lo habitual."
  ],
  fortalezas: [
    "Jerarquía y gol: Vargas (5), Arce (3+4a), Aránguiz como cerebro; plantel muy superior en nombres.",
    "Demoledora de LOCAL: 3,09 xG, presión alta (PPDA ~7), goleadas (6-0, 4-0, 4-1).",
    "Domina el balón en todo contexto (≈60% también de visita): sabe tener la pelota.",
    "Fiabilidad en penales de sus líderes (Aránguiz 84%, Rivero 73%)."
  ],
  vulnerabilidades: [
    "DE VISITA ES OTRO EQUIPO (su contexto mañana): xG cae de 3,09 a 1,64 y PIERDE sin marcar (0-2 y 0-1).",
    "Posesión ESTÉRIL fuera de casa: ante U. Católica 69% de balón y 0 tiros al arco en 11 remates.",
    "Su presión se relaja de visita (PPDA 7→14): nos deja salir y jugar más de lo que presiona en casa.",
    "Aéreo defensivo irregular (43-48% en varios partidos): atacable por centros y balón parado.",
    "Penales no tan sólidos en la 2ª línea: Vargas (64%, 7 fallados), Lucero (69%), Guerrero (0%).",
    "Dependencia de Vargas/Arce para el gol: neutralizados, su volumen baja."
  ],
  recomendaciones: [
    "CEDERLE EL BALÓN SIN COMPLEJOS y defender muy compactos por el centro: de visita su posesión es estéril (U. Católica la dejó en 0 al arco). No perseguir la pelota.",
    "NEGAR EL REMATE CLARO: bloque medio-bajo, líneas juntas, tapar la llegada entre líneas de Aránguiz y la conexión Vargas-Arce. Que remate incómodo y de lejos.",
    "CASTIGAR EN BALÓN PARADO: su aéreo defensivo es irregular (43-48%); con Pratto (188), Pons (186) y Gazzolo, el ABP es nuestra vía más fiable (ver las 3 jugadas diseñadas).",
    "TRANSICIÓN Y EFICACIA: como Antofagasta (ganó 2-0 siendo outxG'd), hay que ser clínicos en las pocas claras: la primera cuenta doble en una semifinal.",
    "MARCA DE REFERENCIA a Vargas y vigilancia de Arce; secar a Aránguiz entre líneas con el pivote.",
    "GESTIÓN DE LA IDA: es ida de local — no regalar un gol de visitante; equilibrio entre buscar ventaja y no exponerse al contragolpe de su jerarquía.",
    "DISCIPLINA EN EL ÁREA: sus líderes (Aránguiz, Rivero) convierten penales; cero manos y barridas evitables. Si hay penal rival, la lista de Sánchez manda (atacar a Guerrero/Vargas)."
  ],
  insights: [
    { t: "De visita es otro equipo: crea la mitad y pierde sin marcar", nivel: "ALTA", capa: "desprotegidas",
      evidencia: "[DATO] Local 3,09 xG/PJ y 0,5 GC; visita 1,64 xG/PJ y dos derrotas 0-2 y 0-1 SIN marcar. Mañana juega de visita en el Rumoroso.",
      interpretacion: "[INFERENCIA] Fuera de casa su dominio no se traduce en gol: conserva el balón pero no penetra. Es el escenario que nuestra identidad reactiva mejor explota.",
      riesgo: "OPORTUNIDAD grande: cederle el balón y golpear. RIESGO: su jerarquía puede resolver una jugada aislada; defender el área en serio.",
      respuesta: "Bloque compacto, posesión estéril para ellos, eficacia nuestra. No temer su balón; temer no ser clínicos." },
    { t: "Posesión estéril fuera: 0 tiros al arco en 11 (U. Católica)", nivel: "ALTA", capa: "ataque",
      evidencia: "[DATO] En su 0-1 ante U. Católica tuvo 69% de posesión y 11 remates con 0 al arco; en su 0-2 ante Antofagasta outcreó y perdió.",
      interpretacion: "[INFERENCIA] Si le niegas el remate claro, su dominio es inofensivo. El molde para ganarle ya existe y lo ejecutaron dos rivales.",
      riesgo: "OPORTUNIDAD: replicar el plan de U. Católica/Antofagasta — compactos y eficaces.",
      respuesta: "Líneas juntas, tapar el último pase, y ser verticales y clínicos al robar." },
    { t: "Aéreo defensivo irregular: el balón parado es la vía", nivel: "ALTA", capa: "desprotegidas",
      evidencia: "[DATO] Aéreos ganados del equipo entre 43% y 48% en varios partidos (O'Higgins 43%, Antofagasta visita 48%, Ñublense 44%).",
      interpretacion: "[INFERENCIA] No manda con regularidad por arriba; concede en el juego aéreo y en segundas jugadas de ABP.",
      riesgo: "OPORTUNIDAD: nuestra mejor palanca con Pratto/Pons/Gazzolo; 4º de la liga en córners generados.",
      respuesta: "Rutinas de ABP ensayadas (3 jugadas), amenaza aérea fija al segundo palo y bloqueos legales." },
    { t: "Penales de la 2ª línea, atacables", nivel: "MEDIA", capa: "ataque",
      evidencia: "[DATO Hudl] Fiables: Aránguiz 84%, Rivero 73%, Zaldivia 80%. Atajables: Vargas 64% (7 fallados), Lucero 69%, Guerrero 0%.",
      interpretacion: "[INFERENCIA] Si la llave o un penal puntual lo decide un lanzador secundario, hay margen para el arquero.",
      riesgo: "OPORTUNIDAD para Diego Sánchez con la lista preparada; RIESGO si lanza Aránguiz/Rivero.",
      respuesta: "Preparar a Sánchez: a Guerrero ir a su izquierda; a Vargas/Lucero, jugársela; respeto a Aránguiz/Rivero (baja potencia, adivinar palo)." }
  ],
  cruce: {
    nuestrasVirtudesVsSusDefectos: [
      { nuestra: "Identidad reactiva y eficaz, campeones: ganamos sin la pelota (1-0 a Audax con 38%, 2-1 a Everton) y somos clínicos.",
        suya: "De visita conserva el balón pero NO crea: posesión estéril (0 al arco ante U. Católica).",
        palanca: "Cederle la pelota y golpear en transición: su dominio fuera de casa es inofensivo si negamos el remate.", fuerza: "ALTA" },
      { nuestra: "Juego aéreo y balón parado: Pratto (188), Pons (186), Gazzolo; 4º en córners; 63% de aéreos ganados ante Limache.",
        suya: "Aéreo defensivo irregular (43-48%) y concede más de visita.",
        palanca: "Atacar por aire y con las 3 jugadas de ABP diseñadas: nuestra vía más fiable de gol.", fuerza: "ALTA" },
      { nuestra: "Eficacia y un arquero (Sánchez) con la lista de penales de la U preparada.",
        suya: "Penales de 2ª línea atajables (Vargas 64%, Lucero 69%, Guerrero 0%).",
        palanca: "Si la llave llega a penales o hay uno puntual, Sánchez tiene ventaja informativa.", fuerza: "MEDIA" },
      { nuestra: "De local y con el envión de ser campeones de Copa de la Liga.",
        suya: "Fuera de casa rinde peor y puede plantear la ida con cautela.",
        palanca: "Imponer ritmo y el aéreo en el Rumoroso, sin regalar el gol de visitante.", fuerza: "MEDIA" }
    ],
    nuestrosDefectosVsSusVirtudes: [
      { nuestro: "Es el rival de mayor jerarquía: una jugada aislada de Vargas/Arce/Aránguiz puede costar caro.",
        suya: "Nombres superiores y gol en sus líderes.",
        mitigacion: "Marca de referencia a Vargas, secar a Aránguiz entre líneas, defender el área con seriedad y no exponerse en transición.", riesgo: "MEDIO-ALTO" },
      { nuestro: "Si nos obligan a proponer, creamos menos; pero la U no nos va a ceder el balón.",
        suya: "Quiere la pelota en todo contexto.",
        mitigacion: "Perfecto: cedérsela, ser reactivos y verticales. No forzar la posesión.", riesgo: "BAJO" },
      { nuestro: "Un penal concedido lo marcan sus líderes (Aránguiz, Rivero).",
        suya: "Fiabilidad en penales de los referentes.",
        mitigacion: "Disciplina absoluta en el área: cero manos y barridas; no dar penales.", riesgo: "MEDIO" }
    ]
  },
  cross: {
    wyscout: { xgProm: 2.28, golProm: 2.56, posProm: 60, ppdaProm: 11, duelosProm: 51 },
    cfdb: { gfpg: null, gapg: null, pts: null, pos: null },
    datalabs2025: { posesion: null, tiros: null, pases: null },
    ligaWy: null,
    veredicto: "El rival de mayor nivel de la temporada, pero con una grieta que define el partido: LOCAL vs VISITA. De local es demoledora (3,09 xG, goleadas); de VISITA —su contexto mañana— crea la mitad (1,64 xG), presiona menos (PPDA 14) y PIERDE sin marcar (0-2, 0-1), con posesión estéril (0 al arco ante U. Católica). Confianza ALTA en el patrón (9 partidos, 4 local / 5 visita bien separados). Clave: cederle el balón, bloque compacto, negar el remate claro, y castigar por aire y balón parado. Material de penales listo para Sánchez."
  },
  // ===== 3 JUGADAS DE BALÓN PARADO DISEÑADAS (ofensivas) contra el sistema de la U =====
  jugadasABP: {
    nota: "3 jugadas ensayadas para castigar el aéreo irregular de la U (43-48%) con nuestro peso aéreo (Pratto 188, Pons 186, Gazzolo, M. Fernández). La marca exacta de la U en ABP es [HIPÓTESIS a confirmar con video]; el diseño explota principios sólidos (bloqueo legal, sobrecarga del segundo palo, señuelo).",
    jugadas: [
      { id:1, nombre:"«Yunque» — córner al segundo palo con bloqueo", tipo:"Córner cerrado (derecha)", dmg:"ALTA",
        setup:"Lanzador: Cornejo/Salinas (pie natural, trayectoria cerrada al segundo palo). 3 hombres en racimo en el primer palo (Gazzolo, M. Fernández, Cordero); Pons parte desde el borde del área hacia el SEGUNDO palo.",
        mov:"El racimo del primer palo ARRASTRA a los centrales de la U (marca al hombre). Gazzolo hace un BLOQUEO LEGAL (pantalla) sobre el marcador de Pons, que llega lanzado y solo al segundo palo. Riveros ataca el rechace/blocaje.",
        clave:"El balón muere en el segundo palo, zona que queda descubierta cuando la U concentra la marca en el primero. Explota su aéreo flojo y la pantalla libera a Pons.",
        coords:{ ball:[300,20], runs:[[150,120,250,55],[60,80,290,45]], blockers:[[150,55],[175,60],[200,58]], target:[290,45] } },
      { id:2, nombre:"«Señuelo corto» — jugada ensayada de córner en corto", tipo:"Córner en corto (izquierda)", dmg:"MEDIA",
        setup:"Córner en corto: Vadalá sale a recibir del lanzador (Cornejo), fijando a 1-2 rivales que salen a presionar.",
        mov:"Vadalá devuelve y el lanzador CENTRA con un ángulo distinto (más abierto) mientras la U reajusta su marca zonal/al hombre: 1-2 defensores quedaron adelantados por salir al corto. Pratto y Pons atacan el corazón del área con la defensa desordenada.",
        clave:"El corto ROMPE la estructura de marca de la U y genera 1-2 segundos de desorden; el centro llega con rivales fuera de posición. Castiga la coordinación, no solo el duelo aéreo.",
        coords:{ ball:[20,20], runs:[[70,70,40,40],[150,140,170,60],[120,150,150,65]], blockers:[], target:[165,60] } },
      { id:3, nombre:"«Tercer hombre» — tiro libre lateral con descarga", tipo:"Tiro libre lateral", dmg:"MEDIA-ALTA",
        setup:"Tiro libre lateral a ~25-30 m. Amague de centro: Galani/Camargo en posición de lanzar. Pratto y Pons arman la referencia aérea en el área.",
        mov:"En vez de centrar, DESCARGA en corto a un tercer hombre (Salinas/Zavala) que llega de segunda línea al borde del área y CENTRA raso-tenso al primer palo o remata/filtra. La U, que se preparó para el centro colgado, no tiene marca para el que llega.",
        clave:"El cambio de tipo de envío (de colgado a raso/tenso) descoloca la defensa; el remate llega por sorpresa a un hombre no marcado. Explota la lectura, no el duelo.",
        coords:{ ball:[40,110], runs:[[120,200,90,130],[150,140,165,70]], blockers:[], target:[90,130] } }
    ]
  },
  zonas: {
    nota: "Ataque ↑ (U de Chile). Capas sobre el modelo de 18 zonas [DATO de magnitud · INFERENCIA de ubicación].",
    capas: [
      { id: "desprotegidas", label: "Grieta de visita (lo que deja fuera de casa)", tipo: "red",
        grid: [[0.10,0.10,0.10],[0.30,0.35,0.30],[0.45,0.55,0.45],[0.55,0.68,0.55],[0.62,0.78,0.64],[0.55,0.72,0.56]],
        interp: "De visita conserva el balón pero deja espacio para la transición y concede en el área (perdió 0-2 y 0-1 fuera). Su aéreo irregular abre la zona de balón parado. Plan Coquimbo: ceder balón, robar y atacar; y castigar por arriba." },
      { id: "ataque", label: "Ataque de local (Vargas + Arce)", tipo: "heat", color: "gold",
        grid: [[0,0,0],[0.10,0.14,0.10],[0.20,0.30,0.20],[0.35,0.55,0.35],[0.50,0.72,0.50],[0.55,0.85,0.55]],
        interp: "De local ataca por el centro y los medios-espacios hacia Vargas y Arce, con Aránguiz filtrando. De visita este mapa se APAGA (crea la mitad). Secar a Aránguiz y marcar a Vargas reduce su producción." },
      { id: "creacion", label: "Red de construcción (inferida)", tipo: "net",
        interp: "[INFERENCIA] Aránguiz baja a recibir y conecta con Arce y Vargas; Guerrero por izquierda. Negarle el tiempo a Aránguiz entre líneas corta el suministro a sus finalizadores." }
    ],
    nodos: [
      { d: 1,  n: "González (GK)", x: 150, y: 432, c: 9 },
      { d: 17, n: "Hormazábal",    x: 245, y: 350, c: 15 },
      { d: 3,  n: "Lichnovsky",    x: 120, y: 372, c: 17 },
      { d: 22, n: "Zaldivia",      x: 180, y: 372, c: 17 },
      { d: 5,  n: "Ramírez",       x: 150, y: 300, c: 16 },
      { d: 20, n: "Aránguiz",      x: 150, y: 240, c: 26 },
      { d: 7,  n: "Guerrero",      x: 70,  y: 200, c: 18 },
      { d: 28, n: "Arce",          x: 235, y: 185, c: 21 },
      { d: 14, n: "Morales",       x: 150, y: 170, c: 14 },
      { d: 11, n: "Vargas",        x: 150, y: 100, c: 22 }
    ],
    edges: [[3,5,1],[22,5,1],[5,20,2],[20,28,2],[20,7,2],[20,11,2],[20,14,1],[28,11,2],[7,11,1],[17,28,1],[14,11,1]]
  },
  copaChile: {
    titulo: "SEMIFINAL (IDA) · Copa Chile Coca-Cola Zero · Coquimbo Unido vs Universidad de Chile",
    sede: "Miércoles 03 de diciembre 2026 · Estadio Bicentenario Francisco Sánchez Rumoroso (Coquimbo) · LOCAL · partido de IDA (vuelta en Santiago).",
    contexto: "Enfrentamos al rival de mayor jerarquía, pero en SU peor contexto: la U es demoledora de local y vulnerable de visita (perdió 0-2 y 0-1 fuera, sin marcar). Jugamos de local, somos campeones de Copa de la Liga y nuestra identidad reactiva explota exactamente lo que la U ofrece fuera de casa: el balón. La ida se juega con equilibrio — buscar ventaja sin regalar el gol de visitante.",
    claves: [
      "Cederle el balón sin complejos: de visita su posesión es estéril (0 al arco ante U. Católica). No perseguir la pelota.",
      "Bloque medio-bajo muy compacto por el centro: negar la llegada entre líneas de Aránguiz y la conexión Vargas-Arce.",
      "Castigar por AIRE y BALÓN PARADO (su aéreo es 43-48%): las 3 jugadas ensayadas con Pratto/Pons/Gazzolo son nuestra vía más fiable.",
      "Ser clínicos en transición: como Antofagasta (ganó 2-0 siendo outxG'd), la primera clara en una semifinal pesa doble.",
      "No regalar el gol de visitante ni un penal: disciplina en el área; la lista de penales de la U está preparada para Sánchez.",
      "Atentos a la rotación: si la U guarda piezas para la liga, su XI baja de nivel — detectarlo en la alineación."
    ],
    cierre: "La U es favorita por nombres, pero el partido se juega en su contexto más débil (visita) y en el nuestro más fuerte (local + reactividad + balón parado). El riesgo real no es su dominio del balón —que fuera de casa es inofensivo— sino que seamos imprecisos en nuestras claras o que concedamos una jugada aislada a su jerarquía."
  },
  reflexiones: {
    contexto: "[DATO+INFERENCIA] SEMIFINAL IDA de Copa Chile, miércoles 03-12 en el Rumoroso (LOCAL). U de Chile es el rival de mayor jerarquía de la temporada pero de VISITA —su contexto mañana— crea la mitad (1,64 xG vs 3,09 de local) y pierde sin marcar (0-2, 0-1). Coquimbo llega campeón de Copa de la Liga y de ganar 3-1 a Limache con 4,41 xG.",
    puntos: [
      { t: "Su balón de visita es inofensivo: no perseguirlo", nivel: "DATO", txt: "Fuera de casa la U conserva la pelota pero no crea (0 tiros al arco en 11 ante U. Católica; 0 goles en sus dos derrotas). Reflexión: cederle la posesión con bloque medio-bajo muy compacto por el centro; que su dominio sea estéril. Nuestra identidad reactiva es la ideal para esto." },
      { t: "El balón parado es nuestra vía más fiable", nivel: "DATO", txt: "Su aéreo defensivo es irregular (43-48%). Reflexión: con Pratto (188), Pons (186) y Gazzolo, atacar córners y tiros libres con las 3 jugadas ensayadas; buscar el segundo palo y los bloqueos legales. Ante Limache ganamos el 63% de los aéreos: es nuestra fortaleza del momento." },
      { t: "Secar a Aránguiz y marcar a Vargas", nivel: "INFERENCIA", txt: "Aránguiz es el cerebro (baja a recibir y filtra) y Vargas-Arce la amenaza (8 goles entre ambos de local). Reflexión: el pivote (Cordero/Camargo) le niega el tiempo a Aránguiz entre líneas; marca de referencia sobre Vargas. Cortado el suministro, su ataque de visita baja aún más." },
      { t: "Ser clínicos: la ida de una semifinal", nivel: "INFERENCIA", txt: "Antofagasta le ganó 2-0 siendo superado en xG: eficacia pura. Reflexión: no necesitamos dominar; necesitamos convertir la primera clara y no regalar el gol de visitante. Equilibrio entre buscar ventaja de local y no exponernos a su jerarquía en transición." },
      { t: "Penales y disciplina", nivel: "DATO", txt: "Aránguiz (84%) y Rivero (73%) convierten; Vargas (64%), Lucero (69%) y Guerrero (0%) son atajables. Reflexión: disciplina absoluta en el área (cero penales); y si la llave o un penal puntual lo deciden, Sánchez tiene la lista — a Guerrero por su izquierda, jugársela con Vargas/Lucero." }
    ]
  }
};
})();
