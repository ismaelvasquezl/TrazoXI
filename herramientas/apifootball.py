#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API-Football -> métricas por 90' para scouting_pro.py.

Los CSV de API-Football NO viven en este repo público: los baja la Action "API-Football -> CSV" del repo
privado trazoxi-datos (data/apifootball/chile_<año>_jugadores.csv) y la Action "Scouting -> página" los
copia aquí como data/jugadores_apifootball_<año>.csv solo durante la corrida. Si no están, scouting_pro.py
sigue usando CFDB como antes.

Qué trae (temporada completa, los 16 clubes) [DATO API-Football]:
  minutos, partidos, goles, asistencias, remates, remates al arco, pases clave, % de pase, regates exitosos,
  entradas, intercepciones, duelos ganados, faltas, tarjetas, atajadas, goles recibidos, rating.
Qué NO trae: ocasiones claras creadas (big chances), xG/xA, pases progresivos. Esas quedan vacías en vez de
mezclar fuentes dentro de un mismo percentil.

Cruce con el universo TrazoXI (IDs de CFDB): mismo club + apellido + inicial del nombre, uno a uno.
Solo se usan los pares de confianza alta [INFERENCIA].
"""
import csv
import re
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
VACIAS = {"de", "del", "la", "los", "las", "da", "dos", "y"}

# nombre de club en cualquiera de las dos fuentes -> clave común (las palabras de 1 letra se descartan:
# "U. de Concepción" y "D. Concepción" quedarían iguales, por eso no se listan)
EQUIPOS = {
    "audax italiano": "italiano", "a italiano": "italiano",
    "deportes concepcion": "concepcion", "concepcion": "concepcion",
    "universidad de concepcion": "udec", "universidad concepcion": "udec",
    "d la serena": "serena", "deportes la serena": "serena",
    "everton de vina": "everton", "everton": "everton",
    "u catolica": "catolica", "universidad catolica": "catolica",
    "union la calera": "calera", "u la calera": "calera",
    "colo colo": "colocolo", "nublense": "nublense",
    "d limache": "limache", "deportes limache": "limache",
}


def tokens(s):
    if not s:
        return []
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return [t for t in re.sub(r"[^a-z ]", " ", s).split() if len(t) > 1 and t not in VACIAS]


EQUIPOS_NORM = {" ".join(tokens(k)): v for k, v in EQUIPOS.items()}


def clave_equipo(nombre):
    t = " ".join(tokens(nombre))
    return EQUIPOS_NORM.get(t, t)


def num(x):
    if x in (None, ""):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def leer(anio):
    p = DATA / f"jugadores_apifootball_{anio}.csv"
    if not p.exists():
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def leer_mercado(liga, anio):
    """Otras ligas para la pestaña de mercado: data/mercado_apifootball_<liga>_<año>.csv (privado)."""
    p = DATA / f"mercado_apifootball_{liga}_{anio}.csv"
    if not p.exists():
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _puntaje(nombre_cfdb, a):
    pt = tokens(nombre_cfdb)
    if not pt:
        return 0, False
    apellidos = tokens(a.get("apellido")) or tokens(a.get("jugador"))[-1:]
    completo = tokens(a.get("nombre")) + tokens(a.get("apellido"))
    crudo = unicodedata.normalize("NFKD", a.get("jugador") or "").encode("ascii", "ignore").decode().lower().strip()
    comunes = set(apellidos) & set(pt)
    if not comunes:
        return 0, False
    inicial = bool((completo and completo[0][0] == pt[0][0]) or crudo[:1] == pt[0][0])
    return len(comunes) * 2 + inicial + 0.5 * len(set(completo) & set(pt)), inicial


def cruzar(universo, filas):
    """universo: [(id_cfdb, nombre, equipo, minutos_o_None)] -> {id_cfdb: fila API} solo confianza alta."""
    por_eq = {}
    for k, a in enumerate(filas):
        por_eq.setdefault(clave_equipo(a.get("equipo")), []).append(k)
    cand = []
    for i, (idc, nombre, eq, mins) in enumerate(universo):
        for k in por_eq.get(clave_equipo(eq), []):
            sc, ini = _puntaje(nombre, filas[k])
            if sc == 0:
                continue
            ma = num(filas[k].get("games_minutes"))
            dif = abs(mins - ma) if mins is not None and ma is not None else 9999
            cand.append((sc, -dif, i, k, ini))
    usados_u, usados_a, out = set(), set(), {}
    for sc, _, i, k, ini in sorted(cand, reverse=True):
        if i in usados_u or k in usados_a:
            continue
        usados_u.add(i)
        usados_a.add(k)
        if ini and sc >= 3:
            out[universo[i][0]] = filas[k]
    return out


def p90(a, col, mins):
    v = num(a.get(col))
    return None if v is None or not mins else round(v * 90 / mins, 3)


def metricas_90(a):
    """Fila API-Football -> mismas claves que explorador.js usa en 'v'."""
    mins = num(a.get("games_minutes")) or 0
    if mins <= 0:
        return {}
    am = num(a.get("cards_yellow")) or 0
    ro = (num(a.get("cards_red")) or 0) + (num(a.get("cards_yellowred")) or 0)
    sv, gc = num(a.get("goals_saves")), num(a.get("goals_conceded"))
    v = dict(
        goles_90=p90(a, "goals_total", mins), asist_90=p90(a, "goals_assists", mins),
        tiros_90=p90(a, "shots_total", mins), tiros_arco_90=p90(a, "shots_on", mins),
        pases_clave_90=p90(a, "passes_key", mins), big_chances_90=None,
        regates_90=p90(a, "dribbles_success", mins), pase_pct=num(a.get("passes_accuracy")),
        entradas_90=p90(a, "tackles_total", mins), intercepciones_90=p90(a, "tackles_interceptions", mins),
        duelos_90=p90(a, "duels_won", mins), faltas_90=p90(a, "fouls_committed", mins),
        tarjetas_90=round((am + 3 * ro) * 90 / mins, 3),
    )
    if (a.get("games_position") or "").lower().startswith("goal"):
        v["atajadas_90"] = p90(a, "goals_saves", mins)
        v["goles_recibidos_90"] = p90(a, "goals_conceded", mins)
        v["pct_atajadas"] = round(100 * sv / (sv + gc), 1) if sv is not None and gc is not None and sv + gc > 0 else None
    return v

def _ratio(a, num_k, den_k, minimo, escala=100):
    n, d = num(a.get(num_k)), num(a.get(den_k))
    if n is None or d is None or d < minimo:
        return None
    return round(escala * n / d, 1)


def metricas_extra(a):
    """Métricas de estilo y eficiencia que no entran a la similitud (para Buscador y Armador).
    Tasas solo con muestra mínima (5 remates, 20 duelos, 5 regates intentados): con menos, None (no se inventa)."""
    mins = num(a.get("games_minutes")) or 0
    if mins <= 0:
        return {}
    pj, tit = num(a.get("games_appearences")), num(a.get("games_lineups"))
    ex = dict(
        pases_90=p90(a, "passes_total", mins),
        pct_duelos=_ratio(a, "duels_won", "duels_total", 20),
        pct_regate=_ratio(a, "dribbles_success", "dribbles_attempts", 5),
        precision_remate=_ratio(a, "shots_on", "shots_total", 5),
        conversion=_ratio(a, "goals_total", "shots_total", 5),
        faltas_recibidas_90=p90(a, "fouls_drawn", mins),
        regateado_90=p90(a, "dribbles_past", mins),
        bloqueos_90=p90(a, "tackles_blocks", mins),
        titular_pct=round(100 * tit / pj, 1) if pj and tit is not None else None,
        rating=num(a.get("games_rating")),
    )
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in ex.items() if v is not None}
