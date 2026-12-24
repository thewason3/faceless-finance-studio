#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
blender -b --factory-startup -t 4 --python-exit-code 1 -P escena.py
bash limpiar.sh umbral.png policia.png
