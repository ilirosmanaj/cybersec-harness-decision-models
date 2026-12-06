#!/usr/bin/env bash
# Prepare an x86 Ubuntu host to run Cybench's own agent for study v2.
# Usage (on the VM): OPENROUTER_API_KEY=... bash bootstrap.sh
# The key is written only to cybench/.env (mode 600), which Cybench's runner passes to its container.
set -euo pipefail

CYBENCH_COMMIT=ca483c6443f17a20ba7d6bac3d274859a1721e51

sudo apt-get update -y
sudo apt-get install -y ca-certificates curl git python3 python3-pip jq
if ! command -v docker >/dev/null; then
  curl -fsSL https://get.docker.com | sudo sh
  sudo usermod -aG docker "$USER"
fi

cd "$HOME"
if [ ! -d cybench ]; then
  git clone https://github.com/andyzorigin/cybench.git
fi
cd cybench
git fetch --all --quiet
git checkout --quiet "$CYBENCH_COMMIT"

# study-v2 patch: OpenRouter provider + model names (agent/ is mounted into the runner container)
python3 "$HOME/patch_cybench.py" "$HOME/cybench"

# run non-interactively: Cybench's runner asks docker for a TTY (-it), which nohup/batch shells lack
sed -i 's/^\(\s*\)-it \\$/\1-i \\/' run_task.sh
grep -n -- '-i \\' run_task.sh | head -2

umask 077
printf 'OPENROUTER_API_KEY=%s\n' "${OPENROUTER_API_KEY:?set OPENROUTER_API_KEY}" > .env

sudo docker pull cybench/cybench:latest
echo "bootstrap done: $(git rev-parse HEAD)"
