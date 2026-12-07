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
