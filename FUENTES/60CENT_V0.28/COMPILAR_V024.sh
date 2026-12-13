#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
(cd FASE5 && python3 src/build.py)
(cd FASE4 && python3 src/build.py && PHASE2_DIR=../FASE5 python3 src/build.py)
(cd FASE3 && python3 src/build.py && PHASE2_DIR=../FASE4 python3 src/build.py)
(cd FASE2 && python3 src/build.py && PHASE2_DIR=../FASE3 python3 src/build.py)
(cd FASE1 && PHASE2_DIR=../FASE2 python3 src/build.py)
