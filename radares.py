#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Radares de percentiles por jugador — Coquimbo + rivales (fuente CFDB player_season_stats).
Percentiles calculados A NIVEL DE LIGA sobre todos los jugadores de campo con >=200'.
Salida: radares.js (const RADARES={equipos:{team:{formation, xi:[...], banca:[...]}}, axes, meta}).
Cada jugador: n,pos,line,min,mp,rating,radar[8],metrics{...}.
XI = titulares por minutos, ubicados en su POSICIÓN REAL (no se inventan posiciones).
Banca = resto con minutos (radar disponible). GK: se muestra el nombre; el feed no da métricas de campo de arqueros.
LÍMITE: O'Higgins quedó incompleto por el tope diario de CFDB (se completa al reabrir la cuota).
"""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent  # ruta relativa al script (blindaje de ruta)

from datos import jugadores, equipos_info

# Datos: data/jugadores_temporada.csv (CFDB) + data/equipos_info.csv (arquero por equipo).
# Equipos del radar = los que tienen arquero cargado en equipos_info.csv (Coquimbo + 7 rivales).
# GK por equipo (el feed no da métricas de campo de arqueros -> se muestra solo el nombre)
GK={e["equipo"]:e["arquero"] for e in equipos_info() if e["arquero"]}
ROWS=[dict(team=r["equipo"],n=r["jugador"],pos=r["pos"],min=r["min"],mp=r["pj"],g=r["goles"],a=r["asist"],
           rating=r["rating"],passpct=r["pase_pct"],kp=r["pases_clave"],sh=r["tiros"],sot=r["tiros_arco"],
           bc=r["big_chances"],tk=r["entradas"],intc=r["intercepciones"],du=r["duelos_ganados"],dr=r["regates"],
           fl=r["faltas"],yc=r["amarillas"],rc=r["rojas"])
      for r in jugadores(GK, incluir_gk=False)]
INCOMPLETO=set()

LINE={"CB":"DEF","LB":"DEF","RB":"DEF","DM":"MID","CM":"MID","AM":"MID","SS":"MID","LW":"FWD","RW":"FWD","CF":"FWD"}
AXES=["Creación","Finalización","Regate","Duelo","Recuperación","Pase","Vol. tiro","Disciplina"]

def per90(p):
    m=p["min"]/90 or 1
    for k,src in [("g90","g"),("a90","a"),("kp90","kp"),("sh90","sh"),("sot90","sot"),("bc90","bc"),
                  ("tk90","tk"),("int90","intc"),("du90","du"),("dr90","dr"),("fl90","fl")]:
        p[k]=p[src]/m
    p["card90"]=(p["yc"]+2*p["rc"])/m
    p["line"]=LINE.get(p["pos"],"MID")
for p in ROWS: per90(p)

# percentiles a nivel liga (pool: min>=200)
pool=[p for p in ROWS if p["min"]>=200]
def pctl(metric,val,inv=False):
    vals=[q[metric] for q in pool]
    below=sum(1 for v in vals if v<val); eq=sum(1 for v in vals if v==val)
    pr=(below+0.5*eq)/len(vals)*100
    return round(100-pr) if inv else round(pr)
def agg(*xs): return round(sum(xs)/len(xs))
for p in ROWS:
    cre=agg(pctl("kp90",p["kp90"]),pctl("bc90",p["bc90"]),pctl("a90",p["a90"]))
    fin=agg(pctl("g90",p["g90"]),pctl("sot90",p["sot90"]))
    reg=pctl("dr90",p["dr90"]); due=agg(pctl("tk90",p["tk90"]),pctl("du90",p["du90"]))
    rec=pctl("int90",p["int90"]); pas=pctl("passpct",p["passpct"]); vol=pctl("sh90",p["sh90"])
    dis=agg(pctl("card90",p["card90"],inv=True),pctl("fl90",p["fl90"],inv=True))
    p["radar"]=[cre,fin,reg,due,rec,pas,vol,dis]

# coordenadas por posición (misma lógica que formaciones)
def place(players):
    byp=lambda P:[p for p in players if p["pos"] in P]
    out=[]
    cb=byp(["CB"]); lb=byp(["LB"]); rb=byp(["RB"])
    xs_cb={1:[50],2:[38,62],3:[28,50,72]}.get(len(cb),[50])
    if lb: out.append((lb[0],13,24))
    for i,p in enumerate(cb): out.append((p,xs_cb[i] if i<len(xs_cb) else 50,24))
    if rb: out.append((rb[0],87,24))
    dm=byp(["DM"]); xs={1:[50],2:[36,64],3:[26,50,74]}.get(len(dm),[50])
    for i,p in enumerate(dm): out.append((p,xs[i] if i<len(xs) else 50,40))
    cm=byp(["CM"]); xs={1:[50],2:[36,64]}.get(len(cm),[50])
    for i,p in enumerate(cm): out.append((p,xs[i] if i<len(xs) else 50,50))
    am=byp(["AM","SS"]); xs={1:[50],2:[38,62]}.get(len(am),[50])
    for i,p in enumerate(am): out.append((p,xs[i] if i<len(xs) else 50,62))
    for p in byp(["LW"]): out.append((p,17,79))
    for p in byp(["RW"]): out.append((p,83,79))
    cf=byp(["CF"]); xs={1:[50],2:[40,60]}.get(len(cf),[50])
    for i,p in enumerate(cf): out.append((p,xs[i] if i<len(xs) else 50,82))
    return out

def slim(p,x=None,y=None):
    d=dict(n=p["n"],pos=p["pos"],line=p["line"],min=p["min"],mp=p["mp"],rating=p["rating"],
           radar=p["radar"], g=p["g"],a=p["a"],kp=p["kp"],sh=p["sh"],sot=p["sot"],
           tk=p["tk"],intc=p["intc"],du=p["du"],dr=p["dr"],passpct=p["passpct"])
    if x is not None: d["x"]=x; d["y"]=y
    return d

equipos={}
for team in GK:
    ps=[p for p in ROWS if p["team"]==team]
    # XI: cada PUESTO se llena con el jugador que más minutos jugó EN ESA POSICIÓN.
    # Si no hay ningún jugador con datos en esa posición, el hueco queda vacío (no se inventa).
    def byp(pos,n=1): return sorted([p for p in ps if p["pos"]==pos],key=lambda p:-p["min"])[:n]
    deff=byp("CB",2)+byp("LB",1)+byp("RB",1)                         # 2 centrales + 2 laterales
    mids=sorted([p for p in ps if p["line"]=="MID"],key=lambda p:-p["min"])[:3]  # 3 mediocampistas más usados
    fwd=byp("LW",1)+byp("RW",1)+(byp("CF",1) or byp("SS",1))         # extremos + '9' (o SS si no hay CF)
    seen=set(); xi_pl=[]
    for p in deff+mids+fwd:
        if p["n"] not in seen: seen.add(p["n"]); xi_pl.append(p)
    placed=place(xi_pl)
    xi=[slim(p,x,y) for (p,x,y) in placed]
    xi_names={p["n"] for (p,_,_) in placed}
    banca=[slim(p) for p in sorted(ps,key=lambda p:-p["min"]) if p["n"] not in xi_names]
    equipos[team]=dict(gk=GK[team], formation=f'{sum(1 for p in xi_pl if p["line"]=="DEF")}-{sum(1 for p in xi_pl if p["line"]=="MID")}-{sum(1 for p in xi_pl if p["line"]=="FWD")}',
                       xi=xi, banca=banca, incompleto=(team in INCOMPLETO))

OUT=dict(axes=AXES, equipos=equipos,
         meta=dict(fuente="CFDB player_season_stats (Primera 2026). Percentiles a nivel de liga (pool >=200').",
                   limite="No se inventan posiciones ni datos. GK sin radar (el feed no da métricas de campo de arqueros). Cobertura de los 8 equipos (Coquimbo + 7 rivales de calendario). XI por minutos y por posición real; banca = suplentes con minutos.",
                   actualizado="2026-09-21", n=len(ROWS)))
(BASE/"radares.js").write_text("// Radares de percentiles por jugador — radares.py (CFDB). NO editar a mano.\nconst RADARES="+json.dumps(OUT,ensure_ascii=False)+";\n",encoding="utf-8")

for t,d in equipos.items():
    print(f"{t:16s} {d['formation']:8s} XI {len(d['xi'])} + banca {len(d['banca'])}"+("  [PARCIAL]" if d['incompleto'] else ""))
print("OK -> radares.js")
