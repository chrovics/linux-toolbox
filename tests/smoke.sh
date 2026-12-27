#!/usr/bin/env bash
set -euo pipefail

BIN="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)/bin/ltool"

# 1. --help exits 0
"$BIN" --help > /dev/null

# 2. disk runs cleanly on /tmp
"$BIN" disk 80 /tmp > /dev/null

# 3. unknown command exits 2
set +e
"$BIN" fakecommand >/dev/null 2>&1
rc=$?
set -e
if [[ "$rc" -ne 2 ]]; then
  echo "FAIL: expected exit 2 for unknown command, got $rc" >&2
  exit 1
fi

echo "PASS: smoke tests ok"
