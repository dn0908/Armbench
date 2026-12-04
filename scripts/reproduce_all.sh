#!/bin/sh
# Regenerate every figure and table from results/raw (unzip release_assets/raw_runs.zip at the repo root first). Run from the repo root.
set -e
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
make all
