#!/bin/bash
# Stage 4.5: re-run every analysis that produces a number in the paper, in place, then report
# whether the committed outputs were reproduced (git diff). Console output goes to the scratchpad.
set -u
REPO=/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models
S=/private/tmp/claude-501/s/480833116682/scratchpad/s45; mkdir -p $S
PY=/private/tmp/claude-501/s/480833116682/scratchpad/venv/bin/python
cd $REPO; export PYTHONPATH=code
step(){ echo "=== $(date -u +%H:%M:%S) $*"; }
step results21 main; $PY -m v2.results21 --latency-phase latency-2 > $S/results21-console.log 2>&1 || echo "FAIL results21"
step results21 own; $PY -m v2.results21 --phase own --instances data/derived/v2.1/instances-own.jsonl --episodes data/derived/v2.1/episodes-own --latency-phase latency-2 --out paper/experiments/v2.1/RESULTS-OWN.md --json paper/experiments/v2.1/results-own.json > $S/results-own-console.log 2>&1 || echo "FAIL own"
step cascade; $PY -m v2.cascade > $S/cascade-console.log 2>&1 || echo "FAIL cascade"
step abandon; $PY -m v2.abandon > $S/abandon-console.log 2>&1 || echo "FAIL abandon"
step sensitivity21; $PY -m v2.sensitivity21 > $S/sens.log 2>&1 || echo "FAIL sensitivity"
step datacheck; $PY -m v2.datacheck > $S/datacheck.log 2>&1 || echo "FAIL datacheck"
step recompute; (cd paper/experiments/v2.1/audit/recompute && $PY score_independent_v21.py > $S/recompute.log 2>&1 && $PY compare_v21.py 2>&1 | tail -3) || echo "FAIL recompute"
step stage4 analyses
for f in paper/manuscript/ieee-access/pipeline/stage4/analyses/*.py paper/manuscript/ieee-access/pipeline/stage4r/analyses/*.py; do
  b=$(basename $f); case $b in common.py|_fam_common.py) continue;; esac
  echo "-- $b"; $PY $f > $S/a4_$b.log 2>&1 || echo "FAIL $b (exit $?)"; tail -1 $S/a4_$b.log
done
step holm_resolution21 "(B=100,000; ~25 min)"; $PY -m v2.holm_resolution21 > $S/holm.log 2>&1 || echo "FAIL holm"
step diff "(any change against the committed outputs is a reproduction failure)"
git status --short | grep -v "^??"; git diff --stat | tail -5
step DONE
