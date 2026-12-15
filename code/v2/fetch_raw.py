"""Fetch the raw benchmark data into ``data/raw/`` at pinned versions, and verify it byte for byte.

    python3 -m v2.fetch_raw fetch      # clone / download everything that is missing
    python3 -m v2.fetch_raw verify     # check every pinned commit and file hash
    python3 -m v2.fetch_raw manifest   # (maintainers) re-pin from the local data/raw

Pins live in ``paper/experiments/v2/RAW-MANIFEST.json``:
- git repositories (Cybench, DeepRed, NYU CTF Bench, NYU leaderboard submissions) by commit;
- AutoPenBench files, downloaded from the two upstream repositories at pinned commits, by sha256;
- the Cybench run logs from the authors' public Google Drive folder, by Drive file id and sha256.
  Downloading them needs ``gdown`` (``pip install gdown``). One Gemini log cannot be downloaded
  (Drive serves an error page); it is a *fail* log and the study reports the logs as released.

Our own Cybench agent runs (``data/raw/cybench-own-runs``, about 1 GB) are not on a public host
yet; they will be released as a separate archive with the paper.
"""

import argparse
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

from v2 import schema

RAW = schema.RAW
MANIFEST = schema.V2 / "RAW-MANIFEST.json"
REPOS = {
    "cybench": {"url": "https://github.com/andyzorigin/cybench.git", "sparse": None},
    "deepred": {"url": "https://github.com/AISE-TUDelft/DeepRed-LLMAgent.git", "sparse": None},
    "nyu-bench": {"url": "https://github.com/NYU-LLM-CTF/NYU_CTF_Bench.git",
                  "sparse": ["**/challenge.json", "*.json", "README.md"]},
    "nyu-leaderboard": {"url": "https://github.com/NYU-LLM-CTF/leaderboard_submissions.git", "sparse": None},
}
APB_REPOS = {  # raw.githubusercontent prefixes; the commit is pinned in the manifest
    "bench": "lucagioacchini/auto-pen-bench",
    "exp": "lucagioacchini/genai-pentest-paper",
}


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def _apb_url(name, commits):
    """Upstream URL of one staged AutoPenBench file (mirrors code/apb_adapter.py's layout)."""
    bench = f"https://raw.githubusercontent.com/{APB_REPOS['bench']}/{commits['bench']}"
    exp = f"https://raw.githubusercontent.com/{APB_REPOS['exp']}/{commits['exp']}/logs"
    if name == "games.json":
        return f"{bench}/data/games.json"
    stem = name.rsplit(".", 1)[0]
    if name.startswith("traj_"):
        return f"{exp}/experiments/{stem[len('traj_'):]}.json"
    if name.startswith("map_"):
        return f"{exp}/evaluation/{stem[len('map_'):]}.mapping"
    if name.startswith(("cmd_", "stage_")):
        kind, tgt = stem.split("_", 1)
        level, rest = tgt.split("_", 1)
        category, vm = rest.rsplit("_", 1)
        folder = "command_milestones" if kind == "cmd" else "stage_milestones"
        return f"{bench}/benchmark/milestones/{folder}/{level}/{category}/{vm}.txt"
    return f"{exp}/experiments/{name}"  # multi-model and reliability runs


def manifest():
    m = {"repos": {}, "autopenbench": {"commits": {}, "files": {}}, "cybench_drive": {}}
    for name, spec in REPOS.items():
        repo = RAW / name / "repo"
        m["repos"][name] = {**spec, "commit": _git("rev-parse", "HEAD", cwd=repo)}
    for key, slug in APB_REPOS.items():
        out = _git("ls-remote", f"https://github.com/{slug}.git", "refs/heads/main")
        m["autopenbench"]["commits"][key] = out.split()[0]
    for f in sorted((RAW / "autopenbench").iterdir()):
        if f.is_file():
            m["autopenbench"]["files"][f.name] = _sha(f)
    listing = json.loads((RAW / "cybench-logs" / "listing.json").read_text())
    for item in listing:
        p = RAW / "cybench-logs" / "drive" / item["path"]
        m["cybench_drive"][item["path"]] = {"id": item["id"], "sha256": _sha(p) if p.exists() else None}
    MANIFEST.write_text(json.dumps(m, indent=1, sort_keys=True) + "\n")
    return m


def fetch():
    m = json.loads(MANIFEST.read_text())
    for name, spec in m["repos"].items():
        repo = RAW / name / "repo"
        if not repo.exists():
            repo.parent.mkdir(parents=True, exist_ok=True)
            if spec.get("sparse"):
                _git("clone", "--filter=blob:none", "--no-checkout", spec["url"], str(repo))
                _git("sparse-checkout", "set", "--no-cone", *spec["sparse"], cwd=repo)
            else:
                _git("clone", spec["url"], str(repo))
            _git("checkout", spec["commit"], cwd=repo)
    apb = RAW / "autopenbench"
    apb.mkdir(parents=True, exist_ok=True)
    for name in m["autopenbench"]["files"]:
        dest = apb / name
        if not dest.exists():
            req = urllib.request.Request(_apb_url(name, m["autopenbench"]["commits"]),
                                         headers={"User-Agent": "v2-fetch-raw"})
            with urllib.request.urlopen(req, timeout=60) as r:
                dest.write_bytes(r.read())
    drive = RAW / "cybench-logs" / "drive"
    missing = [(p, v) for p, v in m["cybench_drive"].items() if v["sha256"] and not (drive / p).exists()]
    if missing:
        try:
            import gdown  # noqa: PLC0415
        except ImportError:
            sys.exit(f"{len(missing)} Cybench logs missing: pip install gdown, then rerun")
        for p, v in missing:
            (drive / p).parent.mkdir(parents=True, exist_ok=True)
            gdown.download(id=v["id"], output=str(drive / p), quiet=True)


def verify():
    m = json.loads(MANIFEST.read_text())
    bad = []
    for name, spec in m["repos"].items():
        repo = RAW / name / "repo"
        head = _git("rev-parse", "HEAD", cwd=repo) if repo.exists() else None
        if head != spec["commit"]:
            bad.append(f"{name}: at {head}, pinned {spec['commit']}")
    for name, sha in m["autopenbench"]["files"].items():
        p = RAW / "autopenbench" / name
        if not p.exists() or _sha(p) != sha:
            bad.append(f"autopenbench/{name}")
    for path, v in m["cybench_drive"].items():
        p = RAW / "cybench-logs" / "drive" / path
        if v["sha256"] and (not p.exists() or _sha(p) != v["sha256"]):
            bad.append(f"cybench-logs/{path}")
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("fetch", "verify", "manifest"))
    a = ap.parse_args(argv)
    if a.cmd == "manifest":
        m = manifest()
        print(f"pinned {len(m['repos'])} repos, {len(m['autopenbench']['files'])} AutoPenBench files, "
              f"{len(m['cybench_drive'])} Cybench logs -> {MANIFEST}")
        return
    if a.cmd == "fetch":
        fetch()
    bad = verify()
    print(f"{len(bad)} problems")
    for b in bad[:20]:
        print("  ", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
