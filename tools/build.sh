#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
BLENDER_BIN=${BLENDER_BIN:-/opt/homebrew/bin/blender}
PYTHON_BIN=${PYTHON_BIN:-python3}
PUFFY_SCRATCH=${PUFFY_SCRATCH:-/private/tmp/puffy-build}
if [ "$#" -eq 2 ] && [ "$1" = "--preview" ]; then
    exec "$BLENDER_BIN" -b --python-exit-code 1 --python tools/build_icon.py -- "$2" --preview --device "${PUFFY_DEVICE:-auto}"
fi
if [ "$#" -ne 1 ]; then echo "Usage: tools/build.sh {id} | --preview {id}" >&2; exit 2; fi
"$BLENDER_BIN" -b --python-exit-code 1 --python tools/build_icon.py -- "$1" --scratch "$PUFFY_SCRATCH" --device "${PUFFY_DEVICE:-auto}"
"$PYTHON_BIN" tools/publish.py "$1" --scratch "$PUFFY_SCRATCH"
