#!/usr/bin/env bash

cmd_net() {
  echo "=== Listening Sockets (TCP/UDP) ==="
  if command -v ss >/dev/null 2>&1; then
    ss -tulnpH 2>/dev/null || ss -tulnp 2>/dev/null
  else
    echo "ss not found" >&2
    return 1
  fi

  echo ""
  echo "=== Firewall Status ==="
  if command -v ufw >/dev/null 2>&1; then
    ufw status 2>/dev/null || true
  elif command -v firewall-cmd >/dev/null 2>&1; then
    firewall-cmd --state 2>/dev/null || true
    firewall-cmd --list-ports 2>/dev/null || true
  else
    echo "No ufw or firewall-cmd detected"
  fi
}
