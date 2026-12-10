"""Perfiles de estilo de equipo — Primera División 2026 (TrazoXI).

Insumos (todos ya en el repo, salvo la tabla final):
  - liga_wyscout.js  : resumen de LIGA Hudl Wyscout tras 23 fechas (16 equipos): xG, xGA, xPoints + estilo
                       (centros/90, toques en área/90, % duelos of/def, % aéreos, formación).
  - wyscout_*.js     : PPDA / posesión promedio de los informes «Informe Partido» (5-9 partidos, 9 equipos).
  - radares.js       : percentiles CFDB por jugador (XI de 8 equipos).
  - Tabla final F30  : CFDB league_standings (pegada abajo, consultada 2026-12-07).

Salida: estilos_liga.js (const ESTILOS_LIGA={...}).  NO editar el .js a mano.
Etiquetas: [DATO] cifra de fuente · [INFERENCIA] cálculo propio · [HIPÓTESIS] lectura a validar.
"""
import json, re, subprocess
from pathlib import Path
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict

BASE = Path(__file__).parent

def load_js(fname, var):
    """Evalúa un .js de datos con node y devuelve el objeto como dict."""
    code = f'const fs=require("fs");eval(fs.readFileSync({json.dumps(str(BASE/fname))},"utf8").replace("const {var}","global.{var}"));console.log(JSON.stringify({var}));'
    return json.loads(subprocess.check_output(["node", "-e", code]))

W = load_js("liga_wyscout.js", "LIGA_WY")
R = load_js("radares.js", "RADARES")

# [DATO CFDB] tabla final Primera 2026 (30 fechas, fixtures_remaining=0). Nombres normalizados a liga_wyscout.
FINAL = {"Colo-Colo":65,"Universidad de Chile":57,"Universidad Católica":55,"Everton":44,"Coquimbo Unido":44,
 "Deportes Limache":43,"Deportes La Serena":42,"Ñublense":42,"D. Concepción":39,"Palestino":38,"Huachipato":38,
 "O'Higgins":35,"Audax Italiano":34,"Cobresal":33,"Unión La Calera":33,"Universidad de Concepción":26}

# [DATO Wyscout, muestra chica] PPDA / posesión promedio de informes de partido (n partidos entre paréntesis).
PRESION = {"Colo-Colo":(9.8,61.2,5),"Coquimbo Unido":(10.9,42.5,12),"Ñublense":(11.2,51.1,4),"Audax Italiano":(11.4,46,5),
 "Unión La Calera":(10.2,49,5),"Everton":(14.3,52.8,5),"Deportes Limache":(14.9,46,5),"O'Higgins":(9.5,60,5),
 "Universidad de Chile":(11.0,60,9)}

teams = W["teams"]; names = [t["team"] for t in teams]
E = W["estilo"]
STYLE = ["cross90","box90","of","def","aer","back3"]
LABEL = {"cross90":"Centros/90","box90":"Toques área/90","of":"% duelos of.","def":"% duelos def.","aer":"% aéreos","back3":"Línea de 3"}
X = np.array([[E[n]["cross90"],E[n]["box90"],E[n]["of"],E[n]["def"],E[n]["aer"], 1.0 if E[n]["form"].startswith("3") else 0.0] for n in names])
Z = StandardScaler().fit_transform(X)

# --- Clustering: elegir k por silhouette (k=2..5) y chequear estabilidad (KMeans vs Ward) ---
sil = {}
for k in range(2,6):
    lab = KMeans(k, n_init=50, random_state=0).fit_predict(Z); sil[k] = round(float(silhouette_score(Z, lab)),3)
K = 4  # [INFERENCIA] silhouette bajo en todo k (0.16-0.23) = grupos débiles. k=3 deja un grupo 'medio' de 9 equipos; k=4 se lee mejor
km = KMeans(K, n_init=50, random_state=0).fit(Z); lab = km.labels_
ward = AgglomerativeClustering(K, linkage="ward").fit_predict(Z)
ari = round(float(adjusted_rand_score(lab, ward)),2)
# estabilidad bootstrap: % de veces que cada par de equipos queda junto
rng = np.random.default_rng(0); co = np.zeros((16,16)); cnt = np.zeros((16,16))
for _ in range(300):
    idx = np.unique(rng.choice(16,16,replace=True))
    l = KMeans(K, n_init=10, random_state=int(rng.integers(1e6))).fit_predict(Z[idx])
    for a,i in enumerate(idx):
        for b,j in enumerate(idx):
            cnt[i,j]+=1; co[i,j]+= l[a]==l[b]
cop = np.divide(co,cnt,out=np.zeros_like(co),where=cnt>0)

pca = PCA(2).fit(Z); P = pca.transform(Z)

# --- Rendimiento ---
pj=np.array([t["pj"] for t in teams],float)
ppg=np.array([t["pts"] for t in teams])/pj
xppg=np.array([t["xpts"] for t in teams])/pj
xgd=np.array([t["xgdif"] for t in teams])/pj
xg=np.array([t["xg"] for t in teams])/pj; xga=np.array([t["xga"] for t in teams])/pj
gfx=np.array([t["gf"]-t["xg"] for t in teams])          # finalización sobre xG
gax=np.array([t["xga"]-t["ga"] for t in teams])         # arquero/defensa bajo xGA (positivo = recibió menos)
post=np.array([(FINAL[n]-t["pts"])/7 for n,t in zip(names,teams)])  # pts/partido F24-F30
def r(a,b): return round(float(np.corrcoef(a,b)[0,1]),2)

# Fuerza de lo que explica el resultado (F1-F23) y lo que PREDICE F24-F30
explica = {"xPts":r(xppg,ppg),"xG dif":r(xgd,ppg),"xG a favor":r(xg,ppg),"xG en contra":r(xga,ppg)}
predice = {"Puntos F1-23":r(ppg,post),"xPts F1-23":r(xppg,post),"xG dif F1-23":r(xgd,post)}

# ¿El estilo explica algo más allá de la calidad de ocasiones? R² LOO de: (a) solo estilo -> ppg, (b) estilo -> xG dif
loo = LeaveOneOut()
def r2_loo(Xm,y):
    pr = cross_val_predict(LinearRegression(),Xm,y,cv=loo); return round(float(1-((y-pr)**2).sum()/((y-y.mean())**2).sum()),2)
style_corr = {LABEL[f]:{"ppg":r(X[:,i],ppg),"xgd":r(X[:,i],xgd),"post":r(X[:,i],post)} for i,f in enumerate(STYLE)}
r2 = {"estilo→pts":r2_loo(Z,ppg),"estilo→xGdif":r2_loo(Z,xgd),"box90→pts":r2_loo(Z[:,[1]],ppg),"xGdif→pts":r2_loo(xgd[:,None],ppg)}

# --- Jugadores: (1) goleadores vs xG ; (2) percentiles CFDB de XI (8 equipos) vs ppg ---
alias = {"U. La Calera":"Unión La Calera","D. Limache":"Deportes Limache"}
gol = [{"n":g["n"],"team":g["team"],"g":g["g"],"xg":g["xg"],"dif":round(g["g"]-g["xg"],2),
        "pctEquipoSobreXG":round((g["g"]-g["xg"])/ (gfx[names.index(g["team"])] or np.nan)*100) if gfx[names.index(g["team"])]>0 else None}
       for g in W["leaders"]["goleadores"]]
ejes = R["axes"]; radar_team = {}
for t,v in R["equipos"].items():
    tn = alias.get(t,t); arr = np.array([p["radar"] for p in v["xi"] if p.get("radar")])
    w = np.array([p["min"] for p in v["xi"] if p.get("radar")],float)
    radar_team[tn] = (arr*w[:,None]).sum(0)/w.sum()
rt = list(radar_team); rppg = np.array([ppg[names.index(t)] for t in rt])
radar_corr = {ax: r(np.array([radar_team[t][i] for t in rt]), rppg) for i,ax in enumerate(ejes)}

# --- Nombres de perfil ([HIPÓTESIS]: etiqueta propia a partir del centroide en z) ---
cent = km.cluster_centers_
def nombre(c):
    d = dict(zip(STYLE,c)); s=[]
    if d["box90"]>0.6: s.append("dominante en área")
    elif d["box90"]<-0.6: s.append("poca llegada al área")
    if d["cross90"]>0.5: s.append("juego por bandas/centros")
    elif d["cross90"]<-0.6: s.append("pocos centros")
    if d["back3"]>0.6: s.append("línea de 3")
    if d["aer"]>0.6: s.append("fuerte en juego aéreo")
    elif d["aer"]<-0.6: s.append("débil por arriba")
    if d["of"]>0.6: s.append("gana duelos ofensivos")
    elif d["of"]<-0.6: s.append("pierde duelos ofensivos")
    if d["def"]>0.6: s.append("sólido en duelo defensivo")
    return ", ".join(s) or "perfil medio"
# [HIPÓTESIS] nombre manual por grupo, anclado a un equipo miembro (estable aunque cambie el id de KMeans)
NOMBRES = {"Colo-Colo":("Asedio por bandas","Muchos centros y toques en área, ganan el duelo defensivo, pierden el ofensivo. Presión alta-media (PPDA 9.8-10.9)."),
  "Everton":("Ataque exterior con duelo","Centros sobre la media, ganan duelos ofensivos, débiles por arriba, línea de 4."),
  "Palestino":("Directo/aéreo","Fuertes en juego aéreo, flojos en duelo defensivo, volumen de área bajo la media."),
  "Audax Italiano":("Bloque con línea de 3","Pocos centros y poca llegada al área, pierden duelos ofensivos, defensa de 3/5.")}
def nombre_manual(miembros):
    for ancla,(n,d) in NOMBRES.items():
        if ancla in miembros: return n,d
    return None,None
clusters=[]
for k in range(K):
    m=[i for i in range(16) if lab[i]==k]
    nm,desc = nombre_manual([names[i] for i in m])
    clusters.append({"id":k,"nombre":nm or nombre(cent[k]),"desc":desc,"rasgosAuto":nombre(cent[k]),"equipos":[names[i] for i in m],
      "centroideZ":{LABEL[f]:round(float(cent[k][j]),2) for j,f in enumerate(STYLE)},
      "ppg":round(float(ppg[m].mean()),2),"xppg":round(float(xppg[m].mean()),2),"xgdPJ":round(float(xgd[m].mean()),2),
      "ppgF24_30":round(float(post[m].mean()),2),
      "ppda":[PRESION[names[i]][0] for i in m if names[i] in PRESION]})

out = {"fuente":"Hudl Wyscout liga (F23) + informes partido (PPDA) + CFDB (tabla F30, radares)","actualizado":"2026-12-07",
 "metodo":f"KMeans k={K} sobre 6 rasgos de estilo estandarizados (z). Sin xG en el clustering: el estilo se compara después con el rendimiento.",
 "silhouette":sil,"acuerdoKMeansWard_ARI":ari,
 "pca":{"varExpl":[round(float(v),2) for v in pca.explained_variance_ratio_],
        "cargas":{LABEL[f]:[round(float(pca.components_[0][j]),2),round(float(pca.components_[1][j]),2)] for j,f in enumerate(STYLE)}},
 "clusters":clusters,
 "teams":[{"team":n,"cluster":int(lab[i]),"pc1":round(float(P[i,0]),2),"pc2":round(float(P[i,1]),2),
   "estabilidad":round(float(np.mean([cop[i,j] for j in range(16) if lab[j]==lab[i] and j!=i] or [1])),2),
   "ppg":round(float(ppg[i]),2),"xppg":round(float(xppg[i]),2),"xgdPJ":round(float(xgd[i]),2),"gfMenosXg":round(float(gfx[i]),1),
   "xgaMenosGa":round(float(gax[i]),1),"ppgF24_30":round(float(post[i]),2),"ptsFinal":FINAL[n],
   "ppda":PRESION.get(n,(None,))[0],"pos":PRESION.get(n,(None,None))[1],"nPresion":PRESION.get(n,(None,None,None))[2],
   **{LABEL[f]:float(X[i,j]) for j,f in enumerate(STYLE)}} for i,n in enumerate(names)],
 "explica":explica,"predice":predice,"r2LOO":r2,"estiloCorr":style_corr,
 "goleadores":gol,"radarCorr":radar_corr,"radarEquipos":rt,
 "ppdaCorr":r(np.array([PRESION[n][0] for n in names if n in PRESION]),np.array([ppg[names.index(n)] for n in names if n in PRESION]))}
(BASE/"estilos_liga.js").write_text("// Perfiles de estilo de equipo — estilos_liga.py. NO editar a mano.\nconst ESTILOS_LIGA="+json.dumps(out,ensure_ascii=False)+";\n",encoding="utf-8")
print(json.dumps({k:out[k] for k in ["silhouette","acuerdoKMeansWard_ARI","pca","clusters","explica","predice","r2LOO","estiloCorr","goleadores","radarCorr","ppdaCorr"]},ensure_ascii=False,indent=1))
for t in out["teams"]: print(t["team"],t["cluster"],t["estabilidad"],t["ppg"],t["xppg"],t["ppgF24_30"],t["gfMenosXg"],t["xgaMenosGa"])
