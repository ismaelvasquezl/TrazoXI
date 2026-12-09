#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modelos ideales de jugador por puesto — Primera División 2026 (universo de 16 clubes).

Para cada uno de los 13 perfiles define: qué métricas importan y cuánto (pesos), en qué zonas del
modelo de 18 y en qué carril vive, y cuál es el "jugador ideal" de la liga (percentil 80 de los
jugadores de ese puesto en cada métrica). Luego puntúa a cada jugador con un índice de encaje 0-100
= promedio ponderado de sus percentiles dentro de su puesto, todo por 90'.

Fuentes (nada inventado):
- CFDB player_season_stats (data/jugadores_cfdb_2026.csv + data/jugadores_temporada.csv) [DATO].
- Hudl Wyscout por partido (data/jugadores_wyscout_partido.csv), solo como complemento informativo
  para quien lo tiene (Coquimbo y Ñublense) [DATO Wyscout]; no entra al índice para no favorecer a
  dos clubes.

LÍMITE IMPORTANTE: las métricas avanzadas de CFDB quedaron congeladas a mediados de septiembre
(fechas 16-21/09) mientras los minutos siguen al día. Por eso los /90 de métricas avanzadas usan los
minutos de ESE corte:
  base "exacta"   = minutos de data/jugadores_temporada.csv (mismo corte que las avanzadas).
  base "estimada" = minutos actuales x (minutos al corte / minutos actuales) de su club [INFERENCIA].
Goles, asistencias y tarjetas (al día) se dividen por los minutos actuales.
La zona y el carril de cada perfil son el marco táctico del modelo de 18 zonas [INFERENCIA]: sin datos
de evento con coordenadas no se mide la ocupación real por zona.

Salida: data/modelos_puesto_perfiles.csv, data/modelos_puesto_ranking.csv y modelos_puesto.js.
Uso: python3 modelos_puesto.py   (tras extraer_jugadores.py)
"""
import csv, json, statistics
from pathlib import Path

import datos
from datos import equipo_canonico as canon

BASE = Path(__file__).resolve().parent
MIN_BASE = 450   # minutos mínimos (al corte de las avanzadas) para entrar al modelo
P_IDEAL = 80     # el "jugador ideal" = percentil 80 de la liga en su puesto

# ------------------------------------------------------------------ 1. perfiles
# signo -1 = menos es mejor. Zonas del modelo de 18 (6 bandas x 3 carriles, desde la defensa propia):
# carril izq = Z1,4,7,10,13,16 · centro = Z2,5,8,11,14,17 · der = Z3,6,9,12,15,18.
DISC = [("faltas_90", .5, -1), ("tarjetas_90", .5, -1)]  # disciplina, se reparte dentro del peso dado
PERFILES = [
    dict(id="GK", nombre="Arquero", pos=["GK"], carril="centro", zonas=[2, 5],
         rol="Último defensor y +1 de la salida (Juego de Posición): ataja, sostiene el marcador y da el primer pase.",
         m=[("atajadas_90", .30, 1), ("pct_atajadas", .30, 1), ("goles_recibidos_90", .20, -1),
            ("pase_pct", .10, 1), ("rating", .10, 1)]),
    dict(id="LI", nombre="Lateral izquierdo", pos=["LB"], carril="izquierdo", zonas=[4, 7, 10, 13, 16],
         rol="Da amplitud por la banda izquierda, llega a Z13/Z16 a centrar y vuelve a cerrar en Z4/Z7.",
         m=[("pases_clave_90", .20, 1), ("big_chances_90", .15, 1), ("asist_90", .05, 1), ("regates_90", .10, 1),
            ("entradas_90", .15, 1), ("intercepciones_90", .15, 1), ("duelos_90", .10, 1), ("pase_pct", .10, 1)]),
    dict(id="CI", nombre="Defensor central por izquierda (constructor)", pos=["CB"], carril="centro-izquierdo",
         zonas=[2, 1, 5], rol="Central del lado de salida: se abre y retrasa para iniciar (Z2→Z5), corta "
         "pases interiores y cubre la espalda del lateral (Z1).",
         m=[("pase_pct", .25, 1), ("intercepciones_90", .20, 1), ("duelos_90", .20, 1), ("entradas_90", .10, 1),
            ("pases_clave_90", .10, 1), ("disciplina", .15, 1)]),
    dict(id="CD", nombre="Defensor central por derecha (duelo y cobertura)", pos=["CB"], carril="centro-derecho",
         zonas=[2, 3, 6], rol="Central de choque: gana el duelo con el 9, anticipa y cubre la espalda del "
         "lateral derecho (Z3/Z6).",
         m=[("duelos_90", .30, 1), ("entradas_90", .20, 1), ("intercepciones_90", .20, 1), ("pase_pct", .15, 1),
            ("disciplina", .15, 1)]),
    dict(id="LD", nombre="Lateral derecho", pos=["RB"], carril="derecho", zonas=[6, 9, 12, 15, 18],
         rol="Da amplitud por la banda derecha, llega a Z15/Z18 a centrar y vuelve a cerrar en Z6/Z9.",
         m=[("pases_clave_90", .20, 1), ("big_chances_90", .15, 1), ("asist_90", .05, 1), ("regates_90", .10, 1),
            ("entradas_90", .15, 1), ("intercepciones_90", .15, 1), ("duelos_90", .10, 1), ("pase_pct", .10, 1)]),
    dict(id="VC-R", nombre="Volante de contención · recuperador", pos=["DM", "CM"], carril="centro", zonas=[5, 8],
         rol="Protege Z8 delante de los centrales: muerde, gana duelos y corta líneas de pase.",
         m=[("entradas_90", .30, 1), ("intercepciones_90", .25, 1), ("duelos_90", .25, 1), ("pase_pct", .10, 1),
            ("disciplina", .10, 1)]),
    dict(id="VC-O", nombre="Volante de contención · organizador (pivote de salida)", pos=["DM", "CM"],
         carril="centro", zonas=[5, 8, 2],
         rol="Baja como tercer central en la salida (Z2/Z5) para dar el hombre libre y ordena el juego desde Z8.",
         m=[("pase_pct", .35, 1), ("intercepciones_90", .20, 1), ("pases_clave_90", .15, 1), ("duelos_90", .15, 1),
            ("disciplina", .15, 1)]),
    dict(id="VCR", nombre="Volante de creación", pos=["AM", "CM", "SS"], carril="centro y medios espacios",
         zonas=[11, 14, 10, 12],
         rol="Recibe entre líneas en Z11/Z14 y los medios espacios (Z10/Z12): filtra, asiste y crea la ocasión.",
         m=[("pases_clave_90", .30, 1), ("big_chances_90", .25, 1), ("asist_90", .15, 1), ("regates_90", .15, 1),
            ("tiros_90", .05, 1), ("pase_pct", .10, 1)]),
    dict(id="BTB", nombre="Volante mixto (box to box)", pos=["CM", "DM", "AM"], carril="centro", zonas=[8, 11, 14, 17],
         rol="Recorre de área a área: recupera en Z8, conduce por Z11 y llega a Z14/Z17 a rematar.",
         m=[("entradas_90", .15, 1), ("intercepciones_90", .10, 1), ("duelos_90", .15, 1), ("pases_clave_90", .15, 1),
            ("tiros_90", .15, 1), ("goles_90", .10, 1), ("regates_90", .10, 1), ("pase_pct", .10, 1)]),
    dict(id="ED", nombre="Extremo por derecha", pos=["RW"], carril="derecho", zonas=[12, 15, 18],
         rol="Fija al lateral rival en la banda derecha y desequilibra en Z15/Z18: encara, centra o diagonaliza a rematar.",
         m=[("regates_90", .25, 1), ("pases_clave_90", .20, 1), ("big_chances_90", .15, 1), ("tiros_arco_90", .15, 1),
            ("goles_90", .15, 1), ("asist_90", .10, 1)]),
    dict(id="EI", nombre="Extremo por izquierda", pos=["LW"], carril="izquierdo", zonas=[10, 13, 16],
         rol="Fija al lateral rival en la banda izquierda y desequilibra en Z13/Z16: encara, centra o diagonaliza a rematar.",
         m=[("regates_90", .25, 1), ("pases_clave_90", .20, 1), ("big_chances_90", .15, 1), ("tiros_arco_90", .15, 1),
            ("goles_90", .15, 1), ("asist_90", .10, 1)]),
    dict(id="CF", nombre="Centrodelantero", pos=["CF", "FW"], carril="centro", zonas=[17, 14],
         rol="Referencia de área en Z17: convierte, pisa el área y juega de espaldas hacia Z14.",
         m=[("goles_90", .35, 1), ("tiros_arco_90", .25, 1), ("tiros_90", .15, 1), ("duelos_90", .10, 1),
            ("asist_90", .10, 1), ("big_chances_90", .05, 1)]),
    dict(id="DD", nombre="Delantero de vocación defensiva", pos=["CF", "FW", "SS"], carril="centro",
         zonas=[17, 14, 11],
         rol="Primera línea de presión: incomoda la salida rival, gana duelos, baja a Z11/Z14 a asociarse y aun así aporta gol.",
         m=[("entradas_90", .25, 1), ("duelos_90", .25, 1), ("intercepciones_90", .15, 1), ("pases_clave_90", .10, 1),
            ("goles_90", .15, 1), ("tiros_arco_90", .10, 1)]),
]
NOMBRE_METRICA = {
    "atajadas_90": "atajadas /90", "pct_atajadas": "% atajadas (atajadas / (atajadas + goles recibidos))",
    "goles_recibidos_90": "goles recibidos /90", "pase_pct": "% pases acertados", "rating": "rating CFDB",
    "pases_clave_90": "pases clave /90", "big_chances_90": "ocasiones claras creadas /90",
    "asist_90": "asistencias /90", "regates_90": "regates exitosos /90", "entradas_90": "entradas /90",
    "intercepciones_90": "intercepciones /90", "duelos_90": "duelos ganados /90", "tiros_90": "remates /90",
    "tiros_arco_90": "remates al arco /90", "goles_90": "goles /90", "faltas_90": "faltas /90",
    "tarjetas_90": "amarillas + 3 x rojas /90", "disciplina": "disciplina (menos faltas y tarjetas /90)",
}

# ------------------------------------------------------------------ 2. base de jugadores
uni = {str(u["id_cfdb"]): u for u in datos.universo()}
por_corto = {}
for u in uni.values():
    for n in (u["nombre_trazoxi"] or "").split(" | "):
        if n:
            por_corto[(u["equipo"], n)] = u
cfdb = {str(r["id_cfdb"]): r for r in datos.leer_jugadores("jugadores_cfdb_2026")}

AV = ["pases_clave", "tiros", "tiros_arco", "big_chances", "entradas", "intercepciones", "duelos_ganados",
      "regates", "faltas", "atajadas", "goles_recibidos"]
base = {}
for r in datos.jugadores():  # snapshot del corte de septiembre (PR 1): minutos y avanzadas coherentes
    u = por_corto.get((canon(r["equipo"]), r["jugador"]))
    if not u:
        continue
    i = str(u["id_cfdb"])
    actual = cfdb.get(i) or {}
    if actual.get("estado") not in ("ok", "sin_avanzadas"):  # aún sin consultar: todo del corte de septiembre
        actual = {}
    base[i] = dict(id_cfdb=i, equipo=u["equipo"], jugador=u["jugador"], corto=r["jugador"],
                   pos=u["pos"] or r["pos"], min_base=r["min"], base_tipo="exacta",
                   min_actual=actual.get("min") or r["min"], pj=actual.get("pj") or r["pj"],
                   goles=actual.get("goles", r["goles"]), asist=actual.get("asist", r["asist"]),
                   amarillas=actual.get("amarillas", r["amarillas"]), rojas=actual.get("rojas", r["rojas"]),
                   rating=r["rating"], pase_pct=r["pase_pct"], **{k: r[k] for k in AV})

# factor de corte por club = minutos al corte / minutos actuales de los jugadores con base exacta
fac = {}
for b in base.values():
    f = fac.setdefault(b["equipo"], [0, 0])
    f[0] += b["min_base"] or 0
    f[1] += b["min_actual"] or 0
fac_liga = sum(f[0] for f in fac.values()) / sum(f[1] for f in fac.values())
fac = {e: f[0] / f[1] for e, f in fac.items() if f[1] > 3000}

for i, c in cfdb.items():
    if i in base or c["estado"] != "ok":
        continue
    u = uni[i]
    k = fac.get(u["equipo"], fac_liga)
    base[i] = dict(id_cfdb=i, equipo=u["equipo"], jugador=u["jugador"], corto=u["nombre_trazoxi"] or "",
                   pos=u["pos"], min_base=round(c["min"] * k), base_tipo="estimada", min_actual=c["min"], pj=c["pj"],
                   goles=c["goles"], asist=c["asist"], amarillas=c["amarillas"], rojas=c["rojas"],
                   rating=c["rating"], pase_pct=c["pase_pct"], **{a: c[a] for a in AV})


def p90(v, m):
    return None if v is None or not m else v * 90 / m


for b in base.values():
    mb, ma = b["min_base"], b["min_actual"]
    b.update(pases_clave_90=p90(b["pases_clave"], mb), big_chances_90=p90(b["big_chances"], mb),
             regates_90=p90(b["regates"], mb), entradas_90=p90(b["entradas"], mb),
             intercepciones_90=p90(b["intercepciones"], mb), duelos_90=p90(b["duelos_ganados"], mb),
             tiros_90=p90(b["tiros"], mb), tiros_arco_90=p90(b["tiros_arco"], mb), faltas_90=p90(b["faltas"], mb),
             atajadas_90=p90(b["atajadas"], mb), goles_recibidos_90=p90(b["goles_recibidos"], mb),
             goles_90=p90(b["goles"], ma), asist_90=p90(b["asist"], ma),
             tarjetas_90=p90((b["amarillas"] or 0) + 3 * (b["rojas"] or 0), ma))
    sv, gc = b["atajadas"], b["goles_recibidos"]
    b["pct_atajadas"] = 100 * sv / (sv + gc) if sv is not None and gc is not None and sv + gc else None

# complemento Wyscout por 90' (solo informativo)
wy = {}
for r in datos.leer_jugadores("jugadores_wyscout_partido"):
    w = wy.setdefault((r["equipo"], r["jugador"]), dict(min=0, xg=0, xa=0, prog=0, prog_n=0))
    w["min"] += r["min"] or 0
    w["xg"] += r["xg"] or 0
    w["xa"] += r["xa"] or 0
    if r["pases_prog"] is not None:
        w["prog"] += r["pases_prog"]
        w["prog_n"] += r["min"] or 0
wy_id = {}
for u in uni.values():
    for n in (u["nombre_wyscout"] or "").split(" | "):
        w = wy.get((u["equipo"], n))
        if w and w["min"] >= 180:
            wy_id[str(u["id_cfdb"])] = dict(min=w["min"], xg_90=round(w["xg"] * 90 / w["min"], 2),
                                            xa_90=round(w["xa"] * 90 / w["min"], 2))

# ------------------------------------------------------------------ 3. modelo
def pct_rank(v, vals):
    """percentil 0-100 de v dentro de vals (empates al medio)."""
    if v is None or not vals:
        return None
    menor = sum(1 for x in vals if x < v)
    igual = sum(1 for x in vals if x == v)
    return 100 * (menor + 0.5 * igual) / len(vals)


def cuantil(vals, q):
    s = sorted(vals)
    if not s:
        return None
    k = (len(s) - 1) * q / 100
    a, b = int(k), min(int(k) + 1, len(s) - 1)
    return s[a] + (s[b] - s[a]) * (k - a)


perfiles_out, ranking = [], []
for P in PERFILES:
    pool = [b for b in base.values() if b["pos"] in P["pos"] and (b["min_base"] or 0) >= MIN_BASE]
    met = []
    for m, w, sgn in P["m"]:
        if m == "disciplina":
            met += [(mm, w * ww, s) for mm, ww, s in DISC]
        else:
            met.append((m, w, sgn))
    vals = {m: [b[m] for b in pool if b[m] is not None] for m, _, _ in met}
    for m, w, sgn in met:
        ideal = cuantil(vals[m], P_IDEAL if sgn > 0 else 100 - P_IDEAL)
        perfiles_out.append(dict(perfil=P["id"], nombre=P["nombre"], posiciones="/".join(P["pos"]),
                                 carril=P["carril"], zonas=" ".join(f"Z{z}" for z in P["zonas"]), rol=P["rol"],
                                 metrica=m, descripcion=NOMBRE_METRICA[m], peso=round(w, 3),
                                 sentido="mayor" if sgn > 0 else "menor",
                                 mediana_liga=round(statistics.median(vals[m]), 2) if vals[m] else "",
                                 ideal=round(ideal, 2) if ideal is not None else "", n_pool=len(pool)))
    filas = []
    for b in pool:
        tot = acc = 0
        det = {}
        for m, w, sgn in met:
            pr = pct_rank(b[m], vals[m])
            if pr is None:
                continue
            pr = pr if sgn > 0 else 100 - pr
            det[m] = round(pr)
            tot += w * pr
            acc += w
        if acc < 0.7:  # le faltan métricas que pesan 30% o más: no se puntúa
            continue
        filas.append(dict(perfil=P["id"], nombre_perfil=P["nombre"], id_cfdb=b["id_cfdb"], jugador=b["jugador"],
                          corto=b["corto"], equipo=b["equipo"], pos=b["pos"], min_base=b["min_base"],
                          base_tipo=b["base_tipo"], min_actual=b["min_actual"], indice=round(tot / acc, 1),
                          cobertura_pesos=round(acc, 2),
                          confianza="alta" if b["base_tipo"] == "exacta" and len(pool) >= 12 else "media",
                          percentiles=json.dumps(det, ensure_ascii=False),
                          **{f"v_{m}": (round(b[m], 2) if b[m] is not None else "") for m, _, _ in met},
                          **(wy_id.get(b["id_cfdb"]) and {"wy_xg_90": wy_id[b["id_cfdb"]]["xg_90"],
                                                          "wy_xa_90": wy_id[b["id_cfdb"]]["xa_90"]} or {})))
    filas.sort(key=lambda r: -r["indice"])
    for k, r in enumerate(filas, 1):
        r["ranking"] = k
    ranking += filas
    P["n_pool"] = len(pool)
    P["n_equipos"] = len({b["equipo"] for b in pool})

# ------------------------------------------------------------------ 4. salidas
with open(BASE / "data" / "modelos_puesto_perfiles.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(perfiles_out[0]))
    w.writeheader()
    w.writerows(perfiles_out)
cols = ["perfil", "nombre_perfil", "ranking", "id_cfdb", "jugador", "corto", "equipo", "pos", "indice", "confianza",
        "base_tipo", "min_base", "min_actual", "cobertura_pesos", "wy_xg_90", "wy_xa_90", "percentiles"]
cols += sorted({k for r in ranking for k in r if k.startswith("v_")})
with open(BASE / "data" / "modelos_puesto_ranking.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(ranking)

# base por 90' de todos los jugadores con avanzadas (la usa explorador.py)
M90 = ["pases_clave_90", "big_chances_90", "regates_90", "entradas_90", "intercepciones_90", "duelos_90", "tiros_90",
       "tiros_arco_90", "faltas_90", "atajadas_90", "goles_recibidos_90", "goles_90", "asist_90", "tarjetas_90",
       "pct_atajadas", "pase_pct", "rating"]
with open(BASE / "data" / "jugadores_metricas_90.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_cfdb", "equipo", "jugador", "pos", "base_tipo", "min_base", "min_actual"] + M90)
    for b in sorted(base.values(), key=lambda b: (b["equipo"], b["jugador"])):
        w.writerow([b["id_cfdb"], b["equipo"], b["jugador"], b["pos"], b["base_tipo"], b["min_base"], b["min_actual"]] +
                   ["" if b[m] is None else round(b[m], 3) for m in M90])

cob = dict(con_avanzadas=len(base), exactas=sum(b["base_tipo"] == "exacta" for b in base.values()),
           equipos=len({b["equipo"] for b in base.values()}), universo=len(uni),
           cfdb_pendientes=sum(1 for c in cfdb.values() if c["estado"] == "pendiente"))
out = dict(meta=dict(
    fuente="CFDB player_season_stats (avanzadas al corte 16-21/09; goles, asist. y tarjetas al día) [DATO]. "
           "Complemento Hudl Wyscout xG/xA por 90 donde existe [DATO Wyscout].",
    metodo=f"Por 90'. Percentil dentro del puesto (jugadores con >= {MIN_BASE}' al corte). Índice = promedio "
           f"ponderado de percentiles (0-100). Jugador ideal = percentil {P_IDEAL} de la liga en cada métrica.",
    limite="Avanzadas congeladas a mediados de septiembre en CFDB. Base 'estimada' = minutos al corte inferidos por "
           "club [INFERENCIA]. Zonas y carriles = marco táctico, no ocupación medida (sin datos x,y). "
           "Lateralidad de centrales sin dato: los perfiles izq/der son arquetipos y comparten candidatos.",
    cobertura=cob, factor_corte_liga=round(fac_liga, 3)),
    perfiles=[dict(id=P["id"], nombre=P["nombre"], rol=P["rol"], carril=P["carril"], zonas=P["zonas"],
                   pos=P["pos"], n_pool=P["n_pool"], n_equipos=P["n_equipos"],
                   metricas=[dict(m=r["metrica"], d=r["descripcion"], peso=r["peso"], sentido=r["sentido"],
                                  mediana=r["mediana_liga"], ideal=r["ideal"]) for r in perfiles_out
                             if r["perfil"] == P["id"]],
                   top=[{k: r.get(k) for k in ("ranking", "jugador", "corto", "equipo", "pos", "indice",
                                               "confianza", "base_tipo", "min_base", "wy_xg_90", "wy_xa_90")}
                        | {"pct": json.loads(r["percentiles"])}
                        for r in ranking if r["perfil"] == P["id"]][:10],
                   coquimbo=[{k: r.get(k) for k in ("ranking", "jugador", "corto", "indice", "confianza")}
                             for r in ranking if r["perfil"] == P["id"] and r["equipo"] == "Coquimbo Unido"])
              for P in PERFILES])
(BASE / "modelos_puesto.js").write_text(
    "// Modelos ideales por puesto — modelos_puesto.py (CFDB). NO editar a mano.\nconst MODELOS=" +
    json.dumps(out, ensure_ascii=False) + ";\n", encoding="utf-8")

print(f"Base: {cob['con_avanzadas']} jugadores con avanzadas ({cob['exactas']} con minutos exactos), "
      f"{cob['equipos']} clubes; {cob['cfdb_pendientes']} aún pendientes en CFDB. Factor corte liga {fac_liga:.2f}")
for P in PERFILES:
    top = [r for r in ranking if r["perfil"] == P["id"]][:3]
    print(f"{P['id']:5s} pool {P['n_pool']:3d} ({P['n_equipos']} clubes) · " +
          " · ".join(f"{r['jugador'].split()[0]} {r['jugador'].split()[-1] if len(r['jugador'].split())>1 else ''} ({r['equipo'][:10]}) {r['indice']}" for r in top))
