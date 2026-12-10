#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scouting TrazoXI v1 — datos para scouting_pro.html.

Cinco herramientas sobre el universo de 16 clubes (explorador.js + data/*.csv):
  1. TrazoXI Potential Score = Rendimiento actual x Margen de mejora x Disponibilidad x Ajuste contextual
     (x Consistencia, solo donde hay Wyscout partido a partido).
  2. performance_index (0-100) y, si se llena data/jugadores_mercado.csv, market_index y
     undervaluation = performance_index - market_index.
  3. Vectores por 90' para el buscador de jugadores similares (la distancia se calcula en la página).
  4. Score por rol táctico (7 roles), percentil ponderado dentro de los jugadores elegibles.
  5. Alertas de scouting automáticas.

Regla de la casa: nada inventado. Cada componente dice de dónde sale y qué cobertura tiene.
  DATO        = viene tal cual de la fuente (CFDB, datalabs, Wyscout).
  INFERENCIA  = cálculo propio sobre datos (percentiles, cuotas de minutos, CV).
  HIPÓTESIS   = supuesto de modelo (curva de edad, peso del contexto). Se puede cambiar abajo.

LÍMITES CONOCIDOS (dic 2026):
  - Avanzadas CFDB por 90' solo para ~132 jugadores (corte 16-21/09, ver modelos_puesto.py).
    Si están data/jugadores_apifootball_2026.csv (y _2025) —privados, los copia la Action "Scouting -> página"
    de trazoxi-datos— TODAS las métricas por 90', minutos, amarillas y la tendencia 2025->2026 pasan a
    API-Football (temporada completa, ~460 jugadores). Sin "ocasiones claras" (no las trae). Ver herramientas/apifootball.py.
  - Edad: data/jugadores_mercado.csv (Transfermarkt), Wyscout temporada (Coquimbo) o API-Football.
  - Historial: líderes de asistencias 2025 (datalabs, 50 jugadores) para la tendencia 2025 -> 2026.
  - Consistencia: Wyscout por partido solo Coquimbo y Ñublense.
  - Lesiones, valor de mercado y contrato: se activan con herramientas/transfermarkt_a_csv.py (corre en un
    computador con la API local felipeall/transfermarkt-api), que llena data/jugadores_mercado.csv y, con
    --lesiones, data/jugadores_lesiones.csv. Salario: sin fuente.

Salida: scouting_pro.js (const SCOUTING_PRO={...}) y data/scouting_pro_jugadores.csv.
Uso: python3 scouting_pro.py   (después de extraer_jugadores.py, modelos_puesto.py y explorador.py)
"""
import csv, json, math, statistics, subprocess, unicodedata
from datetime import date
from pathlib import Path

import datos
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "herramientas"))
import apifootball  # noqa: E402  (métricas por 90' de API-Football, si sus CSV privados están presentes)

BASE = Path(__file__).resolve().parent
HOY = date(2026, 12, 7)
MIN_BASE = 450          # minutos mínimos (al corte de avanzadas) para entrar al pool de percentiles
PJ_TEMPORADA = 30       # la Primera División 2026 se jugó a 30 fechas (CFDB, tabla final) [DATO]

# ------------------------------------------------------------------ supuestos editables [HIPÓTESIS]
EDAD_PICO = {"ARQ": 30, "DEF": 28, "MED": 27, "DEL": 27}  # edad de pico típica por línea
MARGEN_POR_ANIO = 0.025      # +2,5% de margen por cada año bajo el pico (y -2,5% por año sobre él)
MARGEN_RANGO = (0.85, 1.25)
TENDENCIA_PESO = 0.05        # +-5% de margen según la tendencia de G+A/90 2025 -> 2026
CONTEXTO_PESO = 0.08         # +-8% según la fuerza del equipo (mismo número en equipo débil = más mérito)
DISP_PISO = 0.5              # disponibilidad mínima (jugador sin minutos) y techo al 70% de los minutos
DISP_TECHO_CUOTA = 0.70
CONSIST_PESO = 0.15          # hasta -15% por irregularidad partido a partido (solo Wyscout)
LESION_PESO = 0.20           # hasta -20% de disponibilidad por días lesionado en 12 meses (tope a 120 días)

LINEA = {"GK": "ARQ", "CB": "DEF", "LB": "DEF", "RB": "DEF", "DM": "MED", "CM": "MED", "AM": "MED",
         "SS": "DEL", "LW": "DEL", "RW": "DEL", "CF": "DEL"}

# ------------------------------------------------------------------ roles tácticos
# (métrica, peso, sentido). "disciplina" = menos faltas y tarjetas /90.
ROLES = [
    dict(id="EIC", nombre="Extremo invertido creador", pos=["LW", "RW", "AM", "SS"],
         desc="Parte de banda hacia dentro: crea ocasiones, encara y remata con su perfil hábil.",
         m=[("pases_clave_90", .25, 1), ("big_chances_90", .20, 1), ("regates_90", .20, 1),
            ("tiros_arco_90", .15, 1), ("asist_90", .10, 1), ("goles_90", .10, 1)],
         falta="Sin datos de zona de recepción ni pie: no se distingue 'invertido' de extremo puro."),
    dict(id="DMV", nombre="Delantero móvil", pos=["CF", "SS", "LW", "RW"],
         desc="Delantero que sale del área, conduce y asocia, sin dejar de rematar.",
         m=[("goles_90", .25, 1), ("tiros_arco_90", .15, 1), ("regates_90", .20, 1),
            ("pases_clave_90", .15, 1), ("big_chances_90", .10, 1), ("duelos_90", .15, 1)],
         falta="Sin datos de desmarques ni mapas de calor: la movilidad se aproxima con regates y creación."),
    dict(id="B2B", nombre="Mediocampista box-to-box", pos=["CM", "DM", "AM"],
         desc="Recupera, conduce y llega al área rival.",
         m=[("entradas_90", .15, 1), ("intercepciones_90", .10, 1), ("duelos_90", .20, 1),
            ("pases_clave_90", .15, 1), ("tiros_90", .10, 1), ("goles_90", .10, 1),
            ("regates_90", .10, 1), ("pase_pct", .10, 1)],
         falta="Sin distancia recorrida ni toques en área de toda la liga."),
    dict(id="PIV", nombre="Pivote de contención", pos=["DM", "CM"],
         desc="Protege delante de los centrales: corta, gana duelos y entrega simple.",
         m=[("entradas_90", .25, 1), ("intercepciones_90", .25, 1), ("duelos_90", .20, 1),
            ("pase_pct", .20, 1), ("disciplina", .10, 1)],
         falta="Sin recuperaciones totales en CFDB: se usan entradas + intercepciones."),
    dict(id="LOF", nombre="Lateral ofensivo", pos=["LB", "RB"],
         desc="Profundiza por banda y aporta en ataque sin regalar su espalda.",
         m=[("pases_clave_90", .20, 1), ("big_chances_90", .15, 1), ("asist_90", .10, 1),
            ("regates_90", .15, 1), ("duelos_90", .15, 1), ("entradas_90", .10, 1),
            ("intercepciones_90", .15, 1)],
         falta="CFDB no trae centros ni pases progresivos de toda la liga: se aproximan con pases clave, "
               "ocasiones creadas y regates [INFERENCIA]. Wyscout los tiene solo para Coquimbo y Ñublense."),
    dict(id="CPR", nombre="Central progresivo", pos=["CB"],
         desc="Central que inicia y rompe líneas con pase o conducción.",
         m=[("pase_pct", .30, 1), ("pases_clave_90", .15, 1), ("regates_90", .10, 1),
            ("intercepciones_90", .20, 1), ("duelos_90", .15, 1), ("disciplina", .10, 1)],
         falta="Sin pases progresivos de toda la liga: la progresión se aproxima con % de pase, pases clave "
               "y regates [INFERENCIA]."),
    dict(id="ADS", nombre="Arquero de salida", pos=["GK"],
         desc="Arquero que participa en la salida sin perder solidez bajo los tres palos.",
         m=[("pase_pct", .40, 1), ("pct_atajadas", .25, 1), ("atajadas_90", .15, 1),
            ("goles_recibidos_90", .20, -1)],
         falta="Muestra muy chica de arqueros con avanzadas; sin pases largos ni salidas por alto."),
]

# vector de similitud (todas por 90' o %)
SIM_METRICAS = ["goles_90", "asist_90", "tiros_90", "tiros_arco_90", "pases_clave_90", "big_chances_90",
                "regates_90", "pase_pct", "entradas_90", "intercepciones_90", "duelos_90", "faltas_90"]
SIM_GK = ["atajadas_90", "pct_atajadas", "goles_recibidos_90", "pase_pct"]


# ------------------------------------------------------------------ utilidades
def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(s.replace(".", " ").split())


def num(x):
    if x in (None, ""):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def pct_rank(v, vals):
    """percentil 0-100 de v dentro de vals (empates al medio)."""
    if v is None or not vals:
        return None
    menos = sum(1 for x in vals if x < v)
    igual = sum(1 for x in vals if x == v)
    return 100.0 * (menos + 0.5 * igual) / len(vals)


def clip(x, a, b):
    return max(a, min(b, x))


def nombres(u, col):
    return [n for n in (u.get(col) or "").split(" | ") if n]


def leer_csv(nombre):
    p = BASE / "data" / f"{nombre}.csv"
    if not p.exists():
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------ 1. carga
raw = subprocess.run(["node", str(BASE / "herramientas" / "js_a_json.js"), str(BASE / "explorador.js")],
                     capture_output=True, text=True, check=True).stdout
EXP = json.loads(raw)["EXPLORADOR"]
uni = {str(u["id_cfdb"]): u for u in datos.universo()}
m90 = {r["id_cfdb"]: r for r in leer_csv("jugadores_metricas_90")}
cfdb = {r["id_cfdb"]: r for r in leer_csv("jugadores_cfdb_2026")}
dl = {}
for r in leer_csv("jugadores_datalabs_2026"):
    dl.setdefault(r["jugador"], []).append(r)
wy_temp = {r["jugador"]: r for r in leer_csv("jugadores_wyscout_temporada")}
wy_part = {}
for r in leer_csv("jugadores_wyscout_partido"):
    wy_part.setdefault((r["equipo"], r["jugador"]), []).append(r)
cre25 = {}
for r in leer_csv("jugadores_creadores_2025"):
    cre25.setdefault(norm(r["jugador"]), []).append(r)
mercado = {r["id_cfdb"]: r for r in leer_csv("jugadores_mercado") if r.get("id_cfdb")}
lesiones = {}  # id_cfdb -> [filas] (herramientas/transfermarkt_a_csv.py --lesiones) [DATO TM]
for r in leer_csv("jugadores_lesiones"):
    lesiones.setdefault(r["id_cfdb"], []).append(r)
HAY_LESIONES = bool(lesiones) or (BASE / "data" / "jugadores_lesiones.csv").exists()

# API-Football (temporada completa, 16 clubes). Si está, reemplaza a CFDB como fuente ÚNICA de las métricas
# por 90' para que todos los percentiles comparen lo mismo [DATO API-Football + INFERENCIA del cruce]
AF26_FILAS = apifootball.leer(2026)
MODO_AF = bool(AF26_FILAS)
af26 = {}
if MODO_AF:
    af26 = apifootball.cruzar([(str(p["id"]), p["n"], p["eq"], num(p["v"].get("min"))) for p in EXP["jugadores"]],
                              AF26_FILAS)
af25 = {}  # apif_jugador_id -> totales 2025 (sumando clubes si cambió de equipo)
for r in apifootball.leer(2025):
    t = af25.setdefault(r["apif_jugador_id"], dict(min=0.0, goles=0.0, asist=0.0))
    t["min"] += num(r.get("games_minutes")) or 0
    t["goles"] += num(r.get("goals_total")) or 0
    t["asist"] += num(r.get("goals_assists")) or 0
FUENTE_90 = "API-Football (temporada completa)" if MODO_AF else "CFDB (corte 16-21/09)"


def fecha(s):
    try:
        y, m, d = (int(x) for x in s[:10].split("-"))
        return date(y, m, d)
    except (ValueError, AttributeError):
        return None


def lesiones_12m(i):
    """(días fuera en los últimos 365 días, n° de lesiones que empezaron en ese lapso)."""
    desde = date.fromordinal(HOY.toordinal() - 365)
    dias = n = 0
    for r in lesiones.get(i, []):
        a, b = fecha(r.get("desde")), fecha(r.get("hasta")) or HOY
        if not a or b < desde:
            continue
        dias += (min(b, HOY) - max(a, desde)).days
        n += a >= desde
    return dias, n

# fuerza de equipo: puntos por partido en la tabla CFDB (corte 13-10) [DATO]
tabla = {}
for r in leer_csv("equipos_tabla"):
    e = datos.equipo_canonico(r["equipo"])
    e = {"D. Concepción": "Deportes Concepción", "U. de Concepción": "Universidad de Concepción"}.get(e, e)
    tabla[e] = float(r["pts"]) / float(r["pj"])
ppg_media = statistics.mean(tabla.values())
ppg_sd = statistics.pstdev(tabla.values())
corte_tabla = (leer_csv("equipos_tabla") or [{}])[0].get("fecha_corte", "")

# partidos del club al corte datalabs (23-09) = máximo de PJ (o minutos/90) del plantel en esa fuente [INFERENCIA]
pj_club_dl = {}
for rows in dl.values():
    for r in rows:
        # PJ del plantel o minutos/90 (un jugador con más minutos que PJ x 90 delata partidos no contados)
        pj_club_dl[r["equipo"]] = max(pj_club_dl.get(r["equipo"], 0), int(r["pj"] or 0),
                                      math.ceil((num(r["min"]) or 0) / 90))


# ------------------------------------------------------------------ 2. ficha por jugador
def datalabs_de(u):
    for n in nombres(u, "nombre_datalabs"):
        for r in dl.get(n, []):
            if r["equipo"] == u["equipo"]:
                return r
    return None


def edad_de(u):
    m = mercado.get(str(u["id_cfdb"]))
    if m and m.get("fecha_nacimiento"):
        y, mo, d = (int(x) for x in m["fecha_nacimiento"][:10].split("-"))
        e = HOY.year - y - ((HOY.month, HOY.day) < (mo, d))
        return e, f"fecha de nacimiento ({m.get('fuente') or 'jugadores_mercado.csv'})"
    for n in nombres(u, "nombre_wyscout"):
        r = wy_temp.get(n)
        if r and r.get("edad"):
            return int(float(r["edad"])), f"Wyscout temporada (corte {r['fecha_corte']})"
    return None, None


def consistencia_de(u):
    """CV de 'acciones positivas /90' (pases ok + duelos ok + recuperaciones) por partido, Wyscout."""
    filas = []
    for n in nombres(u, "nombre_wyscout"):
        filas += wy_part.get((u["equipo"], n), [])
    vals = []
    for r in filas:
        mi = num(r["min"])
        if not mi or mi < 45:
            continue
        acc = sum(num(r[k]) or 0 for k in ("pases_ok", "duelos_ok", "recuperaciones"))
        vals.append(acc * 90 / mi)
    if len(vals) < 5 or statistics.mean(vals) == 0:
        return None, len(vals)
    return statistics.pstdev(vals) / statistics.mean(vals), len(vals)


J = []
for p in EXP["jugadores"]:
    u = uni.get(str(p["id"]))
    if not u:
        continue
    v = p["v"]
    pos = p["pos"] or (p["puestos"][0] if p["puestos"] else "")
    linea = LINEA.get(pos, "")
    j = dict(id=str(p["id"]), n=p["n"], corto=p["corto"], eq=p["eq"], pos=pos, linea=linea,
             puestos=p["puestos"], v={k: num(x) for k, x in v.items()}, flags=[])
    mm = m90.get(j["id"])
    j["min_base"] = num(mm["min_base"]) if mm else None
    j["con_avanzadas"] = mm is not None
    a = af26.get(j["id"])
    j["af"] = a if a and (num(a.get("games_minutes")) or 0) > 0 else None
    if MODO_AF:
        # una sola fuente por 90' para todos: el que no cruzó con API-Football queda fuera de los percentiles
        if j["af"]:
            j["v"].update(apifootball.metricas_90(j["af"]))
            j["min_base"] = num(j["af"]["games_minutes"])
            j["con_avanzadas"] = True
        else:
            j["con_avanzadas"] = False
    # minutos y cuota de minutos: CFDB al día si ya se consultó; si no, datalabs al 23-09
    c = cfdb.get(j["id"]) or {}
    d = datalabs_de(u)
    j["dl"] = d
    if j["af"]:
        j["min"], j["pj"] = num(j["af"]["games_minutes"]), num(j["af"].get("games_appearences"))
        j["cuota"] = j["min"] / (PJ_TEMPORADA * 90)
        j["cuota_fuente"] = "API-Football temporada completa / 30 fechas"
    elif c.get("estado") in ("ok", "sin_avanzadas") and num(c.get("min")) is not None:
        j["min"], j["pj"] = num(c["min"]), num(c["pj"])
        j["cuota"] = j["min"] / (PJ_TEMPORADA * 90)
        j["cuota_fuente"] = "CFDB al día / 30 fechas"
    elif d and num(d["min"]) is not None and pj_club_dl.get(d["equipo"]):
        j["min"], j["pj"] = num(d["min"]), num(d["pj"])
        j["cuota"] = j["min"] / (pj_club_dl[d["equipo"]] * 90)
        j["cuota_fuente"] = "datalabs al 23-09 / partidos del club a esa fecha"
    else:
        j["min"] = j["pj"] = j["cuota"] = None
        j["cuota_fuente"] = ""
    if j["cuota"] is not None:
        j["cuota"] = min(1.0, j["cuota"])
    j["edad"], j["edad_fuente"] = edad_de(u)
    nac = fecha((j["af"] or {}).get("nacimiento") or "")
    if j["edad"] is None and nac:  # fecha de nacimiento de API-Football [DATO]
        j["edad"] = HOY.year - nac.year - ((HOY.month, HOY.day) < (nac.month, nac.day))
        j["edad_fuente"] = "fecha de nacimiento (API-Football)"
    j["cv"], j["n_partidos_wy"] = consistencia_de(u)
    # tendencia 2025 -> 2026 en G+A/90 (datalabs creadores 2025, mismo proveedor) [DATO + INFERENCIA]
    j["ga90_25"] = j["ga90_26"] = None
    j["ga_fuente"] = ""
    t25 = af25.get(j["af"]["apif_jugador_id"]) if j["af"] else None
    if t25 and t25["min"] >= MIN_BASE and j["min"] and j["min"] >= MIN_BASE:
        # mismo proveedor los dos años: API-Football 2025 -> 2026 [DATO]
        j["ga90_25"] = (t25["goles"] + t25["asist"]) * 90 / t25["min"]
        j["ga90_26"] = ((num(j["af"].get("goals_total")) or 0) + (num(j["af"].get("goals_assists")) or 0)) * 90 / j["min"]
        j["ga_fuente"] = "API-Football 2025 → 2026"
    for n in ([] if j["ga90_25"] is not None else nombres(u, "nombre_datalabs") + [u["jugador"]]):
        r25 = cre25.get(norm(n))
        if r25 and len(r25) == 1 and (num(r25[0]["min"]) or 0) >= MIN_BASE:
            r25 = r25[0]
            j["ga90_25"] = (num(r25["goles"]) + num(r25["asist"])) * 90 / num(r25["min"])
            break
    if j["ga90_25"] is not None and not j["ga_fuente"]:
        j["ga_fuente"] = "datalabs creadores 2025 → 2026"
        if j["af"] and (j["min"] or 0) >= MIN_BASE:
            j["ga90_26"] = ((num(j["af"].get("goals_total")) or 0) + (num(j["af"].get("goals_assists")) or 0)) * 90 / j["min"]
        elif c.get("estado") in ("ok", "sin_avanzadas") and (num(c.get("min")) or 0) >= MIN_BASE:
            j["ga90_26"] = ((num(c["goles"]) or 0) + (num(c["asist"]) or 0)) * 90 / num(c["min"])
        elif d and (num(d["min"]) or 0) >= MIN_BASE:
            j["ga90_26"] = ((num(d["goles"]) or 0) + (num(d["asist"]) or 0)) * 90 / num(d["min"])
    j["mkt"] = mercado.get(j["id"])
    j["les_dias"], j["les_n"] = lesiones_12m(j["id"]) if HAY_LESIONES else (None, None)
    J.append(j)


def val(j, k):
    if k == "disciplina":
        f, t = j["v"].get("faltas_90"), j["v"].get("tarjetas_90")
        return None if f is None or t is None else -(f + 3 * t) / 4  # menos es mejor, ya con signo
    return j["v"].get(k)


# ------------------------------------------------------------------ 3. roles tácticos
for rol in ROLES:
    pool = [j for j in J if j["con_avanzadas"] and j["pos"] in rol["pos"] and (j["min_base"] or 0) >= MIN_BASE]
    rol["n_pool"] = len(pool)
    dist = {k: [val(j, k) for j in pool if val(j, k) is not None] for k, _, _ in rol["m"]}
    for j in J:
        if not (j["con_avanzadas"] and j["pos"] in rol["pos"]):
            continue
        tot = w = 0
        det = {}
        for k, peso, sentido in rol["m"]:
            x = val(j, k)
            if x is None or not dist[k]:
                continue
            pr = pct_rank(x, dist[k])
            if sentido < 0:
                pr = 100 - pr
            det[k] = round(pr)
            tot += peso * pr
            w += peso
        if w >= 0.6:  # al menos 60% del peso con dato
            j.setdefault("roles", {})[rol["id"]] = dict(s=round(tot / w, 1), p=det,
                                                        muestra=(j["min_base"] or 0) >= MIN_BASE)

# ------------------------------------------------------------------ 4. performance_index
COMP = {"ataque": lambda j: None if j["v"].get("goles_90") is None else j["v"]["goles_90"] + (j["v"].get("asist_90") or 0),
        "creacion": lambda j: None if j["v"].get("pases_clave_90") is None else j["v"]["pases_clave_90"] + (j["v"].get("big_chances_90") or 0),
        "defensa": lambda j: None if j["v"].get("entradas_90") is None else sum(j["v"].get(k) or 0 for k in ("entradas_90", "intercepciones_90", "duelos_90")),
        "minutos": lambda j: j["cuota"]}
PESO_PERF = {"DEL": dict(ataque=.40, creacion=.25, defensa=.10, minutos=.25),
             "MED": dict(ataque=.20, creacion=.30, defensa=.25, minutos=.25),
             "DEF": dict(ataque=.10, creacion=.15, defensa=.50, minutos=.25)}
for linea, pesos in PESO_PERF.items():
    pool = [j for j in J if j["linea"] == linea and j["con_avanzadas"] and (j["min_base"] or 0) >= MIN_BASE]
    dist = {k: [COMP[k](j) for j in pool if COMP[k](j) is not None] for k in pesos}
    for j in J:
        if j["linea"] != linea or not j["con_avanzadas"] or (j["min_base"] or 0) < MIN_BASE:
            continue  # con menos de 450' el índice es ruido (p. ej. un central con 3% de los minutos)
        tot = w = 0
        det = {}
        for k, peso in pesos.items():
            x = COMP[k](j)
            if x is None:
                continue
            det[k] = round(pct_rank(x, dist[k]))
            tot += peso * det[k]
            w += peso
        if w >= 0.75:
            j["perf"] = round(tot / w, 1)
            j["perf_det"] = det
for j in J:  # arqueros: el rol ADS más la cuota de minutos
    if j["linea"] == "ARQ" and j.get("roles", {}).get("ADS") and j["cuota"] is not None and (j["min_base"] or 0) >= MIN_BASE:
        j["perf"] = round(.75 * j["roles"]["ADS"]["s"] + .25 * 100 * min(1, j["cuota"]), 1)
        j["perf_det"] = dict(rol_ADS=j["roles"]["ADS"]["s"], minutos=round(100 * j["cuota"]))

# market_index: solo si hay valor de mercado cargado [DATO externo + INFERENCIA]
con_valor = [j for j in J if j["mkt"] and num(j["mkt"].get("valor_mercado_eur"))]
vals_mkt = [num(j["mkt"]["valor_mercado_eur"]) for j in con_valor]
for j in con_valor:
    base_v = pct_rank(num(j["mkt"]["valor_mercado_eur"]), vals_mkt)
    aj = 0
    if j["edad"] is not None:              # el mercado paga juventud: se descuenta para no confundirla con caro
        aj -= 1.5 * (EDAD_PICO.get(j["linea"], 27) - j["edad"])
    ch = j["mkt"].get("contrato_hasta")
    if ch:                                  # contrato corto = costo de traspaso menor
        anios = (int(ch[:4]) - HOY.year) + (int(ch[5:7]) - HOY.month) / 12 if len(ch) >= 7 else int(ch[:4]) - HOY.year
        aj += 5 * clip(anios - 1.5, -1.5, 2)
    j["market"] = round(clip(base_v + aj, 0, 100), 1)

# ------------------------------------------------------------------ 5. Potential Score
for j in J:
    comp, cob = {}, {}
    # R: rendimiento actual
    if j.get("roles"):
        rid, r = max(j["roles"].items(), key=lambda kv: kv[1]["s"])
        comp["R"] = r["s"]
        cob["R"] = (f"mejor rol táctico ({rid}), percentil por 90' en la liga ({FUENTE_90})"
                    + ("" if r["muestra"] else " · muestra < 450'"))
        j["rol_top"] = rid
    elif j["v"].get("rating_api") is not None and j["dl"] and num(j["dl"]["min"]) and num(j["dl"]["min"]) >= MIN_BASE:
        pool = [x["v"]["rating_api"] for x in J if x["linea"] == j["linea"] and x["v"].get("rating_api") is not None
                and x["dl"] and (num(x["dl"]["min"]) or 0) >= MIN_BASE]
        comp["R"] = round(pct_rank(j["v"]["rating_api"], pool), 1)
        cob["R"] = "percentil del rating API-Football en su línea (sin avanzadas CFDB) · confianza baja"
    else:
        continue
    # M: margen de mejora
    if j["edad"] is not None:
        M = 1 + MARGEN_POR_ANIO * (EDAD_PICO.get(j["linea"], 27) - j["edad"])
        cob["M"] = f"edad {j['edad']} ({j['edad_fuente']}) vs pico {EDAD_PICO.get(j['linea'], 27)} de su línea [HIPÓTESIS]"
    else:
        M = 1.0
        cob["M"] = "sin edad: margen neutro 1,00"
    if j["ga90_25"] is not None and j["ga90_26"] is not None:
        t = clip((j["ga90_26"] - j["ga90_25"]) / max(j["ga90_25"], 0.1), -1, 1)
        M *= 1 + TENDENCIA_PESO * t
        cob["M"] += f" · tendencia G+A/90 {j['ga90_25']:.2f} (2025) → {j['ga90_26']:.2f} (2026, {j['ga_fuente']})"
    comp["M"] = round(clip(M, *MARGEN_RANGO), 3)
    # D: disponibilidad
    if j["cuota"] is not None:
        comp["D"] = round(DISP_PISO + (1 - DISP_PISO) * min(1, j["cuota"] / DISP_TECHO_CUOTA), 3)
        cob["D"] = f"{round(100 * j['cuota'])}% de los minutos posibles ({j['cuota_fuente']})"
    else:
        comp["D"] = 1.0
        cob["D"] = "sin minutos: neutro"
    if j["les_dias"] is not None and j["mkt"]:
        comp["D"] = round(comp["D"] * (1 - LESION_PESO * min(1, j["les_dias"] / 120)), 3)
        cob["D"] += f" · lesiones 12 meses: {j['les_n']} ({j['les_dias']} días fuera, Transfermarkt)"
    else:
        cob["D"] += " · lesiones: sin dato"
    # A: ajuste contextual
    if j["eq"] in tabla and ppg_sd:
        z = (ppg_media - tabla[j["eq"]]) / ppg_sd
        comp["A"] = round(1 + CONTEXTO_PESO * clip(z, -1.5, 1.5) / 1.5, 3)
        cob["A"] = f"{j['eq']}: {tabla[j['eq']]:.2f} pts/partido vs media {ppg_media:.2f} (tabla CFDB {corte_tabla}) [HIPÓTESIS]"
    else:
        comp["A"] = 1.0
        cob["A"] = "sin tabla del club: neutro"
    # C: consistencia
    if j["cv"] is not None:
        comp["C"] = round(1 - CONSIST_PESO * min(1, j["cv"] / 0.5), 3)
        cob["C"] = f"CV {j['cv']:.2f} de acciones positivas /90 en {j['n_partidos_wy']} partidos Wyscout"
    else:
        comp["C"] = 1.0
        cob["C"] = "sin datos partido a partido: neutro"
    j["pot"] = round(comp["R"] * comp["M"] * comp["D"] * comp["A"] * comp["C"], 1)
    j["pot_c"], j["pot_cob"] = comp, cob
    j["pot_conf"] = ("alta" if j.get("roles") and j["edad"] is not None else
                     "media" if j.get("roles") else "baja")

# undervaluation = rendimiento PROYECTADO - market_index. Proyectado = performance_index x margen de mejora (M)
# del Potential, para que un veterano barato no aparezca como "infravalorado" solo por su edad [INFERENCIA]
for j in J:
    if j.get("perf") is not None and j.get("market") is not None:
        m = (j.get("pot_c") or {}).get("M", 1.0)
        j["perf_proj"] = round(min(100.0, j["perf"] * m), 1)
        j["underv"] = round(j["perf_proj"] - j["market"], 1)

# ------------------------------------------------------------------ 6. alertas
AL = []


def alerta(j, tipo, texto, etiqueta):
    AL.append(dict(id=j["id"], n=j["corto"] or j["n"], eq=j["eq"], pos=j["pos"], tipo=tipo, t=texto, e=etiqueta))


for j in J:
    nom = j["corto"] or j["n"]
    # a) tendencia 2025 -> 2026
    if j["ga90_25"] is not None and j["ga90_26"] is not None and j["ga90_25"] > 0:
        ch = (j["ga90_26"] - j["ga90_25"]) / j["ga90_25"]
        if ch >= 0.35:
            alerta(j, "ascenso", f"Subió {ch:.0%} su G+A/90 respecto de 2025 ({j['ga90_25']:.2f} → {j['ga90_26']:.2f}).", "DATO")
        elif ch <= -0.35:
            alerta(j, "descenso", f"Bajó {-ch:.0%} su G+A/90 respecto de 2025 ({j['ga90_25']:.2f} → {j['ga90_26']:.2f}).", "DATO")
    # b) caída de minutos después del 23-09 (datalabs) vs hoy (CFDB)
    c = cfdb.get(j["id"]) or {}
    d = j["dl"]
    min_hoy = num(j["af"]["games_minutes"]) if j["af"] else (num(c.get("min")) if c.get("estado") in ("ok", "sin_avanzadas") else None)
    if d and min_hoy is not None and pj_club_dl.get(d["equipo"]):
        pj_antes = pj_club_dl[d["equipo"]]
        cuota_antes = min(1.0, (num(d["min"]) or 0) / (pj_antes * 90))
        pj_desp = PJ_TEMPORADA - pj_antes
        if pj_desp > 0:
            cuota_desp = min(1.0, max(0, min_hoy - (num(d["min"]) or 0)) / (pj_desp * 90))
            if cuota_antes >= 0.5 and cuota_desp <= 0.6 * cuota_antes:
                per90 = ""
                if j["v"].get("goles_90") is not None:
                    per90 = f" Su producción por 90' {'(temporada completa)' if j['af'] else 'al corte de sept.'}: {j['v']['goles_90']:.2f} goles, {j['v'].get('tiros_arco_90') or 0:.2f} remates al arco."
                alerta(j, "minutos", f"Caída de minutos: {cuota_antes:.0%} de los posibles hasta el 23-09 → {cuota_desp:.0%} después.{per90}",
                       "INFERENCIA")
    # c) rendimiento alto con pocos minutos
    if j.get("perf") is not None and j.get("roles") and j["cuota"] is not None:
        top = max(r["s"] for r in j["roles"].values())
        if top >= 70 and j["cuota"] < 0.4:
            alerta(j, "oportunidad", f"Rinde en el percentil {top:.0f} de su rol táctico jugando solo el {j['cuota']:.0%} de los minutos.",
                   "INFERENCIA")
    # d) joven con volumen alto
    if j["edad"] is not None and j["edad"] <= 23 and j.get("roles"):
        rid, r = max(j["roles"].items(), key=lambda kv: kv[1]["s"])
        if r["s"] >= 60:
            alerta(j, "juvenil", f"{j['edad']} años y percentil {r['s']:.0f} como {next(x['nombre'] for x in ROLES if x['id'] == rid)}.",
                   "INFERENCIA")
    # e) riesgo de suspensión por amarillas (reemplaza riesgo de lesión, que no tiene fuente)
    am = num(j["af"].get("cards_yellow")) if j["af"] else (num(c.get("amarillas")) if c.get("estado") in ("ok", "sin_avanzadas") else None)
    if am is not None and am >= 4:
        alerta(j, "disciplina", f"{int(am)} amarillas en el torneo (4 = riesgo de suspensión, 5 = suspensión).", "DATO")
    # e2) riesgo de lesión: historial de los últimos 12 meses (Transfermarkt) [DATO + HIPÓTESIS del umbral]
    if j["les_dias"] is not None and (j["les_n"] >= 3 or j["les_dias"] >= 60):
        alerta(j, "lesion", f"{j['les_n']} lesiones y {j['les_dias']} días fuera en los últimos 12 meses.", "DATO")
    # f) contrato por vencer + rendimiento ascendente (solo si hay mercado cargado)
    if j["mkt"] and j["mkt"].get("contrato_hasta") and j["mkt"]["contrato_hasta"][:7] <= f"{HOY.year + 1}-06":
        if j["ga90_25"] is not None and j["ga90_26"] is not None and j["ga90_26"] > j["ga90_25"]:
            alerta(j, "contrato", f"Contrato hasta {j['mkt']['contrato_hasta']} y G+A/90 en alza.", "DATO")
        elif j.get("pot") and j["pot"] >= 60:
            alerta(j, "contrato", f"Contrato hasta {j['mkt']['contrato_hasta']} con Potential {j['pot']:.0f}.", "DATO")
    # g) central joven/progresivo barato: necesita edad y valor
    if j["pos"] == "CB" and j.get("roles", {}).get("CPR") and j["edad"] is not None and j["edad"] <= 23 \
            and j.get("market") is not None and j["market"] <= 40 and j["roles"]["CPR"]["s"] >= 65:
        alerta(j, "valor", f"Central de {j['edad']} años, percentil {j['roles']['CPR']['s']:.0f} como central progresivo y bajo costo relativo.",
               "INFERENCIA")

ORDEN_AL = ["ascenso", "oportunidad", "juvenil", "minutos", "contrato", "valor", "descenso", "lesion", "disciplina"]
AL.sort(key=lambda a: (ORDEN_AL.index(a["tipo"]), a["eq"], a["n"]))

# ------------------------------------------------------------------ 6b. mercado externo (API-Football, otras ligas)
# Solo si están los CSV privados data/mercado_apifootball_<liga>_<año>.csv (los copia la Action de trazoxi-datos).
# Mismo proveedor y mismas métricas por 90' que Chile en modo API-Football, así que la similitud con jugadores
# chilenos es comparable [INFERENCIA]. Sin valor de mercado (Transfermarkt solo baja Chile).
LINEA_AF = {"goalkeeper": "ARQ", "defender": "DEF", "midfielder": "MED", "attacker": "DEL"}
# nombre y sigla de las ligas conocidas; cualquier otra que aparezca en data/ entra con su nombre de archivo
NOMBRES_EXT = {"argentina": ("Argentina", "ARG"), "brasil": ("Brasil", "BRA"), "colombia": ("Colombia", "COL"),
               "ecuador": ("Ecuador", "ECU"), "peru": ("Perú", "PER"), "uruguay": ("Uruguay", "URU"),
               "paraguay": ("Paraguay", "PAR"), "bolivia": ("Bolivia", "BOL"), "venezuela": ("Venezuela", "VEN"),
               "libertadores": ("Libertadores", "LIB"), "sudamericana": ("Sudamericana", "SUD")}
def _con_minutos(liga, anio):
    return [r for r in apifootball.leer_mercado(liga, anio) if (num(r.get("games_minutes")) or 0) > 0]


# temporada por liga: 2026 si trae jugadores con minutos; si no, 2025 (y se rotula con el año). Sin ninguna, no entra.
LIGAS_EXT, ANIO_EXT = {}, {}
for f in sorted((BASE / "data").glob("mercado_apifootball_*_20*.csv")):
    liga = f.stem[len("mercado_apifootball_"):].rsplit("_", 1)[0]
    if liga in LIGAS_EXT:
        continue
    anio = next((y for y in (2026, 2025) if _con_minutos(liga, y)), None)
    if anio is None:
        print(f"mercado externo: {liga} sin jugadores con minutos (API-Football no trae estadísticas de jugador)")
        continue
    nombre, sigla = NOMBRES_EXT.get(liga, (liga.replace("_", " ").title(), liga[:3].upper()))
    LIGAS_EXT[liga] = (nombre if anio == 2026 else f"{nombre} {anio}", sigla)
    ANIO_EXT[liga] = anio
# primero las ligas (alfabético), después las copas
LIGAS_EXT = dict(sorted(LIGAS_EXT.items(), key=lambda kv: (kv[0] in ("libertadores", "sudamericana"), kv[1][0])))
EXT = []
MIN_EXT = 90   # menos de un partido completo no sirve para comparar por 90' (y aliviana la página)
for liga, (liga_nombre, liga_sigla) in LIGAS_EXT.items():
    filas = apifootball.leer_mercado(liga, ANIO_EXT[liga])
    if not filas:
        continue
    prev = {}
    for r in apifootball.leer_mercado(liga, ANIO_EXT[liga] - 1):
        t = prev.setdefault(r["apif_jugador_id"], dict(min=0.0, ga=0.0))
        t["min"] += num(r.get("games_minutes")) or 0
        t["ga"] += (num(r.get("goals_total")) or 0) + (num(r.get("goals_assists")) or 0)
    max_eq = {}
    for r in filas:
        max_eq[r["equipo"]] = max(max_eq.get(r["equipo"], 0), num(r.get("games_minutes")) or 0)
    E = []
    for r in filas:
        mi = num(r.get("games_minutes")) or 0
        if mi < MIN_EXT:
            continue
        lin = LINEA_AF.get((r.get("games_position") or "").lower(), "")
        nac = fecha(r.get("nacimiento") or "")
        x = dict(id=f"{liga_sigla.lower()}{r['apif_jugador_id']}-{r['apif_equipo_id']}", liga=liga_nombre, sigla=liga_sigla,
                 n=" ".join(t for t in (r.get("nombre"), r.get("apellido")) if t) or r["jugador"], corto=r["jugador"],
                 eq=r["equipo"], pos=lin, linea=lin, min=mi, pj=num(r.get("games_appearences")),
                 edad=(HOY.year - nac.year - ((HOY.month, HOY.day) < (nac.month, nac.day))) if nac else None,
                 nac=r.get("nacionalidad") or None, rating=num(r.get("games_rating")),
                 cuota=round(min(1.0, mi / max_eq[r["equipo"]]), 3) if max_eq.get(r["equipo"]) else None,
                 v=apifootball.metricas_90(r), ex=apifootball.metricas_extra(r), temporada=ANIO_EXT[liga])
        x["ga90"] = None if mi < MIN_BASE else round(((num(r.get("goals_total")) or 0) + (num(r.get("goals_assists")) or 0)) * 90 / mi, 3)
        t25 = prev.get(r["apif_jugador_id"])
        x["ga25"] = round(t25["ga"] * 90 / t25["min"], 3) if t25 and t25["min"] >= MIN_BASE else None
        E.append(x)
    # performance_index dentro de la liga y la línea, mismos componentes y pesos que Chile [INFERENCIA]
    for linea, pesos in PESO_PERF.items():
        pool = [x for x in E if x["linea"] == linea and x["min"] >= MIN_BASE]
        dist = {k: [COMP[k](x) for x in pool if COMP[k](x) is not None] for k in pesos}
        for x in pool:
            tot = w = 0
            for k, peso in pesos.items():
                val_k = COMP[k](x)
                if val_k is None:
                    continue
                tot += peso * pct_rank(val_k, dist[k])
                w += peso
            if w >= 0.75:
                x["perf"] = round(tot / w, 1)
    for x in E:
        vec = {k: x["v"].get(k) for k in (SIM_GK if x["linea"] == "ARQ" else SIM_METRICAS) if x["v"].get(k) is not None}
        x["vec"] = {k: round(val_k, 2) for k, val_k in vec.items()}
        x["ex"] = {k: round(v, 2) for k, v in x["ex"].items()}
        x["min_base"] = x["min"]
        del x["v"]
        x.setdefault("perf", None)
    EXT += E
print("mercado externo:", len(EXT), "jugadores")

# ------------------------------------------------------------------ 7. salida
NOMBRE_M = {m["k"]: m["l"] for m in EXP["metricas"]}
NOMBRE_M["disciplina"] = "Disciplina (menos faltas y tarjetas /90)"
out_j = []
for j in J:
    if not (j.get("pot") is not None or j.get("perf") is not None or j["con_avanzadas"]):
        continue
    vec = {k: j["v"].get(k) for k in (SIM_GK if j["linea"] == "ARQ" else SIM_METRICAS) if j["v"].get(k) is not None}
    out_j.append(dict(
        id=j["id"], n=j["n"], corto=j["corto"], eq=j["eq"], pos=j["pos"], linea=j["linea"], puestos=j["puestos"],
        edad=j["edad"], edad_f=j["edad_fuente"], min=j["min"], pj=j["pj"],
        cuota=None if j["cuota"] is None else round(j["cuota"], 3), min_base=j["min_base"],
        f90="API-Football" if j["af"] else ("CFDB" if j["con_avanzadas"] else ""),
        roles=j.get("roles", {}), rol_top=j.get("rol_top"), perf=j.get("perf"), perf_det=j.get("perf_det"),
        market=j.get("market"), underv=j.get("underv"), perf_proj=j.get("perf_proj"),
        valor=num(j["mkt"]["valor_mercado_eur"]) if j["mkt"] and j["mkt"].get("valor_mercado_eur") else None,
        contrato=(j["mkt"] or {}).get("contrato_hasta") or None,
        pot=j.get("pot"), pot_c=j.get("pot_c"), pot_cob=j.get("pot_cob"), pot_conf=j.get("pot_conf"),
        ga25=None if j["ga90_25"] is None else round(j["ga90_25"], 3),
        ga26=None if j["ga90_26"] is None else round(j["ga90_26"], 3),
        vec={k: round(x, 3) for k, x in vec.items()},
        **({"ex": apifootball.metricas_extra(j["af"])} if j["af"] else {}),
        wy={k: j["v"][k] for k in ("wy_xg_90", "wy_xa_90", "wy_prog_90", "wy_recuperaciones_90") if j["v"].get(k) is not None},
    ))

meta = dict(
    generado=HOY.isoformat(), jugadores=len(out_j), universo=len(J),
    con_avanzadas=sum(1 for j in J if j["con_avanzadas"]),
    fuente_90=FUENTE_90, con_apifootball=sum(1 for j in J if j["af"]),
    con_apifootball_2025=sum(1 for j in J if j["ga_fuente"].startswith("API")),
    con_potencial=sum(1 for j in J if j.get("pot") is not None),
    con_edad=sum(1 for j in J if j["edad"] is not None),
    con_consistencia=sum(1 for j in J if j["cv"] is not None),
    con_tendencia=sum(1 for j in J if j["ga90_25"] is not None and j["ga90_26"] is not None),
    con_mercado=len(con_valor), con_lesiones=sum(1 for j in J if j["les_dias"] is not None and j["mkt"]),
    corte_tabla=corte_tabla,
    supuestos=dict(edad_pico=EDAD_PICO, margen_por_anio=MARGEN_POR_ANIO, margen_rango=MARGEN_RANGO,
                   tendencia_peso=TENDENCIA_PESO, contexto_peso=CONTEXTO_PESO, disp_piso=DISP_PISO,
                   disp_techo_cuota=DISP_TECHO_CUOTA, consist_peso=CONSIST_PESO, lesion_peso=LESION_PESO,
                   min_base=MIN_BASE),
)
roles_out = [dict(id=r["id"], nombre=r["nombre"], pos=r["pos"], desc=r["desc"], falta=r["falta"], n_pool=r["n_pool"],
                  m=[dict(k=k, l=NOMBRE_M.get(k, k), w=w, s=s) for k, w, s in r["m"]]) for r in ROLES]
metricas = [dict(k=k, l=NOMBRE_M.get(k, k)) for k in SIM_METRICAS + SIM_GK]

(BASE / "scouting_pro.js").write_text(
    "// Scouting TrazoXI v1 — scouting_pro.py. NO editar a mano.\nconst SCOUTING_PRO="
    + json.dumps(dict(meta=meta, roles=roles_out, metricas=metricas, jugadores=out_j, alertas=AL,
                      **({"ext": EXT} if EXT else {})),
                 ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

cols = ["id_cfdb", "equipo", "jugador", "pos", "edad", "min", "cuota_min", "potential", "pot_conf", "R", "M", "D", "A", "C",
        "performance_index", "market_index", "undervaluation", "rol_top"] + [f"rol_{r['id']}" for r in ROLES]
with open(BASE / "data" / "scouting_pro_jugadores.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for j in sorted(out_j, key=lambda x: -(x["pot"] or -1)):
        c = j["pot_c"] or {}
        w.writerow([j["id"], j["eq"], j["n"], j["pos"], j["edad"] or "", j["min"] if j["min"] is not None else "",
                    j["cuota"] if j["cuota"] is not None else "", j["pot"] if j["pot"] is not None else "", j["pot_conf"] or "",
                    c.get("R", ""), c.get("M", ""), c.get("D", ""), c.get("A", ""), c.get("C", ""),
                    j["perf"] if j["perf"] is not None else "", j["market"] if j["market"] is not None else "",
                    j["underv"] if j["underv"] is not None else "", j["rol_top"] or ""]
                   + [j["roles"].get(r["id"], {}).get("s", "") for r in ROLES])

print(json.dumps(meta, ensure_ascii=False, indent=1))
print("alertas:", len(AL), {t: sum(1 for a in AL if a["tipo"] == t) for t in ORDEN_AL})
