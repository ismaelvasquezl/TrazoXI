#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Transfermarkt -> data/jugadores_mercado.csv (y opcionalmente data/jugadores_lesiones.csv).

Lee los 16 planteles de la Primera División desde una copia LOCAL de la API abierta
felipeall/transfermarkt-api (https://github.com/felipeall/transfermarkt-api, licencia MIT), cruza cada
jugador con nuestro universo (data/jugadores_universo.csv, llave id_cfdb) y escribe:
  - data/jugadores_mercado.csv           fecha de nacimiento, valor de mercado (EUR), contrato hasta [DATO TM]
  - data/jugadores_mercado_sin_cruce.csv jugadores de TM que no calzaron (o calzaron con 2): revisar a mano
  - data/jugadores_lesiones.csv          (solo con --lesiones) historial de lesiones por jugador [DATO TM]

Las filas que alguien agregó a mano en jugadores_mercado.csv (fuente que NO empieza con
"Transfermarkt") se conservan; solo se reemplazan las que vienen de este script.

Antes de correrlo, la API tiene que estar encendida en tu computador:
    git clone https://github.com/felipeall/transfermarkt-api.git
    cd transfermarkt-api
    docker build -t transfermarkt-api .
    docker run -d -p 8000:8000 transfermarkt-api
    (comprobar abriendo http://localhost:8000/docs)

Uso (desde la carpeta del repo TrazoXI):
    python3 herramientas/transfermarkt_a_csv.py                 # planteles: edad, valor, contrato (~17 consultas)
    python3 herramientas/transfermarkt_a_csv.py --lesiones      # + lesiones (1 consulta más por jugador, lento)
    python3 herramientas/transfermarkt_a_csv.py --club "Everton=1234"   # forzar el id TM de un club
    python3 scouting_pro.py                                      # después, para recalcular los índices

Uso responsable: los datos son de Transfermarkt y sus términos restringen la extracción automática.
El script consulta poco (una vez por club, con pausa entre consultas) y es para uso interno; no publicar
la tabla de valores en el sitio público. Solo librería estándar.
"""
import argparse, csv, json, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
sys.path.insert(0, str(BASE))
import datos  # noqa: E402

COLS = ["id_cfdb", "equipo", "jugador", "fecha_nacimiento", "valor_mercado_eur", "contrato_hasta",
        "salario_mensual_clp", "fuente", "fecha_consulta", "tm_id", "nombre_tm", "posicion_tm"]
COLS_LES = ["id_cfdb", "equipo", "jugador", "tm_id", "temporada", "lesion", "desde", "hasta", "dias",
            "partidos_perdidos", "fuente", "fecha_consulta"]
VACIAS = {"cd", "csd", "club", "de", "del", "la", "el", "sadp", "fc", "deportes", "deportivo", "vina", "mar"}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    for c in ".-'’,()":
        s = s.replace(c, " ")
    return " ".join(s.split())


def tokens(s, quitar=()):
    return [t for t in norm(s).split() if t not in quitar]


# ------------------------------------------------------------------ API
def pedir(api, ruta, pausa, params=None):
    url = api.rstrip("/") + ruta + ("?" + urllib.parse.urlencode(params) if params else "")
    for intento in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "application/json"}),
                                        timeout=60) as r:
                time.sleep(pausa)
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 429 or e.code >= 500:
                time.sleep(pausa * (3 + 3 * intento))
                continue
            raise
        except urllib.error.URLError as e:
            if intento == 0 and "refused" in str(e.reason).lower():
                sys.exit(f"No hay nada escuchando en {api}. ¿Está encendida la API? (docker run -d -p 8000:8000 "
                         "transfermarkt-api) — compruébalo abriendo " + api.rstrip("/") + "/docs")
            time.sleep(pausa * 3)
    raise RuntimeError(f"La API no respondió bien tras 3 intentos: {url}")


# ------------------------------------------------------------------ cruce de clubes
def cruzar_clubes(clubes_tm, nuestros, forzados):
    """clubes_tm: [{id, name}] -> {equipo canónico: id_tm}. Mejor coincidencia de palabras, única."""
    out = dict(forzados)
    for e in nuestros:
        if e in out:
            continue
        te = set(tokens(e, VACIAS))
        puntajes = []
        for c in clubes_tm:
            tc = set(tokens(c.get("name"), VACIAS))
            if te and tc:
                puntajes.append((len(te & tc) / len(te | tc), c))
        puntajes.sort(key=lambda x: -x[0])
        if puntajes and puntajes[0][0] >= 0.5 and (len(puntajes) == 1 or puntajes[0][0] > puntajes[1][0]):
            out[e] = puntajes[0][1]["id"]
    return out


# ------------------------------------------------------------------ cruce de jugadores
def candidatos_nombre(u):
    """Todos los nombres que tenemos de un jugador (CFDB completo + los de cada fuente)."""
    ns = [u["jugador"]]
    for col in ("nombre_trazoxi", "nombre_datalabs", "nombre_fbref", "nombre_wyscout"):
        ns += [n for n in (u.get(col) or "").split(" | ") if n]
    return ns


def calza(nombre_tm, u):
    """Nivel de coincidencia: 3 = nombre idéntico, 2 = todas las palabras de TM están en uno de nuestros
    nombres, 1 = mismo apellido y misma inicial del nombre. 0 = no calza."""
    t = tokens(nombre_tm)
    if not t:
        return 0
    mejor = 0
    for n in candidatos_nombre(u):
        tn = tokens(n)
        if not tn:
            continue
        if t == tn:
            return 3
        if all(x in tn for x in t) and len(t) >= 2:
            mejor = max(mejor, 2)
        elif len(t) >= 2 and t[-1] in tn and tn[0][0] == t[0][0]:
            mejor = max(mejor, 1)
    return mejor


def cruzar_jugadores(jug_tm, plantel):
    """Devuelve (asignados {tm_id: fila universo}, sin_cruce [(jugador TM, motivo)])."""
    asign, sin = {}, []
    usados = set()
    for p in jug_tm:
        niveles = [(calza(p.get("name"), u), u) for u in plantel]
        top = max((n for n, _ in niveles), default=0)
        if top == 0:
            sin.append((p, "sin_match"))
            continue
        cands = [u for n, u in niveles if n == top]
        if len(cands) > 1:
            sin.append((p, "ambiguo: " + " / ".join(u["jugador"] for u in cands)))
            continue
        u = cands[0]
        if u["id_cfdb"] in usados:
            sin.append((p, f"repetido con otro de TM: {u['jugador']}"))
            continue
        usados.add(u["id_cfdb"])
        asign[p["id"]] = u
    return asign, sin


# ------------------------------------------------------------------ principal
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--api", default="http://localhost:8000", help="dirección de la API local")
    ap.add_argument("--competicion", default="CLPD", help="id TM de la liga (Primera División de Chile = CLPD)")
    ap.add_argument("--temporada", default=None, help="season_id TM de la liga (por defecto la actual)")
    ap.add_argument("--club", action="append", default=[], help='forzar id TM: "Equipo canónico=ID" (repetible)')
    ap.add_argument("--lesiones", action="store_true", help="bajar también el historial de lesiones (lento)")
    ap.add_argument("--pausa", type=float, default=2.0, help="segundos entre consultas (por defecto 2)")
    a = ap.parse_args()
    hoy = date.today().isoformat()

    uni = datos.universo()
    nuestros = sorted({u["equipo"] for u in uni})
    forzados = {}
    for c in a.club:
        e, _, i = c.partition("=")
        if e.strip() not in nuestros:
            sys.exit(f'--club: "{e}" no es un club del universo. Opciones: {", ".join(nuestros)}')
        forzados[e.strip()] = i.strip()

    print(f"Liga {a.competicion}: pidiendo clubes…")
    liga = pedir(a.api, f"/competitions/{a.competicion}/clubs", a.pausa,
                 {"season_id": a.temporada} if a.temporada else None) or {}
    clubes_tm = liga.get("clubs", [])
    mapa = cruzar_clubes(clubes_tm, nuestros, forzados)
    faltan = [e for e in nuestros if e not in mapa]
    print(f"  {len(clubes_tm)} clubes en TM, {len(mapa)}/{len(nuestros)} cruzados.")
    if faltan:
        print("  Sin cruce (usa --club \"Equipo=ID\"; el id está en la URL del club en transfermarkt):")
        for e in faltan:
            print("   -", e)
        print("  Clubes TM:", "; ".join(f"{c.get('name')}={c.get('id')}" for c in clubes_tm))

    filas, sin_cruce, lesiones = [], [], []
    for equipo, club_id in sorted(mapa.items()):
        data = pedir(a.api, f"/clubs/{club_id}/players", a.pausa) or {}
        jug = data.get("players", [])
        plantel = [u for u in uni if u["equipo"] == equipo]
        asign, sin = cruzar_jugadores(jug, plantel)
        print(f"  {equipo:28s} TM {len(jug):3d} jugadores · cruzados {len(asign):3d} · sin cruce {len(sin)}")
        for p in jug:
            u = asign.get(p["id"])
            if not u:
                continue
            filas.append({"id_cfdb": u["id_cfdb"], "equipo": equipo, "jugador": u["jugador"],
                          "fecha_nacimiento": p.get("dateOfBirth") or "",
                          "valor_mercado_eur": p.get("marketValue") if p.get("marketValue") is not None else "",
                          "contrato_hasta": p.get("contract") or "", "salario_mensual_clp": "",
                          "fuente": f"Transfermarkt (transfermarkt-api, club {club_id})", "fecha_consulta": hoy,
                          "tm_id": p["id"], "nombre_tm": p.get("name") or "", "posicion_tm": p.get("position") or ""})
        for p, motivo in sin:
            sin_cruce.append({"equipo": equipo, "tm_id": p["id"], "nombre_tm": p.get("name") or "",
                              "posicion_tm": p.get("position") or "", "motivo": motivo})

    if a.lesiones:
        print(f"Lesiones: {len(filas)} jugadores, ~{len(filas) * a.pausa / 60:.0f} min…")
        for k, f in enumerate(filas, 1):
            pag, ult = 1, 1
            while pag <= ult:
                r = pedir(a.api, f"/players/{f['tm_id']}/injuries", a.pausa, {"page_number": pag}) or {}
                ult = r.get("lastPageNumber") or 1
                for i in r.get("injuries", []):
                    lesiones.append({"id_cfdb": f["id_cfdb"], "equipo": f["equipo"], "jugador": f["jugador"],
                                     "tm_id": f["tm_id"], "temporada": i.get("season") or "",
                                     "lesion": i.get("injury") or "", "desde": i.get("fromDate") or "",
                                     "hasta": i.get("untilDate") or "", "dias": i.get("days") or "",
                                     "partidos_perdidos": i.get("gamesMissed") or "",
                                     "fuente": "Transfermarkt (transfermarkt-api)", "fecha_consulta": hoy})
                pag += 1
            if k % 25 == 0:
                print(f"  {k}/{len(filas)}")

    # conservar filas manuales (fuente que no viene de este script)
    previas = []
    p_merc = DATA / "jugadores_mercado.csv"
    if p_merc.exists():
        with open(p_merc, encoding="utf-8", newline="") as fh:
            previas = [r for r in csv.DictReader(fh) if not (r.get("fuente") or "").startswith("Transfermarkt")]
    ids_tm = {f["id_cfdb"] for f in filas}
    previas = [r for r in previas if r.get("id_cfdb") not in ids_tm]
    with open(p_merc, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        for r in previas + sorted(filas, key=lambda x: (x["equipo"], x["jugador"])):
            w.writerow({c: r.get(c, "") for c in COLS})
    with open(DATA / "jugadores_mercado_sin_cruce.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["equipo", "tm_id", "nombre_tm", "posicion_tm", "motivo"])
        w.writeheader()
        w.writerows(sin_cruce)
    if a.lesiones:
        with open(DATA / "jugadores_lesiones.csv", "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=COLS_LES)
            w.writeheader()
            w.writerows(lesiones)

    con_valor = sum(1 for f in filas if f["valor_mercado_eur"] != "")
    print(f"\nListo: {len(filas)} jugadores cruzados ({con_valor} con valor de mercado) -> data/jugadores_mercado.csv"
          f"\n       {len(sin_cruce)} sin cruce -> data/jugadores_mercado_sin_cruce.csv (revisar a mano)"
          + (f"\n       {len(lesiones)} lesiones -> data/jugadores_lesiones.csv" if a.lesiones else "")
          + "\nSiguiente paso: python3 scouting_pro.py")


if __name__ == "__main__":
    main()
