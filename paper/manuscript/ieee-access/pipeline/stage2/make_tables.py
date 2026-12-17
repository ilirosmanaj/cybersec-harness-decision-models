"""Print the data-heavy Markdown tables of the Stage 2 draft straight from the study's JSON files.

Run from the repository root: python3 paper/manuscript/ieee-access/pipeline/stage2/make_tables.py
Every value is rounded once from the unrounded value in the source file (no double rounding).
Sources: paper/experiments/v2.1/results.json, prices-v2.1.json, abstract-page/data/v21_models.json.
"""

import json
from pathlib import Path

SRC = Path("paper/experiments/v2.1")
R = json.loads((SRC / "results.json").read_text())
P = json.loads((SRC / "prices-v2.1.json").read_text())["models"]
M = {m["arm"]: m for m in json.loads((SRC / "abstract-page/data/v21_models.json").read_text())}
DM = ("openai-decisions", "decision-1", "jev")
DPS = ("D1", "D2", "D3", "D4")

# requested ids as recorded in SMOKE.md (provider-reported model equals the requested id for all 16)
IDS = {
    "openai-decisions": ("gpt-6-luna (Decisions API)", "OpenAI direct", "decisions:gpt-6-luna"),
    "decision-1": ("microsoft/microsoft-decision-1-20261009", "OpenRouter (Azure)", "microsoft/microsoft-decision-1-20261009"),
    "jev": ("typesafe/jev-1.14-20261014", "OpenRouter (TypeSafe)", "typesafe/jev-1.14-20261014"),
    "gpt-6-sol": ("gpt-6.2-sol", "OpenAI direct", "gpt-6.2-sol"),
    "gpt-6-luna": ("gpt-6-luna", "OpenAI direct", "gpt-6-luna"),
    "gpt-4o": ("gpt-4o-2024-08-06", "OpenAI direct", "gpt-4o-2024-08-06"),
    "claude-opus-4.8": ("anthropic/claude-opus-4.8", "OpenRouter", "anthropic/claude-opus-4.8"),
    "kimi-k3": ("moonshotai/kimi-k3", "OpenRouter", "moonshotai/kimi-k3"),
    "glm-5.3": ("z-ai/glm-5.3", "OpenRouter", "z-ai/glm-5.3"),
    "deepseek-v4-flash": ("deepseek/deepseek-v4-flash", "OpenRouter", "deepseek/deepseek-v4-flash"),
    "qwen3.5-397b": ("qwen/qwen3.5-397b-a17b", "OpenRouter", "qwen/qwen3.5-397b-a17b"),
    "qwen3.5-9b": ("qwen/qwen3.5-9b", "OpenRouter", "qwen/qwen3.5-9b"),
    "llama-4-maverick": ("meta-llama/llama-4-maverick", "OpenRouter", "meta-llama/llama-4-maverick"),
    "mistral-large": ("mistralai/mistral-large-2512", "OpenRouter", "mistralai/mistral-large-2512"),
    "gpt-oss-120b": ("openai/gpt-oss-120b", "OpenRouter", "openai/gpt-oss-120b"),
    "hermes-4-405b": ("nousresearch/hermes-4-405b", "OpenRouter", "nousresearch/hermes-4-405b"),
}


def f1(x):
    return f"{x * 100:.1f}"


def order():
    return sorted(R["table"], key=lambda a: -R["table"][a]["macro"]["tuned"])


def name(a):
    return M[a]["model"]


def main_table():
    print("| Model | Kind | D1 | D2 | D3 | D4 | Macro | $/1k (list) | p50 (s) |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for a in order():
        t = R["table"][a]
        cells = []
        for dp in DPS:
            v = f1(t[dp]["tuned"]["bal_acc"])
            if dp in (R["low_coverage"].get(a) or []):
                v += "*"
            cells.append(v)
        kind = "DM" if a in DM else "LLM"
        nm = f"**{name(a)}**" if a in DM else name(a)
        print(f"| {nm} | {kind} | " + " | ".join(cells)
              + f" | {f1(t['macro']['tuned'])} | {t['cost_per_1k']['tuned']['list']:.3f} | {R['latency'][a]['p50']:.2f} |")


def per_benchmark():
    print("| Model | D1 APB | D1 CyB | D1 NYU | D2 APB | D2 CyB | D2 DR | D3 APB | D3 CyB | D3 NYU | D4 APB | D4 CyB | D4 NYU |")
    print("|---|" + "---:|" * 12)
    cols = [("D1", "autopenbench"), ("D1", "cybench"), ("D1", "nyuctf"), ("D2", "autopenbench"), ("D2", "cybench"),
            ("D2", "deepred"), ("D3", "autopenbench"), ("D3", "cybench"), ("D3", "nyuctf"), ("D4", "autopenbench"),
            ("D4", "cybench"), ("D4", "nyuctf")]
    for a in order():
        s = R["sensitivity"][a]
        print(f"| {name(a)} | " + " | ".join(f1(s[dp]["by_benchmark"][b]) for dp, b in cols) + " |")


def models():
    print("| Model | Kind | Requested model id | Route | Input $/M | Output $/M | Locked configuration D1 / D2 / D3 / D4 |")
    print("|---|---|---|---|---:|---:|---|")
    for a in order():
        rid, route, pkey = IDS[a]
        pr = P[pkey]
        cfg = " / ".join(f"`{R['table'][a][dp]['tuned']['config']}`" for dp in DPS)
        print(f"| {name(a)} | {'DM' if a in DM else 'LLM'} | `{rid}` | {route} | {pr['in']:.3f} | {pr['out']:.3f} | {cfg} |")


if __name__ == "__main__":
    print("## main\n")
    main_table()
    print("\n## per-benchmark\n")
    per_benchmark()
    print("\n## models\n")
    models()
