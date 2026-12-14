#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 build.py
pages=(logical star lineage)
for n in 0 1 2; do
  for ext in png svg; do
    "${DRAWIO:-drawio}" -x -b 24 -p "$n" -f "$ext" -o "${pages[n]}.$ext" model.drawio
    test -s "${pages[n]}.$ext"
  done
done
