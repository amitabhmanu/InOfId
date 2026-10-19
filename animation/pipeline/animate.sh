#!/usr/bin/env bash
# Animate one strip end to end without prompts: bash animate.sh 11
# Runs the /animate-strip orchestrator headless with only the tools the pipeline needs.
set -euo pipefail
cd "$(dirname "$0")"
[ $# -eq 1 ] || { echo "usage: $0 <strip number>" >&2; exit 2; }
mkdir -p work
exec claude -p "/animate-strip $1" \
  --permission-mode acceptEdits \
  --allowedTools "Bash(python3 tools/*)" "Bash(node *)" "Read" "Glob" "Grep" "Write" "Edit" "Agent" "Task" \
  --output-format stream-json --verbose > "work/run-$1.jsonl"
