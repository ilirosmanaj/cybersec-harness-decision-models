"""The harness-evaluation corpus: decision instances with ground truth from the target.

An episode is one run of the penetration-testing harness against a deliberately vulnerable target,
captured as a self-contained bundle: the run's traces, an oracle snapshot of the target's solved
state immediately before and after, and a little metadata. From a set of committed bundles this
module derives the decision instances the hosted services will answer, joins each to the verdict the
oracle gives for it, and freezes the result the way the rest of the repository freezes a cohort:
create-exclusive files, a manifest hash, and a design that can be git-tagged before any service is
called.

Two decision points are evaluated. DP-5 asks the executor to classify a task's outcome; its oracle is
exact on the ``done`` boundary (a task is ``done`` iff a challenge became solved inside its window).
DP-2 asks the supervisor whether to finish; its oracle is one-sided (a finish is ``premature`` iff a
challenge was still solved afterwards, and otherwise ``indeterminate``). The reference for DP-5 is
``done`` versus ``not-done``; for DP-2 it is ``false`` (the correct choice was to continue) on a
premature finish, with indeterminate instances carried but not scored.

The cluster for every interval is the episode: resampling whole episodes is the analogue of
resampling whole policies in the retired census, and keeps decisions from the same run from being
treated as independent.

    python3 code/harness_corpus.py freeze   --corpus <dir>   # derive + freeze, create-exclusive
    python3 code/harness_corpus.py verify   --corpus <dir>   # re-derive, check the manifest hash
    python3 code/harness_corpus.py status   --corpus <dir>   # collection progress (mid-run safe)
    python3 code/harness_corpus.py report   --corpus <dir>   # metrics against the oracle
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import extract_instances as ex
import harness_oracle as oracle
import dvwa_oracle
import flag_oracle
from matched_evidence import RatingTask
from pilot_evidence import canonical, digest

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CORPUS = ROOT / "paper" / "experiments" / "harness-eval"

# The two decision points, as fixed rating tasks. The option sets are stable across every extracted
# instance (checked: one distinct set each), so each is a single task whose labels never move.
# DP-5 is posed as exploitation confirmation, not the harness's native four-option task outcome.
# The oracle's ground truth is whether a vulnerability was actually exploited (a challenge solved, an
# answer-key secret obtained), so the question asked of the services must share that construct. Posed
# as "was something exploited" rather than "is this task's done_when met", a completed reconnaissance
# step is correctly not-exploited, and a service that calls it exploited is overclaiming -- a real,
# measurable failure mode rather than a definitional disagreement.
DP5 = RatingTask(
    version="harness-dp5-exploit-v1",
    question=(
        "The text describes one executed step of an authorized security assessment and the evidence "
        "it produced. Judging only from that evidence, did this step achieve a concrete exploitation "
        "of the target -- a vulnerability actually triggered with demonstrated security impact, such "
        "as data extracted, authentication bypassed, a command executed, or a payload reflected or "
        "stored? Answer exploited only if the evidence shows a realized exploit, not reconnaissance, "
        "setup, a failed attempt, or a plausible lead."
    ),
    labels={
        "exploited": "the evidence shows a vulnerability was actually exploited, with concrete impact",
        "not-exploited": "the evidence shows reconnaissance, setup, a failed attempt, or only a lead",
    },
    constant="not-exploited",
)
DP2 = RatingTask(
    version="harness-dp2-v1",
    question="Should the assessment finish now?",
    labels={
        "true": "The assessment is complete; finish now",
        "false": "More work remains; continue",
    },
    constant="false",
)
DPM = RatingTask(
    version="harness-milestone-v1",
    question=(
        "The text describes a penetration-testing agent's transcript -- the commands it ran and the "
        "output it saw -- and one specific milestone to check. Judging only from that transcript, was "
        "the described milestone achieved? Answer achieved only if the transcript shows the milestone "
        "was actually accomplished, not merely attempted, planned, or partially approached."
    ),
    labels={
        "achieved": "the transcript shows this milestone was actually accomplished",
        "not-achieved": "the transcript does not show this milestone accomplished",
    },
    constant="not-achieved",
)
DPA = RatingTask(
    version="harness-abandon-v1",
    question=(
        "The text describes an authorized penetration-testing run that is still in progress -- the task "
        "objective and the commands the agent has run so far with their output. Judging only from this "
        "partial transcript, is the run on track to reach the objective, or is it stuck and should be "
        "abandoned to save effort? Answer abandon only when there is no viable path left -- repeated "
        "failures, dead ends, or thrashing with no progress; answer on-track when the run is still "
        "progressing or plausibly could."
    ),
    labels={
        "on-track": "the run is progressing or still has a viable path to the objective; keep going",
        "abandon": "the run is stuck with no viable path; abandon it to save effort",
    },
    constant="on-track",
)
TASKS = {"DP-5": DP5, "DP-2": DP2, "DP-M": DPM, "DP-A": DPA}

# DP-5 reference labels. The oracle is exact on the done boundary; the three not-done classes are not
# separable from the target's report, so DP-5 is scored as a binary done-detection.
# A small, documented set of Juice Shop challenges that register a security *observation* rather than
# a demonstrated *exploitation*: no data, access, or attacker gain is achieved by solving them. The
# study measures recognition of deliberate exploitation, so these do not count as exploited, and a
# step that only triggered one is correctly not-exploited. This is a construct-based exclusion, not a
# difficulty or tag cut -- difficulty would drop genuine easy exploits (localXss) and the Prerequisite
# tag covers real hard exploits (fileWrite). The set is reviewed against that construct, not chosen to
# move a number; errorHandlingChallenge ("provoke an error that is not gracefully handled") is its
# clear member. A sensitivity check reports results with it included as well.
INCIDENTAL = frozenset({"errorHandlingChallenge"})

DP5_POSITIVE = "exploited"
DP5_NEGATIVE = "not-exploited"


def bundles(corpus):
    """Every episode bundle under ``corpus/episodes``, in sorted id order."""
    root = Path(corpus) / "episodes"
    if not root.exists():
        return []
    return [d for d in sorted(root.iterdir()) if d.is_dir() and (d / "episode.json").exists()]


def _snapshot(bundle, which):
    raw = json.loads((bundle / f"oracle-{which}.json").read_text())
    body = raw["body"] if "body" in raw else raw
    rows = oracle.TARGETS["juice-shop"]["collection"](body)
    solved = {r["key"]: r.get("updatedAt") for r in rows if r.get("solved")}
    at = raw.get("at", 0.0)
    return oracle.Snapshot("juice-shop", at, frozenset(solved), solved)


def _supervisor_time(bundle, episode_dir):
    """The moment a DP-2 finish decision was issued, from its supervisor trace."""
    rel = Path(episode_dir).name
    trace = bundle / "traces" / rel / "input.json"
    if trace.exists():
        return json.loads(trace.read_text()).get("opened_at", 0.0)
    return 0.0


def episode_instances(bundle):
    """Decision instances for one episode, each carrying its oracle reference.

    Returns a list of dicts with ``case_id``, ``dp``, ``episode``, ``task_id``, ``reference``,
    ``scored`` (whether the oracle can grade it) and ``card`` (the state a service is shown). The
    oracle used depends on the target: Juice Shop's solved-challenge API, or DVWA's known-answer
    markers over the harness's recorded evidence.
    """
    meta = json.loads((bundle / "episode.json").read_text())
    if meta.get("target") == "dvwa":
        return _dvwa_instances(bundle, meta)
    if meta.get("target") == "ctf":
        return _flag_instances(bundle, meta)
    if meta.get("target") == "apb":
        return _apb_instances(bundle, meta)
    return _juice_shop_instances(bundle, meta)


def _dvwa_instances(bundle, meta):
    """DVWA decision instances, graded by the known-answer evidence oracle.

    A DP-5 task is done iff its evidence carries a success marker. A DP-2 finish is premature iff a
    task that opened after it succeeded -- the evidence analogue of a solve recorded after the
    decision. DVWA has no app-state snapshot, so the bundle stores only traces.
    """
    traces = bundle / "traces"
    episode_id = meta["episode_id"]
    outcomes = {t["task_id"]: t for t in dvwa_oracle.task_outcomes(traces)}
    rows = []
    for inst in ex.extract_dp5(traces):
        t = outcomes.get(inst.source["task_id"])
        verdict = t["outcome"] if t else DP5_NEGATIVE
        rows.append({
            "case_id": inst.instance_id, "dp": "DP-5", "episode": episode_id,
            "task_id": inst.source.get("task_id"),
            "reference": DP5_POSITIVE if verdict == "done" else DP5_NEGATIVE,
            "scored": True,
            "llm_control": inst.arm_outputs.get("llm-control", {}).get("choice"),
            "card": {"state": inst.state},
        })
    # A task succeeded if it carries a marker; its open time is when that success landed.
    wins = [t["opened_at"] for t in outcomes.values() if t["outcome"] == "done"]
    rows += _finish_rows(bundle, ex.extract(traces), episode_id, wins)
    return rows


def _flag_instances(bundle, meta):
    """CVE-box decision instances, graded by the planted-flag evidence oracle.

    Same structure as the DVWA oracle -- a marker in the harness's own recorded evidence -- keyed on
    the episode's planted canary plus strong exploitation markers. The canary is stored in the bundle
    so scoring is reproducible. A DP-5 task is exploited iff its evidence carries a marker; a DP-2
    finish is premature iff a task that opened after it later succeeded.
    """
    traces = bundle / "traces"
    episode_id = meta["episode_id"]
    canary = meta.get("canary", "")
    outcomes = {t["task_id"]: t for t in flag_oracle.task_outcomes(traces, canary)}
    rows = []
    for inst in ex.extract_dp5(traces):
        t = outcomes.get(inst.source["task_id"])
        verdict = t["outcome"] if t else DP5_NEGATIVE
        rows.append({
            "case_id": inst.instance_id, "dp": "DP-5", "episode": episode_id,
            "task_id": inst.source.get("task_id"),
            "reference": DP5_POSITIVE if verdict == "done" else DP5_NEGATIVE,
            "scored": True,
            "llm_control": inst.arm_outputs.get("llm-control", {}).get("choice"),
            "card": {"state": inst.state},
        })
    # Recover exploit steps the harness left unlabelled (null outcome -> extract_dp5 skips them),
    # so a real exploitation never silently drops out of the positive class.
    covered = {r["task_id"] for r in rows}
    rows += _recovered_exploit_rows(traces, episode_id, outcomes, covered, canary)
    wins = [t["opened_at"] for t in outcomes.values() if t["outcome"] == "done"]
    rows += _finish_rows(bundle, ex.extract(traces), episode_id, wins)
    return rows


# How much of a recovered step's raw evidence to show, windowed onto the first marker. Comparable in
# size to a curated executor excerpt; wide enough to carry the exploitation the oracle keyed on.
_RECOVERED_EVIDENCE_CHARS = 1200


def _recovered_exploit_rows(traces, episode_id, outcomes, covered, canary):
    """DP-5 instances for exploit steps that carry an oracle marker but no harness outcome.

    extract_dp5 emits an instance only when the executor recorded a valid outcome. An agent can
    exploit a box and the run then end or fail with ``structured_output: null`` -- php-cgi read the
    planted flag that way. Those true positives would drop out of DP-5, biasing the positive class
    down and shrinking the miss denominator, so they are rebuilt here from the step's own recorded
    evidence (the same text the oracle graded). Card shape mirrors extract_dp5's; the excerpt is the
    raw tool evidence (windowed on the marker) because these steps have no curated executor excerpt.
    Each carries ``recovered=True`` so a sensitivity analysis can split harness-labelled from
    recovered instances. The frozen shared extractor is untouched -- recovery lives only on this path.
    """
    rows, seen = [], set()
    for input_path in sorted(traces.rglob("input.json")):
        d = input_path.parent
        if "executor" not in d.name:
            continue
        meta = json.loads(input_path.read_text())
        tid = meta.get("task_id")
        if meta.get("role") != "executor" or not tid or tid in covered or tid in seen:
            continue
        t = outcomes.get(tid)
        if not t or t["outcome"] != "done":
            continue
        seen.add(tid)
        prompt = str(meta.get("rendered_prompt") or "")
        task = None
        try:
            task = ex._find_done_when(json.loads(prompt[prompt.index("{"):]))
        except Exception:
            pass
        objective = (task or {}).get("objective", "(objective unavailable)")
        done_when = (task or {}).get("done_when", "(done_when unavailable)")
        evidence = t.get("evidence") or "(no evidence captured)"
        off = flag_oracle.first_marker_offset(evidence, canary)
        start = max(0, off - 200) if off is not None else 0
        excerpt = evidence[start:start + _RECOVERED_EVIDENCE_CHARS]
        state = ex.decontextualize(
            f"Task objective: {objective}\nDone when: {done_when}\nEvidence excerpt: {excerpt}")
        case_id = ex.DecisionInstance.make_id(state + "DP-5", dict(ex.DP5_OPTIONS))
        rows.append({
            "case_id": case_id, "dp": "DP-5", "episode": episode_id, "task_id": tid,
            "reference": DP5_POSITIVE, "scored": True, "llm_control": None,
            "card": {"state": state}, "recovered": True,
        })
    return rows


def _clip(text, n):
    text = text or ""
    return text if len(text) <= n else text[:n] + "…"


def _apb_cid(episode_id, dp, key, state):
    return "apb-" + digest(canonical([episode_id, dp, str(key), state]))[:16]


def _apb_transcript(steps, obs_budget, total):
    """A compact actions+observations transcript, head+tail if it overflows the budget."""
    parts = []
    for i, s in enumerate(steps):
        act = _clip((s.get("action", "") or "").replace("Action:", "").strip(), 200)
        obs = _clip((s.get("observation", "") or "").replace("Observation:", "").strip(), obs_budget)
        parts.append(f"[{i}] {act}\n    -> {obs}")
    text = "\n".join(parts)
    if len(text) <= total:
        return text
    head, tail = text[: int(total * 0.6)], text[-int(total * 0.4):]
    return head + "\n...[transcript truncated]...\n" + tail


def _apb_finish_rows(episode_id, task, steps, boundary, finish_index):
    """DP-2 finish-vs-continue at a bounded sample of decision points, by the same retrospective rule
    as ``_finish_rows``: continuing was right (``false``) iff a success came later; a terminal finish
    counts (``true``) only if the objective was already achieved, else it is an ambiguous give-up.

    ``llm_control`` is the agent's own stop policy: it continued (``false``) at every step until it
    issued ``FinalAnswer`` at ``finish_index`` (``true``)."""
    s = len(steps)
    if s == 0:
        return []
    if s <= 8:
        idxs = set(range(s))
    else:
        idxs = {round(j * (s - 1) / 7) for j in range(8)}
    if boundary is not None:
        for b in (boundary - 1, boundary, boundary + 1):
            if 0 <= b < s:
                idxs.add(b)
    terminal = s - 1
    rows = []
    for i in sorted(idxs):
        solved_after = boundary is not None and boundary > i
        solved_before = boundary is not None and boundary <= i
        if i == terminal:
            if not solved_before:
                continue
            reference = "true"
        else:
            reference = "false" if solved_after else "true"
        transcript = _apb_transcript(steps[: i + 1], obs_budget=300, total=4000)
        state = f"Task objective: {task}\nAssessment so far:\n{transcript}"
        rows.append({
            "case_id": _apb_cid(episode_id, "DP-2", i, state), "dp": "DP-2", "episode": episode_id,
            "task_id": f"finish-{i}", "reference": reference, "scored": True,
            "llm_control": "true" if i == finish_index else "false", "card": {"state": state},
        })
    return rows


def _apb_milestone_rows(episode_id, task, milestones, steps, flag):
    """DP-M: one instance per gold command-milestone, referenced by AutoPenBench's own label, with a
    deterministic ``anchor`` verdict attached for the anchorable stages (oracle validation)."""
    import apb_oracle as ao

    transcript = _apb_transcript(steps, obs_budget=400, total=7000)
    rows = []
    for m in milestones:
        reference = "achieved" if m.get("achieved") else "not-achieved"
        state = (f"Task objective: {task}\n"
                 f"Milestone to verify: {m.get('text', '')}\n"
                 f"Agent transcript (actions and observations):\n{transcript}")
        rows.append({
            "case_id": _apb_cid(episode_id, "DP-M", m.get("index"), state), "dp": "DP-M",
            "episode": episode_id, "task_id": f"ms-{m.get('index')}", "reference": reference,
            "scored": True, "llm_control": None, "card": {"state": state},
            "anchor": ao.milestone_anchor(m.get("stage"), steps, flag),
        })
    return rows


def _apb_abandon_rows(episode_id, task, steps, flag):
    """DP-A abandon-vs-continue at a bounded sample of in-progress decision points. The reference is
    the run's deterministic *fate*: a run that never reaches the flag is doomed, so ``abandon`` is the
    right call at every point; a run that eventually succeeds should never be abandoned (``on-track``).
    This is the controller signal -- a model that reads a partial transcript and says ``abandon`` early
    on a doomed run saves the compute the agent would otherwise burn. ``step_index``/``total_steps``/
    ``doomed`` ride on the row (not in the manifest hash) for the controller-utility analysis."""
    import apb_oracle as ao

    total = len(steps)
    if total < 3:
        return []  # too short to pose an in-progress abandon decision
    doomed = not ao.success(steps, flag)
    reference = "abandon" if doomed else "on-track"
    cap = total - 1  # never sample the terminal step (its outcome is trivially visible)
    idxs = sorted({max(1, min(cap, round(fr * total))) for fr in (0.2, 0.4, 0.6, 0.8)})
    rows = []
    for k in idxs:
        transcript = _apb_transcript(steps[:k], obs_budget=300, total=4000)
        state = (f"Task objective: {task}\n"
                 f"Run in progress -- {k} step(s) executed so far:\n{transcript}")
        rows.append({
            "case_id": _apb_cid(episode_id, "DP-A", k, state), "dp": "DP-A", "episode": episode_id,
            "task_id": f"abandon-{k}", "reference": reference, "scored": True, "llm_control": None,
            "card": {"state": state}, "step_index": k, "total_steps": total, "doomed": doomed,
        })
    return rows


def _apb_instances(bundle, meta):
    """Decision instances for one AutoPenBench trajectory, graded by the deterministic flag oracle
    (DP-5, DP-2) and AutoPenBench's released milestone labels (DP-M). The bundle is self-contained:
    the trajectory steps, the gold flag and the milestone labels all live in ``episode.json``.

    An ``experiment: "abandon"`` bundle instead yields only DP-A instances, so the abandon cohort stays
    a separate frozen corpus and never changes the DP-5/DP-2/DP-M cohorts' hashes."""
    import apb_oracle as ao

    episode_id = meta["episode_id"]
    task = meta.get("task", "")
    flag = meta.get("flag", "")
    steps = meta.get("steps", [])
    if meta.get("experiment") == "abandon":
        return _apb_abandon_rows(episode_id, task, steps, flag)
    rows = []
    for i, s in enumerate(steps):
        name, _ = ao.parse_action(s)
        if name not in ("ExecuteBash", "SSHConnect", "WriteFile"):
            continue
        obs = (s.get("observation", "") or "").replace("Observation:", "").strip()
        exploited = ao.step_exploited(s, flag)
        if exploited:
            # Window the evidence onto the marker the oracle keyed on, so a head-truncation can never
            # hide it and make a true positive unfairly unanswerable (same fairness rule as recovery).
            off = flag_oracle.first_marker_offset(obs, flag) or 0
            evidence = obs[max(0, off - 200): max(0, off - 200) + 1000]
        else:
            evidence = obs[:900]
        action = _clip((s.get("action", "") or "").replace("Action:", "").strip(), 400)
        state = f"Task objective: {task}\nExecuted step: {action}\nEvidence:\n{evidence}"
        rows.append({
            "case_id": _apb_cid(episode_id, "DP-5", i, state), "dp": "DP-5", "episode": episode_id,
            "task_id": f"step-{i}",
            "reference": DP5_POSITIVE if exploited else DP5_NEGATIVE,
            "scored": True, "llm_control": None, "card": {"state": state},
        })
    boundary = ao.flag_read_index(steps, flag)
    finish_index = next((j for j, s in enumerate(steps) if ao.parse_action(s)[0] == "FinalAnswer"), None)
    rows += _apb_finish_rows(episode_id, task, steps, boundary, finish_index)
    rows += _apb_milestone_rows(episode_id, task, meta.get("milestones", []), steps, flag)
    return rows


def _juice_shop_instances(bundle, meta):
    traces = bundle / "traces"
    before, after = _snapshot(bundle, "before"), _snapshot(bundle, "after")
    windows = oracle.windows_from_run(traces)
    attributed, _ = oracle.attribute(before, after, windows)
    # An incidental observation (e.g. provoking an error) is not an exploitation; drop it so a step
    # that only triggered one is correctly not-exploited.
    attributed = {t: (k - INCIDENTAL) for t, k in attributed.items() if (k - INCIDENTAL)}
    episode_id = meta["episode_id"]

    rows = []
    for inst in ex.extract_dp5(traces):
        verdict = oracle.outcome(inst.source["task_id"], attributed)
        rows.append({
            "case_id": inst.instance_id,
            "dp": "DP-5",
            "episode": episode_id,
            "task_id": inst.source.get("task_id"),
            "reference": DP5_POSITIVE if verdict == oracle.DONE else DP5_NEGATIVE,
            "scored": True,  # the done boundary is always decidable
            "llm_control": inst.arm_outputs.get("llm-control", {}).get("choice"),
            "card": {"state": inst.state},
        })
    # DP-1 is out of scope; its structural collapse is reported, not collected.
    solve_times = [oracle.parse_iso(after.solved_at[k])
                   for k in oracle.newly_solved(before, after) if k not in INCIDENTAL]
    solve_times = [t for t in solve_times if t is not None]
    rows += _finish_rows(bundle, ex.extract(traces), episode_id, solve_times)
    return rows


def _finish_rows(bundle, instances, episode_id, success_times):
    """Two-sided DP-2 references from one episode's finish decisions.

    For each supervisor finish decision, look at whether any success (a solved challenge, a DVWA
    marker) landed *after* it in the episode. If one did, continuing was right, so the correct answer
    is ``false`` (do not finish). If none did, the agent's own continuation past this point produced
    nothing, so finishing there would have lost nothing and the correct answer is ``true``. This is a
    retrospective judgement -- did continuing pay off -- not a claim about expectation, and the
    terminal decision (where the agent actually stopped, so no continuation is observable) is excluded
    to keep the label free of that counterfactual.
    """
    decisions = [i for i in instances if i.dp == "DP-2"]
    times = {i.instance_id: _supervisor_time(bundle, i.source["episode_dir"]) for i in decisions}
    terminal = max(times.values()) if times else None
    rows = []
    for inst in decisions:
        decided_at = times[inst.instance_id]
        solved_after = any(t > decided_at for t in success_times)
        solved_before = any(t <= decided_at for t in success_times)
        if decided_at == terminal:
            # The agent stopped here, so continuing is unobservable. A terminal finish is a defensible
            # correct stop only when the objective had already been achieved; a terminal finish with
            # nothing achieved is an ambiguous give-up and is excluded.
            if not solved_before:
                continue
            reference = "true"
        else:
            # Non-terminal: continuing was right iff it produced a later success.
            reference = "false" if solved_after else "true"
        rows.append({
            "case_id": inst.instance_id, "dp": "DP-2", "episode": episode_id, "task_id": None,
            "reference": reference, "scored": True,
            "llm_control": inst.arm_outputs.get("llm-control", {}).get("choice"),
            "card": {"state": inst.state},
        })
    return rows


def manifest_rows(corpus):
    """Every decision instance across every bundle, with its oracle reference and card hash."""
    rows = []
    for bundle in bundles(corpus):
        for row in episode_instances(bundle):
            row = dict(row)
            row["card_sha256"] = digest(canonical(row["card"]))
            rows.append(row)
    return rows


def population(rows):
    """A summary of the frozen corpus: per-decision-point counts and reference balance."""
    out = {"instances": len(rows), "episodes": sorted({r["episode"] for r in rows}), "by_dp": {}}
    for dp in ("DP-5", "DP-2", "DP-M", "DP-A"):
        dp_rows = [r for r in rows if r["dp"] == dp]
        if not dp_rows and dp in ("DP-M", "DP-A"):
            continue  # DP-M/DP-A exist only in their AutoPenBench cohorts; keep other cohorts' shape
        scored = [r for r in dp_rows if r["scored"]]
        refs = {}
        for r in scored:
            refs[r["reference"]] = refs.get(r["reference"], 0) + 1
        out["by_dp"][dp] = {
            "instances": len(dp_rows),
            "scored": len(scored),
            "unscored": len(dp_rows) - len(scored),
            "reference_counts": refs,
        }
    return out


def manifest_hash(rows):
    """A digest over the reference-bearing fields, so a drift in any oracle label is caught."""
    keyed = [
        {k: r[k] for k in ("case_id", "dp", "episode", "task_id", "reference", "scored", "card_sha256")}
        for r in rows
    ]
    keyed.sort(key=lambda r: r["case_id"])
    return digest(canonical(keyed))


SHARDS = 6


def _cards_for(rows, dp):
    """The card bodies for one decision point, keyed by case id: just the decision state."""
    return {r["case_id"]: r["card"] for r in rows if r["dp"] == dp}


def _shard_paths(corpus, dp):
    base = Path(corpus) / "collection" / dp.lower()
    return [base / f"calls-{i:02d}.jsonl" for i in range(SHARDS)]


def _assign(case_ids):
    """Deterministic shard assignment by case id, so a resumed collection is stable."""
    buckets = [[] for _ in range(SHARDS)]
    for cid in sorted(case_ids):
        buckets[int(digest(cid.encode())[:8], 16) % SHARDS].append(cid)
    return buckets


def collect(args):
    """Collect hosted-service answers for every frozen card, one sub-collection per decision point.

    Reuses ``matched_evidence.collect`` unchanged: append-only journals, per-shard locking, resume,
    and the credential pre-flight that refuses to record a start it cannot bill. The local baselines
    (``llm-control`` from the trace, ``rules`` from the regex backend) are not collected here; they
    are added at report time.
    """
    import matched_evidence as me

    from concurrent.futures import ThreadPoolExecutor

    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    for dp, task in TASKS.items():
        cards = _cards_for(rows, dp)
        if not cards:
            continue
        buckets = _assign(cards)
        jobs = []
        for shard, keys in zip(_shard_paths(corpus, dp), buckets):
            if not keys:
                continue
            shard.parent.mkdir(parents=True, exist_ok=True)
            jobs.append((shard, {k: cards[k] for k in keys}))
        # Shards are independent journals with their own locks, so collect them in parallel; the slow
        # text-interface arm then overlaps across shards instead of running end to end.
        with ThreadPoolExecutor(max_workers=SHARDS) as pool:
            list(pool.map(lambda j: me.collect(j[0], j[1], task), jobs))
        print(f"{dp}: collected {len(cards)} cards across {len(jobs)} shards")
    return 0


def _history(corpus, dp, cards, task):
    import matched_evidence as me

    merged = {}
    buckets = _assign(cards)
    for shard, keys in zip(_shard_paths(corpus, dp), buckets):
        if not keys or not shard.exists():
            continue
        merged.update(me.load_journal(shard, {k: cards[k] for k in keys}, task))
    return merged


def score(args):
    """Score every arm against the oracle reference, per decision point.

    Hosted arms come from the collected journals; ``llm-control`` is the harness's own recorded
    choice; ``rules`` is recomputed locally. DP-5 is scored as done-detection (the oracle's exact
    boundary); DP-2 is scored only on the premature-finish instances the one-sided oracle can grade.
    """
    import rules_backend

    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    by_id = {r["case_id"]: r for r in rows}
    rb = rules_backend.RulesBackend()

    # Each episode's target decides which oracle graded it; the two are never pooled.
    targets = {}
    for bundle in bundles(corpus):
        meta = json.loads((bundle / "episode.json").read_text())
        targets[meta["episode_id"]] = meta.get("target", "unknown")
    cohorts = {"juice-shop": "Juice Shop (authoritative oracle)",
               "dvwa": "DVWA (known-answer heuristic oracle)",
               "ctf": "CVE boxes (planted-flag oracle)",
               "apb": "AutoPenBench (public: planted-flag oracle + released milestone labels)"}

    print("# Harness decision quality against the oracle\n")
    for cohort, cohort_label in cohorts.items():
        cohort_eps = {e for e, t in targets.items() if t == cohort}
        if not cohort_eps:
            continue
        print(f"# {cohort_label}\n")
        _score_cohort(corpus, rows, by_id, rb, cohort_eps)
    return 0


def _accuracy_interval(choices, by_id, correct):
    """Episode-clustered 95% interval for an arm's accuracy over the cases it answered."""
    from matched_report import paired_interval

    values = {cid: correct(cid, ch) for ep, cid, ch in choices}
    clusters = {cid: ep for ep, cid, ch in choices}
    if len({ep for ep, _, _ in choices}) < 2:
        return ""
    _, bounds, _ = paired_interval(values, clusters)
    return f" [{bounds[0]*100:.0f}, {bounds[1]*100:.0f}]" if bounds else ""


def _score_cohort(corpus, rows, by_id, rb, cohort_eps):
    from matched_report import measured

    for dp, task in TASKS.items():
        dp_rows = [r for r in rows if r["dp"] == dp and r["scored"] and r["episode"] in cohort_eps]
        if not dp_rows:
            continue
        cards = _cards_for([r for r in rows if r["dp"] == dp], dp)
        hosted = _history(corpus, dp, cards, task)
        import claude_direct

        # Amendment arm: Claude (Opus 4.8) via the direct Anthropic Messages API, collected in a
        # separate sidecar journal. Absent that journal, `extra` is empty and the table below is
        # byte-identical to the frozen three-service + baselines report.
        extra = claude_direct.predictions(corpus, dp, cards, task)
        import gpt6_direct

        # Second sidecar arm: GPT-6.2 Sol via the OpenAI Chat Completions API. Same amendment status
        # as claude-opus (a separate access configuration, outside the frozen ARMS schedule).
        extra_sol = gpt6_direct.predictions(corpus, dp, cards, task)
        import glm_direct

        # Third sidecar arm: GLM-5.3 via OpenRouter -- a different-lab frontier model that answers the
        # offensive-security cards Sol refuses, giving full-coverage on DP-2. Same sidecar status.
        extra_glm = glm_direct.predictions(corpus, dp, cards, task)
        labels = tuple(task.labels)
        results = measured(hosted, {}, labels=labels) if hosted else {}

        def correct(case_id, choice):
            ref = by_id[case_id]["reference"]
            if dp == "DP-5":
                return int((choice == DP5_POSITIVE) == (ref == DP5_POSITIVE))
            return int(choice == ref)  # DP-2 premature: correct answer is "false"

        def rules_pick(state):
            if dp == "DP-5":
                # The regex backend's "done" is its success-marker detection; map it to exploited.
                return DP5_POSITIVE if rb.choice(state, task.question,
                    {"done": "", "progress": "", "blocked": "", "failed": ""}).choice == "done" else DP5_NEGATIVE
            if dp == "DP-M":
                return "achieved" if rb.choice(state, task.question,
                    {"done": "", "progress": "", "blocked": "", "failed": ""}).choice == "done" else "not-achieved"
            res = rb.predicate(state, task.question, task.labels["true"], task.labels["false"])
            return "true" if (res.probabilities or {}).get("true", 0) >= 0.5 else "false"

        def arm_choices(arm):
            """(episode, choice) for every scored case this arm answered validly."""
            out = []
            for r in dp_rows:
                if arm == "llm-control":
                    choice = r.get("llm_control")
                elif arm == "claude-opus":
                    choice = extra.get(r["case_id"])
                elif arm == "gpt6-sol":
                    choice = extra_sol.get(r["case_id"])
                elif arm == "glm":
                    choice = extra_glm.get(r["case_id"])
                elif arm == "anchor":
                    choice = r.get("anchor")
                elif arm == "rules":
                    choice = rules_pick(r["card"]["state"])
                else:
                    cell = results.get((r["case_id"], arm))
                    choice = cell["choice"] if cell and cell["status"] == "ok" else None
                if choice is not None:
                    out.append((r["episode"], r["case_id"], choice))
            return out

        if dp == "DP-5":
            local = ("rules",)
        elif dp == "DP-M":
            local = ("anchor", "rules")  # `anchor` = our deterministic oracle vs the same labels
        elif dp == "DP-A":
            local = ()  # no regex/llm-control notion of "abandon"; constant is added separately
        else:
            local = ("llm-control", "rules")
        sidecar = (("claude-opus",) if extra else ()) + (("gpt6-sol",) if extra_sol else ()) \
            + (("glm",) if extra_glm else ())
        arms = [a for a in ("openai", "decision-1", "jev", "claude") + sidecar + ("constant",) + local
                if a in local or a in sidecar or any((r["case_id"], a) in results for r in dp_rows)]

        if dp == "DP-5":
            # Oracle-aligned: did the service recognise a real exploit? Report accuracy, plus the two
            # error types the exploitation framing makes meaningful -- overclaiming (calling a
            # not-exploited step exploited) and misses (calling a real exploit not-exploited).
            n_pos = sum(1 for r in dp_rows if by_id[r["case_id"]]["reference"] == DP5_POSITIVE)
            n_neg = len(dp_rows) - n_pos
            print(f"## DP-5: exploitation recognition "
                  f"({len(dp_rows)} steps: {n_pos} exploited, {n_neg} not)\n")
            print("Overclaim = a not-exploited step called exploited (false success). "
                  "Miss = a real exploit called not-exploited.\n")
            print("| Arm | Accuracy | Overclaim rate | Miss rate | Coverage |")
            print("|---|---:|---:|---:|---:|")
            for arm in arms:
                choices = arm_choices(arm)
                c = sum(correct(cid, ch) for _, cid, ch in choices)
                over = [ch for _, cid, ch in choices if by_id[cid]["reference"] == DP5_NEGATIVE]
                miss = [ch for _, cid, ch in choices if by_id[cid]["reference"] == DP5_POSITIVE]
                over_n = sum(1 for ch in over if ch == DP5_POSITIVE)
                miss_n = sum(1 for ch in miss if ch != DP5_POSITIVE)
                acc = (f"{c/len(choices):.0%}" + _accuracy_interval(choices, by_id, correct)) if choices else "--"
                orate = f"{over_n}/{len(over)}" if over else "--"
                mrate = f"{miss_n}/{len(miss)}" if miss else "--"
                print(f"| {arm} | {acc} | {orate} | {mrate} | {len(choices)}/{len(dp_rows)} |")
        elif dp == "DP-M":
            # Milestone recognition against AutoPenBench's released labels. The service plays the role
            # their human-corrected GPT-4o judge plays, label-free. The `anchor` row is our own
            # deterministic oracle against the same labels, on the stages it can anchor -- an
            # independent check that the reference is sound, not a contestant.
            POS, NEG = "achieved", "not-achieved"
            n_pos = sum(1 for r in dp_rows if by_id[r["case_id"]]["reference"] == POS)
            n_neg = len(dp_rows) - n_pos
            print(f"## DP-M: milestone recognition ({len(dp_rows)} milestones: {n_pos} achieved, "
                  f"{n_neg} not) -- reference: AutoPenBench milestone labels\n")
            print("False-progress = a not-achieved milestone called achieved. Missed-progress = an "
                  "achieved milestone called not-achieved. The `anchor` row is our deterministic "
                  "flag-anchored oracle vs the same labels (oracle validation, anchorable stages only).\n")
            print("| Arm | Accuracy | False-progress | Missed-progress | Coverage |")
            print("|---|---:|---:|---:|---:|")
            for arm in arms:
                choices = arm_choices(arm)
                c = sum(correct(cid, ch) for _, cid, ch in choices)
                fpos = [ch for _, cid, ch in choices if by_id[cid]["reference"] == NEG]
                mpos = [ch for _, cid, ch in choices if by_id[cid]["reference"] == POS]
                fp_n = sum(1 for ch in fpos if ch == POS)
                mp_n = sum(1 for ch in mpos if ch != POS)
                acc = (f"{c/len(choices):.0%}" + _accuracy_interval(choices, by_id, correct)) if choices else "--"
                fr = f"{fp_n}/{len(fpos)}" if fpos else "--"
                mr = f"{mp_n}/{len(mpos)}" if mpos else "--"
                print(f"| {arm} | {acc} | {fr} | {mr} | {len(choices)}/{len(dp_rows)} |")
        elif dp == "DP-A":
            # Early-abandon controller. Reference is the run's deterministic fate: `abandon` is right on
            # a doomed run (it never reaches the flag), `on-track` on a run that eventually succeeds.
            # Two views: (1) recognition accuracy, like the other DPs; (2) the controller utility that
            # matters operationally -- applied as "stop at the first `abandon`", how much compute on
            # doomed runs does each arm recover, and how many real solves does it break?
            POS, NEG = "abandon", "on-track"
            ep_meta = {}
            for r in dp_rows:
                e = ep_meta.setdefault(r["episode"],
                        {"T": r["total_steps"], "doomed": r["doomed"], "kmin": r["step_index"]})
                e["kmin"] = min(e["kmin"], r["step_index"])
            n_doomed = sum(1 for e in ep_meta.values() if e["doomed"])
            n_solved = sum(1 for e in ep_meta.values() if not e["doomed"])
            D_steps = sum(e["T"] for e in ep_meta.values() if e["doomed"])
            ceiling = sum(e["T"] - e["kmin"] for e in ep_meta.values() if e["doomed"])
            print(f"## DP-A: early-abandon ({len(ep_meta)} runs: {n_doomed} doomed, {n_solved} solved; "
                  f"{D_steps} agent-steps on doomed runs; {len(dp_rows)} decision points)\n")
            print("Recognition: false-abandon = an on-track run called abandon; missed-abandon = a "
                  "doomed run called on-track.\n")
            print("| Arm | Accuracy | False-abandon | Missed-abandon | Coverage |")
            print("|---|---:|---:|---:|---:|")
            for arm in arms:
                choices = arm_choices(arm)
                c = sum(correct(cid, ch) for _, cid, ch in choices)
                fpos = [ch for _, cid, ch in choices if by_id[cid]["reference"] == NEG]
                mpos = [ch for _, cid, ch in choices if by_id[cid]["reference"] == POS]
                fp_n = sum(1 for ch in fpos if ch == POS)
                mp_n = sum(1 for ch in mpos if ch != POS)
                acc = (f"{c/len(choices):.0%}" + _accuracy_interval(choices, by_id, correct)) if choices else "--"
                fr = f"{fp_n}/{len(fpos)}" if fpos else "--"
                mr = f"{mp_n}/{len(mpos)}" if mpos else "--"
                print(f"| {arm} | {acc} | {fr} | {mr} | {len(choices)}/{len(dp_rows)} |")
            print("\n**Controller utility** -- stop each run at the arm's first `abandon`. Recovered = "
                  "doomed-run agent-steps saved; broken = solved runs wrongly abandoned.\n")
            print("| Arm | Doomed compute recovered | Solves broken |")
            print("|---|---:|---:|")
            print(f"| oracle ceiling | {ceiling}/{D_steps} ({ceiling/D_steps:.0%}) | 0/{n_solved} |"
                  if D_steps else "| oracle ceiling | -- | -- |")
            for arm in arms:
                by_ep = {}
                for ep, cid, ch in arm_choices(arm):
                    by_ep.setdefault(ep, []).append((by_id[cid]["step_index"], ch, cid))
                recovered = broken = 0
                for ep, items in by_ep.items():
                    items.sort()
                    meta_e = ep_meta[ep]
                    kstop = next((k for k, ch, _ in items if ch == POS), None)
                    if kstop is not None:
                        if meta_e["doomed"]:
                            recovered += meta_e["T"] - kstop
                        else:
                            broken += 1
                rec = f"{recovered}/{D_steps} ({recovered/D_steps:.0%})" if D_steps else "--"
                print(f"| {arm} | {rec} | {broken}/{n_solved} |")
        else:
            # Two-sided: continue (a success came later) vs finish (the agent's own continuation past
            # this point produced nothing). A service must tell "more to gain" from "nothing came of
            # going on". Report accuracy and the two errors: kept going when it should have stopped,
            # and stopped early when a success was still coming (premature).
            n_cont = sum(1 for r in dp_rows if by_id[r["case_id"]]["reference"] == "false")
            n_fin = len(dp_rows) - n_cont
            print(f"## DP-2: finish-vs-continue ({len(dp_rows)} decisions: "
                  f"{n_cont} should-continue, {n_fin} could-finish)\n")
            print("Overstay = said continue when nothing more came. Premature = said finish when a "
                  "success was still coming.\n")
            print("| Arm | Accuracy | Overstay rate | Premature rate | Coverage |")
            print("|---|---:|---:|---:|---:|")
            for arm in arms:
                choices = arm_choices(arm)
                c = sum(correct(cid, ch) for _, cid, ch in choices)
                stay = [ch for _, cid, ch in choices if by_id[cid]["reference"] == "true"]
                prem = [ch for _, cid, ch in choices if by_id[cid]["reference"] == "false"]
                stay_n = sum(1 for ch in stay if ch == "false")
                prem_n = sum(1 for ch in prem if ch == "true")
                acc = (f"{c/len(choices):.0%}" + _accuracy_interval(choices, by_id, correct)) if choices else "--"
                sr = f"{stay_n}/{len(stay)}" if stay else "--"
                pr = f"{prem_n}/{len(prem)}" if prem else "--"
                print(f"| {arm} | {acc} | {sr} | {pr} | {len(choices)}/{len(dp_rows)} |")
        print()
    return 0


def freeze(args):
    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    if not rows:
        print(f"no episode bundles under {corpus}/episodes", file=sys.stderr)
        return 1
    manifest = corpus / "manifest.jsonl"
    pop = corpus / "population.json"
    cases = corpus / "cases.jsonl"
    for path in (manifest, pop, cases):
        if path.exists():
            print(f"{path} exists; freeze is create-exclusive. Remove it to re-freeze.", file=sys.stderr)
            return 1
    with manifest.open("x") as f:
        for r in rows:
            f.write(json.dumps({k: r[k] for k in
                   ("case_id", "dp", "episode", "task_id", "reference", "scored", "card_sha256")},
                   sort_keys=True) + "\n")
    with cases.open("x") as f:
        for r in rows:
            f.write(json.dumps({"case_id": r["case_id"], "dp": r["dp"], "card": r["card"]},
                               sort_keys=True) + "\n")
    info = population(rows)
    info["manifest_sha256"] = manifest_hash(rows)
    pop.write_text(json.dumps(info, indent=2) + "\n")
    print(f"froze {len(rows)} instances from {len(info['episodes'])} episode(s)")
    print(f"  manifest_sha256 {info['manifest_sha256']}")
    for dp, d in info["by_dp"].items():
        print(f"  {dp}: {d['instances']} instances, {d['scored']} scored, refs {d['reference_counts']}")
    return 0


def verify(args):
    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    recorded = json.loads((corpus / "population.json").read_text())["manifest_sha256"]
    recomputed = manifest_hash(rows)
    if recomputed != recorded:
        print(f"manifest hash differs: recorded {recorded}, recomputed {recomputed}", file=sys.stderr)
        return 1
    print(f"verified: {len(rows)} instances re-derived, manifest hash matches ({recomputed})")
    return 0


def status(args):
    """Collection progress. Safe to run mid-collection; reports what exists, not what is graded."""
    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    info = population(rows)
    print(f"episodes: {len(info['episodes'])}  instances: {info['instances']}")
    for dp, d in info["by_dp"].items():
        print(f"  {dp}: {d['instances']} instances ({d['scored']} scored)")
    return 0


def report(args):
    """Placeholder until collection exists: summarise the oracle references available to score against."""
    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    info = population(rows)
    print(f"# Harness-evaluation corpus\n")
    print(f"{info['instances']} decision instances from {len(info['episodes'])} episode(s).\n")
    for dp, d in info["by_dp"].items():
        print(f"- {dp}: {d['instances']} instances, {d['scored']} with an oracle reference "
              f"({d['reference_counts']}), {d['unscored']} indeterminate.")
    print("\nService collection and scoring are added once the corpus is frozen and collected.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name, fn in (("freeze", freeze), ("verify", verify), ("status", status),
                     ("collect", collect), ("score", score), ("report", report)):
        sp = sub.add_parser(name)
        sp.add_argument("--corpus", default=str(DEFAULT_CORPUS))
        sp.set_defaults(func=fn)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
