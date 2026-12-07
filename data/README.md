# data/ — datos de TrazoXI separados del código

Los scripts de análisis (`radares.py`, `plantel_avanzado.py`, `scouting.py`, `sim_montecarlo.py`)
ya no traen los datos pegados: los leen de estos CSV a través de `datos.py` (solo librería estándar).
Para actualizar un número se edita el CSV y se vuelve a correr el script; el código no se toca.

Formato: CSV UTF-8, separador coma, decimales con punto, celda vacía = sin dato (nunca 0 inventado).

## Nivel jugador

### `jugadores_temporada.csv` — acumulado de temporada por jugador
Clave: `(equipo, jugador)`. Fuente actual: CFDB `player_season_stats`, Primera División 2026.

| columna | significado |
|---|---|
| fuente, temporada, competicion | origen del dato |
| equipo | nombre del club tal como lo usa el sitio (p. ej. `D. Limache`, `U. La Calera`) |
| jugador | nombre corto usado en las páginas (`Gazzolo`, `M. Fernández`) |
| nombre_completo | opcional; se usa en scouting y en la ficha del arquero |
| pos | GK, CB, LB, RB, DM, CM, AM, SS, LW, RW, CF (la línea DEF/MID/FWD se deriva en `datos.py`) |
| pj, min | partidos y minutos |
| goles, asist, rating, pase_pct | totales; `pase_pct` en % |
| pases_clave, tiros, tiros_arco, big_chances | creación y finalización (totales) |
| entradas, intercepciones, duelos_ganados, regates, faltas, amarillas, rojas | totales |
| atajadas, goles_recibidos | solo arqueros (hoy solo D. Sánchez) |
| nota | marcas de HIPÓTESIS cuando un valor no viene tal cual de la fuente |

### `scouting_candidatos.csv`
Qué jugadores evalúa `scouting.py` por puesto (`puesto, equipo, jugador`). Sus estadísticas se buscan
en `jugadores_temporada.csv`. El orden del archivo se respeta.

## Nivel equipo

| archivo | clave | contenido |
|---|---|---|
| `equipos_tabla.csv` | (fecha_corte, equipo) | tabla CFDB `league_standings`: pos, pj, pts, gf, ga |
| `equipos_forma.csv` | (fecha_corte, equipo, n) | últimos 5 (CFDB `team_form`); `n=1` es el más reciente; sede H/A |
| `h2h.csv` | (equipo, rival) | historial CFDB `team_h2h` desde la óptica de `equipo`: g/e/p, total, últimos, nota |
| `equipos_info.csv` | equipo | arquero titular (define qué equipos salen en `radares.js`) y goleador de referencia (texto) |

## Nivel partido

### `partidos_calendario.csv`
Fixture de Coquimbo: `fecha, equipo, rival, sede (H/A/N), competicion (LIG/COPA), nota, comentario`.
`nota` se publica en el sitio; `comentario` es interno y no sale a los .js.

## Pendiente / supuestos (v1)
- Los 7 candidatos de scouting que no estaban en los radares (Da Silva, Carvallo, Palavecino, Caroca,
  Bechtholdt, Mac Allister, J. Valencia) tienen `pos` = puesto en que se los evalúa y nombre corto
  inferido. Marcados con HIPÓTESIS en `nota`.
- `fecha_corte` de tabla y forma = 2026-10-13 (lo que decía el script). Los jugadores no traían fecha
  por fila; los scripts declaraban 2026-09-16 a 2026-09-21.
- Los textos de lectura (ámbitos, insights, tendencias) siguen en el código y citan cifras fijas:
  si cambian los CSV, esos textos no se actualizan solos.
- Formato Parquet: no se agregó para no sumar dependencias (pyarrow). Se puede generar desde los CSV.

## Universo amplio de jugadores (16 clubes) — `extraer_jugadores.py`

Todas las métricas por jugador que había en el repo, más la descarga de CFDB de los 16 planteles,
quedan en tablas planas. Se regeneran con `python3 extraer_jugadores.py` (necesita `node` para leer
los `.js` del sitio, vía `herramientas/js_a_json.js`). Cada columna está explicada en
`diccionario_metricas.csv` (tabla, columna, tipo, unidad, definición); el script falla si aparece una
columna sin definir.

| tabla | qué trae | cobertura |
|---|---|---|
| `jugadores_universo.csv` | **una fila por jugador** (`id_cfdb`) con su nombre en cada fuente y qué fuentes lo tienen | 572 jugadores, 16 clubes |
| `jugadores_cfdb_2026.csv` | CFDB `player_season_stats` (Primera División): PJ, minutos, goles, asist., tarjetas + 13 avanzadas | 572; `estado` dice si ya se consultó |
| `jugadores_datalabs_2026.csv` | API-Football: rating, minutos, PJ, partidos ganados y % victorias con el jugador | 487, 16 clubes (corte 23-09) |
| `jugadores_fbref_temporada.csv` | FBref: minutos, titularidades, tiros, intercepciones, centros, +/- por 90, puntos por partido | U. de Chile, UdeC, UC, Coquimbo |
| `jugadores_fbref_partido.csv` | FBref del último partido cargado, ambos equipos | Coquimbo vs Colo-Colo |
| `jugadores_wyscout_partido.csv` | Hudl Wyscout por jugador y partido: xG, xA, pases, regates, duelos, pérdidas, recuperaciones y (formato «Informe del equipo») aéreos, progresivos, último tercio | Coquimbo (12 partidos), Ñublense (4) |
| `jugadores_wyscout_temporada.csv` | Wyscout temporada Coquimbo: edad, altura, xG, xA, pases | 25 |
| `jugadores_wyscout_lideres_liga.csv` | rankings Wyscout de liga (goleadores, jugadas clave, toques en área, duelos def.) | top de los 16 clubes |
| `jugadores_notas_wyscout.csv` | lectura cualitativa de jugadores clave de cada rival | 8 rivales |
| `jugadores_carrera.csv` | minutos por temporada y totales de carrera | 9 jugadores de Coquimbo |
| `jugadores_creadores_2025.csv` | líderes de asistencias 2025 (sin club en la fuente) | 50 |
| `jugadores_sin_cruce.csv` | nombres de otras fuentes que no calzan (o calzan con 2) en los planteles CFDB: revisar a mano | — |

Llave común: `id_cfdb`. El cruce de nombres compara palabras sin tildes, acepta iniciales («M. Fernández»)
y desempata por posición; si un nombre no está en su club lo busca en el resto de la liga y lo anota en
`otros_clubes` (traspasos durante el año). `datos.universo()` y `datos.ficha(id_cfdb)` leen todo esto.

### CFDB por tandas
CFDB se consulta por su conector y corta en **100 consultas al día** (se reinicia a las 00:00 UTC).
Los planteles (`fuentes/cfdb/planteles_2026.csv`) ya están completos; las estadísticas por jugador
(`fuentes/cfdb/player_season_stats_2026.csv`) se van sumando con `herramientas/cfdb_agregar.py`.
Mientras tanto, `estado = pendiente` en `jugadores_cfdb_2026.csv`.

### Avisos
- Las métricas avanzadas de CFDB (rating, pases clave, entradas, etc.) parecen congeladas a mediados de
  septiembre: coinciden con las de `jugadores_temporada.csv`, mientras PJ, minutos y goles sí están al
  7-12. No mezclar por 90' avanzadas con minutos actuales sin tenerlo en cuenta.
- `estado = sin_avanzadas`: CFDB no tiene métricas avanzadas para ese jugador (o las trae todas en 0 con
  rating nulo, que es lo mismo). Quedan vacías, no en 0.
- datalabs trae algunos jugadores duplicados con distinta ortografía (p. ej. «Martín Valdés» / «Martin
  Valdes»); se conservan tal cual y el universo los junta en el mismo `id_cfdb`.
- `_udechile_roster.json` es un subconjunto de `rosters.js` y no se extrae aparte.
- La nómina formativa (`formativo_roster.js`) no trae métricas y tiene fechas de nacimiento de menores:
  no entra al universo.

## Modelos ideales por puesto — `modelos_puesto.py`

13 perfiles (arquero, laterales, central izq. constructor, central der. de duelo, dos volantes de
contención —recuperador y organizador—, creación, box to box, extremos por lado, centrodelantero y
delantero de vocación defensiva). Cada perfil fija métricas y pesos, su zona en el modelo de 18 y su
carril. El "ideal" es el percentil 80 de la liga en ese puesto; el índice de encaje (0-100) es el
promedio ponderado de percentiles del jugador dentro de su puesto, por 90'.

- `modelos_puesto_perfiles.csv`: perfil, métrica, peso, sentido, mediana de liga e ideal.
- `modelos_puesto_ranking.csv`: índice, ranking, confianza, valores por 90' y percentiles de cada jugador.
- `modelos_puesto.js` + `modelos_puesto.html`: la página con la cancha de 18 zonas y el top 10.

Corre después de `extraer_jugadores.py`; a medida que se completa el barrido de CFDB, el pool por puesto
crece solo. Como las avanzadas de CFDB están al corte de septiembre, los /90 usan los minutos de ese
corte (exactos para los jugadores de `jugadores_temporada.csv`, estimados por club para el resto).

## Explorador de jugadores — `explorador.py` + `explorador.html`

Página con los 572 jugadores y filtros dinámicos: club, puesto, minutos, multiposición y cualquier
cantidad de filtros "métrica ≥ / ≤ valor" sobre las 48 métricas (CFDB, datalabs, Wyscout e índices
de los modelos por puesto). Ordena por cualquier columna, abre la ficha completa de cada jugador y
descarga el listado filtrado en CSV. `explorador.py` corre después de `modelos_puesto.py` y se
regenera con cada tanda de CFDB.

`jugadores_posiciones.csv`: todos los puestos que registra cada fuente para cada jugador (plantel CFDB,
sitio, FBref, Wyscout, perfil de carrera), con `multiposicion` (2 o más puestos) y `multilinea`
(2 o más líneas). Es un piso: ninguna fuente trae hoy la posición partido a partido de toda la liga.

## Scouting TrazoXI v1 — `scouting_pro.py` → `scouting_pro.js` / `scouting_pro.html`

Cinco herramientas sobre el universo (correr después de `explorador.py`):
Potential Score (R × M × D × A × C), jugadores similares + comparador, radar por 7 roles tácticos,
detector de infravalorados (`performance_index − market_index`) y alertas automáticas.
Cada componente sin dato queda neutro (1,00) y baja la confianza; nunca se rellena.
Salida tabular: `scouting_pro_jugadores.csv`. Supuestos editables al inicio del script (curva de edad, pesos).

### `jugadores_mercado.csv` — plantilla a llenar (hoy vacía)
| columna | significado |
|---|---|
| id_cfdb, equipo, jugador | llave (id_cfdb de `jugadores_universo.csv`) |
| fecha_nacimiento | AAAA-MM-DD; habilita edad y margen de mejora |
| valor_mercado_eur | valor de mercado en euros (p. ej. Transfermarkt); habilita market_index |
| contrato_hasta | AAAA-MM-DD o AAAA-MM; habilita alerta de contrato por vencer |
| salario_mensual_clp | opcional, aún no se usa en el índice |
| fuente, fecha_consulta | de dónde y cuándo se tomó el dato |

### Llenar `jugadores_mercado.csv` desde Transfermarkt — `herramientas/transfermarkt_a_csv.py`
Corre en un computador con la API abierta [felipeall/transfermarkt-api](https://github.com/felipeall/transfermarkt-api)
encendida en local (`docker build -t transfermarkt-api .` y `docker run -d -p 8000:8000 transfermarkt-api`).
Pide los 16 planteles (una consulta por club, con 2 s de pausa), cruza nombres con `id_cfdb` y escribe
`jugadores_mercado.csv` (fecha de nacimiento, valor en EUR, contrato) y `jugadores_mercado_sin_cruce.csv`.
Con `--lesiones` agrega `jugadores_lesiones.csv` (id_cfdb, temporada, lesion, desde, hasta, dias, partidos_perdidos),
que `scouting_pro.py` usa para descontar disponibilidad y para la alerta de riesgo de lesión.
Los datos son de Transfermarkt: uso interno, no publicar la tabla de valores en el sitio.
