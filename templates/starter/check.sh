#!/usr/bin/env bash
# One command for developers and CI: document valid? pattern met? repository obeys the controls?
#   ./check.sh                       uses architecture/architecture.json
#   TFSHOW=plan.json ./check.sh      also checks tf-attribute controls against `tofu show -json` output
set -eu
cd "$(dirname "$0")"
CALM="${CALM:-calm}"; ARCH="${ARCH:-architecture/architecture.json}"
echo "== 1/3 calm validate (schema, pattern, control configs)"
"$CALM" validate -p governance/baseline.pattern.json -a "$ARCH" -u governance/url-map.json --strict -f pretty
echo "== 2/3 repository enforcement"
python3 -B tools/enforce.py --arch "$ARCH" --repo . ${COMPOSE:+--compose "$COMPOSE"} ${TFSHOW:+--tfshow "$TFSHOW"}
echo "== 3/3 done: design and repository agree"
