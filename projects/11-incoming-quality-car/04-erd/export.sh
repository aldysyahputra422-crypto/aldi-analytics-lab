#!/bin/bash
# Rebuild model.drawio and export each page to PNG and SVG with the draw.io desktop CLI.
set -eu
cd "$(dirname "$0")"
python3 build.py
DRAWIO=${DRAWIO:-$(command -v drawio)}
RUN=""
[ -z "${DISPLAY:-}" ] && export DISPLAY=:0
i=0
for f in as-is to-be fishbone erd-3nf lineage; do
  for fmt in png svg; do
    $RUN "$DRAWIO" -x -f "$fmt" -p "$i" -s 2 -b 24 -o "$f.$fmt" model.drawio >/dev/null 2>&1
  done
  i=$((i + 1))
done
for f in as-is to-be fishbone erd-3nf lineage; do test -s "$f.svg" && test -s "$f.png"; done
echo exported
