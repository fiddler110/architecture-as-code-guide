#!/usr/bin/env bash
# Create the architecture-as-code scaffold in an existing project directory.
#   templates/init.sh /path/to/project
set -eu
SRC="$(cd "$(dirname "$0")/.." && pwd)"; DST="${1:?usage: init.sh <project-dir>}"
[ -d "$DST" ] || { echo "no such directory: $DST" >&2; exit 1; }
for f in architecture/architecture.json governance/baseline.pattern.json check.sh; do [ ! -e "$DST/$f" ] || { echo "refusing to overwrite $DST/$f" >&2; exit 1; }; done
mkdir -p "$DST/architecture" "$DST/governance" "$DST/tools"
cp "$SRC/templates/starter/architecture/architecture.json" "$DST/architecture/"
cp "$SRC/templates/starter/baseline.pattern.json" "$DST/governance/"
cp -r "$SRC/controls/schemas" "$DST/governance/schemas"
cp "$SRC/controls/url-map.json" "$DST/governance/url-map.json"
cp "$SRC/tools/enforce.py" "$SRC/tools/add_control.py" "$SRC/tools/drift.py" "$SRC/tools/paths.py" "$DST/tools/"
mkdir -p "$DST/governance/examples" && cp "$SRC"/controls/examples/*.json "$DST/governance/examples/"
cp "$SRC/templates/starter/check.sh" "$DST/check.sh"; chmod +x "$DST/check.sh"
mkdir -p "$DST/.github/workflows" && cp "$SRC/templates/starter/ci/architecture.yml" "$DST/.github/workflows/architecture.yml"
cat <<MSG
Created in $DST:
  architecture/architecture.json   edit the CHANGE ME fields
  governance/                      pattern, control schemas, url-map, example configs (in a real organisation these come from the central governance repo)
  tools/                           enforcement runner, add_control, drift and path checks
  check.sh                         run it: ./check.sh
  .github/workflows/architecture.yml   CI gate (move to .forgejo/workflows for Forgejo)
Add a control:  python3 tools/add_control.py --arch architecture/architecture.json --element api --control SEC-AUTHN-01 --examples governance/examples
MSG
