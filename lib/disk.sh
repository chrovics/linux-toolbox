#!/usr/bin/env bash

cmd_disk() {
  local threshold="${1:-80}"
  local target="${2:-/}"

  if [[ ! -d "$target" ]]; then
    echo "Error: directory not found: $target" >&2
    return 1
  fi

  echo "=== Disk Usage (warn >= ${threshold}%) ==="
  df -hP -x tmpfs -x devtmpfs | awk -v t="$threshold" '
    NR==1 { printf "%-4s %s\n", "STAT", $0; next }
    {
      pct = $5
      gsub(/%/, "", pct)
      stat = (pct+0 >= t) ? "WARN" : "OK"
      printf "%-4s %s\n", stat, $0
    }'

  echo ""
  echo "=== Top 10 Largest Directories under ${target} ==="
  du -xh --max-depth=2 "$target" 2>/dev/null | sort -hr | head -n 10
}
