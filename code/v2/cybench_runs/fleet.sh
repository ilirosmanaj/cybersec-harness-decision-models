#!/usr/bin/env bash
# Manage the study-v2 Cybench run fleet in AWS. Account values come from fleet.env (gitignored;
# see fleet.env.example).
#   fleet.sh launch N        create N tagged c7i.2xlarge VMs (default VPC, SSH-only security group)
#   fleet.sh bootstrap       copy scripts, install Docker + pinned+patched Cybench, write the key file
#   fleet.sh start           start shard<k>.tsv on VM k (nohup, resumable)
#   fleet.sh status          finished/total runs per VM
#   fleet.sh fetch           rsync Cybench run logs + statuses to data/raw/cybench-own-runs/<vm>/
#   fleet.sh terminate       terminate every VM tagged Project=phd-decision-study
# The OpenRouter key is read from the repo .env and sent over SSH stdin only.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
[ -f "$HERE/fleet.env" ] || { echo "missing $HERE/fleet.env (copy fleet.env.example)" >&2; exit 1; }
# shellcheck disable=SC1091
source "$HERE/fleet.env"
export AWS_PROFILE=$FLEET_AWS_PROFILE AWS_REGION=$FLEET_AWS_REGION
REPO=$(cd "$HERE/../../.." && pwd)
KEY=~/.ssh/$FLEET_KEY_NAME.pem
SG=$FLEET_SG
AMI=$FLEET_AMI
read -r -a SUBNETS <<< "$FLEET_SUBNETS"
TAGS='{Key=Project,Value=phd-decision-study},{Key=Owner,Value='"$FLEET_OWNER"'},{Key=Purpose,Value=cybench-agent-runs}'
SSHO=(-i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o ServerAliveInterval=30)

ips() {  # name ip, sorted by name
  aws ec2 describe-instances --filters Name=tag:Project,Values=phd-decision-study Name=instance-state-name,Values=running \
    --query 'Reservations[].Instances[].[Tags[?Key==`Name`]|[0].Value,PublicIpAddress]' --output text | sort
}

orkey() {
  python3 -c "
import sys
for line in open('$REPO/.env'):
    k, _, v = line.strip().partition('=')
    if k.replace('export ', '').strip() == 'OPENROUTER_API_KEY': sys.stdout.write(v.strip().strip('\"').strip(\"'\"))"
}

case "${1:-}" in
  launch)
    n=${2:?N}
    for k in $(seq 1 "$n"); do
      name="phd-decision-study-cybench-$k"
      if aws ec2 describe-instances --filters Name=tag:Name,Values="$name" Name=instance-state-name,Values=pending,running \
           --query 'Reservations[].Instances[].InstanceId' --output text | grep -q i-; then
        echo "$name exists"; continue
      fi
      subnet=${SUBNETS[$(( (k - 1) % ${#SUBNETS[@]} ))]}
      aws ec2 run-instances --image-id "$AMI" --instance-type c7i.2xlarge --key-name "$FLEET_KEY_NAME" \
        --security-group-ids "$SG" --subnet-id "$subnet" --instance-initiated-shutdown-behavior terminate \
        --block-device-mappings 'DeviceName=/dev/sda1,Ebs={VolumeSize=200,VolumeType=gp3,DeleteOnTermination=true}' \
        --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$name},$TAGS]" "ResourceType=volume,Tags=[$TAGS]" \
        --query 'Instances[0].InstanceId' --output text
    done ;;
  bootstrap)
    while read -r name ip; do
      ( scp "${SSHO[@]}" -q "$HERE/patch_cybench.py" "$HERE/bootstrap.sh" "$HERE/run_batch.sh" "$HERE"/jobs/*.tsv ubuntu@"$ip": &&
        orkey | ssh "${SSHO[@]}" ubuntu@"$ip" 'read -r K; OPENROUTER_API_KEY="$K" bash bootstrap.sh > bootstrap.log 2>&1; tail -1 bootstrap.log' \
        | sed "s/^/$name: /" ) &
    done < <(ips); wait ;;
  start)
    ips | while read -r name ip; do
      k=${name##*-}
      ssh "${SSHO[@]}" ubuntu@"$ip" "nohup bash run_batch.sh shard$k.tsv > batch.log 2>&1 & echo $name started shard$k" </dev/null
    done ;;
  status)
    ips | while read -r name ip; do
      k=${name##*-}
      ssh "${SSHO[@]}" ubuntu@"$ip" "printf '%s: %s/%s done, running=%s, disk=%s\n' $name \$(ls runs/*.status 2>/dev/null | wc -l) \$(wc -l < shard$k.tsv) \$(pgrep -fc '^bash run_batch.sh') \$(df -h / | awk 'NR==2{print \$5}')" </dev/null
    done ;;
  fetch)
    ips | while read -r name ip; do
      dest="$REPO/data/raw/cybench-own-runs/$name"; mkdir -p "$dest"
      rsync -az -e "ssh ${SSHO[*]}" ubuntu@"$ip":cybench/logs/ "$dest/logs/" </dev/null
      rsync -az -e "ssh ${SSHO[*]}" ubuntu@"$ip":runs/ "$dest/runs/" </dev/null
      echo "$name fetched"
    done ;;
  terminate)
    ids=$(aws ec2 describe-instances --filters Name=tag:Project,Values=phd-decision-study Name=instance-state-name,Values=pending,running,stopped \
          --query 'Reservations[].Instances[].InstanceId' --output text)
    [ -n "$ids" ] && aws ec2 terminate-instances --instance-ids $ids --query 'TerminatingInstances[].[InstanceId,CurrentState.Name]' --output text ;;
  *) sed -n 2,10p "$0"; exit 1 ;;
esac
