#!/bin/bash
# Self-check for validate-skills.py: the repo passes, and each broken copy fails.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
validator="$root/scripts/validate-skills.py"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

python3 "$validator" "$root" >/dev/null || { echo "FAIL: repo should pass"; exit 1; }

expect_failure() {
  local label="$1" pattern="$2" copy="$tmp/$1" output
  mkdir -p "$copy"
  cp -R "$root/skills" "$root/directory.json" "$root/skills.sh.json" "$copy/"
  "break_$label" "$copy"
  if output="$(python3 "$validator" "$copy")"; then
    echo "FAIL: $label should fail"; exit 1
  fi
  grep -q "$pattern" <<<"$output" || { echo "FAIL: $label: expected '$pattern' in: $output"; exit 1; }
}

break_missing_path() { rm -r "$1/skills/error-handling"; }
break_name_mismatch() { sed -i.bak 's/^name: error-handling$/name: errors/' "$1/skills/error-handling/SKILL.md"; }
break_unregistered() { mkdir "$1/skills/extra"; printf -- '---\nname: extra\ndescription: x\n---\n' > "$1/skills/extra/SKILL.md"; }
break_unknown_group() {
  python3 -c "import json,sys;p=sys.argv[1]+'/skills.sh.json';d=json.load(open(p));d['groupings'][0]['skills'].append('ghost');json.dump(d,open(p,'w'))" "$1"
}

expect_failure missing_path "does not exist"
expect_failure name_mismatch "must equal the folder name"
expect_failure unregistered "not registered"
expect_failure unknown_group "ghost is not in directory.json"

echo "validate-skills: all checks passed"
