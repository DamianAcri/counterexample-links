#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
echo 'Part 1. Full scan and extension by inheritance'
for name in spiders extend midpoint; do
    "${CXX:-g++}" -std=c++17 -O3 "$name.cpp" -o "$tmp/$name"
done
"$tmp/spiders" > spiders.csv
"$tmp/extend" > extend.csv
echo 'Part 2. Independent midpoint scan'
python3 audit.py prepare
"$tmp/midpoint" < targets.txt > midpoint.csv
echo 'Part 3. Spectral intervals and checks'
python3 energy.py
python3 small.py
python3 control.py
python3 verify.py
python3 audit.py
if test -f build.py; then python3 build.py; fi
