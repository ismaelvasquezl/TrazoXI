#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Universo de jugadores de la Primera División 2026: los 16 clubes, no solo Coquimbo.

Saca TODAS las métricas por jugador que hoy viven repartidas en el repo (archivos .js del sitio)
y en la descarga de CFDB (data/fuentes/cfdb/), y las deja en tablas planas data/jugadores_*.csv
con un mismo esquema de nombres. Después cruza los nombres de cada fuente contra el plantel
oficial de CFDB y escribe data/jugadores_universo.csv (una fila por jugador, con su id_cfdb).

Regla de la casa: nada inventado. Un dato que la fuente no trae queda vacío (nunca 0).
Uso:  python3 extraer_jugadores.py        (requiere node para leer los .js del sitio)
"""
import csv, json, re, subprocess, unicodedata

from difflib import SequenceMatcher
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
CFDB = DATA / "fuentes" / "cfdb"

# ---------------------------------------------------------------- utilidades
from datos import equipo_canonico as equipo  # alias de clubes -> nombre canónico


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z. ]", " ", s)


PARTICULAS = {"de", "del", "la", "los", "las", "da", "do", "dos", "y"}


def tokens(s):
    return [t for t in norm(s).replace(".", ". ").split() if t not in PARTICULAS]


def coincide(corto, largo):
    """Puntaje de que el nombre `corto` (p. ej. 'M. Fernández') sea el jugador `largo` (nombre CFDB).
    0 = no es. Cada palabra completa debe estar en el nombre largo (o parecerse >= 0.85);
    cada inicial debe ser la inicial de alguna palabra del largo."""
    tl = tokens(largo)
    score = 0
    if norm(corto).replace(" ", "").replace(".", "") in norm(largo).replace(" ", ""):  # Asta-Buruaga
        return len(tokens(corto))
    for t in tokens(corto):
        if len(t) == 1:
            t += "."
        if t.endswith("."):
            if not any(x.startswith(t[0]) for x in tl):
                return 0
            score += 0.3
        elif t in tl:
            score += 1
        elif max((SequenceMatcher(None, t, x).ratio() for x in tl), default=0) >= 0.8:
            score += 0.8
        else:
            return 0
    return score


def _mejor(nombre, jugadores, pos=None):
    cands = sorted([(coincide(nombre, p["nombre"]), p["id_cfdb"], p["pos"]) for p in jugadores], reverse=True)
    cands = [c for c in cands if c[0] > 0]
    if not cands:
        return "", "sin_match"
    if len(cands) > 1 and cands[0][0] == cands[1][0]:
        empate = [c for c in cands if c[0] == cands[0][0] and pos and c[2] == pos]
        if len(empate) == 1:  # desempate por posición
            return empate[0][1], "ok"
        return "", "ambiguo"
    return cands[0][1], "ok"


def cruzar(nombre, eq, plantel, pos=None):
    """Busca `nombre` en el plantel CFDB del equipo; si no está, en toda la liga (cambió de club).
    Devuelve (id_cfdb, estado): ok | otro_club | ambiguo | sin_match."""
    i, est = _mejor(nombre, plantel.get(eq, []), pos)
    if est != "sin_match":
        return i, est
    i, est = _mejor(nombre, [p for e, ps in plantel.items() if e != eq for p in ps])
    if est == "ok" and len(tokens(nombre)) >= 2:  # en otra liga-equipo solo con nombre y apellido
        return i, "otro_club"
    return "", "sin_match"


def num(v):
    return "" if v is None else v


def escribir(nombre, cols, filas):
    with open(DATA / f"{nombre}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in filas:
            w.writerow({k: num(r.get(k)) for k in cols})
    print(f"  {nombre}.csv: {len(filas)} filas")


def leer_csv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def js(*archivos):
    out = subprocess.run(["node", str(BASE / "herramientas" / "js_a_json.js"), *[str(BASE / a) for a in archivos]],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


# ---------------------------------------------------------------- 1. CFDB (base del universo)
planteles = leer_csv(CFDB / "planteles_2026.csv")
planteles = [p for p in planteles if not p["nota"].startswith("CFDB lo marca")]  # cuerpo técnico
PLANTEL = {}
for p in planteles:
    PLANTEL.setdefault(p["equipo"], []).append(p)
stats = {r["id_cfdb"]: r for r in leer_csv(CFDB / "player_season_stats_2026.csv")}

M_CFDB = ["pj", "min", "goles", "asist", "amarillas", "rojas", "rating", "pase_pct", "pases_clave", "tiros",
          "tiros_arco", "big_chances", "entradas", "intercepciones", "duelos_ganados", "regates", "faltas",
          "atajadas", "goles_recibidos"]
filas = []
for p in planteles:
    s = stats.get(p["id_cfdb"])
    r = dict(fuente="CFDB", temporada=2026, competicion="Primera División", equipo=p["equipo"],
             id_cfdb=p["id_cfdb"], jugador=p["nombre"], pos=p["pos"], ultima_aparicion=p["ultima_aparicion"],
             estado=s["estado"] if s else "pendiente", fecha_consulta=s["fecha_consulta"] if s else "")
    if s:
        r.update({k: s[k] for k in M_CFDB})
    filas.append(r)
print("Tablas por jugador:")
escribir("jugadores_cfdb_2026", ["fuente", "temporada", "competicion", "equipo", "id_cfdb", "jugador", "pos",
                                 "ultima_aparicion", "estado", "fecha_consulta"] + M_CFDB, filas)

# ---------------------------------------------------------------- 2. archivos .js del sitio
G = js("datalabs.js", "rosters.js", "coquimbo_data.js", "nosotros.js", "nosotros_partidos.js",
       "ultimo_partido.js", "primera_creadores.js", "liga_wyscout.js", "wyscout_acumulado.js",
       "wyscout.js", "wyscout_audax.js", "wyscout_calera.js", "wyscout_everton.js", "wyscout_limache.js",
       "wyscout_nublense.js", "wyscout_ohiggins.js", "wyscout_udechile.js")
PROFILES = json.loads((BASE / "player_profiles.json").read_text(encoding="utf-8"))

# 2a. datalabs (API-Football) 2026, 16 equipos
dl = [dict(fuente="datalabs (API-Football)", temporada=2026, fecha_corte=G["DATALABS"].get("actualizado"),
           equipo=equipo(p["team"]), jugador=p["n"], goles=p.get("g"), asist=p.get("a"),
           rating_api=p.get("ratingAPI"), min=p.get("min"), pj=p.get("mp"), partidos_ganados=p.get("mg"),
           pct_victorias=p.get("winpct")) for p in G["DATALABS"]["players"]]
escribir("jugadores_datalabs_2026", ["fuente", "temporada", "fecha_corte", "equipo", "jugador", "pj", "min",
                                     "goles", "asist", "rating_api", "partidos_ganados", "pct_victorias"], dl)

# 2b. FBref temporada (rosters.js: U. de Chile, UdeC, UC; coquimbo_data.js: Coquimbo)
fb = []
for eq, ps in G["ROSTERS"].items():
    for p in ps:
        fb.append(dict(fuente="FBref (rosters.js)", equipo=equipo(eq), jugador=p["n"], pos=p.get("pos"),
                       min=p.get("min"), titular=p.get("st"), goles=p.get("g"), asist=p.get("a"), tiros=p.get("sh"),
                       tiros_arco=p.get("sot"), intercepciones=p.get("intc"), entradas_ganadas=p.get("tklw"),
                       centros=p.get("crs"), faltas=p.get("fls"), amarillas=p.get("cy"), rojas=p.get("cr"),
                       min_pct=p.get("minpct"), puntos_por_partido=p.get("ppm"), mas_menos_90=p.get("pm90")))
for p in G["COQ"]["players"]:
    fb.append(dict(fuente="FBref (coquimbo_data.js)", equipo="Coquimbo Unido", jugador=p["n"], pos=p.get("pos"),
                   nacionalidad=p.get("nat"), edad=p.get("edad"), pj=p.get("mp"), titular=p.get("st"),
                   min=p.get("min"), goles=p.get("gls"), asist=p.get("ast"), goles_mas_asist=p.get("ga"),
                   penales=p.get("pk"), amarillas=p.get("cy"), rojas=p.get("cr"), goles_90=p.get("p90g"),
                   asist_90=p.get("p90a")))
escribir("jugadores_fbref_temporada", ["fuente", "equipo", "jugador", "pos", "nacionalidad", "edad", "pj", "titular",
                                       "min", "min_pct", "goles", "asist", "goles_mas_asist", "penales", "goles_90",
                                       "asist_90", "tiros", "tiros_arco", "intercepciones", "entradas_ganadas",
                                       "centros", "faltas", "amarillas", "rojas", "puntos_por_partido",
                                       "mas_menos_90"], fb)

# 2c. FBref por partido (ultimo_partido.js: los dos equipos del último partido cargado)
U = G["ULT"]
up = []
for lado, eq in (("coq", "Coquimbo Unido"), ("dco", U["rival"])):
    for p in U[lado]:
        up.append(dict(fuente="FBref (ultimo_partido.js)", fecha=U["fecha"], equipo=equipo(eq), rival=U["rival"]
                       if lado == "coq" else "Coquimbo Unido", jugador=p["n"], pos=p.get("pos"), min=p.get("min"),
                       goles=p.get("g"), asist=p.get("a"), tiros=p.get("sh"), tiros_arco=p.get("sot"),
                       amarillas=p.get("cy"), rojas=p.get("cr"), faltas=p.get("fls"), centros=p.get("crs"),
                       entradas_ganadas=p.get("tklw"), intercepciones=p.get("intc"), rating=p.get("rating")))
escribir("jugadores_fbref_partido", ["fuente", "fecha", "equipo", "rival", "jugador", "pos", "min", "goles", "asist",
                                     "tiros", "tiros_arco", "centros", "entradas_ganadas", "intercepciones", "faltas",
                                     "amarillas", "rojas", "rating"], up)

# 2d. Hudl Wyscout por jugador y partido
WY_BASE = ["min", "g", "xg", "a", "xa", "tiros", "arco", "pases", "pasesC", "regInt", "regOk", "duInt", "duOk",
           "perd", "rec", "toq"]
WY_EXT = ["centros", "centrosC", "perdPropia", "recAdv", "duDef", "duDefOk", "duOf", "duOfOk", "aer", "aerOk", "intc",
          "despejes", "faltas", "faltasRec", "prog", "progC", "ult3", "ult3C", "ta", "tr"]
WY_COL = dict(min="min", g="goles", xg="xg", a="asist", xa="xa", tiros="tiros", arco="tiros_arco", pases="pases",
              pasesC="pases_ok", regInt="regates_int", regOk="regates_ok", duInt="duelos_int", duOk="duelos_ok",
              perd="perdidas", rec="recuperaciones", toq="toques_area", centros="centros", centrosC="centros_ok",
              perdPropia="perdidas_campo_propio", recAdv="recuperaciones_campo_rival", duDef="duelos_def_int",
              duDefOk="duelos_def_ok", duOf="duelos_of_int", duOfOk="duelos_of_ok", aer="aereos_int",
              aerOk="aereos_ok", intc="intercepciones", despejes="despejes", faltas="faltas",
              faltasRec="faltas_recibidas", prog="pases_prog", progC="pases_prog_ok", ult3="pases_ult_tercio",
              ult3C="pases_ult_tercio_ok", ta="amarillas", tr="rojas")


def fecha_dmy(s):
    d, m, y = s.split(".")
    return f"{y}-{m}-{d}"


ext = {}  # (equipo, nombre, fecha) -> campos extendidos de WY_ACUM
wp = []
for j in G["WY_ACUM"]["jugadores"]:
    for pt in j["partidos"]:
        ext[(j["team"], j["n"], pt["fecha"])] = pt
        if j["team"] != "Coquimbo Unido":  # Coquimbo sale completo de NOSOTROS_PM (12 partidos)
            r = dict(fuente="Hudl Wyscout (wyscout_acumulado.js)", equipo=equipo(j["team"]), dorsal=j.get("d"),
                     jugador=j["n"], fecha=pt["fecha"], rival=pt.get("rival"))
            r.update({WY_COL[k]: pt.get(k) for k in WY_BASE + WY_EXT})
            wp.append(r)
nombres_coq = {str(p["d"]): p["n"] for p in G["NOSOTROS"]["players"]}
for j in G["WY_ACUM"]["jugadores"]:
    if j["team"] == "Coquimbo Unido":
        nombres_coq.setdefault(str(j["d"]), j["n"])
PM = G["NOSOTROS_PM"]
for d, lista in PM["jug"].items():
    n = nombres_coq.get(d, f"dorsal {d}")
    for i, pt in enumerate(lista):
        if not pt:
            continue
        info = PM["partidos"][i]
        f = fecha_dmy(info["fecha"])
        r = dict(fuente="Hudl Wyscout (nosotros_partidos.js)", equipo="Coquimbo Unido", dorsal=d, jugador=n, fecha=f,
                 rival=info.get("rival"), local_visita=info.get("loc"), resultado=info.get("res"))
        r.update({WY_COL[k]: pt.get(k) for k in WY_BASE})
        e = ext.get(("Coquimbo Unido", n, f))
        if e:
            r.update({WY_COL[k]: e.get(k) for k in WY_EXT})
        wp.append(r)
escribir("jugadores_wyscout_partido", ["fuente", "equipo", "dorsal", "jugador", "fecha", "rival", "local_visita",
                                       "resultado"] + [WY_COL[k] for k in WY_BASE + WY_EXT], wp)

# 2e. Hudl Wyscout temporada (Coquimbo, informe de equipo)
wt = [dict(fuente="Hudl Wyscout (nosotros.js)", fecha_corte=G["NOSOTROS"].get("actualizado"),
           equipo="Coquimbo Unido", dorsal=p.get("d"), jugador=p["n"], pos=p.get("pos"), grupo=p.get("grupo"),
           edad=p.get("edad"), altura_cm=p.get("alt"), pj=p.get("pj"), min=p.get("min"), goles=p.get("g"),
           xg=p.get("xg"), asist=p.get("a"), xa=p.get("xa"), tiros=p.get("tiros"), tiros_arco=p.get("tirosArco"),
           pases=p.get("pases"), pase_pct=p.get("pasesPct"), nota=p.get("nota"))
      for p in G["NOSOTROS"]["players"]]
escribir("jugadores_wyscout_temporada", ["fuente", "fecha_corte", "equipo", "dorsal", "jugador", "pos", "grupo",
                                         "edad", "altura_cm", "pj", "min", "goles", "xg", "asist", "xa", "tiros",
                                         "tiros_arco", "pases", "pase_pct", "nota"], wt)

# 2f. Hudl Wyscout: líderes de liga (16 equipos)
lid = []
for ranking, lista in G["LIGA_WY"]["leaders"].items():
    for pos, p in enumerate(lista, 1):
        lid.append(dict(fuente="Hudl Wyscout (liga_wyscout.js)", fecha_corte=G["LIGA_WY"].get("actualizado"),
                        ranking=ranking, puesto=pos, equipo=equipo(p.get("team")), jugador=p["n"], goles=p.get("g"),
                        valor_90=p.get("p90"), xg=p.get("xg"), pct=p.get("pct")))
escribir("jugadores_wyscout_lideres_liga", ["fuente", "fecha_corte", "ranking", "puesto", "equipo", "jugador",
                                            "goles", "valor_90", "xg", "pct"], lid)

# 2g. Hudl Wyscout: fichas cualitativas de rivales (rol + lectura)
no = []
for eq, e in G["WYSCOUT"]["equipos"].items():
    for p in e.get("jugadores") or []:
        no.append(dict(fuente="Hudl Wyscout (wyscout*.js)", equipo=equipo(eq), dorsal=p.get("d"), jugador=p["n"],
                       rol=p.get("rol"), perdidas_campo_propio=p.get("perdProp"), lectura=p.get("metr")))
escribir("jugadores_notas_wyscout", ["fuente", "equipo", "dorsal", "jugador", "rol", "perdidas_campo_propio",
                                     "lectura"], no)

# 2h. Carrera (player_profiles.json) por temporada
ca = []
for p in PROFILES:
    for s in p.get("minutes_by_season") or []:
        ca.append(dict(fuente="player_profiles.json", equipo="Coquimbo Unido", jugador=p["player"],
                       roles="/".join(p.get("roles") or []), es_arquero=p.get("is_gk"), temporada=s["s"],
                       min=s["min"], temporadas=p.get("seasons"), clubes=p.get("clubs"),
                       carrera_min=p.get("career_min"), carrera_pj=p.get("career_mp"),
                       carrera_goles=p.get("career_gls"), carrera_asist=p.get("career_ast"),
                       carrera_amarillas=p.get("career_crdy"), carrera_rojas=p.get("career_crdr"),
                       amarillas_90=p.get("cards_y_per90"), rojas_por_temporada=p.get("red_per_season")))
escribir("jugadores_carrera", ["fuente", "equipo", "jugador", "roles", "es_arquero", "temporada", "min", "temporadas",
                               "clubes", "carrera_min", "carrera_pj", "carrera_goles", "carrera_asist",
                               "carrera_amarillas", "carrera_rojas", "amarillas_90", "rojas_por_temporada"], ca)

# 2i. Creadores 2025 (datalabs; sin equipo en la fuente)
cr = [dict(fuente="datalabs (primera_creadores.js)", temporada=2025, jugador=p["n"], asist=p.get("a"),
           goles=p.get("g"), rating_api=p.get("rating"), min=p.get("min"), pj=p.get("mp"))
      for p in G["CREADORES"]["players"]]
escribir("jugadores_creadores_2025", ["fuente", "temporada", "jugador", "pj", "min", "goles", "asist", "rating_api"], cr)

# ---------------------------------------------------------------- 3. cruce de nombres -> universo
FUENTES = [  # (columna en el universo, filas, campo equipo)
    ("nombre_trazoxi", [dict(equipo=equipo(r["equipo"]), jugador=r["jugador"], pos=r["pos"])
                        for r in leer_csv(DATA / "jugadores_temporada.csv")]),
    ("nombre_datalabs", dl), ("nombre_fbref", fb + up), ("nombre_wyscout", wp + wt + lid +
                       [dict(equipo=r["equipo"], jugador=re.sub(r"\(.*?\)", "", n).strip())  # "A / B" -> 2 nombres
                        for r in no for n in re.split(r" / | · ", r["jugador"])]),
]
uni = {p["id_cfdb"]: dict(id_cfdb=p["id_cfdb"], equipo=p["equipo"], jugador=p["nombre"], pos=p["pos"],
                          ultima_aparicion=p["ultima_aparicion"], estado_cfdb=(stats.get(p["id_cfdb"]) or {}).get(
                              "estado", "pendiente")) for p in planteles}
pendientes = []
for col, filas_f in FUENTES:
    vistos = set()
    for r in filas_f:
        clave = (r["equipo"], r["jugador"])
        if clave in vistos:
            continue
        vistos.add(clave)
        i, est = cruzar(r["jugador"], r["equipo"], PLANTEL, r.get("pos"))
        if est == "otro_club":
            u = uni[i]
            nota = f'{col.replace("nombre_", "")}: figura en {r["equipo"]}'
            u["otros_clubes"] = (u.get("otros_clubes", "") + " | " if u.get("otros_clubes") else "") + nota
        if i:
            prev = uni[i].get(col)
            if prev and r["jugador"] not in prev.split(" | "):
                uni[i][col] = prev + " | " + r["jugador"]
            elif not prev:
                uni[i][col] = r["jugador"]
        else:
            pendientes.append(dict(fuente=col.replace("nombre_", ""), equipo=r["equipo"], jugador=r["jugador"],
                                   motivo=est))
for u in uni.values():
    u["fuentes"] = ";".join(["cfdb"] * (u["estado_cfdb"] in ("ok", "sin_avanzadas")) +
                            [c.replace("nombre_", "") for c, _ in FUENTES if u.get(c)])
print("Universo:")
escribir("jugadores_universo", ["id_cfdb", "equipo", "jugador", "pos", "ultima_aparicion", "estado_cfdb",
                                "nombre_trazoxi", "nombre_datalabs", "nombre_fbref", "nombre_wyscout", "fuentes", "otros_clubes"],
         sorted(uni.values(), key=lambda u: (u["equipo"], u["jugador"])))
escribir("jugadores_sin_cruce", ["fuente", "equipo", "jugador", "motivo"], pendientes)

# ---------------------------------------------------------------- 4. diccionario de métricas
# Cada columna de cada tabla data/jugadores_*.csv con su significado. Si aparece una columna nueva sin
# definición, el script falla: así ninguna métrica queda sin documentar.
DEF = {
    # identidad / contexto
    "fuente": ("id", "", "origen del dato (proveedor y archivo)"),
    "temporada": ("id", "", "temporada"), "competicion": ("id", "", "competición"),
    "fecha_corte": ("id", "fecha", "fecha a la que corresponde el acumulado de la fuente"),
    "fecha_consulta": ("id", "fecha", "día en que se consultó CFDB para ese jugador"),
    "fecha": ("id", "fecha", "fecha del partido"), "rival": ("id", "", "rival del partido"),
    "local_visita": ("id", "", "L = local, V = visita"), "resultado": ("id", "", "W/D/L del equipo"),
    "equipo": ("id", "", "club (nombre canónico CFDB)"), "jugador": ("id", "", "nombre tal como lo trae la fuente"),
    "id_cfdb": ("id", "", "id del jugador en CFDB: llave común del universo"),
    "dorsal": ("id", "", "número de camiseta"), "pos": ("id", "", "posición declarada por la fuente"),
    "grupo": ("id", "", "grupo posicional (GK/DEF/MID/FWD) según Wyscout"),
    "roles": ("id", "", "posiciones registradas en el perfil de carrera"),
    "es_arquero": ("id", "", "true si es arquero"), "nacionalidad": ("id", "", "nacionalidad (FBref)"),
    "edad": ("perfil", "años", "edad informada por la fuente"), "altura_cm": ("perfil", "cm", "estatura"),
    "ultima_aparicion": ("id", "fecha", "último partido del jugador con ese club (CFDB)"),
    "estado": ("id", "", "ok | sin_avanzadas (CFDB no tiene métricas avanzadas) | nombre_ambiguo | pendiente (aún no consultado)"),
    "estado_cfdb": ("id", "", "igual que `estado` de jugadores_cfdb_2026"),
    "ranking": ("id", "", "nombre del ranking de líderes Wyscout"), "puesto": ("id", "", "lugar en el ranking"),
    "rol": ("cualitativo", "", "rol táctico descrito por el analista"),
    "lectura": ("cualitativo", "", "lectura del analista a partir de los informes"),
    "nota": ("cualitativo", "", "comentario del analista"),
    "nombre_completo": ("id", "", "nombre completo (cuando la fuente lo trae)"),
    "nombre_trazoxi": ("id", "", "nombre corto que usa el sitio (data/jugadores_temporada.csv)"),
    "nombre_datalabs": ("id", "", "nombre(s) en datalabs"), "nombre_fbref": ("id", "", "nombre(s) en FBref"),
    "nombre_wyscout": ("id", "", "nombre(s) en informes Wyscout"),
    "fuentes": ("id", "", "fuentes que tienen datos de ese jugador"),
    "otros_clubes": ("id", "", "otra fuente lo registra en otro club (traspaso durante el año)"),
    "motivo": ("id", "", "sin_match = no está en ningún plantel CFDB; ambiguo = calza con 2 o más"),
    # volumen
    "pj": ("volumen", "partidos", "partidos jugados"), "titular": ("volumen", "partidos", "partidos como titular"),
    "min": ("volumen", "minutos", "minutos jugados"), "min_pct": ("volumen", "%", "% de los minutos posibles del equipo"),
    "temporadas": ("carrera", "n", "temporadas con minutos"), "clubes": ("carrera", "n", "clubes en la carrera"),
    "carrera_min": ("carrera", "minutos", "minutos en toda la carrera"), "carrera_pj": ("carrera", "partidos", "partidos en la carrera"),
    "carrera_goles": ("carrera", "n", "goles en la carrera"), "carrera_asist": ("carrera", "n", "asistencias en la carrera"),
    "carrera_amarillas": ("carrera", "n", "amarillas en la carrera"), "carrera_rojas": ("carrera", "n", "rojas en la carrera"),
    "rojas_por_temporada": ("carrera", "n", "rojas por temporada"),
    # finalización
    "goles": ("finalizacion", "n", "goles"), "goles_90": ("finalizacion", "por 90", "goles cada 90'"),
    "penales": ("finalizacion", "n", "goles de penal"), "xg": ("finalizacion", "xG", "goles esperados (Wyscout)"),
    "tiros": ("finalizacion", "n", "remates"), "tiros_arco": ("finalizacion", "n", "remates al arco"),
    "toques_area": ("finalizacion", "n", "toques en el área rival (Wyscout)"),
    "valor_90": ("ranking", "por 90", "valor del ranking cada 90' (goles, jugadas clave, toques en área o duelos)"),
    "pct": ("ranking", "%", "% de éxito en el ranking de duelos defensivos"),
    # creación
    "asist": ("creacion", "n", "asistencias (CFDB las infiere de los goles y puede subcontar)"),
    "asist_90": ("creacion", "por 90", "asistencias cada 90'"), "goles_mas_asist": ("creacion", "n", "goles + asistencias"),
    "xa": ("creacion", "xA", "asistencias esperadas (Wyscout)"), "pases_clave": ("creacion", "n", "pases clave"),
    "big_chances": ("creacion", "n", "ocasiones claras creadas"), "centros": ("creacion", "n", "centros"),
    "centros_ok": ("creacion", "n", "centros acertados"),
    # pase y progresión
    "pase_pct": ("pase", "%", "% de pases acertados"), "pases": ("pase", "n", "pases intentados"),
    "pases_ok": ("pase", "n", "pases acertados"), "pases_prog": ("progresion", "n", "pases progresivos intentados"),
    "pases_prog_ok": ("progresion", "n", "pases progresivos acertados"),
    "pases_ult_tercio": ("progresion", "n", "pases al último tercio intentados"),
    "pases_ult_tercio_ok": ("progresion", "n", "pases al último tercio acertados"),
    "regates": ("progresion", "n", "regates exitosos"), "regates_int": ("progresion", "n", "regates intentados"),
    "regates_ok": ("progresion", "n", "regates exitosos"),
    # defensa y duelo
    "entradas": ("defensa", "n", "entradas (tackles)"), "entradas_ganadas": ("defensa", "n", "entradas ganadas (FBref)"),
    "intercepciones": ("defensa", "n", "intercepciones"), "despejes": ("defensa", "n", "despejes"),
    "duelos_ganados": ("duelo", "n", "duelos ganados"), "duelos_int": ("duelo", "n", "duelos disputados"),
    "duelos_ok": ("duelo", "n", "duelos ganados"), "duelos_def_int": ("duelo", "n", "duelos defensivos disputados"),
    "duelos_def_ok": ("duelo", "n", "duelos defensivos ganados"), "duelos_of_int": ("duelo", "n", "duelos ofensivos disputados"),
    "duelos_of_ok": ("duelo", "n", "duelos ofensivos ganados"), "aereos_int": ("duelo", "n", "duelos aéreos disputados"),
    "aereos_ok": ("duelo", "n", "duelos aéreos ganados"),
    "recuperaciones": ("defensa", "n", "recuperaciones de balón"),
    "recuperaciones_campo_rival": ("defensa", "n", "recuperaciones en campo rival"),
    "perdidas": ("seguridad", "n", "pérdidas de balón"), "perdidas_campo_propio": ("seguridad", "n", "pérdidas en campo propio (por partido en las notas)"),
    # disciplina
    "faltas": ("disciplina", "n", "faltas cometidas"), "faltas_recibidas": ("disciplina", "n", "faltas recibidas"),
    "amarillas": ("disciplina", "n", "tarjetas amarillas"), "rojas": ("disciplina", "n", "tarjetas rojas"),
    "amarillas_90": ("disciplina", "por 90", "amarillas cada 90' en la carrera"),
    # arquero
    "atajadas": ("arquero", "n", "atajadas"),
    "linea": ("id", "", "línea DEF/MID/FWD"),
    "goles_recibidos": ("arquero", "n", "goles recibidos con el jugador en cancha (también se informa a jugadores de campo)"),
    # rendimiento global
    "rating": ("global", "0-10", "nota del proveedor (CFDB / FBref por partido)"),
    "rating_api": ("global", "0-10", "nota API-Football (datalabs)"),
    "partidos_ganados": ("global", "partidos", "partidos ganados con el jugador en cancha"),
    "pct_victorias": ("global", "%", "% de partidos ganados con el jugador en cancha"),
    "puntos_por_partido": ("global", "pts", "puntos por partido del equipo con el jugador (FBref)"),
    "mas_menos_90": ("global", "por 90", "diferencia de gol del equipo con el jugador en cancha, cada 90' (FBref)"),
    # jugadores_metricas_90.csv (lo genera modelos_puesto.py)
    "base_tipo": ("id", "", "exacta = minutos al corte de las avanzadas CFDB; estimada = minutos actuales x factor del club"),
    "min_base": ("volumen", "min", "minutos usados para pasar las avanzadas CFDB a por 90'"),
    "min_actual": ("volumen", "min", "minutos actuales en CFDB (al día)"),
    "pases_clave_90": ("creacion", "por 90", "pases clave cada 90' (CFDB)"),
    "big_chances_90": ("creacion", "por 90", "ocasiones claras creadas cada 90' (CFDB)"),
    "regates_90": ("progresion", "por 90", "regates exitosos cada 90' (CFDB)"),
    "entradas_90": ("defensa", "por 90", "entradas cada 90' (CFDB)"),
    "intercepciones_90": ("defensa", "por 90", "intercepciones cada 90' (CFDB)"),
    "duelos_90": ("duelo", "por 90", "duelos ganados cada 90' (CFDB)"),
    "tiros_90": ("finalizacion", "por 90", "tiros cada 90' (CFDB)"),
    "tiros_arco_90": ("finalizacion", "por 90", "tiros al arco cada 90' (CFDB)"),
    "faltas_90": ("disciplina", "por 90", "faltas cometidas cada 90' (CFDB)"),
    "atajadas_90": ("arquero", "por 90", "atajadas cada 90' (CFDB)"),
    "goles_recibidos_90": ("arquero", "por 90", "goles recibidos con el jugador en cancha cada 90' (CFDB)"),
    "tarjetas_90": ("disciplina", "por 90", "amarillas + rojas cada 90' (CFDB, minutos actuales)"),
    "pct_atajadas": ("arquero", "%", "atajadas / (atajadas + goles recibidos) (CFDB)"),
    # jugadores_posiciones.csv (lo genera explorador.py)
    "puestos": ("id", "", "puestos registrados entre todas las fuentes, separados por |"),
    "lineas": ("id", "", "líneas del campo (ARQ/DEF/MED/DEL) que suman esos puestos"),
    "multiposicion": ("id", "0/1", "1 si tiene 2 o más puestos registrados (piso, no total)"),
    "multilinea": ("id", "0/1", "1 si sus puestos cruzan 2 o más líneas del campo"),
    "lado_central": ("id", "", "lado del central (LCB/RCB) cuando Wyscout lo informa"),
    "codigos_fuente": ("id", "", "códigos de puesto tal como vienen en las fuentes"),
    "detalle": ("id", "", "qué fuente respalda cada puesto"),
}
dic = []
for f in sorted(DATA.glob("jugadores_*.csv")):
    with open(f, encoding="utf-8") as fh:
        cols = next(csv.reader(fh))
    for c in cols:
        if c not in DEF:
            raise SystemExit(f"Falta definir la columna '{c}' de {f.name} en DEF")
        tipo, unidad, d = DEF[c]
        dic.append(dict(tabla=f.stem, columna=c, tipo=tipo, unidad=unidad, definicion=d))
with open(DATA / "diccionario_metricas.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["tabla", "columna", "tipo", "unidad", "definicion"])
    w.writeheader()
    w.writerows(dic)
print(f"  diccionario_metricas.csv: {len(dic)} columnas documentadas "
      f"({sum(1 for d in dic if d['tipo'] not in ('id', 'cualitativo'))} métricas)")
