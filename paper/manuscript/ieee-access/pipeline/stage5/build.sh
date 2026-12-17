#!/bin/sh
# Regenerate main.tex from the Stage 4.5 draft and compile it in a scratch build dir.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
PKG=$(cd "$HERE/../.." && pwd)
B=${BUILD_DIR:-/private/tmp/claude-501/s/480833116682/scratchpad/build}
python3 "$HERE/md2tex.py"
rm -rf "$B"; mkdir -p "$B"
cp -r "$PKG/main.tex" "$PKG/references.bib" "$PKG/figures" "$B/"
T="$PKG/template"
export TEXINPUTS="$T//:" TFMFONTS="$T//:" T1FONTS="$T//:" TEXFONTMAPS="$T//:" BSTINPUTS="$T//:"
cd "$B"
pdflatex -interaction=nonstopmode -halt-on-error main >/dev/null
bibtex main >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main >/dev/null
echo "pages: $(pdfinfo main.pdf | awk '/Pages/{print $2}')"
echo "bibtex warnings: $(grep -c Warning main.blg || true)"
grep -E "^! |undefined|Rerun" main.log | grep -v "formata/m/sl" || true
grep -A1 "^Overfull" main.log | grep -v "output is active" | grep "Overfull" || true
