#!/bin/zsh
set -e
root=artifacts/qasper-1024-question-type-confirmation
export PYTHONPATH=/private/tmp/qasper-audit-test-libs-qwa6gsjt:/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages
.venv/bin/python "$root/run.py" run
.venv/bin/python "$root/same_facts_run.py" run
