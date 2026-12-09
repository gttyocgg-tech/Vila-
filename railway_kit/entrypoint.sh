#!/bin/sh
set -e
cd /app
# Guarda dados no volume do Railway (monte o volume em /data)
for p in ${VILA_PASTAS_DADOS:-memoria saida videos energia_estado}; do
  mkdir -p "/data/$p"
  [ -e "$p" ] && [ ! -L "$p" ] && cp -rn "$p/." "/data/$p/" 2>/dev/null || true
  rm -rf "$p"; ln -s "/data/$p" "$p"
done
python proxy.py &
exec python vila.py
