#!/bin/bash
# Rebuild ERD renders (SVG/PNG via Graphviz) and model.drawio from the live p09 schema.
# Requires: graphviz `dot`, PostgreSQL with `python run.py --persist` already executed.
set -eu
cd "$(dirname "$0")"
python3 build.py
for f in logical physical star lineage; do test -s "$f.svg" && test -s "$f.png"; done
