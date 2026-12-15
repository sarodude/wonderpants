#!/bin/bash
# usage: post_case.sh CASE_DIR  -> forces at the latest time (ofpost.py wants a binary mesh and ASCII fields)
set -e
C=$(realpath "$1"); HERE=$(dirname "$(realpath "$0")")
export WM_PROJECT_DIR=${WM_PROJECT_DIR:-/usr/share/openfoam} FOAM_ETC=${FOAM_ETC:-/usr/share/openfoam/etc}
cd "$C"
T=$(ls -d [0-9]* | sort -n | tail -1)
sed -i 's/writeFormat ascii;/writeFormat binary;/' system/controlDict
foamFormatConvert -constant -latestTime > log.ffc 2>&1
sed -i 's/writeFormat binary;/writeFormat ascii;/' system/controlDict
foamFormatConvert -latestTime -noConstant > log.ffc2 2>&1
U=$(cat cond_U); NU=$(cat cond_NU)
python3 "$HERE/../scripts/ofpost.py" "$C" "$T" "$U" "$NU" | tee post_$T.txt
