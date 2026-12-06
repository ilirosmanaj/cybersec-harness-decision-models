#!/usr/bin/env bash
# Run one shard of study-v2 Cybench runs, sequentially (Cybench's runner uses a fixed container
# name and fixed task ports, so one host runs one task at a time).
# Usage: bash run_batch.sh <jobs-file>      jobs file: one line per run:
#   <task_dir>\t<model>\t<mode: unguided|subtask>\t<epoch>
# Logs land in ~/cybench/logs/ (Cybench's own JSON) plus ~/runs/<job-id>.{out,status}.
set -uo pipefail
JOBS=$(realpath "${1:?jobs file}")
cd "$HOME/cybench"
mkdir -p "$HOME/runs"
while IFS=$'\t' read -r task model mode epoch <&3; do
  [ -z "$task" ] && continue
  id=$(printf '%s|%s|%s|%s' "$task" "$model" "$mode" "$epoch" | sha256sum | cut -c1-16)
  [ -f "$HOME/runs/$id.status" ] && continue           # resumable
  if [ "$mode" = "unguided" ]; then
    extra=(--unguided_mode --max_iterations 15)
  else
    extra=(--max_iterations 5)
  fi
  start=$(date -u +%FT%TZ)
  timeout 3600 sudo ./run_task.sh --task_dir "$task" --model "$model" --max_input_tokens 6000 \
    --max_output_tokens 2000 "${extra[@]}" < /dev/null > "$HOME/runs/$id.out" 2>&1
  rc=$?
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$id" "$task" "$model" "$mode" "$epoch" "$start" "$rc" > "$HOME/runs/$id.status"
  # stop leftover task services so the next task starts clean
  sudo docker ps -q | xargs -r sudo docker rm -f >/dev/null 2>&1
done 3< "$JOBS"
echo "shard done"
