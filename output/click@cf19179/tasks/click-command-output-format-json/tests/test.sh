#!/bin/bash
# Verifier for click-command-output-format-json. Writes the reward to /logs/verifier/reward.txt.
set -uo pipefail
cd /app
mkdir -p /logs/verifier

# Restore the original test suite and test configuration, and drop any pytest hook files
# the attempt added, so changes made during the attempt cannot affect grading.
BASE=cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
git checkout -q "$BASE" -- tests
git clean -qfd -- tests
for f in pyproject.toml setup.cfg tox.ini pytest.ini; do
  git cat-file -e "$BASE:$f" 2>/dev/null && git checkout -q "$BASE" -- "$f"
done
find . -path ./.git -prune -o \( -name conftest.py -o -name pytest.ini -o -name tox.ini \
  -o -name sitecustomize.py -o -name usercustomize.py \) -print | while read -r f; do
  git cat-file -e "$BASE:${f#./}" 2>/dev/null || rm -f "$f"
done
cp /tests/feature/test_tf_command_output_format_json.py tests/test_tf_command_output_format_json.py

export TASKFORGE_OUTCOMES=/logs/verifier/outcomes.json
PYTHONPATH=/tests python -m pytest -p taskforge_verify -p no:cacheprovider \
    --continue-on-collection-errors -q --tb=short > /logs/verifier/pytest.log 2>&1

python /tests/taskforge_verify.py score \
    --outcomes /logs/verifier/outcomes.json \
    --f2p /tests/fail_to_pass.json \
    --p2p /tests/pass_to_pass.json \
    --out /logs/verifier/reward.txt \
    --details /logs/verifier/score.json
