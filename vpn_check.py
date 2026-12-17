#!/usr/bin/env python3
"""
OpenVPN connection checker and monitor.

Usage:
    python vpn_check.py                    # Check all connections
    python vpn_check.py --watch            # Monitor continuously
    python vpn_check.py --config /etc/openvpn/client.conf  # Check specific config
    python vpn_check.py --reconnect        # Auto-reconnect if down
    python vpn_check.py --json             # JSON output for scripting
"""

import argparse
import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional


@dataclass
class VPNConnection:
    name: str
    status: str  # connected, disconnected, connecting, error
    pid: Optional[int] = None
    local_ip: Optional[str] = None
    remote_ip: Optional[str] = None
    virtual_ip: Optional[str] = None
    bytes_sent: Optional[int] = None
    bytes_recv: Optional[int] = None
    uptime: Optional[str] = None
    config_file: Optional[str] = None
    error: Optional[str] = None


def run_cmd(cmd: list[str], timeout: int = 5) -> tuple[int, str, str]:
    """Run command and return (exit_code, stdout, stderr)."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"
    except FileNotFoundError:
        return -1, "", f"Command not found: {cmd[0]}"
    except Exception as e:
        return -1, "", str(e)


def get_openvpn_processes() -> list[dict]:
    """Find running OpenVPN processes."""
    code, out, _ = run_cmd(["pgrep", "-af", "openvpn"])
    if code != 0:
        return []

    processes = []
    for line in out.strip().split("\n"):
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            pid = int(parts[0])
            cmdline = parts[1]
            # Extract config file from command line
            config_match = re.search(r"--config\s+(\S+)", cmdline)
            config_file = config_match.group(1) if config_match else None
            # Extract name from config filename
            name = Path(config_file).stem if config_file else f"openvpn-{pid}"
            processes.append({"pid": pid, "name": name, "config_file": config_file, "cmdline": cmdline})
    return processes


def get_vpn_interface_info(interface: str = "tun0") -> dict:
    """Get IP and traffic info for a VPN interface."""
    info = {}
    code, out, _ = run_cmd(["ip", "-j", "addr", "show", "dev", interface])
    if code == 0:
        try:
            data = json.loads(out)
            if data:
                for addr in data[0].get("addr_info", []):
                    if addr.get("family") == "inet":
                        info["local_ip"] = addr.get("local")
                        info["virtual_ip"] = addr.get("local")
        except json.JSONDecodeError:
            pass

    # Get traffic stats
    code, out, _ = run_cmd(["cat", f"/sys/class/net/{interface}/statistics/tx_bytes"])
    if code == 0:
        info["bytes_sent"] = int(out.strip())
    code, out, _ = run_cmd(["cat", f"/sys/class/net/{interface}/statistics/rx_bytes"])
    if code == 0:
        info["bytes_recv"] = int(out.strip())

    return info


def get_public_ip() -> Optional[str]:
    """Get current public IP via external service."""
    for url in ["https://api.ipify.org", "https://ifconfig.me/ip", "https://icanhazip.com"]:
        code, out, _ = run_cmd(["curl", "-s", "--max-time", "5", url])
        if code == 0 and out.strip():
            return out.strip()
    return None


def parse_openvpn_status(status_file: str) -> dict:
    """Parse OpenVPN status file (if management interface enabled)."""
    info = {}
    try:
        content = Path(status_file).read_text()
        # Parse common status format
        for line in content.split("\n"):
            if line.startswith("CLIENT_LIST"):
                parts = line.split(",")
                if len(parts) >= 4:
                    info["virtual_ip"] = parts[2]
            elif line.startswith("ROUTING_TABLE"):
                pass
    except Exception:
        pass
    return info


def check_connection(config_file: Optional[str] = None) -> list[VPNConnection]:
    """Check OpenVPN connection status."""
    connections = []
    processes = get_openvpn_processes()

    # If specific config requested, filter
    if config_file:
        processes = [p for p in processes if p["config_file"] == config_file or p["name"] == config_file]

    for proc in processes:
        name = proc["name"]
        pid = proc["pid"]
        cfg_file = proc["config_file"]

        # Get interface info (assumes tun0, but could be tun1, etc.)
        # Try to find the right tun interface
        interface_info = {}
        for i in range(10):
            iface = f"tun{i}"
            code, _, _ = run_cmd(["ip", "link", "show", iface])
            if code == 0:
                # Check if this interface belongs to our PID (rough heuristic)
                interface_info = get_vpn_interface_info(iface)
                if interface_info:
                    break

        public_ip = get_public_ip()

        conn = VPNConnection(
            name=name,
            status="connected",
            pid=pid,
            local_ip=interface_info.get("local_ip"),
            virtual_ip=interface_info.get("virtual_ip"),
            bytes_sent=interface_info.get("bytes_sent"),
            bytes_recv=interface_info.get("bytes_recv"),
            config_file=cfg_file,
        )
        connections.append(conn)

    # Also check for systemd-managed OpenVPN services
    code, out, _ = run_cmd(["systemctl", "list-units", "--type=service", "--state=active", "openvpn*"])
    if code == 0 and out.strip():
        for line in out.split("\n"):
            if "openvpn@" in line:
                parts = line.split()
                if len(parts) >= 1:
                    service_name = parts[0]
                    # Check if already captured
                    if not any(c.name == service_name for c in connections):
                        conn = VPNConnection(
                            name=service_name,
                            status="connected",
                            config_file=f"/etc/openvpn/{service_name.replace('openvpn@', '')}.conf",
                        )
                        connections.append(conn)

    if not connections:
        # No active connections found
        connections.append(VPNConnection(
            name="none",
            status="disconnected",
            error="No active OpenVPN connections found",
        ))

    return connections


def format_bytes(b: Optional[int]) -> str:
    if b is None:
        return "N/A"
    for unit in ["B", "KB", "MB", "GB"]:
        if b < 1024:
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} TB"


def print_connections(connections: list[VPNConnection], json_output: bool = False):
    """Print connection status."""
    if json_output:
        print(json.dumps([asdict(c) for c in connections], indent=2))
        return

    for conn in connections:
        if conn.status == "disconnected":
            print(f"\n❌  No active VPN connections")
            if conn.error:
                print(f"   {conn.error}")
            continue

        print(f"\n🔗  {conn.name}")
        print(f"   Status:     {conn.status}")
        if conn.pid:
            print(f"   PID:        {conn.pid}")
        if conn.config_file:
            print(f"   Config:     {conn.config_file}")
        if conn.virtual_ip:
            print(f"   VPN IP:     {conn.virtual_ip}")
        if conn.local_ip:
            print(f"   Local IP:   {conn.local_ip}")
        public_ip = get_public_ip()
        if public_ip:
            print(f"   Public IP:  {public_ip}")
        if conn.bytes_sent is not None:
            print(f"   Sent:       {format_bytes(conn.bytes_sent)}")
        if conn.bytes_recv is not None:
            print(f"   Received:  {format_bytes(conn.bytes_recv)}")
        if conn.error:
            print(f"   Error:      {conn.error}")


def watch_connections(interval: int = 5):
    """Continuously monitor VPN connections."""
    print("Monitoring VPN connections (Ctrl+C to stop)...\n")
    try:
        while True:
            # Clear screen (ANSI escape)
            print("\033[2J\033[H", end="")
            print(f"=== VPN Monitor - {time.strftime('%H:%M:%S')} ===\n")
            conns = check_connection()
            print_connections(conns)
            print(f"\n--- Refreshing in {interval}s ---")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n\nStopped monitoring.")


def reconnect_vpn(config_file: str) -> bool:
    """Attempt to reconnect a specific VPN config."""
    print(f"Attempting to reconnect {config_file}...")
    # Try systemd first
    service_name = Path(config_file).stem
    code, _, _ = run_cmd(["systemctl", "restart", f"openvpn@{service_name}"])
    if code == 0:
        print("Restarted via systemd")
        return True

    # Fallback: direct openvpn
    code, _, err = run_cmd(["openvpn", "--config", config_file, "--daemon"])
    if code == 0:
        print("Started via openvpn daemon")
        return True

    print(f"Failed to reconnect: {err}")
    return False


def main():
    parser = argparse.ArgumentParser(description="OpenVPN connection checker")
    parser.add_argument("-c", "--config", help="Check specific config file")
    parser.add_argument("-w", "--watch", action="store_true", help="Monitor continuously")
    parser.add_argument("-i", "--interval", type=int, default=5, help="Watch interval in seconds")
    parser.add_argument("-r", "--reconnect", action="store_true", help="Auto-reconnect if down")
    parser.add_argument("-j", "--json", action="store_true", help="JSON output")
    parser.add_argument("--public-ip", action="store_true", help="Show public IP")
    args = parser.parse_args()

    if args.watch:
        watch_connections(args.interval)
        return

    connections = check_connection(args.config)

    if args.reconnect:
        for conn in connections:
            if conn.status == "disconnected" and conn.config_file:
                reconnect_vpn(conn.config_file)
                time.sleep(2)
                connections = check_connection(args.config)
                break

    print_connections(connections, args.json)


if __name__ == "__main__":
    main()