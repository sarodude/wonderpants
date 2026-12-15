#!/bin/bash
# usage: run_case.sh CASE_DIR [NP]   (mesh if needed, solve, post). Reruns resume from the last save.
set -e
C=$(realpath "$1"); NP=${2:-2}
export WM_PROJECT_DIR=${WM_PROJECT_DIR:-/usr/share/openfoam} FOAM_ETC=${FOAM_ETC:-/usr/share/openfoam/etc}
HERE=$(dirname "$(realpath "$0")")
cd "$C"
sed -i "s/numberOfSubdomains [0-9]*;/numberOfSubdomains $NP;/; s/n (1 1 [0-9]*);/n (1 1 $NP);/" system/decomposeParDict
if [ ! -s constant/polyMesh/owner ]; then
  blockMesh > log.blockMesh 2>&1
  decomposePar -force > log.decomp0 2>&1
  mpirun --allow-run-as-root -np $NP snappyHexMesh -parallel -overwrite > log.snappy 2>&1
  reconstructParMesh -constant > log.reconMesh 2>&1
  rm -rf processor*
  checkMesh > log.checkMesh 2>&1 || true
fi
if [ ! -d processor0 ]; then decomposePar -force > log.decomp 2>&1; fi
mpirun --allow-run-as-root -np $NP simpleFoam -parallel >> log.simple 2>&1
reconstructPar -latestTime > log.recon 2>&1
"$HERE/post_case.sh" "$C"
