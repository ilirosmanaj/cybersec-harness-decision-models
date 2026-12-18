#!/bin/sh
# Regenerate the tables and build supplementary.pdf in a scratch directory.
# Usage: sh build_supplementary.sh [STUDY_DIR]   (STUDY_DIR defaults to the script's built-in path)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
BUILD=${BUILD_DIR:-/tmp/claude-501/supp}
export PATH=/Library/TeX/texbin:$PATH
PY=${PYTHON:-/opt/homebrew/bin/python3.13}
if [ -n "$1" ]; then "$PY" "$HERE/make_supplementary_tables.py" --study "$1"; else "$PY" "$HERE/make_supplementary_tables.py"; fi
rm -rf "$BUILD"; mkdir -p "$BUILD"
cp "$HERE/supplementary.tex" "$HERE/s1_benchmark_use.tex" "$BUILD/"
cp -R "$HERE/tables" "$BUILD/tables"
cp "$HERE/s10_moved.tex" "$BUILD/"
mkdir -p "$BUILD/figures" && cp "$HERE/../figures/fig5_abandon.pdf" "$HERE/../figures/fig6_calibration.pdf" "$BUILD/figures/"
cd "$BUILD"
for i in 1 2 3; do pdflatex -interaction=nonstopmode -halt-on-error supplementary.tex > build.log 2>&1 || { tail -40 build.log; exit 1; }; done
grep -E "^! |Warning" supplementary.log || true
cp supplementary.pdf "$HERE/supplementary.pdf"
echo "built $HERE/supplementary.pdf"
