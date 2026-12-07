#!/usr/bin/env node
/* Carga archivos .js de datos del sitio (const X = {...}) y escribe en stdout un JSON
   con todas las variables globales que definen.
   Uso: node herramientas/js_a_json.js wyscout.js wyscout_audax.js ...
   Se usa desde extraer_jugadores.py; no modifica nada. */
'use strict';
const fs = require('fs'), vm = require('vm');
const ctx = { console: { log() {}, warn() {}, error() {} } };
ctx.window = ctx;
vm.createContext(ctx);
for (const f of process.argv.slice(2)) {
  const src = fs.readFileSync(f, 'utf8').replace(/^(\s*)(const|let)\s+/mg, '$1var ');
  vm.runInContext(src, ctx, { filename: f });
}
const out = {};
for (const k of Object.keys(ctx)) if (k !== 'window' && k !== 'console') out[k] = ctx[k];
process.stdout.write(JSON.stringify(out));
