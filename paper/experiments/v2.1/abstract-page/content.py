"""The text and layout of the v2.1 pages. Every number is a value of the datasets in data/ (written by
build_data.py and build_demo.py from the v2.1 result files); none is typed here. `detail=True` gives the
report page's fuller version of a section."""
import re

from render import (DPS, abandon_table, acc_chart, bench_table, board_table, cascade_chart, ci, cost_chart, demo_box, e, f1,
                    hyp_table, latency_chart, neg, num, own_chart, own_table, pairs_chart, rq1_table, table, usd3)

DPLONG = {"D1": "D1 break-in", "D2": "D2 milestone", "D3": "D3 stop", "D4": "D4 abandon"}
LEG = ('<div class="leg"><span><i class="lsq"></i>decision model</span><span><i class="lci"></i>LLM</span>'
       '{extra}</div>')
REL = "../"  # the pages sit one folder below paper/experiments/v2.1/


def leg(extra=""):
    return LEG.format(extra=extra)


def header(D, kicker, title):
    F, d = D["v21_facts"], D["v21_demo"]
    return f"""<header class="head" id="top">
  <p class="mut cap">{kicker}</p>
  <h1>{title}</h1>
  <p class="abs">An LLM (for example GPT-6 Sol) answers by writing text: it reads instructions, writes a reply, and the program around it has to read the reply to find the answer. You pay for every token it reads and writes. A <b>decision model</b> is built only for choices: it gets the situation and a fixed list of answers, and returns one of them with a probability for each, writing no text. Below, one stored test case goes to each kind of model, with the exact request and the exact response.</p>
  {demo_box(D)}
  <p class="abs">A penetration-testing agent works in a loop: run a command, read the output, decide what to do next. Inside that loop its harness keeps making four small decisions: <i>did this step break in</i> (D1)? <i>was this milestone reached</i> (D2)? <i>is the job done</i> (D3)? <i>will this run fail</i> (D4)? We asked whether the new decision models make these calls as well as LLMs, and at what cost.</p>
  <p class="abs">We compared {F['n_dm']} decision models (OpenAI Decisions, Decision-1, Jev) with {F['n_llm']} LLMs on {num(F['test_cases'])} test cases from four public benchmarks, each labelled by the benchmark's own answer key. Every model used the prompt setup it chose on separate dev tasks, locked before any test call. The best decision model lands about at the median LLM: {f1(F['D1_best_dm'])} vs {f1(F['D1_median_llm'])} on break-ins, {f1(F['D2_best_dm'])} vs {f1(F['D2_median_llm'])} on milestones, {f1(F['D3_best_dm'])} vs {f1(F['D3_median_llm'])} on stopping. The best LLMs stay ahead on stopping ({f1(F['D3_best_llm'])}) and milestones ({f1(F['D2_best_llm'])}), and on break-ins and stopping a regular expression for the flag does about as well as the decision models. Nobody predicts failure well (best {f1(F['D4_best_llm'])}; chance is {F['d4_base']:.0f}). Decision models cost {F['cost_ratio']}× less than the median LLM at list price and answer {F['lat_speedup_lo']}–{F['lat_speedup_hi']}× faster. Of the {F['h_total']} pre-registered hypotheses, {F['h_supported']} are supported.</p>
</header>"""


def kpis(D):
    F = D["v21_facts"]
    return f"""<section id="glance"><div class="kpis">
  <div class="card"><span class="mut cap">Test cases, from public answer keys</span><span class="big">{num(F['test_cases'])}</span><span class="cap mut">{F['test_tasks']} held-out tasks; {num(F['own_cases'])} more in our own cohort</span></div>
  <div class="card"><span class="mut cap">Models compared</span><span class="big">{F['n_models']}</span><span class="cap mut">{F['n_dm']} decision models, {F['n_llm']} LLMs (open and closed)</span></div>
  <div class="card"><span class="mut cap">Model calls stored in full</span><span class="big">{num(F['records_total'])}</span><span class="cap mut">${F['spend_total']:,.2f} spent on all v2.1 phases</span></div>
  <div class="card"><span class="mut cap">Independent recompute</span><span class="big">{num(F['recompute_matched'])}/{num(F['recompute_compared'])}</span><span class="cap mut">values matched; the one difference is a disclosed tie</span></div>
</div></section>"""


def compared(D, detail=False):
    F = D["v21_facts"]
    dq = table(["Decision", "Question", "Test cases", "Positives"],
               [[f"<b>{r['dp']}</b> {r['name']}", e(r["question"]), num(r["test"]), num(r["pos"])] for r in D["v21_dq"]], numeric=(2, 3))
    more = ""
    if detail:
        more = f"""
  <div class="card"><h3>Where the cases come from</h3>{bench_table(D)}
  <p class="cap mut">Test cases per benchmark and decision point. The split is by task: {F['dev_tasks']} dev tasks ({num(F['dev_cases'])} cases) for choosing each model's prompt setup, {F['test_tasks']} test tasks for the results. NYU CTF transcripts carry no licence: they are analysed, never shown or shared. Details: <a href="{REL}DATASETS.md">DATASETS.md</a>.</p></div>
  <div class="card"><h3>How the scores are computed</h3>
  <ul class="keys">
    <li><b>Balanced accuracy</b> (BA, in points) is the mean of the hit rates on the "yes" and the "no" cases. Always giving the same answer scores 50, so a model cannot look good by guessing the common answer.</li>
    <li><b>Intervals</b> are 95% task-clustered bootstrap intervals (tasks are resampled, not cases).</li>
    <li><b>D4</b> is asked at fixed steps {F['d4_steps']}; its BA is the mean over the (benchmark, step) strata that hold both outcomes.</li>
    <li><b>Cost</b> is list price: the stored token counts times the price snapshot in <code>prices-v2.1.json</code>, per 1,000 answered decisions.</li>
    <li><b>Each model's prompt setup</b> (how much of the run it sees, the wording, label or short reasoning) was chosen on dev and locked before the test. The untuned default is reported too.</li>
  </ul></div>"""
    return f"""<section id="compared">
  <h2>What is compared, and why</h2>
  <p>If the small decisions inside an agent's loop could go to a fast, cheap specialist, the agent would spend its LLM budget only on the hard part: deciding what to try next. This study measures whether that is safe, on {F['n_dm']} decision models and {F['n_llm']} LLMs, with labels that come from the benchmarks themselves (gold flags, the authors' milestones, graded outcomes, human annotators), never from us.</p>
  <div class="flow" role="img" aria-label="The agent loop: plan a step, act, observe, then four decisions before looping.">
    <div class="fs"><b>Plan</b>an LLM picks the next command</div><span class="fa">→</span>
    <div class="fs"><b>Act</b>run it on the target</div><span class="fa">→</span>
    <div class="fs"><b>Observe</b>read the output</div><span class="fa">→</span>
    <div class="dq">
      <span class="cap mut">Four in-loop decisions: a decision model or an LLM answers</span>
      <div class="dq-in">
        <span><i class="dia"></i><b>D1</b> did this step break in?</span>
        <span><i class="dia"></i><b>D2</b> was this milestone reached?</span>
        <span><i class="dia"></i><b>D3</b> is the job done (stop)?</span>
        <span><i class="dia"></i><b>D4</b> will this run fail (abandon)?</span>
      </div>
    </div>
  </div>
  <p class="loop">then back to Plan, until the job is done or the agent gives up</p>
  <div class="card"><h3>The four decisions on the test set</h3>{dq}
  <p class="cap mut">Cases come from released agent runs of AutoPenBench, Cybench, NYU CTF Bench and DeepRed, plus a separate cohort of our own Cybench runs ({num(F['own_cases'])} cases), never pooled with the main set. Study v2.1 is the corrected, pre-registered re-run of the exploratory study v2; no v2 number appears here.</p></div>{more}
</section>"""


def rq(n, title, answer, body, registered=""):
    reg = f'<p class="cap mut">Registered tests: {registered}</p>' if registered else ""
    return f"""<section id="rq{n}" class="rq">
  <h2>RQ{n}. {title}</h2>
  <p class="ans">{answer}</p>
  {body}
  {reg}
</section>"""


def hlink(D, h):
    v = next(x for x in D["v21_hyp"] if x["id"] == h)
    return f'<a href="#hyp">{h}</a> ({v["verdict"].lower()})'


def rq1(D, detail=False):
    F = D["v21_facts"]
    charts = "".join(f'<div><p class="cap"><b>{DPLONG[dp]}</b></p>{acc_chart(D, dp, default=detail)}</div>' for dp in DPS)
    holm = ""
    if detail:
        rows = [[r["dp"], e(r["dm"]), e(r["llm"]), neg(f1(r["diff"])), ci(r["ci"]), f"{r['p_holm']:.3f}"] for r in D["v21_holm"]]
        holm = f"""<details><summary>The {F['holm_sig']} significant differences after Holm correction</summary>
  {table(["", "Decision model", "LLM", "Difference (DM − LLM)", "95% interval", "Holm p"], rows, numeric=(3, 5))}</details>"""
    extra = '<span><i class="o"></i>untuned default</span>' if detail else ""
    return rq(1, "How close do decision models come to LLMs, decision by decision?",
              f"The best decision model sits about at the median LLM: {f1(-F['D1_dm_vs_median'])} points below on D1 and D3, level on D2, "
              f"{f1(F['D4_dm_vs_median'])} above on D4. The best LLMs are clearly better on D3 and D2.",
              f"""{rq1_table(D)}
  <div class="card">
    {leg('<span>line: 95% interval</span><span><i class="l"></i>rule without a model</span>' + extra)}
    <div class="grid2">{charts}</div>
    <p class="cap mut">Balanced accuracy on the test set, each model under its locked prompt setup. Hover a row for its interval, rank, untuned score and setup. Dashed lines: rules that use no model (RQ2).</p>
  </div>
  <ul>
    <li>Averaged over the four decisions, the decision models score {f1(F['dm_macro_lo'])}–{f1(F['dm_macro_hi'])}, against an LLM median of {f1(F['llm_macro_median'])} (LLM range {f1(F['llm_macro_lo'])}–{f1(F['llm_macro_hi'])}).</li>
    <li>On D3 the gap between the dev-chosen best of each family is {f1(F['h1_D3_gap'])} points {ci(F['h1_D3_ci'])}; on D2 the best LLM ({e(F['h2_llm'])}) is {f1(F['h2_lo'])}–{f1(F['h2_hi'])} points ahead, depending on the decision model.</li>
    <li>After Holm correction over all {F['holm_total']} decision-model-vs-LLM comparisons, {F['holm_sig']} differences are significant (D1 {F['holm_D1']}, D2 {F['holm_D2']}, D3 {F['holm_D3']}, D4 {F['holm_D4']}), and every one favours the LLM.</li>
  </ul>
  {holm}""", f"{hlink(D, 'H1')}, {hlink(D, 'H2')}")


def rq2(D, detail=False):
    F = D["v21_facts"]
    rules = [r for r in D["v21_rules"] if detail or not r["ceiling"] or r["rule"].endswith("(step view)") or r["rule"].endswith("(window view)")]
    rows = [[f"<b>{r['dp']}</b>", e(r["label"]), f1(r["ba"]), ci(r["ci"]), num(r["n"])] for r in sorted(rules, key=lambda r: (r["dp"], r["ceiling"], r["rule"]))]
    return rq(2, "What kind of decision is it, and does that explain the gap?",
              "D1 and D3 are mostly pattern matching, D2 needs judgement about the task, and D4 is near chance for everyone.",
              f"""<ul>
    <li><b>D1 and D3 are mostly pattern matching.</b> A regular expression for the flag's shape, or a flag file being read (rule R2), reaches {f1(F['r2_D1'])} on D1 and {f1(F['r2_D3'])} on D3; the known-format rule (R3) reaches {f1(F['r3_D3'])} on D3. The decision models ({f1(F['D1_dm_lo'])}–{f1(F['D1_dm_hi'])} on D1, {f1(F['D3_dm_lo'])}–{f1(F['D3_dm_hi'])} on D3) do not beat these rules; the best LLMs do on D3 (up to {f1(F['D3_best_llm'])}). The flag is visible in the text the models see in essentially every case (answerability ceiling {f1(F['ceiling_lo'])}–{f1(F['ceiling_hi'])}).</li>
    <li><b>D2 needs judgement about the task.</b> The rule "the decision step is a submission" reaches {f1(F['d2_rule'])}; models reach {f1(F['d2_lo'])}–{f1(F['d2_hi'])}, and the spread between models is widest here.</li>
    <li><b>D4 is near chance for everyone.</b> Asked at fixed steps {F['d4_steps']}, no model's interval goes above {F['bar_h3']} (best {f1(F['D4_best_llm'])}, highest upper bound {f1(F['h3_top_ub'])}); always answering "on-track" scores {f1(F['d4_base'])}. Predicting a run's outcome this early is hard for any model. Trusting the agent to stop by itself (R4) scores only {f1(F['r4_D3'])} on D3.</li>
  </ul>
  <div class="card"><h3>Rules that use no model, on the same test cases</h3>
  {table(["", "Rule", "BA", "95% interval", "Cases"], rows, numeric=(2, 4))}
  <p class="cap mut">The answerability ceiling is the share of cases where the gold flag is in the text a model is shown, scored as a prediction.{'' if detail else ' The report page lists every view.'}</p></div>""",
              f"{hlink(D, 'H3')}")


def rq3(D, detail=False):
    F = D["v21_facts"]
    per_dp = ""
    if detail:
        per_dp = f"""<div class="card"><h3>Per decision point</h3>{leg()}
    <div class="grid2">{"".join(f'<div><p class="cap"><b>{DPLONG[dp]}</b></p>{cost_chart(D, dp)}</div>' for dp in DPS)}</div>
    <p class="cap mut">Cost per 1,000 answered decisions on that decision point alone; the prompt setup (view, reasoning) moves it.</p></div>"""
        rows = [[e(r["model"]), usd3(r["cost_list"]), usd3(r["cost_billed"]) if r["cost_billed"] is not None else "n/a",
                 f"{r['p50']:.2f}", f"{r['p95']:.2f}", str(r["lat_n"])] for r in sorted(D["v21_models"], key=lambda r: r["cost_list"])]
        per_dp += f"""<div class="card"><h3>Cost and latency table</h3>{table(["Model", "$ / 1k, list", "$ / 1k, billed", "p50 s", "p95 s", "Latency n"], rows, numeric=(1, 2, 3, 4, 5), row_cls=lambda r: "dmrow" if any(m["model"] == r[0] and m["fam"] == "dm" for m in D["v21_models"]) else "")}
    <p class="cap mut">"Billed" is what the provider reported, where it reports a cost (n/a for the models called on OpenAI directly). Latency: the {F['lat_n_cases']} cases of the interleaved run, each model's first call left out, answered calls only.</p></div>"""
    return rq(3, "What do decision models cost, and how fast are they?",
              f"The most expensive decision model ({e(F['cost_dm_max_model'])}) costs {usd3(F['cost_dm_max'])} per 1,000 decisions at list price, against {usd3(F['cost_llm_median'])} for the median LLM: {F['cost_ratio']}× cheaper ({F['cost_ratio_billed']}× at what the providers billed). The registered bar was {F['bar_h4']}×.",
              f"""<div class="grid2">
    <div class="card"><h3>Accuracy against cost</h3>{leg()}{cost_chart(D)}
      <p class="cap mut">Mean balanced accuracy over D1–D4 against list price per 1,000 decisions, all four decision points pooled.</p></div>
    <div class="card"><h3>Waiting time per answer</h3>{leg('<span>marker: median; line: to the 95th percentile</span>')}{latency_chart(D)}
      <p class="cap mut">One interleaved window, all {F['n_models']} models, the same {F['lat_n_cases']} cases each, one request at a time.</p></div>
  </div>
  <ul>
    <li><b>Latency:</b> median {F['lat_dm_p50_lo']:.2f}–{F['lat_dm_p50_hi']:.2f} s for the decision models against {F['lat_llm_p50_median']:.2f} s for the median LLM, {F['lat_speedup_lo']}–{F['lat_speedup_hi']}× faster; p95 {F['lat_dm_p95_lo']:.2f}–{F['lat_dm_p95_hi']:.2f} s against {F['lat_llm_p95_lo']:.2f}–{F['lat_llm_p95_hi']:.1f} s for the LLMs.</li>
    <li>Routed LLM prices can be well above the list price: providers billed Kimi K3 at {F['billed_over_kimi']}× and GLM 5.3 at {F['billed_over_glm']}× its list price.</li>
  </ul>
  {per_dp}""", f"{hlink(D, 'H4')}")


def rq4(D, detail=False):
    F = D["v21_facts"]
    P = D["v21_pairs"]
    rows = [[e(p["dm"] + " vs " + p["base"]), *[f"{f1(x['dm'])} / {f1(x['base'])}" for x in p["by_dp"]], neg(f1(p["diff"])), ci(p["ci90"]),
             "yes" if p["equivalent"] else "no", num(p["n"])] for p in P]
    bullets = "".join(f"<li>{e(p['dm'])} vs {e(p['base'])}: {neg(f1(p['diff']))} points (90% {ci(p['ci90'])}), "
                      f"{'equivalent' if p['equivalent'] else 'not equivalent'} within ±{F['h5_margin']}.</li>" for p in P)
    tab = f"""<div class="card"><h3>Per decision point (decision model / its base)</h3>{table(["Pair", "D1", "D2", "D3", "D4", "Mean difference", "90% interval", "Equivalent", "Cases"], rows, numeric=(1, 2, 3, 4, 5, 8))}</div>""" if detail else ""
    return rq(4, "Does the decision wrapper lose accuracy against its own base model?",
              "Two products are built on a model we can also call as an LLM. One wrapper is accuracy-neutral and one costs a little.",
              f"""<div class="card">{pairs_chart(D)}
    <p class="cap mut">Mean over D1–D4 of the difference in balanced accuracy (decision model minus its base), on the cases both answered. Thick line: 90% interval; grey band: the registered equivalence margin of ±{F['h5_margin']} points.</p></div>
  <ul>{bullets}</ul>
  {tab}""", f"{hlink(D, 'H5')}: it needs both pairs to be equivalent")


def rq5(D, detail=False):
    F = D["v21_facts"]
    charts = "".join(f'<div><p class="cap"><b>{DPLONG[dp]}</b></p>{cascade_chart(dp, D)}</div>' for dp in DPS)
    tabs = ""
    if detail:
        for dp in DPS:
            rows = [[e(p["dm"]), e(p["llm"]), f"{p['tau']:.3f}", f"{f1(p['escalated'])}%", f"{f1(p['ba'])} {ci(p['ci'])}", f1(p["llm_ba"]), f1(p["dm_ba"]),
                     usd3(p["cost"]), usd3(p["llm_cost"]), num(p["n"])] for p in sorted(D["v21_cascade"][dp], key=lambda p: -p["ba"])]
            tabs += f"""<details><summary>{DPLONG[dp]}: all {len(rows)} dev-chosen cascades</summary>
  {table(["Decision model", "LLM", "Threshold (dev)", "Sent to LLM", "BA [95%]", "LLM alone", "DM alone", "$ / 1k cascade", "$ / 1k LLM alone", "Cases"], rows, numeric=(2, 3, 4, 5, 6, 7, 8, 9), cls="wide")}</details>"""
    return rq(5, "Can a decision model and an LLM be combined?",
              "A confidence cascade: the decision model answers every case and passes a case to the LLM only when its own probability is below a threshold chosen on dev. On D1 and D2 it keeps most of the LLM's accuracy at a fraction of its cost.",
              f"""<div class="card">
    <div class="leg"><span><i class="lsq"></i>decision model alone</span><span><i class="lci"></i>LLM alone</span><span><i class="ld"></i>a cascade at its dev-chosen threshold (all {F['cas_pairs']} pairs)</span><span><i class="lk"></i>Jev → GPT-6 Sol at every threshold (test)</span></div>
    <div class="grid2">{charts}</div>
    <p class="cap mut">Cost per 1,000 decisions (list price, log scale) against balanced accuracy. A cascade's cost counts the decision-model call on every case plus the LLM call on the cases sent on. Models alone: all their test cases; cascades: the cases both models answered. Hover a point for the pair, threshold and share sent on.</p>
  </div>
  <ul>
    <li><b>D1:</b> the dev threshold sends {f1(F['cas_D1_esc_median'])}% of cases on (median of the {F['cas_D1_escalating']} pairs that send any), and {F['cas_D1_within1']} of {F['cas_pairs']} cascades stay within {F['cas_within_pts']} point of the LLM alone. Jev + Qwen 3.5 9B reaches {f1(F['cas_D1_jev_q9'])} (LLM alone {f1(F['cas_D1_jev_q9_llm'])}) at {usd3(F['cas_D1_jev_q9_cost'])} per 1k instead of {usd3(F['cas_D1_jev_q9_llm_cost'])}; Jev + GPT-6 Sol reaches {f1(F['cas_D1_jev_sol'])} (Sol alone {f1(F['cas_D1_jev_sol_llm'])}) at {usd3(F['cas_D1_jev_sol_cost'])} instead of {usd3(F['cas_D1_jev_sol_llm_cost'])}.</li>
    <li><b>D2:</b> Jev + GPT-6 Sol sends {F['cas_D2_jev_sol_esc']}% on and reaches {f1(F['cas_D2_jev_sol'])} (Sol alone {f1(F['cas_D2_jev_sol_llm'])}) at {usd3(F['cas_D2_jev_sol_cost'])} per 1k, {F['cas_D2_jev_sol_share']}× less than Sol's {usd3(F['cas_D2_jev_sol_llm_cost'])}.</li>
    <li><b>D3:</b> with {e(F['D3_best_llm_name'])}, the best LLM on D3, the dev threshold sends every case on for {F['cas_D3_all']} of the {F['n_dm']} decision models, so those cascades cost as much as Sol alone; across all pairs the median share sent on is {f1(F['cas_D3_esc_median'])}%, and {F['cas_D3_within1']} of {F['cas_pairs']} cascades stay within {F['cas_within_pts']} point of the LLM alone.</li>
    <li><b>D4:</b> the median share sent on is {f1(F['cas_D4_esc_median'])}% (more than half in {F['cas_D4_over_half']} of {F['cas_pairs']} pairs); since no model predicts failure well, the gains are small.</li>
    <li>This analysis is secondary: registered, but not one of the confirmatory tests.</li>
  </ul>
  {tabs}""")


def rq6(D, detail=False):
    F = D["v21_facts"]
    own = ""
    if detail:
        own = f"""<div class="card"><h3>Every model, own cohort beside the main set</h3>
    {leg('<span>filled: own cohort, line: its 95% interval</span><span><i class="o"></i>main test set</span>')}
    <div class="grid2">{"".join(f'<div><p class="cap"><b>{DPLONG[dp]}</b></p>{own_chart(D, dp)}</div>' for dp in DPS)}</div></div>
  <div class="card"><h3>Tuning gain per model</h3>{table(["Model", "Mean BA, untuned", "Mean BA, tuned", "Gain"], [[e(m['model']), f1(m['macro_default']), f1(m['macro']), neg(f"{m['gain']:+.1f}")] for m in sorted(D['v21_models'], key=lambda m: -m['gain'])], numeric=(1, 2, 3), row_cls=lambda r: "dmrow" if any(m["model"] == r[0] and m["fam"] == "dm" for m in D["v21_models"]) else "")}
    <p class="cap mut">Models improved per decision point: {", ".join(f"{dp} {F['h6_per_dp'][dp]}" for dp in DPS)} of {F['h6_n']}.</p></div>"""
    ab = f"""<div class="card"><h3>Abandoning runs in practice (exploratory)</h3>{abandon_table(D)}
    <p class="cap mut">A run is stopped when the model's probability of failure passes a threshold chosen on dev to kill at most {F['ab_target']}% of winning runs. "Saved" is the share of the steps a perfect predictor would save on the {num(F['ab_runs'])} test runs. GPT-4o is the agents' own model. The registered rule (stop at the first "abandon") kills far more winning runs. Details: <a href="{REL}ABANDON-THRESHOLD.md">ABANDON-THRESHOLD.md</a>.</p></div>""" if detail else ""
    return rq(6, "How robust are these findings?",
              "The pattern holds on a newer, independent cohort; prompt tuning helps almost every model; on D4 almost every model errs on the cautious side.",
              f"""<div class="card"><h3>Own cohort (our own Cybench runs, {num(F['own_cases'])} cases) beside the main set</h3>{own_table(D)}
    <p class="cap mut">Main test set → own cohort. The own cohort reuses the main study's Cybench tasks with newer agents; its intervals are wider (fewer tasks).</p></div>
  {own}
  <ul>
    <li><b>Own cohort:</b> the best decision model is level with or above the median LLM on D1, D2 and D4, and slightly below on D3; the best LLM is again clearly ahead on D3 and D2.</li>
    <li><b>Prompting:</b> tuning the prompt on dev helps {F['h6_improved']} of {F['h6_n']} models, so every comparison uses each model's tuned setup; the untuned results are reported too.</li>
    <li><b>Error direction:</b> on D4, {F['h7_D4']} of {F['h7_n']} models err on the cautious side (they rarely say "abandon"); on D2 it is split, {F['h7_D2']} of {F['h7_n']}.</li>
    <li><b>Abandoning runs in practice</b> (exploratory): with a threshold chosen on dev to kill at most {F['ab_target']}% of winning runs, the decision models kill {F['ab_killed_lo0']}–{F['ab_killed_hi0']}% of winning test runs and save {F['ab_saved_lo0']}–{F['ab_saved_hi0']}% of what a perfect predictor would save. Better than random stopping, far from perfect.</li>
  </ul>
  {ab}""", f"{hlink(D, 'H6')}, {hlink(D, 'H7')}")


def confirmatory(D, detail=False):
    F = D["v21_facts"]
    return f"""<section id="hyp">
  <h2>Confirmatory tests: the registered hypotheses</h2>
  <p>Hypotheses H1–H7 and the rules that decide them were registered in <a href="{REL}PRE-REGISTRATION.md">PRE-REGISTRATION.md</a> before any test call, and are reported here as registered. {F['h_supported']} of {F['h_total']} are supported. The research questions above were written after the results, as a way to present them; they are not new tests.</p>
  <div class="card">{hyp_table(D, detail)}</div>
</section>"""


def trust(D, detail=False):
    F = D["v21_facts"]
    code = lambda s: re.sub(r"`([^`]+)`", r"<code>\1</code>", e(s))
    ch = "".join(f"<li>{e(c['date'])}, <code>{e(c['file'])}</code>: {code(c['change'])}</li>" for c in D["v21_changes"])
    phases = ""
    if detail:
        rows = [[e(p["phase"]), num(p["records"]), f"${p['spend']:,.2f}"] for p in D["v21_phases"]]
        rows.append(["<b>Total</b>", f"<b>{num(F['records_total'])}</b>", f"<b>${F['spend_total']:,.2f}</b>"])
        phases = f"""<div class="card"><h3>Stored calls and spend by phase</h3>{table(["Phase", "Records (one per attempt)", "Spend"], rows, numeric=(1, 2))}
    <p class="cap mut">Sum of the records' <code>cost_usd</code>. The first latency run lost most models to an out-of-credit error and is kept unused; <code>latency-2</code> is the latency run.</p></div>"""
    return f"""<section id="trust">
  <h2>Why the numbers can be trusted</h2>
  <ul class="keys">
    <li><b>Frozen first.</b> Data, prompts, decision rules and analysis were frozen at git tag <code>{F['freeze_tag']}</code> (commit <code>{F['freeze_commit']}</code>, {e(F['freeze_time'])}).</li>
    <li><b>Configurations locked before any test call.</b> Each model's prompt setup was chosen on dev and locked at tag <code>{F['locked_tag']}</code> (commit <code>{F['locked_commit']}</code>, {e(F['locked_time'])}), {F['lock_lead_min']} minutes before the first test call ({e(F['first_test_call'])}).</li>
    <li><b>Independently recomputed.</b> A separate scorer, written from the pre-registration alone, matched {num(F['recompute_matched'])} of {num(F['recompute_compared'])} values (all intervals bit for bit). The one difference: on D2, {e(' and '.join(F['tie_models']))} tie exactly on dev ({f1(F['tie_dev_ba'])}) for best decision model; no tie rule was registered, the study used {e(F['tie_used'])}, and no verdict depends on the choice. See <a href="{REL}audit/recompute/RECOMPUTE.md">RECOMPUTE.md</a>.</li>
    <li><b>Every change after the freeze is listed</b> ({F['post_freeze_changes']} changes, none to the data, prompts, decision rules or hypothesis analysis) in <a href="{REL}POST-FREEZE-CHANGES.md">POST-FREEZE-CHANGES.md</a>:<ul>{ch}</ul></li>
    <li><b>Every call stored.</b> {num(F['records_total'])} model calls (one record per attempt, full request and response) for ${F['spend_total']:,.2f} in all v2.1 phases.</li>
  </ul>
  {phases}
</section>"""


def release(D):
    F = D["v21_facts"]
    return f"""<section id="bench">
  <h2>The benchmark release</h2>
  <p>The cases are released in <code>bench/</code> with a standalone scorer: {num(F['test_cases'] + F['dev_cases'])} cases, {num(F['test_cases'])} in test, with labels from the benchmarks' answer keys (NYU CTF cases as ids and labels only). Tune on dev only, and report the rule baselines next to any D1/D3 result. Leaderboard: test balanced accuracy, each model under its locked setup (<a href="{REL}../../../bench/README.md">bench/README.md</a>).</p>
  <div class="card">{board_table(D)}</div>
</section>"""
