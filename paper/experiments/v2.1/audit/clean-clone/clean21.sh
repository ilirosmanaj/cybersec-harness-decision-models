set -u
S=/private/tmp/claude-501/s/480833116682/scratchpad
C=$S/clean; L=$S/clean21.log
REPO=/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models
step(){ echo "=== $(date -u +%H:%M:%S) $*"; }
rm -rf $C
step venv; python3.13 -m venv $S/venv >/dev/null && $S/venv/bin/pip -q install gdown && PY=$S/venv/bin/python || { echo FAIL venv; exit 1; }
step clone; git clone -q --branch stage1-research-results-pack git@github.com:ilirosmanaj/cybersec-harness-decision-models.git $C && cd $C && git lfs pull && git log --oneline -1 || { echo FAIL clone; exit 1; }
export PYTHONPATH=code
step fetch_raw; $PY -m v2.fetch_raw fetch || echo "FAIL fetch"
step verify_raw; $PY -m v2.fetch_raw verify || echo "FAIL verify"
step own_runs_copy "(not public; copied from the working tree, as documented)"; cp -R $REPO/data/raw/cybench-own-runs data/raw/
step adapters
for b in autopenbench cybench nyuctf deepred; do $PY -m v2.adapters.$b build || echo "FAIL adapter $b"; done
$PY -m v2.adapters.cybench build --own || echo "FAIL adapter own"
step instances
$PY -m v2.instances build || echo "FAIL instances"
$PY -m v2.instances build --episodes data/derived/v2.1/episodes-own --out data/derived/v2.1/instances-own.jsonl || echo "FAIL instances own"
shasum -a 256 data/derived/v2.1/instances.jsonl data/derived/v2.1/instances-own.jsonl
grep -o "sha256 \`[0-9a-f]*\`" paper/experiments/v2.1/PRE-REGISTRATION.md | head -3
step tests; (cd code && $PY -m unittest v2.test_v2 2>&1 | tail -1)
step rebuild
for ph in smoke tune tune-reason main abandon-dev latency-2; do echo "-- $ph"; $PY -m v2.rebuild --phase $ph 2>&1 | tail -2; done
echo "-- own"; $PY -m v2.rebuild --phase own --instances data/derived/v2.1/instances-own.jsonl --episodes data/derived/v2.1/episodes-own --examples-from data/derived/v2.1/instances.jsonl 2>&1 | tail -2
step analyses
$PY -m v2.results21 --latency-phase latency-2 > paper/experiments/v2.1/results21-console.log 2>&1 || echo "FAIL results21"
$PY -m v2.results21 --phase own --instances data/derived/v2.1/instances-own.jsonl --episodes data/derived/v2.1/episodes-own --latency-phase latency-2 --out paper/experiments/v2.1/RESULTS-OWN.md --json paper/experiments/v2.1/results-own.json > paper/experiments/v2.1/results-own-console.log 2>&1 || echo "FAIL own"
$PY -m v2.cascade > paper/experiments/v2.1/cascade-console.log 2>&1 || echo "FAIL cascade"
$PY -m v2.abandon > paper/experiments/v2.1/abandon-console.log 2>&1 || echo "FAIL abandon"
(cd paper/experiments/v2.1/audit/recompute && $PY score_independent_v21.py >/dev/null 2>&1 && $PY compare_v21.py 2>&1 | tail -3) || echo "FAIL recompute"
step diff "(any change against the committed outputs is a reproduction failure)"
git status --short | grep -v "^??" ; git diff --stat | tail -3
step DONE
