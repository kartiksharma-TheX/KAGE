#!/usr/bin/env bash
# Recreate the asset-pipeline Python environment. Not needed to consume the generated assets.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r tools/requirements.txt
echo "venv ready: $(.venv/bin/python -c 'import numpy,PIL,scipy,soundfile;print("numpy",numpy.__version__,"pillow",PIL.__version__,"scipy",scipy.__version__,"soundfile",soundfile.__version__)')"
