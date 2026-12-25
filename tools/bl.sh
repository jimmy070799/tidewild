#!/bin/sh
# usage: tools/bl.sh <script> [creature]   rebuilds model files with Blender
ONLY="$2" nice -n 5 "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --factory-startup --python-exit-code 1 -P "$(dirname "$0")/$1.py" 2>&1 | grep -vE "INFO|^$|Saved|Blender|Fra:" | tail -12
