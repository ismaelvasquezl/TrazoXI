#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agrega (o reemplaza) filas en data/fuentes/cfdb/player_season_stats_2026.csv.

CFDB solo se consulta por su conector (player_season_stats, liga Primera División) y corta en
100 consultas al día, así que el barrido de los 573 jugadores se carga por tandas. Cada respuesta
se anota en una línea con este formato compacto y se pasa por stdin:

  id|pj|min|goles|asist|amarillas|rojas|rating|pase_pct|pases_clave|tiros|tiros_arco|big_chances|
     entradas|intercepciones|duelos_ganados|regates|faltas|atajadas|goles_recibidos
  id|pj|min|goles|asist|amarillas|rojas|NA        (advanced_stats = null)
  id|AMBIG                                       (CFDB no resuelve el nombre: hay homónimos)

'-' = el campo vino null. Uso:
  python3 herramientas/cfdb_agregar.py 2026-12-08 < tanda.txt
  python3 extraer_jugadores.py
"""
import csv, sys
from pathlib import Path

ARCH = Path(__file__).resolve().parent.parent / "data" / "fuentes" / "cfdb" / "player_season_stats_2026.csv"
H = ["id_cfdb", "pj", "min", "goles", "asist", "amarillas", "rojas", "rating", "pase_pct", "pases_clave", "tiros",
     "tiros_arco", "big_chances", "entradas", "intercepciones", "duelos_ganados", "regates", "faltas", "atajadas",
     "goles_recibidos"]
COLS = ["fuente", "fecha_consulta", "competicion", "estado"] + H


def fila(linea, fecha):
    v = linea.strip().split("|")
    base = dict(fuente="CFDB player_season_stats", fecha_consulta=fecha, competicion="Primera División")
    if v[1] == "AMBIG":
        return dict(base, estado="nombre_ambiguo", id_cfdb=v[0])
    if len(v) == 8 and v[7] == "NA":
        v, est = v[:7] + [""] * 13, "sin_avanzadas"
    else:
        if len(v) != len(H):
            raise SystemExit(f"línea con {len(v)} campos (se esperaban {len(H)}): {linea}")
        adv = v[7:]
        # rating null y todo en cero = la fuente no tiene métricas avanzadas reales para ese jugador
        est = "sin_avanzadas" if adv[0] == "-" and all(x in ("0", "-") for x in adv) else "ok"
        if est == "sin_avanzadas":
            v = v[:7] + [""] * 13
    return dict(base, estado=est, **{k: ("" if x == "-" else x) for k, x in zip(H, v)})


def main():
    fecha = sys.argv[1]
    with open(ARCH, encoding="utf-8", newline="") as f:
        filas = {r["id_cfdb"]: r for r in csv.DictReader(f)}
    n = 0
    for linea in sys.stdin:
        if linea.strip():
            r = fila(linea, fecha)
            filas[r["id_cfdb"]] = r
            n += 1
    with open(ARCH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(filas.values())
    print(f"{n} filas cargadas; total {len(filas)} jugadores consultados")


if __name__ == "__main__":
    main()
