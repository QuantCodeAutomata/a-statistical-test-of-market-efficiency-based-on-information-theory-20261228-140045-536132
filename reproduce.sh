#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

python -m pip install -r requirements.txt
python -m pytest
for experiment in exp1 exp2 exp3 exp4 exp5; do
    python -m "exp.${experiment}"
done
