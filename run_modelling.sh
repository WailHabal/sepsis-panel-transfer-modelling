#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -lt 1 ]; then echo "Usage: bash run_modelling.sh /path/to/analytic_dataset.csv [output_dir]" >&2; exit 2; fi
DATA="$1"
OUT="${2:-outputs/reproduced}"
python src/run_modelling.py --data "$DATA" --config config/modelling_config.json --out "$OUT"
