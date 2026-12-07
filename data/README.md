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
