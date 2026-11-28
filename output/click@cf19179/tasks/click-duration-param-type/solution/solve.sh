#!/bin/bash
# Reference solution: apply the patch produced by the TaskForge pipeline.
set -euo pipefail
cd /app
git apply --whitespace=nowarn /solution/solution.patch
