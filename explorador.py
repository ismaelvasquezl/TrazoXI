#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Explorador de jugadores — datos para explorador.html (filtros dinámicos por métrica).

Junta, por jugador del universo (16 clubes, data/jugadores_universo.csv):
  - CFDB al día: PJ, minutos, goles, asistencias, tarjetas [DATO].
  - CFDB avanzadas por 90' (data/jugadores_metricas_90.csv, de modelos_puesto.py) [DATO; base de minutos
    exacta o estimada, ver ese script].
  - datalabs/API-Football: rating y % de victorias con el jugador [DATO, fuente secundaria, corte 23-09].
  - Hudl Wyscout por 90' (Coquimbo y Ñublense): xG, xA, progresivos, duelos, recuperaciones... [DATO Wyscout].
  - Índice de encaje de cada modelo por puesto (modelos_puesto_ranking.csv).
  - TODAS las posiciones que registra cada fuente, y la marca de jugador multiposición.

Posiciones: hoy ninguna fuente trae la posición partido a partido de toda la liga, así que la
multiposición se arma con lo que registra cada fuente (CFDB plantel, sitio, FBref, Wyscout, carrera).
Un jugador es "multiposición" si aparece en 2 o más puestos distintos. Es un piso, no el total:
con las alineaciones de CFDB (match_lineups) se podría medir partido a partido.

Salida: explorador.js (const EXPLORADOR={meta, metricas, jugadores}) y data/jugadores_posiciones.csv.
Uso: python3 explorador.py   (después de extraer_jugadores.py y modelos_puesto.py)
"""
import csv, json
from pathlib import Path

import datos

BASE = Path(__file__).resolve().parent

# ------------------------------------------------------------------ posiciones
PUESTO = {  # código de cualquier fuente -> puesto fino
    "GK": "GK", "CB": "CB", "DFC": "CB", "LCB": "CB", "RCB": "CB", "LB": "LB", "LI": "LB", "RB": "RB", "LD": "RB",
    "DM": "DM", "MCD": "DM", "LDMF": "DM", "RDMF": "DM", "DMF": "DM", "CM": "CM", "MC": "CM",
    "AM": "AM", "AMF": "AM", "MCO": "AM", "LAMF": "AM", "RAMF": "AM", "SS": "SS", "LW": "LW", "EI": "LW", "LWF": "LW",
    "RW": "RW", "ED": "RW", "RWF": "RW", "CF": "CF", "DC": "CF",
}
LINEA_GEN = {"DF": "DEF", "MF": "MED", "FW": "DEL", "DFI": "DEF", "DFD": "DEF"}  # genéricos: solo dicen la línea
LINEA = {"GK": "ARQ", "CB": "DEF", "LB": "DEF", "RB": "DEF", "DM": "MED", "CM": "MED", "AM": "MED", "SS": "DEL",
         "LW": "DEL", "RW": "DEL", "CF": "DEL"}
NOMBRE_PUESTO = {"GK": "Arquero", "CB": "Central", "LB": "Lateral izq.", "RB": "Lateral der.", "DM": "Contención",
                 "CM": "Volante central", "AM": "Volante ofensivo", "SS": "Segundo delantero", "LW": "Extremo izq.",
                 "RW": "Extremo der.", "CF": "Centrodelantero"}
LADO = {"LCB": "izq", "RCB": "der", "DFI": "izq", "DFD": "der"}

uni = datos.universo()
por_id = {str(u["id_cfdb"]): u for u in uni}


def nombres(u, col):
    return [n for n in (u.get(col) or "").split(" | ") if n]


pos_reg = {i: [] for i in por_id}  # id -> [(codigo, fuente)]
for i, u in por_id.items():
    if u["pos"]:
        pos_reg[i].append((u["pos"], "CFDB plantel"))
idx = {}
for i, u in por_id.items():
    for col, src in (("nombre_trazoxi", "sitio"), ("nombre_fbref", "FBref"), ("nombre_wyscout", "Wyscout")):
        for n in nombres(u, col):
            idx[(src, u["equipo"], n)] = i
for r in datos.leer("jugadores_temporada"):
    i = idx.get(("sitio", datos.equipo_canonico(r["equipo"]), r["jugador"]))
    if i and r["pos"]:
        pos_reg[i].append((r["pos"], "sitio (CFDB sept.)"))
for t in ("jugadores_fbref_temporada", "jugadores_fbref_partido"):
    for r in datos.leer_jugadores(t):
        i = idx.get(("FBref", r["equipo"], r["jugador"]))
        if i and r["pos"]:
            for c in str(r["pos"]).split(","):
                pos_reg[i].append((c.strip(), "FBref"))
for r in datos.leer_jugadores("jugadores_wyscout_temporada"):
    i = idx.get(("Wyscout", r["equipo"], r["jugador"]))
    if i and r["pos"]:
        pos_reg[i].append((r["pos"], "Wyscout"))
# carrera: player_profiles.json usa nombres propios; se cruzan por apellido dentro de Coquimbo
coq = [u for u in uni if u["equipo"] == "Coquimbo Unido"]
for r in datos.leer_jugadores("jugadores_carrera"):
    if r["temporada"] != "2026":
        continue
    ap = r["jugador"].split()[-1].lower()
    cands = [u for u in coq if ap in u["jugador"].lower()]
    if len(cands) == 1 and r["roles"]:
        for c in r["roles"].split("/"):
            pos_reg[str(cands[0]["id_cfdb"])].append((c, "perfil de carrera"))

posiciones = {}
for i, regs in pos_reg.items():
    finos, lineas, lado = {}, set(), set()
    for c, src in regs:
        p = PUESTO.get(c)
        if p:
            finos.setdefault(p, set()).add(src)
            lineas.add(LINEA[p])
        elif c in LINEA_GEN:
            lineas.add(LINEA_GEN[c])
        if c in LADO:
            lado.add(LADO[c])
    posiciones[i] = dict(puestos=sorted(finos), fuentes_puesto={p: sorted(s) for p, s in finos.items()},
                         lineas=sorted(lineas), multi=len(finos) >= 2, multi_linea=len(lineas) >= 2,
                         lado_central="/".join(sorted(lado)), codigos=sorted({c for c, _ in regs}))

with open(BASE / "data" / "jugadores_posiciones.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_cfdb", "equipo", "jugador", "puestos", "lineas", "multiposicion", "multilinea", "lado_central",
                "codigos_fuente", "detalle"])
    for i, p in sorted(posiciones.items(), key=lambda kv: (por_id[kv[0]]["equipo"], por_id[kv[0]]["jugador"])):
        u = por_id[i]
        w.writerow([i, u["equipo"], u["jugador"], "/".join(p["puestos"]), "/".join(p["lineas"]), int(p["multi"]),
                    int(p["multi_linea"]), p["lado_central"], " ".join(p["codigos"]),
                    "; ".join(f"{k}: {', '.join(v)}" for k, v in p["fuentes_puesto"].items())])

# ------------------------------------------------------------------ métricas
cf = {str(r["id_cfdb"]): r for r in datos.leer_jugadores("jugadores_cfdb_2026")}
m90 = {str(r["id_cfdb"]): r for r in datos.leer_jugadores("jugadores_metricas_90")}

dl = {}
dl_rows = {(r["equipo"], r["jugador"]): r for r in datos.leer_jugadores("jugadores_datalabs_2026")}
for i, u in por_id.items():
    rows = [r for n in nombres(u, "nombre_datalabs") for (e, j), r in dl_rows.items() if j == n]
    if rows:
        r = max(rows, key=lambda r: r["min"] or 0)  # duplicados de ortografía: el de más minutos
        dl[i] = r

wy = {}
for r in datos.leer_jugadores("jugadores_wyscout_partido"):
    i = idx.get(("Wyscout", r["equipo"], r["jugador"]))
    if not i:
        continue
    a = wy.setdefault(i, {})
    for k, v in r.items():
        if isinstance(v, (int, float)) and k not in ("dorsal",):
            a[k] = a.get(k, 0) + v
    if r["aereos_int"] is not None:
        a["min_ext"] = a.get("min_ext", 0) + (r["min"] or 0)


def r2(v):
    return None if v is None or v == "" else round(float(v), 2)


def div(a, b, k=90):
    return r2(a * k / b) if a is not None and b else None


modelos = {}
for r in datos.leer_jugadores("modelos_puesto_ranking"):
    modelos.setdefault(str(r["id_cfdb"]), {})[r["perfil"]] = r["indice"]

METRICAS = [  # (clave, etiqueta, grupo, fuente)
    ("pj", "Partidos jugados", "Volumen", "CFDB"), ("min", "Minutos", "Volumen", "CFDB"),
    ("goles", "Goles", "Totales", "CFDB"), ("asist", "Asistencias", "Totales", "CFDB"),
    ("amarillas", "Amarillas", "Totales", "CFDB"), ("rojas", "Rojas", "Totales", "CFDB"),
    ("goles_90", "Goles /90", "Finalización", "CFDB"), ("tiros_90", "Remates /90", "Finalización", "CFDB"),
    ("tiros_arco_90", "Remates al arco /90", "Finalización", "CFDB"),
    ("asist_90", "Asistencias /90", "Creación", "CFDB"), ("pases_clave_90", "Pases clave /90", "Creación", "CFDB"),
    ("big_chances_90", "Ocasiones claras creadas /90", "Creación", "CFDB"),
    ("regates_90", "Regates exitosos /90", "Progresión", "CFDB"), ("pase_pct", "% pases acertados", "Pase", "CFDB"),
    ("entradas_90", "Entradas /90", "Defensa", "CFDB"), ("intercepciones_90", "Intercepciones /90", "Defensa", "CFDB"),
    ("duelos_90", "Duelos ganados /90", "Defensa", "CFDB"), ("faltas_90", "Faltas /90", "Disciplina", "CFDB"),
    ("tarjetas_90", "Amarillas + 3x rojas /90", "Disciplina", "CFDB"),
    ("atajadas_90", "Atajadas /90", "Arquero", "CFDB"), ("pct_atajadas", "% atajadas", "Arquero", "CFDB"),
    ("goles_recibidos_90", "Goles recibidos /90", "Arquero", "CFDB"), ("rating", "Rating CFDB", "Global", "CFDB"),
    ("rating_api", "Rating API-Football", "Global", "datalabs"),
    ("pct_victorias", "% victorias con el jugador", "Global", "datalabs"),
    ("wy_xg_90", "xG /90", "Finalización", "Wyscout"), ("wy_xa_90", "xA /90", "Creación", "Wyscout"),
    ("wy_toques_area_90", "Toques en el área /90", "Finalización", "Wyscout"),
    ("wy_pase_pct", "% pases acertados (Wyscout)", "Pase", "Wyscout"),
    ("wy_regate_pct", "% regates exitosos", "Progresión", "Wyscout"),
    ("wy_duelo_pct", "% duelos ganados", "Defensa", "Wyscout"),
    ("wy_recuperaciones_90", "Recuperaciones /90", "Defensa", "Wyscout"),
    ("wy_perdidas_90", "Pérdidas /90", "Seguridad", "Wyscout"),
    ("wy_aereo_pct", "% duelos aéreos ganados", "Defensa", "Wyscout"),
    ("wy_prog_90", "Pases progresivos /90", "Progresión", "Wyscout"),
] + [(f"idx_{p}", f"Índice modelo {p}", "Modelos por puesto", "modelo") for p in
     ("GK", "LI", "CI", "CD", "LD", "VC-R", "VC-O", "VCR", "BTB", "ED", "EI", "CF", "DD")]

jug = []
for i, u in por_id.items():
    c, m, d, w, p = cf.get(i, {}), m90.get(i, {}), dl.get(i, {}), wy.get(i), posiciones[i]
    v = dict(pj=c.get("pj"), min=c.get("min"), goles=c.get("goles"), asist=c.get("asist"),
             amarillas=c.get("amarillas"), rojas=c.get("rojas"))
    for k in ("goles_90", "tiros_90", "tiros_arco_90", "asist_90", "pases_clave_90", "big_chances_90", "regates_90",
              "pase_pct", "entradas_90", "intercepciones_90", "duelos_90", "faltas_90", "tarjetas_90", "atajadas_90",
              "pct_atajadas", "goles_recibidos_90", "rating"):
        v[k] = r2(m.get(k))
    if c.get("estado") in ("ok", "sin_avanzadas") and c.get("min"):  # goles/asist. /90 al día aunque no haya avanzadas
        v["goles_90"] = div(c["goles"], c["min"])
        v["asist_90"] = div(c["asist"], c["min"])
    v["rating_api"], v["pct_victorias"] = d.get("rating_api"), d.get("pct_victorias")
    if w and w.get("min", 0) >= 180:
        mn = w["min"]
        v.update(wy_xg_90=div(w.get("xg"), mn), wy_xa_90=div(w.get("xa"), mn),
                 wy_toques_area_90=div(w.get("toques_area"), mn),
                 wy_pase_pct=div(w.get("pases_ok"), w.get("pases"), 100),
                 wy_regate_pct=div(w.get("regates_ok"), w.get("regates_int"), 100),
                 wy_duelo_pct=div(w.get("duelos_ok"), w.get("duelos_int"), 100),
                 wy_recuperaciones_90=div(w.get("recuperaciones"), mn), wy_perdidas_90=div(w.get("perdidas"), mn),
                 wy_aereo_pct=div(w.get("aereos_ok"), w.get("aereos_int"), 100) if w.get("aereos_int") else None,
                 wy_prog_90=div(w.get("pases_prog"), w.get("min_ext")) if w.get("min_ext") else None,
                 wy_min=mn)
    for perf, ind in (modelos.get(i) or {}).items():
        v[f"idx_{perf}"] = ind
    v = {k: x for k, x in v.items() if x is not None}
    jug.append(dict(id=i, n=u["jugador"], corto=u["nombre_trazoxi"] or "", eq=u["equipo"], pos=u["pos"] or "",
                    ult=u["ultima_aparicion"], estado=u["estado_cfdb"], base=m.get("base_tipo", ""),
                    puestos=p["puestos"], lineas=p["lineas"], multi=p["multi"], multi_linea=p["multi_linea"],
                    lado=p["lado_central"], pos_det=p["fuentes_puesto"], fuentes=u["fuentes"],
                    otros=u.get("otros_clubes") or "", v=v))

meta = dict(
    jugadores=len(jug), equipos=len({j["eq"] for j in jug}),
    cfdb_consultados=sum(1 for j in jug if j["estado"] in ("ok", "sin_avanzadas")),
    con_avanzadas=sum(1 for j in jug if "pases_clave_90" in j["v"]),
    con_wyscout=sum(1 for j in jug if "wy_xg_90" in j["v"]),
    multiposicion=sum(1 for j in jug if j["multi"]), multilinea=sum(1 for j in jug if j["multi_linea"]),
    nota=("Avanzadas CFDB por 90' al corte 16-21/09 (base de minutos exacta o estimada por club). "
          "Multiposición = 2 o más puestos registrados entre las fuentes (piso, no total; sin alineaciones "
          "partido a partido de toda la liga)."))
(BASE / "explorador.js").write_text(
    "// Explorador de jugadores — explorador.py. NO editar a mano.\nconst EXPLORADOR=" +
    json.dumps(dict(meta=meta, metricas=[dict(k=k, l=l, g=g, f=f) for k, l, g, f in METRICAS], jugadores=jug),
               ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print(json.dumps(meta, ensure_ascii=False))
