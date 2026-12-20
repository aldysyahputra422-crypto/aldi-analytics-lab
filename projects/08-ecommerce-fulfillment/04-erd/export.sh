#!/bin/bash
# Rebuild model.drawio from live p08 schema and export PNG + SVG per page via draw.io desktop CLI.
set -eu
cd "$(dirname "$0")"
../../../.venv/bin/python build.py
DRAWIO=${DRAWIO:-$(command -v drawio || true)}
if [ -z "$DRAWIO" ]; then
  echo "drawio CLI not found" >&2
  exit 1
fi
RUN=""
if [ -z "${DISPLAY:-}" ]; then
  command -v xvfb-run >/dev/null || { echo "draw.io export needs DISPLAY or xvfb-run" >&2; exit 1; }
  RUN="xvfb-run -a"
fi
i=0
for f in logical physical star lineage; do
  for fmt in png svg; do
    $RUN "$DRAWIO" --no-sandbox -x -f "$fmt" -p "$i" -s 2 -b 24 -o "$f.$fmt" model.drawio >/dev/null 2>&1
  done
  i=$((i + 1))
done
for f in logical physical star lineage; do
  test -s "$f.svg" && test -s "$f.png"
done
echo "Exported logical, physical, star, lineage (PNG + SVG)"
