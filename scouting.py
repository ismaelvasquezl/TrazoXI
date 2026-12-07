#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scouting de liga — Coquimbo Unido 2026 (fuente CFDB player_stat_leaders + player_season_stats).
Sugiere >=3 candidatos por puesto en las MÉTRICAS donde Coquimbo está bajo, con scoring compuesto
(percentil normalizado por métrica relevante, ponderado) y comparación vs nuestro titular actual.
Salida: scouting.js (const SCOUTING={...}).
LÍMITE HONESTO: cobertura = Primera División. CFDB no expone métricas avanzadas por jugador de
Primera B (Segunda) vía sus rankings, así que NO se inventan candidatos de Segunda. El "índice de
encaje" usa el acumulado de temporada; una versión ponderada por forma (últimas 5) requiere datos
partido a partido (mejora futura). Se reejecuta al re-extraer líderes -> el scouting se actualiza.
"""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent  # ruta relativa al script (blindaje de ruta)

from datos import leer, jugador

# Datos: data/scouting_candidatos.csv (qué jugadores se evalúan por puesto) +
# data/jugadores_temporada.csv (sus estadísticas CFDB). El orden del CSV se respeta.
def mk(r):
    return dict(n=r["nombre_completo"] or r["jugador"],team=r["equipo"],min=r["min"],mp=r["pj"],g=r["goles"],
                a=r["asist"],rating=r["rating"],**{"pass":r["pase_pct"]},kp=r["pases_clave"],sh=r["tiros"],
                sot=r["tiros_arco"],bc=r["big_chances"],tk=r["entradas"],intc=r["intercepciones"],
                du=r["duelos_ganados"],dr=r["regates"],fl=r["faltas"],yc=r["amarillas"],rc=r["rojas"])
POOL={}
for c in leer("scouting_candidatos"):
    POOL.setdefault(c["puesto"],[]).append(mk(jugador(c["equipo"],c["jugador"])))
# titular actual de Coquimbo (baseline) por puesto: nombre elegido aquí, cifras desde el CSV
COQ="Coquimbo Unido"
def _p90(n,k): r=jugador(COQ,n); return round(r[k]/(r["min"]/90),2)
_j=jugador(COQ,"Johansen"); _gz=jugador(COQ,"Gazzolo")
BASE_INC={
 "CF":dict(nombre="Johansen", g90=_p90("Johansen","goles"), conv=round(_j["goles"]/_j["tiros"]*100,1)),
 "AM":dict(nombre="Vadalá", kp90=_p90("Vadalá","pases_clave")),
 "CB":dict(nombre="Gazzolo", int90=_p90("Gazzolo","intercepciones"), duel90=_p90("Gazzolo","duelos_ganados"), passpct=round(_gz["pase_pct"],1)),
 "DM":dict(nombre="Camargo", tk90=_p90("Camargo","entradas"), int90=_p90("Camargo","intercepciones")),
}
NEED={
 "CF":dict(titulo="Delantero centro goleador", porque="Ningún jugador de Coquimbo en el top-10 de la liga; el gol depende solo de Johansen (0,48 g/90). Falta un '9' que garantice cifras.", metrica="goles por 90'", ref=f"Johansen {BASE_INC['CF']['g90']} g/90"),
 "AM":dict(titulo="Enganche creador (por dentro)", porque="La creación nace de los laterales (Cornejo), no del enganche. Nuestros AM aportan poco pase clave central.", metrica="pases clave por 90'", ref=f"Vadalá {BASE_INC['AM']['kp90']} PC/90"),
 "CB":dict(titulo="Central de solidez y salida", porque="Fragilidad de visita (1,83 GC/PJ). Se busca un central que sume intercepción, duelo y pase seguro para blindar la última línea.", metrica="intercepciones por 90' + % pase", ref=f"Gazzolo {BASE_INC['CB']['int90']} int/90, {BASE_INC['CB']['passpct']}% pase"),
 "DM":dict(titulo="Pivote recuperador", porque="Para proteger la línea de fondo de visita se necesita un volante de marca de alto volumen de recuperación.", metrica="entradas + intercepciones por 90'", ref=f"Camargo {BASE_INC['DM']['tk90']} tk/90"),
}
# métricas relevantes y pesos por puesto (para el índice de encaje)
WEIGHTS={
 "CF":{"g90":.40,"sot90":.25,"conv":.20,"bc90":.15},
 "AM":{"kp90":.40,"bc90":.25,"a90":.20,"dr90":.15},
 "CB":{"int90":.30,"du90":.30,"tk90":.20,"pass":.20},
 "DM":{"tk90":.35,"int90":.25,"du90":.20,"pass":.20},
}
HEADLINE={"CF":("g90","g/90"),"AM":("kp90","PC/90"),"CB":("int90","int/90"),"DM":("tk90","tk/90")}

def per90(p):
    m=p["min"]/90
    p["g90"]=round(p["g"]/m,2); p["a90"]=round(p["a"]/m,2); p["kp90"]=round(p["kp"]/m,2)
    p["sh90"]=round(p["sh"]/m,2); p["sot90"]=round(p["sot"]/m,2); p["bc90"]=round(p["bc"]/m,2)
    p["tk90"]=round(p["tk"]/m,2); p["int90"]=round(p["intc"]/m,2); p["du90"]=round(p["du"]/m,2)
    p["dr90"]=round(p["dr"]/m,2); p["fl90"]=round(p["fl"]/m,2)
    p["conv"]=round(p["g"]/p["sh"]*100,1) if p["sh"] else 0
    p["card90"]=round((p["yc"]+2*p["rc"])/m,2)

def build_group(pos):
    cands=POOL[pos]
    for p in cands: per90(p)
    w=WEIGHTS[pos]; keys=list(w)
    # min-max por métrica dentro del pool
    rng={k:(min(p[k] for p in cands),max(p[k] for p in cands)) for k in keys}
    def norm(p,k):
        lo,hi=rng[k]; return 50 if hi==lo else round((p[k]-lo)/(hi-lo)*100)
    for p in cands:
        p["fit"]=round(sum(w[k]*norm(p,k) for k in keys))
        hk,hu=HEADLINE[pos]; p["headline"]=hu; p["headline_val"]=p[hk]
        # razón + standout
        best=max(keys,key=lambda k:w[k]*norm(p,k))
        LB={"g90":"goles/90","sot90":"tiros al arco/90","conv":"conversión","bc90":"big chances/90",
            "kp90":"pases clave/90","a90":"asistencias/90","dr90":"regates/90","int90":"intercepciones/90",
            "du90":"duelos ganados/90","tk90":"entradas/90","pass":"% de pase"}
        p["standout"]=LB[best]
    cands.sort(key=lambda p:-p["fit"])
    # delta vs titular en la métrica headline
    for p in cands:
        if pos=="CF": d=p["g90"]-BASE_INC["CF"]["g90"]; base=f"Johansen {BASE_INC['CF']['g90']}"
        elif pos=="AM": d=p["kp90"]-BASE_INC["AM"]["kp90"]; base=f"Vadalá {BASE_INC['AM']['kp90']}"
        elif pos=="CB": d=p["int90"]-BASE_INC["CB"]["int90"]; base=f"Gazzolo {BASE_INC['CB']['int90']}"
        else: d=p["tk90"]-BASE_INC["DM"]["tk90"]; base=f"Camargo {BASE_INC['DM']['tk90']}"
        p["delta"]=round(d,2); p["delta_txt"]=f"{'+' if d>=0 else ''}{round(d,2)} vs {base}"
    return cands

def card(p):
    return {k:p[k] for k in ("n","team","mp","min","rating","pass","g","a","fit","headline","headline_val",
            "standout","delta_txt","g90","a90","kp90","sh90","sot90","conv","bc90","tk90","int90","du90","dr90","card90")}

grupos=[]
for pos in ["CF","AM","CB","DM"]:
    cands=build_group(pos)
    grupos.append(dict(pos=pos, need=NEED[pos], baseline=BASE_INC[pos], candidatos=[card(p) for p in cands]))

# tendencias / impacto (lectura de alto rendimiento)
tendencias=[
 "El mercado de '9' en la liga tiene dos perfiles: killers de volumen (Da Silva 3,4 tiros/90, 0,66 g/90) y definidores eficientes (Sáez 22% conversión). Coquimbo, que crea por banda, se beneficia más de un rematador de volumen dentro del área.",
 "La creación central de élite está en equipos que no pelean arriba (Carvallo en Cobresal 3,2 PC/90; Palavecino en UC con 10 big chances): oportunidad de mercado — talento creativo en clubes de media/baja tabla.",
 "Los mejores centrales por intercepción+pase (Caroca 89,8% pase y 1,5 int/90; Ferrario 5,7 duelos/90) están en equipos que igual conceden mucho: el dato individual separa al jugador del contexto de su equipo.",
 "En pivotes recuperadores, el volumen de entradas suele venir con costo disciplinario (Mac Allister 7A+1R); Ogaz combina recuperación alta (32 int) con mejor disciplina: perfil más 'limpio'.",
]
impacto=[
 dict(t="Prioridad 1 · un '9' de volumen", d="El techo goleador hoy depende de un solo jugador (Johansen 0,48 g/90). Un delantero tipo Da Silva (0,66 g/90, 3,4 tiros/90) elevaría la producción sin cambiar el estilo de centros."),
 dict(t="Prioridad 2 · creación por dentro", d="Sumar un enganche como Carvallo (3,2 PC/90) o Palavecino (10 big chances) reduciría la dependencia de los laterales y daría una segunda vía de gol en partidos trabados."),
 dict(t="Prioridad 3 · blindaje de la última línea", d="Para la fragilidad de visita, un central-interceptor con salida limpia (Caroca) o un pivote como Ogaz (32 int, buena disciplina) atacan directamente la causa de los goles fuera de casa."),
 dict(t="Método de decisión", d="Cada candidato trae un índice de encaje (0-100) y su diferencia vs nuestro titular en la métrica objetivo: la administración prioriza por impacto sobre la necesidad, no por nombre."),
]

SCOUT=dict(
 meta=dict(fuente="CFDB player_stat_leaders + player_season_stats (Primera División 2026, DATO).",
           metodo="Índice de encaje = percentil normalizado (min-max) por métrica relevante del puesto, ponderado. Excluye jugadores de Coquimbo (son la línea base).",
           limite="Cobertura: Primera División. CFDB no expone métricas avanzadas por jugador de Primera B (Segunda) vía sus rankings — no se inventan candidatos de Segunda. Índice sobre acumulado de temporada; forma reciente (últimas 5) es mejora futura (requiere datos por partido).",
           actualizado="2026-09-17"),
 grupos=grupos, tendencias=tendencias, impacto=impacto)
(BASE/"scouting.js").write_text("// Scouting de liga — scouting.py (CFDB). NO editar a mano.\nconst SCOUTING="+json.dumps(SCOUT,ensure_ascii=False)+";\n",encoding="utf-8")

# consola
for g in grupos:
    print("\n==",g["pos"],"·",g["need"]["titulo"],"==")
    for c in g["candidatos"]:
        print(f"  fit {c['fit']:3d}  {c['n']:20s} {c['team']:18s} {c['headline_val']} {c['headline']}  ({c['delta_txt']})  destaca: {c['standout']}")
print("\nOK -> scouting.js")
