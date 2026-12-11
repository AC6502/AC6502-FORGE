#!/bin/zsh
# Builds work/venv (which git ignores) from core/requirements.txt, afresh, with
# every package's version pinned. forge and every tool it runs use it. Python 3.12: the pinned packages need it
# (Deprecated 3.0.1 needs 3.12 or newer).
set -e
T=${0:A:h:h}
PY=${PYTHON:-$(command -v python3.12)}
[[ -n $PY ]] || { echo 'setup.sh needs Python 3.12 (Homebrew: brew install python@3.12)'; exit 1 }
rm -rf $T/work/venv
$PY -m venv $T/work/venv
$T/work/venv/bin/pip install -q --upgrade pip
$T/work/venv/bin/pip install -q --no-deps -r $T/core/requirements.txt
$T/work/venv/bin/pip check
$T/work/venv/bin/python -c 'import build123d, shapely, brotli, fontTools, PIL; print("venv ready: build123d", build123d.__version__)'
