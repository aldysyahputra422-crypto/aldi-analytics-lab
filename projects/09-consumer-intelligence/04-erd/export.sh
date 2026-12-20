#!/bin/bash
# Rebuild ERD renders and model.drawio from the live p09 schema.
# Requires: graphviz `dot`, PostgreSQL with `python run.py --persist` already executed.
# Published PNG/SVG come from model.drawio when the draw.io desktop CLI is available
# (DRAWIO=/path/to/drawio; headless runs also need xvfb-run); otherwise the Graphviz renders are kept.
set -eu
cd "$(dirname "$0")"
python3 build.py
DRAWIO=${DRAWIO:-$(command -v drawio || true)}
if [ -n "$DRAWIO" ]; then
  RUN=""
  if [ -z "${DISPLAY:-}" ]; then
    command -v xvfb-run >/dev/null || { echo "draw.io export needs DISPLAY or xvfb-run" >&2; exit 1; }
    RUN="xvfb-run -a"
  fi
  i=0
  for f in logical physical star lineage; do
    for fmt in png svg; do
      $RUN "$DRAWIO" -x -f "$fmt" -p "$i" -s 2 -b 24 -o "$f.$fmt" model.drawio >/dev/null 2>&1
    done
    i=$((i + 1))
  done
fi
for f in logical physical star lineage; do test -s "$f.svg" && test -s "$f.png"; done
