#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
compiler="${PIONC:-pionc}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

for gate in fmt check test; do
  args=("$gate")
  if [[ "$gate" == fmt ]]; then args+=(--check); fi
  echo "+ pionc ${args[*]} --json"
  "$compiler" "${args[@]}" --json | tee "$work/result"
  python3 - "$gate" "$work/result" <<'PY'
import json
import sys
with open(sys.argv[2]) as output:
    result = json.load(output)
if result.get("ok") is not True:
    sys.exit("Compiler gate failed")
if sys.argv[1] == "test" and result.get("failed") != 0:
    sys.exit("Test gate failed")
PY
done

python3 scripts/check_hygiene.py "$@"
policy="${PION_CI_POLICY:-}"
if [[ -z "$policy" ]]; then
  policy="$work/check-ci-policy.sh"
  if ! curl -fsSL --connect-timeout 4 --max-time 12 \
    https://raw.githubusercontent.com/AFK-surf/pion/38caa7f2d9f37575ba2c9fc0bd6abe768ee045cd/scripts/check-ci-policy.sh -o "$policy"; then
    echo "CI policy unavailable. Set PION_CI_POLICY to run it offline." >&2
    exit 0
  fi
fi
sh "$policy" --default-branch main --max-timeout 3 --forbid-pr-cache-save .
