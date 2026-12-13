#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for i in 1 2 3 4 5; do
 (cd "FASE$i" && python3 src/test_director28.py && python3 src/test_shadow.py && python3 src/test_boss23.py && python3 src/test_food20.py && python3 src/test_loading.py && python3 src/test_sinclair.py && python3 src/test_z80.py)
done
(cd FASE1 && python3 src/test_blast18.py && python3 src/test_multicarga.py)
