"""
API-Football -> apifootball_liga.js (datos agregados para el sitio público).

Lee los CSV que la Action "API-Football -> CSV" deja en el repo privado
trazoxi-datos (data/apifootball/) y escribe un único archivo JS con cifras
AGREGADAS por equipo y por jugador de Coquimbo Unido. No copia los CSV crudos.

Uso:
    python herramientas/apifootball_sitio.py <carpeta data/apifootball> [año]
    (por defecto año 2026; escribe apifootball_liga.js en la raíz del repo)

Qué calcula (todo con datos de API-Football, Primera División de Chile):
  - Por equipo: remates por partido a favor y en contra, % dentro del área,
    al arco, posesión, % de pase, córners, puntos local/visita, goles por
    tramo de 15', ventajas perdidas y remontadas (marcador minuto a minuto),
    estabilidad del XI, G+A desde la banca, reparto del ataque y puntos
    reales vs esperados por diferencia de gol.
  - Coquimbo Unido: partido a partido, resultado por formación inicial,
    uso del plantel (roles) y tabla de jugadores por 90'.

Sin la carpeta de CSV no hace nada (el sitio sigue con el archivo anterior).
"""
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
COQ = "Coquimbo Unido"
# Nombres de API-Football -> como se escriben en el sitio
NOMBRES = {
    "Colo Colo": "Colo-Colo", "U. Catolica": "U. Católica", "Everton de Vina": "Everton",
    "D. La Serena": "La Serena", "Nublense": "Ñublense", "Concepción": "D. Concepción",
    "A. Italiano": "Audax Italiano", "Union La Calera": "U. La Calera",
    "Universidad de Concepcion": "U. de Concepción", "Universidad de Chile": "U. de Chile",
    "Deportes Limache": "D. Limache",
}
TRAMOS = ["0-15", "16-30", "31-45", "46-60", "61-75", "76-90"]


def nom(x):
    return NOMBRES.get(x, x)


def pct(s):
    """'54%' -> 54.0"""
    if pd.isna(s):
        return math.nan
    return float(str(s).replace("%", ""))


def r(x, d=2):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return round(float(x), d)


def pts(gf, gc):
    return 3 if gf > gc else (1 if gf == gc else 0)


def cargar(base, anio):
    f = lambda n: base / f"chile_{anio}_{n}.csv"
    return {
        "partidos": pd.read_csv(f("partidos")),
        "pj": pd.read_csv(f("partidos_jugadores")),
        "eventos": pd.read_csv(f("eventos")),
        "alin": pd.read_csv(f("alineaciones")),
        "jug": pd.read_csv(f("jugadores")),
        "equipos": pd.read_csv(f("equipos")),
        "tabla": pd.read_csv(f("tabla")),
    }


def marcador_en_el_tiempo(ev, partidos):
    """Para cada (partido, equipo): ¿estuvo en ventaja? ¿estuvo abajo? (con eventos de gol)."""
    goles = ev[(ev.tipo == "Goal") & (ev.detalle != "Missed Penalty")].copy()
    goles["t"] = goles.minuto.fillna(0) + goles.adicional.fillna(0) / 100.0
    info = partidos.drop_duplicates("apif_partido_id").set_index("apif_partido_id")
    out = {}
    descuadres = 0
    for pid, g in goles.sort_values("t").groupby("apif_partido_id"):
        if pid not in info.index:
            continue
        loc, vis = info.loc[pid, "local"], info.loc[pid, "visita"]
        a = b = 0
        arriba = {loc: False, vis: False}
        abajo = {loc: False, vis: False}
        for _, e in g.iterrows():
            # API-Football anota el autogol en el equipo que recibe el gol a favor
            if e.equipo == loc:
                a += 1
            else:
                b += 1
            if a > b:
                arriba[loc] = True; abajo[vis] = True
            elif b > a:
                arriba[vis] = True; abajo[loc] = True
        if (a, b) != (info.loc[pid, "goles_local"], info.loc[pid, "goles_visita"]):
            descuadres += 1
        out[(pid, loc)] = (arriba[loc], abajo[loc])
        out[(pid, vis)] = (arriba[vis], abajo[vis])
    return out, descuadres


def calcular(base, anio):
    D = cargar(base, anio)
    P = D["partidos"].copy()
    # solo fase regular (API-Football agrega partidos extra como "Final")
    P = P[P.ronda.astype(str).str.startswith("Regular Season")].copy()
    for c in ["ball_possession", "passes_pct"]:
        P[c] = P[c].map(pct)
    P["pts"] = [pts(a, b) for a, b in zip(P.goles_favor, P.goles_contra)]
    # cada fila es (partido, equipo); el rival de esa fila es la otra fila
    riv = P[["apif_partido_id", "equipo", "total_shots", "shots_on_goal", "shots_insidebox",
             "corner_kicks"]].rename(columns={
        "equipo": "rival", "total_shots": "rem_c", "shots_on_goal": "arco_c",
        "shots_insidebox": "area_c", "corner_kicks": "corn_c"})
    P = P.merge(riv, on=["apif_partido_id", "rival"], how="left")

    marc, desc = marcador_en_el_tiempo(D["eventos"], P)

    # ---- tabla de la liga (para puntos esperados) ----
    tabla = D["tabla"]
    tabla = tabla[tabla.grupo == tabla.grupo.iloc[0]]
    # ajuste lineal pts/PJ ~ DG/PJ con todas las temporadas disponibles
    xs, ys = [], []
    for f in sorted(base.glob("chile_*_tabla.csv")):
        t = pd.read_csv(f)
        t = t[t.grupo == t.grupo.iloc[0]]
        xs += list(t.dif / t.total_played)
        ys += list(t.pts / t.total_played)
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    a = my - b * mx

    # ---- minutos por jugador (estabilidad del XI y reparto) ----
    PJ = D["pj"]
    PJ["ga"] = PJ.goals_total.fillna(0) + PJ.goals_assists.fillna(0)

    EQ = D["equipos"].set_index("equipo")
    equipos = []
    for eq, g in P.groupby("equipo"):
        n_pj = len(g)
        con_stats = g[g.total_shots.notna()]
        ns = max(len(con_stats), 1)
        loc, vis = g[g.es_local], g[~g.es_local]
        # ventajas
        perd = recup = en_ventaja = en_desv = 0
        for _, row in g.iterrows():
            k = (row.apif_partido_id, eq)
            if k not in marc:
                continue
            arriba, abajo = marc[k]
            if arriba:
                en_ventaja += 1
                perd += 3 - row.pts
            if abajo:
                en_desv += 1
                recup += row.pts
        # tramos de 15'
        tr_f, tr_c = [], []
        if eq in EQ.index:
            for t in TRAMOS:
                tr_f.append(int(EQ.loc[eq].get(f"goals_for_minute_{t}_total") or 0) if not pd.isna(EQ.loc[eq].get(f"goals_for_minute_{t}_total")) else 0)
                tr_c.append(int(EQ.loc[eq].get(f"goals_against_minute_{t}_total") or 0) if not pd.isna(EQ.loc[eq].get(f"goals_against_minute_{t}_total")) else 0)
        # minutos y XI
        pj_eq = PJ[PJ.equipo == eq]
        mins = pj_eq.groupby("jugador").games_minutes.sum().sort_values(ascending=False)
        xi = mins.head(11).sum() / mins.sum() * 100 if mins.sum() else math.nan
        banca = pj_eq[pj_eq.games_substitute == True]
        ga_banca = int(banca.ga.sum())
        jt = D["jug"][D["jug"].equipo == eq]
        ga_jug = (jt.goals_total.fillna(0) + jt.goals_assists.fillna(0)).groupby(jt.jugador).sum().sort_values(ascending=False)
        top_share = ga_jug.iloc[0] / ga_jug.sum() * 100 if ga_jug.sum() else math.nan
        # tabla
        tt = tabla[tabla.equipo == eq]
        dg = int(g.goles_favor.sum() - g.goles_contra.sum())
        pts_tot = int(g.pts.sum())
        esperados = (a + b * dg / n_pj) * n_pj
        equipos.append({
            "equipo": nom(eq),
            "pj": n_pj, "pj_stats": int(len(con_stats)),
            "pts": pts_tot, "gf": int(g.goles_favor.sum()), "gc": int(g.goles_contra.sum()),
            "pos_api": int(tt.posicion.iloc[0]) if len(tt) else None,
            "ppj_local": r(loc.pts.mean()), "ppj_visita": r(vis.pts.mean()),
            "rem_f": r(con_stats.total_shots.sum() / ns, 1), "rem_c": r(con_stats.rem_c.sum() / ns, 1),
            "arco_f": r(con_stats.shots_on_goal.sum() / ns, 1), "arco_c": r(con_stats.arco_c.sum() / ns, 1),
            "area_pct_f": r(con_stats.shots_insidebox.sum() / con_stats.total_shots.sum() * 100, 1),
            "area_pct_c": r(con_stats.area_c.sum() / con_stats.rem_c.sum() * 100, 1),
            "cuota_rem": r(con_stats.total_shots.sum() / (con_stats.total_shots.sum() + con_stats.rem_c.sum()) * 100, 1),
            "posesion": r(con_stats.ball_possession.mean(), 1),
            "pase_pct": r(con_stats.passes_pct.mean(), 1),
            "corn_f": r(con_stats.corner_kicks.sum() / ns, 1), "corn_c": r(con_stats.corn_c.sum() / ns, 1),
            "faltas": r(con_stats.fouls.sum() / ns, 1),
            "amarillas": r(con_stats.yellow_cards.sum() / ns, 1),
            "tramos_f": tr_f, "tramos_c": tr_c,
            "en_ventaja": en_ventaja, "pts_perdidos_ganando": int(perd),
            "en_desventaja": en_desv, "pts_recuperados": int(recup),
            "xi_pct": r(xi, 1), "ga_banca": ga_banca,
            "top_ga_share": r(top_share, 1), "top_ga_jugador": ga_jug.index[0] if len(ga_jug) else None,
            "pts_esperados": r(esperados, 1), "suerte": r(pts_tot - esperados, 1),
        })
    equipos.sort(key=lambda e: (-e["pts"], -(e["gf"] - e["gc"])))

    # ---- Coquimbo en detalle ----
    C = P[P.equipo == COQ].sort_values("fecha")
    A = D["alin"]
    form = A[(A.equipo == COQ)].drop_duplicates("apif_partido_id").set_index("apif_partido_id").formacion
    partidos = []
    for _, row in C.iterrows():
        partidos.append({
            "fecha": row.fecha[:10], "fecha_n": int(str(row.ronda).split("-")[-1].strip()) if "-" in str(row.ronda) else None,
            "rival": nom(row.rival), "ven": "L" if row.es_local else "V",
            "gf": int(row.goles_favor), "gc": int(row.goles_contra),
            "res": "W" if row.pts == 3 else ("D" if row.pts == 1 else "L"),
            "rem_f": None if pd.isna(row.total_shots) else int(row.total_shots),
            "rem_c": None if pd.isna(row.rem_c) else int(row.rem_c),
            "area_f": None if pd.isna(row.shots_insidebox) else int(row.shots_insidebox),
            "area_c": None if pd.isna(row.area_c) else int(row.area_c),
            "arco_f": None if pd.isna(row.shots_on_goal) else int(row.shots_on_goal),
            "arco_c": None if pd.isna(row.arco_c) else int(row.arco_c),
            "posesion": r(row.ball_possession, 0),
            "pases": None if pd.isna(row.total_passes) else int(row.total_passes),
            "pase_pct": r(row.passes_pct, 0),
            "corners": None if pd.isna(row.corner_kicks) else int(row.corner_kicks),
            "faltas": None if pd.isna(row.fouls) else int(row.fouls),
            "amarillas": None if pd.isna(row.yellow_cards) else int(row.yellow_cards),
            "rojas": None if pd.isna(row.red_cards) else int(row.red_cards),
            "atajadas": None if pd.isna(row.goalkeeper_saves) else int(row.goalkeeper_saves),
            "offsides": None if pd.isna(row.offsides) else int(row.offsides),
            "xg": r(row.expected_goals, 2),
            "formacion": form.get(row.apif_partido_id) if isinstance(form.get(row.apif_partido_id), str) else None,
        })
    por_form = defaultdict(lambda: [0, 0, 0, 0])
    for p in partidos:
        if isinstance(p["formacion"], str) and p["formacion"]:
            f = por_form[p["formacion"]]
            f[0] += 1; f[1] += {"W": 3, "D": 1, "L": 0}[p["res"]]; f[2] += p["gf"]; f[3] += p["gc"]
    formaciones = sorted(
        [{"formacion": k, "pj": v[0], "ppj": r(v[1] / v[0]), "gf": r(v[2] / v[0]), "gc": r(v[3] / v[0])}
         for k, v in por_form.items()], key=lambda x: -x["pj"])

    # jugadores Coquimbo (temporada, API-Football)
    J = D["jug"]
    J = J[(J.equipo == COQ) & (J.games_minutes.fillna(0) > 0)].copy()
    pjc = PJ[PJ.equipo == COQ]
    tit = pjc[pjc.games_substitute == False].groupby("jugador").size()
    ent = pjc[pjc.games_substitute == True].groupby("jugador").size()
    jugadores = []
    tot_ga = (J.goals_total.fillna(0) + J.goals_assists.fillna(0)).sum()
    for _, j in J.sort_values("games_minutes", ascending=False).iterrows():
        m = j.games_minutes
        pj_ = int(j.games_appearences or 0)
        t_ = int(j.games_lineups or 0)
        sal = int(j.substitutes_out or 0)
        ga = (j.goals_total or 0) + (j.goals_assists or 0) if not pd.isna(j.goals_assists) else (j.goals_total or 0)
        if pj_ and t_ / pj_ >= 0.8 and m / pj_ >= 75:
            rol = "Indiscutido"
        elif pj_ and (pj_ - t_) / pj_ >= 0.5:
            rol = "Revulsivo"
        elif m >= 900:
            rol = "Titular rotativo"
        else:
            rol = "Marginal"
        p90 = lambda v: r((0 if pd.isna(v) else v) / m * 90, 2) if m else None
        jugadores.append({
            "jugador": j.jugador, "pos": j.games_position, "pj": pj_, "tit": t_, "min": int(m),
            "sal": sal, "ent": int(j.substitutes_in or 0), "rol": rol,
            "g": int(j.goals_total or 0), "a": int(0 if pd.isna(j.goals_assists) else j.goals_assists),
            "ga_share": r(ga / tot_ga * 100, 1) if tot_ga else None,
            "rem90": p90(j.shots_total), "clave90": p90(j.passes_key),
            "duelos_pct": r(j.duels_won / j.duels_total * 100, 0) if j.duels_total and not pd.isna(j.duels_total) else None,
            "def90": p90((j.tackles_total if not pd.isna(j.tackles_total) else 0) + (j.tackles_interceptions if not pd.isna(j.tackles_interceptions) else 0) + (j.tackles_blocks if not pd.isna(j.tackles_blocks) else 0)),
            "nota": r(j.games_rating, 2) if not pd.isna(j.games_rating) else None,
            "pases90": p90(j.passes_total), "pase_pct": None if pd.isna(j.passes_accuracy) else int(j.passes_accuracy),
            "arco90": p90(j.shots_on),
            "reg_int90": p90(j.dribbles_attempts),
            "reg_pct": r(j.dribbles_success / j.dribbles_attempts * 100, 0) if not pd.isna(j.dribbles_attempts) and j.dribbles_attempts else None,
            "duelos90": p90(j.duels_total),
            "fc90": p90(j.fouls_committed), "fr90": p90(j.fouls_drawn),
            "ta": int(0 if pd.isna(j.cards_yellow) else j.cards_yellow), "tr": int((0 if pd.isna(j.cards_red) else j.cards_red) + (0 if pd.isna(j.cards_yellowred) else j.cards_yellowred)),
            "pen_gan": int(0 if pd.isna(j.penalty_won) else j.penalty_won), "pen_com": int(0 if pd.isna(j.penalty_commited) else j.penalty_commited),
            "pen_gol": int(0 if pd.isna(j.penalty_scored) else j.penalty_scored), "pen_err": int(0 if pd.isna(j.penalty_missed) else j.penalty_missed),
            "atajadas90": p90(j.goals_saves) if j.games_position == "Goalkeeper" else None,
            "gc90": p90(j.goals_conceded) if j.games_position == "Goalkeeper" else None,
        })

    # promedios de liga
    def media(k):
        v = [e[k] for e in equipos if e[k] is not None]
        return r(sum(v) / len(v), 2)
    liga = {k: media(k) for k in ["rem_f", "arco_f", "area_pct_f", "posesion", "pase_pct", "corn_f",
                                  "faltas", "amarillas", "xi_pct", "ga_banca", "pts_perdidos_ganando",
                                  "pts_recuperados", "top_ga_share"]}
    liga["tramos_c"] = [r(sum(e["tramos_c"][i] for e in equipos) / len(equipos), 1) for i in range(6)]
    liga["tramos_f"] = [r(sum(e["tramos_f"][i] for e in equipos) / len(equipos), 1) for i in range(6)]

    salida = {
        "meta": {
            "fuente": "API-Football v3 (Primera División de Chile)",
            "temporada": anio,
            "generado": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "partidos": int(P.apif_partido_id.nunique()),
            "descuadres_marcador": desc,
            "ajuste_pts": {"a": r(a, 3), "b": r(b, 3), "n_temporadas_equipo": n},
            "nota": "Cifras agregadas por equipo y por jugador de Coquimbo. El xG de API-Football "
                    "viene incompleto en Chile, por eso no se usa: xG y PPDA siguen saliendo de Wyscout.",
        },
        "liga": liga,
        "equipos": equipos,
        "coquimbo": {"partidos": partidos, "formaciones": formaciones, "jugadores": jugadores},
    }
    salida["coquimbo"]["extra"] = extra_coquimbo(D, P, equipos)
    return salida


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    base = Path(sys.argv[1])
    anio = int(sys.argv[2]) if len(sys.argv) > 2 else 2026
    if not (base / f"chile_{anio}_partidos.csv").exists():
        print(f"No encuentro chile_{anio}_partidos.csv en {base}: no cambio nada.")
        return
    salida = calcular(base, anio)
    # comparación con la temporada anterior (si está descargada)
    if (base / f"chile_{anio - 1}_partidos.csv").exists():
        prev = calcular(base, anio - 1)
        salida["coquimbo"]["comparativa"] = comparativa(prev, salida)
    equipos = salida["equipos"]; partidos = salida["coquimbo"]["partidos"]; jugadores = salida["coquimbo"]["jugadores"]
    desc = salida["meta"]["descuadres_marcador"]
    destino = RAIZ / "apifootball_liga.js"
    destino.write_text(
        "/* Generado por herramientas/apifootball_sitio.py — no editar a mano. */\n"
        "const APIF=" + json.dumps(salida, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")
    print(f"OK {destino.name}: {len(equipos)} equipos, {len(partidos)} partidos de Coquimbo, "
          f"{len(jugadores)} jugadores; descuadres de marcador: {desc}")


def _num(v):
    try:
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return None
        return float(str(v).replace("%", ""))
    except ValueError:
        return None


def extra_coquimbo(D, P, equipos):
    """Todo lo demás que API-Football entrega para Coquimbo (temporada, eventos, cambios, minutos)."""
    EQ = D["equipos"].set_index("equipo")
    out = {}
    # --- A. resumen de temporada (teams/statistics) con promedio de liga ---
    campos = {
        "vallas_invictas": "clean_sheet_total", "vallas_local": "clean_sheet_home", "vallas_visita": "clean_sheet_away",
        "sin_marcar": "failed_to_score_total", "pen_convertidos": "penalty_scored_total", "pen_errados": "penalty_missed_total",
        "racha_victorias": "biggest_streak_wins", "racha_empates": "biggest_streak_draws", "racha_derrotas": "biggest_streak_loses",
        "over25_favor": "goals_for_under_over_2.5_over", "over25_contra": "goals_against_under_over_2.5_over",
    }
    temp = {}
    for k, c in campos.items():
        vals = [_num(v) for v in EQ[c]] if c in EQ.columns else []
        vals = [0.0 if v is None else v for v in vals]
        me = _num(EQ.loc[COQ, c]) if c in EQ.columns else None
        temp[k] = {"v": 0 if me is None else int(me), "liga": r(sum(vals) / len(vals), 1) if vals else None,
                   "rank": 1 + sum(1 for v in vals if v > (me or 0))}
    temp["pj"] = int(_num(EQ.loc[COQ, "fixtures_played_total"]) or 0)
    for k in ["biggest_wins_home", "biggest_wins_away", "biggest_loses_home", "biggest_loses_away"]:
        temp[k] = None if pd.isna(EQ.loc[COQ, k]) else str(EQ.loc[COQ, k])
    tr = ["0-15", "16-30", "31-45", "46-60", "61-75", "76-90", "91-105"]
    temp["amarillas_tramo"] = [int(_num(EQ.loc[COQ, f"cards_yellow_{t}_total"]) or 0) for t in tr]
    temp["rojas_tramo"] = [int(_num(EQ.loc[COQ, f"cards_red_{t}_total"]) or 0) for t in tr]
    temp["amarillas_tramo_liga"] = [r(sum((_num(v) or 0) for v in EQ[f"cards_yellow_{t}_total"]) / len(EQ), 1) for t in tr]
    out["temporada"] = temp

    # --- B. promedios por partido vs liga (team statistics por partido) ---
    cols = {"total_passes": "Pases", "passes_pct": "% de pase", "corner_kicks": "Córners", "offsides": "Fueras de juego",
            "fouls": "Faltas cometidas", "yellow_cards": "Amarillas", "red_cards": "Rojas", "goalkeeper_saves": "Atajadas",
            "blocked_shots": "Remates bloqueados", "shots_outsidebox": "Remates desde fuera del área", "free_kicks": "Tiros libres"}
    prom = []
    g = P.groupby("equipo")
    for c, lbl in cols.items():
        if c not in P.columns:
            continue
        m = pd.to_numeric(P[c], errors="coerce").groupby(P.equipo).mean()
        if COQ not in m.index or pd.isna(m[COQ]):
            continue
        orden = m.dropna().sort_values(ascending=False)
        prom.append({"k": c, "l": lbl, "v": r(m[COQ], 1), "liga": r(orden.mean(), 1),
                     "rank": int(list(orden.index).index(COQ) + 1), "n": int(len(orden))})
    out["promedios"] = prom

    # --- C. eventos: goles, asociaciones, tarjetas, cambios ---
    # nombres: API-Football escribe distinto al mismo jugador según el partido; se usa el de la ficha de temporada
    NOMJ = {int(k): v for k, v in D["jug"].drop_duplicates("apif_jugador_id").set_index("apif_jugador_id").jugador.items()}
    def nj(i, alt):
        try:
            return NOMJ.get(int(i), alt)
        except (TypeError, ValueError):
            return alt
    ev = D["eventos"].copy()
    ev = ev[ev.apif_partido_id.isin(P.apif_partido_id.unique())]
    ev["jugador"] = [nj(i, a) for i, a in zip(ev.apif_jugador_id, ev.jugador)]
    ev["asistencia"] = [a if pd.isna(a) else nj(i, a) for i, a in zip(ev.asistencia_id, ev.asistencia)]
    mine = ev[ev.equipo == COQ]
    goles = mine[(mine.tipo == "Goal") & (mine.detalle != "Missed Penalty")]
    propios = goles[goles.detalle != "Own Goal"]
    gol = []
    for jug, gg in propios.groupby("jugador"):
        gol.append({"jugador": jug, "goles": int(len(gg)), "penal": int((gg.detalle == "Penalty").sum()),
                    "min": sorted(int(m) for m in gg.minuto)})
    gol.sort(key=lambda x: (-x["goles"], x["jugador"]))
    out["goleadores"] = gol
    asoc = propios[propios.asistencia.notna()].groupby(["asistencia", "jugador"]).size().sort_values(ascending=False)
    out["sociedades"] = [{"da": a, "recibe": b, "n": int(n)} for (a, b), n in asoc.head(10).items()]
    out["origen_goles"] = {"jugada": int((propios.detalle == "Normal Goal").sum()), "penal": int((propios.detalle == "Penalty").sum()),
                           "autogol_rival": int((goles.detalle == "Own Goal").sum()),
                           "con_asistencia": int(propios.asistencia.notna().sum()), "total": int(len(goles))}
    contra = ev[(ev.rival == COQ) & (ev.tipo == "Goal") & (ev.detalle != "Missed Penalty")]
    out["origen_contra"] = {"jugada": int((contra.detalle == "Normal Goal").sum()), "penal": int((contra.detalle == "Penalty").sum()),
                            "autogol_propio": int((contra.detalle == "Own Goal").sum()), "total": int(len(contra))}
    out["pen_fallados"] = int(((mine.tipo == "Goal") & (mine.detalle == "Missed Penalty")).sum())
    cards = mine[mine.tipo == "Card"]
    tarj = []
    for jug, gg in cards.groupby("jugador"):
        tarj.append({"jugador": jug, "am": int((gg.detalle == "Yellow Card").sum()), "ro": int((gg.detalle == "Red Card").sum()),
                     "motivos": {str(k): int(v) for k, v in gg.comentario.fillna("Sin detalle").value_counts().items()}})
    tarj.sort(key=lambda x: (-(x["ro"] * 3 + x["am"]), x["jugador"]))
    out["tarjetas"] = tarj[:12]
    out["motivos_tarjeta"] = {str(k): int(v) for k, v in cards.comentario.fillna("Sin detalle").value_counts().items()}
    # cambios (en subst: jugador = sale, asistencia = entra)
    sub = mine[mine.tipo == "subst"].copy()
    sub["t"] = sub.minuto + sub.adicional.fillna(0)
    prim = sub.groupby("apif_partido_id").t.min()
    liga_sub = ev[ev.tipo == "subst"].copy(); liga_sub["t"] = liga_sub.minuto + liga_sub.adicional.fillna(0)
    prim_l = liga_sub.groupby(["apif_partido_id", "equipo"]).t.min()
    n_l = liga_sub.groupby(["apif_partido_id", "equipo"]).size()
    out["cambios"] = {
        "primer_cambio_min": r(prim.mean(), 0), "primer_cambio_liga": r(prim_l.mean(), 0),
        "por_partido": r(sub.groupby("apif_partido_id").size().mean(), 1), "por_partido_liga": r(n_l.mean(), 1),
        "antes_60": int((sub.t < 60).sum()), "total": int(len(sub)),
        "mas_sustituidos": [{"jugador": k, "n": int(v)} for k, v in sub.jugador.value_counts().head(6).items()],
        "mas_ingresos": [{"jugador": k, "n": int(v)} for k, v in sub.asistencia.value_counts().head(6).items()],
    }
    # goles y asistencias de quienes entraron desde la banca
    pj = D["pj"]; pjc = pj[(pj.equipo == COQ) & (pj.apif_partido_id.isin(P.apif_partido_id.unique()))].copy()
    pjc["jugador"] = [nj(i, a) for i, a in zip(pjc.apif_jugador_id, pjc.jugador)]
    pjc = pjc[pjc.games_minutes.fillna(0) > 0]
    banca = pjc[pjc.games_substitute == True]
    out["banca"] = {"goles": int(banca.goals_total.fillna(0).sum()), "asist": int(banca.goals_assists.fillna(0).sum()),
                    "min": int(banca.games_minutes.fillna(0).sum())}
    # --- D. matriz de minutos (jugador x partido) ---
    Pc = P[P.equipo == COQ].sort_values("fecha")
    ids = list(Pc.apif_partido_id)
    mins = pjc.pivot_table(index="jugador", columns="apif_partido_id", values="games_minutes", aggfunc="sum")
    tit = pjc[pjc.games_substitute == False].pivot_table(index="jugador", columns="apif_partido_id", values="games_minutes", aggfunc="count")
    orden = mins.sum(axis=1).sort_values(ascending=False).head(24).index
    out["minutos"] = {"partidos": [("F" + str(row.ronda).split("-")[-1].strip()) + " " + nom(row.rival) for _, row in Pc.iterrows()],
                      "filas": [{"jugador": j, "m": [None if pd.isna(mins.loc[j].get(i)) else int(mins.loc[j].get(i)) for i in ids],
                                 "t": [bool(j in tit.index and not pd.isna(tit.loc[j].get(i))) for i in ids]} for j in orden]}
    # --- E. nota media por partido (solo como referencia) ---
    nota = pjc.groupby("apif_partido_id").games_rating.mean()
    out["nota_equipo"] = [r(nota.get(i), 2) for i in ids]
    return out


def comparativa(prev, cur):
    """Coquimbo 2025 vs 2026 con las mismas métricas de equipo."""
    a = next(e for e in prev["equipos"] if e["equipo"] == COQ)
    b = next(e for e in cur["equipos"] if e["equipo"] == COQ)
    ks = [("pts_pj", "Puntos por partido"), ("gf_pj", "Goles a favor por partido"), ("gc_pj", "Goles en contra por partido"),
          ("rem_f", "Remates por partido"), ("rem_c", "Remates concedidos"), ("cuota_rem", "Cuota de remates (%)"),
          ("arco_f", "Remates al arco"), ("area_pct_f", "% remates dentro del área"), ("area_pct_c", "% rival dentro del área"),
          ("posesion", "Posesión (%)"), ("corn_f", "Córners"), ("faltas", "Faltas"), ("amarillas", "Amarillas"),
          ("xi_pct", "Estabilidad del XI (%)"), ("pts_perdidos_ganando", "Puntos perdidos ganando"), ("ga_banca", "G+A desde la banca")]
    for e in (a, b):
        e["pts_pj"] = r(e["pts"] / e["pj"], 2); e["gf_pj"] = r(e["gf"] / e["pj"], 2); e["gc_pj"] = r(e["gc"] / e["pj"], 2)
    return {"anios": [prev["meta"]["temporada"], cur["meta"]["temporada"]],
            "filas": [{"k": k, "l": l, "a": a.get(k), "b": b.get(k)} for k, l in ks]}


if __name__ == "__main__":
    main()
