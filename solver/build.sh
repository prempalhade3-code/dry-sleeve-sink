#!/bin/bash
set -e
for t in "$@"; do clang++ -O3 -ffast-math -march=native -std=c++17 "solver/$t.cpp" -o "solver/$t" & done
for j in $(jobs -p); do wait $j; done
