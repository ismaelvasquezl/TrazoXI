#!/usr/bin/env python3
# Arma una versión de scouting_pro.html en UN solo archivo (css, guard y datos adentro) para abrirla sin servidor.
# Uso: python3 herramientas/empaquetar_pagina.py <carpeta TrazoXI> <scouting_pro.js> <salida.html>
# Pensado para el repo privado: la versión con datos de Transfermarkt NO se sube al repo público.
import sys, pathlib
trz, js, out = map(pathlib.Path, sys.argv[1:4])
h = (trz / "scouting_pro.html").read_text(encoding="utf-8")
css = (trz / "trazoxi_fx.css").read_text(encoding="utf-8")
guard = (trz / "trazoxi_guard.js").read_text(encoding="utf-8")
datos = js.read_text(encoding="utf-8").replace("</script", "<\\/script")
h = h.replace('<link rel="stylesheet" href="trazoxi_fx.css">', "<style>\n" + css + "\n</style>")
h = h.replace('<script src="trazoxi_guard.js"></script>', "<script>\n" + guard + "\n</script>")
h = h.replace('<script src="scouting_pro.js"></script>', "<script>\n" + datos + "\n</script>")
h = h.replace("<title>", "<title>[INTERNO · datos Transfermarkt] ", 1)
assert "src=\"scouting_pro.js\"" not in h
out.write_text(h, encoding="utf-8")
print(out, len(h))
