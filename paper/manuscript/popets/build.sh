#!/bin/sh
# Build the PoPETs submission. Writes into a build directory given as $1, default a temp directory.
# The vendored template in template/ is reached through TEXINPUTS and BSTINPUTS rather than copied,
# so a build can never silently edit it. pdflatex runs with shell escape off. On failure the TeX
# errors are printed, because a silent build failure is worse than a noisy one.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=${1:-$(mktemp -d)}
mkdir -p "$out"
TEXINPUTS="$here/template:$here:"
BSTINPUTS="$here/template:"
BIBINPUTS="$here:"
export TEXINPUTS BSTINPUTS BIBINPUTS

fail() {
  echo "pdflatex failed; errors from $out/main.log:" >&2
  grep -n -A4 '^! ' "$out/main.log" >&2 || true
  exit 1
}
run() {
  pdflatex -no-shell-escape -halt-on-error -interaction=batchmode \
    -output-directory="$out" "$here/main.tex" >/dev/null 2>&1 || fail
}
run
(cd "$out" && bibtex main >/dev/null 2>&1) || echo "bibtex reported problems; see $out/main.blg" >&2
run
run
echo "$out/main.pdf"
