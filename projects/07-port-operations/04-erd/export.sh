#!/bin/bash
# Rebuild model.drawio from live PostgreSQL schema p07 and export PNG/SVG per page via draw.io CLI.
set -eu
cd "$(dirname "$0")"
../../../.venv/bin/python build.py
DRAWIO=${DRAWIO:-$(command -v drawio || true)}
if [ -z "$DRAWIO" ]; then
  echo "drawio CLI not found; set DRAWIO=/path/to/drawio" >&2
  exit 1
fi
RUN=""
if [ -z "${DISPLAY:-}" ]; then
  command -v xvfb-run >/dev/null || { echo "draw.io export needs DISPLAY or xvfb-run" >&2; exit 1; }
  RUN="xvfb-run -a"
fi
i=1
for f in logical physical star lineage; do
  for fmt in png svg; do
    $RUN "$DRAWIO" -x -f "$fmt" -p "$i" -s 2 -b 24 -o "$f.$fmt" model.drawio --no-sandbox >/dev/null 2>&1
  done
  i=$((i + 1))
done
for f in logical physical star lineage; do
  test -s "$f.svg" && test -s "$f.png"
done
ls -lh logical.* physical.* star.* lineage.* model.drawio
