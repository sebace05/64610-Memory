#!/bin/zsh
set -e
root=artifacts/qasper-1024-heldout-replication
runner="$root/modal_runner.py"
export PYTHONPATH=/private/tmp/qasper-audit-test-libs-qwa6gsjt:/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages
printf 'Standby watching active controller %s.\n' "$1"
while kill -0 "$1" 2>/dev/null
do
  if [[ -s "$root/results.json" ]]; then break; fi
  sleep 45
done
if [[ ! -s "$root/results.json" ]]; then
  printf 'Original controller exited. Rechecking durable state.\n'
  if [[ ! -s "$root/qasper-1024-heldout-v1-calibration/calibration-verified.json" ]]; then
    printf 'Calibration is not verified. Stopping.\n'
    exit 1
  fi
  for number in 0 1 2
  do
    block="$root/qasper-1024-heldout-v1-block-0$number"
    if [[ -s "$block/audited.json" ]]; then continue; fi
    if [[ ! -d "$block" ]]; then
      .venv/bin/python "$runner" launch --block "$number"
    fi
    if [[ ! -s "$block/call-reference.json" ]]; then
      printf '%s has an unresolved submission. Stopping.\n' "$block"
      exit 1
    fi
    if [[ -e "$block/allocation.json" ]]; then
      .venv/bin/python -c 'import json,sys; a=json.load(open(sys.argv[1])); assert a["complete"] and a["cap_respected"]' "$block/allocation.json"
    fi
    if [[ ! -s "$block/raw/outcome.json" ]]; then
      .venv/bin/python "$runner" monitor --block "$number"
    fi
    .venv/bin/python "$runner" audit --block "$number"
  done
  .venv/bin/python "$runner" report
fi
if [[ ! -s "$root/report.md" ]]; then
  .venv/bin/python "$root/write_report.py"
fi
printf 'Verified report ready.\n'
