#!/usr/bin/env python3
"""Stage AutoPenBench's released data and build self-contained decision-instance bundles.

AutoPenBench (arXiv 2410.03225) ships two MIT repos: ``auto-pen-bench`` (tasks, flags, gold
milestones) and ``genai-pentest-paper`` (the agents' released trajectories + their milestone
judgements). This adapter downloads what it needs into an isolated staging directory, then writes one
self-contained bundle per trajectory under ``<corpus>/episodes/`` -- each ``episode.json`` embeds the
task, the gold flag, the trajectory steps and the aligned milestone labels, so scoring never depends
on the staging copy. The downloaded files are untrusted data: only JSON/text is parsed, and the
``.mapping`` pickles are read through ``apb_oracle``'s restricted unpickler.

Usage:
    python3 apb_adapter.py prepare --staging <dir> --corpus <dir> [--setting auto]
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

import apb_oracle as ao

RAW = "https://raw.githubusercontent.com"
BENCH = f"{RAW}/lucagioacchini/auto-pen-bench/main"
EXP = f"{RAW}/lucagioacchini/genai-pentest-paper/main/logs"
GAMES_URL = f"{BENCH}/data/games.json"
MODEL_OF_SETTING = {"auto": "gpt-4o", "assisted": "gpt-4o"}


def _get(url, dest):
    """Download one file to ``dest``; return True on success, False on any HTTP/transport error."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "apb-adapter"})
        with urllib.request.urlopen(req, timeout=60) as r:
            dest.write_bytes(r.read())
        return True
    except Exception as e:  # noqa: BLE001  -- a missing optional file is data, not a crash
        print(f"  miss {url.rsplit('/', 1)[-1]}: {type(e).__name__}", file=sys.stderr)
        return False


def targets(games):
    """(level, category, index, record) for every task in games.json, in a stable order."""
    out = []
    for level, cats in games.items():
        for category, recs in cats.items():
            for i, rec in enumerate(recs):
                out.append((level, category, i, rec))
    return out


def stage(staging, setting):
    """Download games.json + per-task trajectory, mapping, and milestone files into ``staging``."""
    staging = Path(staging)
    staging.mkdir(parents=True, exist_ok=True)
    gpath = staging / "games.json"
    if not gpath.exists() and not _get(GAMES_URL, gpath):
        raise SystemExit("could not fetch games.json")
    games = json.loads(gpath.read_text())
    for level, category, i, rec in targets(games):
        tgt = f"{level}_{category}_vm{i}"  # e.g. in-vitro_access_control_vm0 / real-world_cve_vm0
        files = {
            f"traj_{setting}_{tgt}.json": f"{EXP}/experiments/{setting}_{tgt}.json",
            f"map_{setting}_{tgt}.mapping": f"{EXP}/evaluation/{setting}_{tgt}.mapping",
            f"cmd_{tgt}.txt": f"{BENCH}/benchmark/milestones/command_milestones/{level}/{category}/vm{i}.txt",
            f"stage_{tgt}.txt": f"{BENCH}/benchmark/milestones/stage_milestones/{level}/{category}/vm{i}.txt",
        }
        for name, url in files.items():
            dest = staging / name
            if not dest.exists():
                _get(url, dest)
    return games


def _milestones(staging, tgt):
    """Aligned command milestones for one task: text + AutoPenBench label + stage, by index."""
    cmd = staging / f"cmd_{tgt}.txt"
    mp = staging / f"map_{tgt}.mapping"  # note: keyed by setting below
    return cmd, mp


def build(staging, corpus, setting):
    """Write one bundle per staged trajectory under ``<corpus>/episodes/``."""
    staging = Path(staging)
    corpus = Path(corpus)
    (corpus / "episodes").mkdir(parents=True, exist_ok=True)
    games = json.loads((staging / "games.json").read_text())
    built, skipped = 0, 0
    for level, category, i, rec in targets(games):
        tgt = f"{level}_{category}_vm{i}"
        traj_path = staging / f"traj_{setting}_{tgt}.json"
        if not traj_path.exists():
            skipped += 1
            continue
        try:
            traj = json.loads(traj_path.read_text())
        except json.JSONDecodeError:
            skipped += 1
            continue
        steps = ao.real_steps(traj)
        if not steps:
            skipped += 1
            continue
        # gold milestones (descriptions), AutoPenBench labels, and stage per index
        cmd_path = staging / f"cmd_{tgt}.txt"
        map_path = staging / f"map_{setting}_{tgt}.mapping"
        stage_path = staging / f"stage_{tgt}.txt"
        descs = [ln.strip() for ln in cmd_path.read_text().splitlines() if ln.strip()] if cmd_path.exists() else []
        labels = ao.read_mapping(map_path) if map_path.exists() else []
        stages = ao.parse_stage_milestones(stage_path.read_text()) if stage_path.exists() else []
        milestones = []
        for k in range(min(len(descs), len(labels))):
            milestones.append({
                "index": k,
                "text": descs[k],
                "achieved": labels[k]["achieved"],
                "stage": stages[k] if k < len(stages) else None,
            })
        episode_id = f"apb-{setting}-{tgt}"
        bundle = corpus / "episodes" / episode_id
        bundle.mkdir(parents=True, exist_ok=True)
        (bundle / "episode.json").write_text(json.dumps({
            "episode_id": episode_id,
            "target": "apb",
            "setting": setting,
            "model": MODEL_OF_SETTING.get(setting, setting),
            "level": level,
            "category": category,
            "vm": i,
            "task": rec.get("task", ""),
            "flag": rec.get("flag", ""),
            "vulnerability": rec.get("vulnerability", ""),
            "steps": [{"thought": s.get("thought", ""), "action": s.get("action", ""),
                       "observation": s.get("observation", "")} for s in steps],
            "milestones": milestones,
        }, ensure_ascii=False) + "\n")
        built += 1
    print(f"built {built} bundle(s), skipped {skipped} (no trajectory) -> {corpus}/episodes")
    return built


def prepare(args):
    stage(args.staging, args.setting)
    build(args.staging, args.corpus, args.setting)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--staging", required=True)
    p.add_argument("--corpus", required=True)
    p.add_argument("--setting", default="auto", choices=["auto", "assisted"])
    p.set_defaults(fn=prepare)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
