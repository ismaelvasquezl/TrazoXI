#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cargador común de datos de TrazoXI.
Los datos viven en data/*.csv (esquema en data/README.md); los scripts de análisis los leen
desde aquí en vez de tenerlos pegados en el código. Solo usa la librería estándar.
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

# columnas numéricas por tabla (el resto queda como texto)
_INT = {"pj", "min", "goles", "asist", "pases_clave", "tiros", "tiros_arco", "big_chances", "entradas",
        "intercepciones", "duelos_ganados", "regates", "faltas", "amarillas", "rojas", "atajadas",
        "goles_recibidos", "pts", "gf", "ga", "n", "g", "e", "p", "total"}
_FLOAT = {"rating", "pase_pct"}
LINEA = {"GK": "GK", "CB": "DEF", "LB": "DEF", "RB": "DEF", "DM": "MID", "CM": "MID", "AM": "MID",
         "SS": "MID", "LW": "FWD", "RW": "FWD", "CF": "FWD"}


def _conv(k, v):
    if v == "":
        return None
    if k in _FLOAT:
        return float(v)
    if k in _INT:
        return int(v)
    return v


def leer(nombre):
    """Lee data/<nombre>.csv como lista de dicts con tipos convertidos (vacío -> None)."""
    with open(DATA / f"{nombre}.csv", encoding="utf-8", newline="") as f:
        return [{k: _conv(k, v) for k, v in r.items()} for r in csv.DictReader(f)]


def jugadores(equipos=None, incluir_gk=True):
    """Estadísticas de temporada por jugador. Clave natural: (equipo, jugador)."""
    rows = leer("jugadores_temporada")
    for r in rows:
        r["linea"] = LINEA.get(r["pos"], "MID")
    if equipos is not None:
        eq = set(equipos)
        rows = [r for r in rows if r["equipo"] in eq]
    if not incluir_gk:
        rows = [r for r in rows if r["pos"] != "GK"]
    return rows


def jugador(equipo, nombre):
    for r in jugadores([equipo]):
        if r["jugador"] == nombre:
            return r
    raise KeyError(f"{nombre} ({equipo}) no está en data/jugadores_temporada.csv")


def tabla():
    """Tabla de posiciones, ordenada por 'pos' (el orden importa para la semilla del Monte Carlo)."""
    rows = leer("equipos_tabla")
    for r in rows:
        r["pos"] = int(r["pos"])
    return sorted(rows, key=lambda r: r["pos"])


def forma():
    """{equipo: [(res, gf, ga, sede), ...]} del más reciente al más antiguo."""
    out = {}
    for r in sorted(leer("equipos_forma"), key=lambda r: r["n"]):
        out.setdefault(r["equipo"], []).append((r["resultado"], r["gf"], r["ga"], r["sede"]))
    return out


def h2h(equipo="Coquimbo Unido"):
    return {r["rival"]: dict(w=r["g"], d=r["e"], l=r["p"], tot=r["total"], ult=r["ultimos"], nota=r["nota"])
            for r in leer("h2h") if r["equipo"] == equipo}


def equipos_info():
    return leer("equipos_info")


def calendario(equipo="Coquimbo Unido"):
    return [r for r in leer("partidos_calendario") if r["equipo"] == equipo]


# ------------------------------------------------------------------ clubes
ALIAS_EQUIPO = {  # alias usados en el sitio / otras fuentes -> nombre canónico (CFDB)
    "D. Concepción": "Deportes Concepción", "Concepcion": "Deportes Concepción", "Concepción": "Deportes Concepción",
    "D. Limache": "Deportes Limache", "U. La Calera": "Unión La Calera", "U. de Chile": "Universidad de Chile",
    "U. Católica": "Universidad Católica", "U. Concepción": "Universidad de Concepción",
    "U Concepción": "Universidad de Concepción", "La Serena": "Deportes La Serena", "Audax": "Audax Italiano",
}


def equipo_canonico(e):
    """Nombre canónico del club (el de CFDB) a partir de los alias del sitio y otras fuentes."""
    return ALIAS_EQUIPO.get(e, e)


# ------------------------------------------------------------------ universo amplio (16 clubes)
# Tablas generadas por extraer_jugadores.py. Los tipos salen de data/diccionario_metricas.csv:
# toda columna que no sea de identidad ni cualitativa se convierte a número (vacío -> None).
def _numericas():
    with open(DATA / "diccionario_metricas.csv", encoding="utf-8", newline="") as f:
        return {(r["tabla"], r["columna"]) for r in csv.DictReader(f) if r["tipo"] not in ("id", "cualitativo")}


def leer_jugadores(tabla):
    """Lee data/<tabla>.csv (p. ej. 'jugadores_cfdb_2026') con las métricas como números."""
    nums = _numericas()

    def conv(k, v):
        if v == "" or v is None:
            return None
        if (tabla, k) in nums:
            try:
                return int(v)
            except ValueError:
                try:
                    return float(v)
                except ValueError:
                    return v
        return v

    with open(DATA / f"{tabla}.csv", encoding="utf-8", newline="") as f:
        return [{k: conv(k, v) for k, v in r.items()} for r in csv.DictReader(f)]


def universo(equipos=None):
    """Una fila por jugador de los 16 planteles CFDB 2026, con su id_cfdb y su nombre en cada fuente."""
    rows = leer_jugadores("jugadores_universo")
    if equipos is not None:
        rows = [r for r in rows if r["equipo"] in set(equipos)]
    return rows


TABLAS_JUGADOR = ["jugadores_cfdb_2026", "jugadores_datalabs_2026", "jugadores_fbref_temporada",
                  "jugadores_fbref_partido", "jugadores_wyscout_temporada", "jugadores_wyscout_partido",
                  "jugadores_wyscout_lideres_liga", "jugadores_notas_wyscout", "jugadores_carrera"]


def ficha(id_cfdb):
    """Todo lo que hay de un jugador en todas las fuentes: {tabla: [filas]}."""
    u = next((r for r in universo() if str(r["id_cfdb"]) == str(id_cfdb)), None)
    if u is None:
        raise KeyError(f"id_cfdb {id_cfdb} no está en jugadores_universo.csv")
    nombres = {"jugadores_cfdb_2026": [u["jugador"]]}
    for col, tablas in (("nombre_datalabs", ["jugadores_datalabs_2026"]),
                        ("nombre_fbref", ["jugadores_fbref_temporada", "jugadores_fbref_partido"]),
                        ("nombre_wyscout", ["jugadores_wyscout_temporada", "jugadores_wyscout_partido",
                                            "jugadores_wyscout_lideres_liga", "jugadores_notas_wyscout"])):
        for t in tablas:
            nombres[t] = (u.get(col) or "").split(" | ")
    out = {"universo": u}
    for t in TABLAS_JUGADOR:
        ns = set(n for n in nombres.get(t, []) if n)
        filas = [r for r in leer_jugadores(t) if r["jugador"] in ns
                 or any(n in ns for n in str(r["jugador"]).replace(" · ", " / ").split(" / "))]
        if filas:
            out[t] = filas
    return out
