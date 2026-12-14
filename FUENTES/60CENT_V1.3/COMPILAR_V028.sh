#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
(cd FASE5 && python3 src/build.py)
for i in 4 3 2 1; do (cd "FASE$i" && PHASE2_DIR="../FASE$((i+1))" python3 src/build.py); done
