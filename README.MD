# Linux-Toolbox

![Fedora](https://img.shields.io/badge/Fedora-Linux-51A2DA?style=for-the-badge&logo=fedora&logoColor=white)
![Bash](https://img.shields.io/badge/Bash-Scripts-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-SysAdmin-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![systemd](https://img.shields.io/badge/systemd-Services-303030?style=for-the-badge&logo=linux&logoColor=white)
<br>
![QEMU/KVM](https://img.shields.io/badge/QEMU%2FKVM-libvirt-FF6600?style=for-the-badge&logo=qemu&logoColor=white)
![OpenVPN](https://img.shields.io/badge/OpenVPN-Tunnel-EA7E20?style=for-the-badge&logo=openvpn&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Podman-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Git](https://img.shields.io/badge/Git-Toolbox-F05032?style=for-the-badge&logo=git&logoColor=white)

A collection of daily-driver Bash automation scripts for Fedora Linux, QEMU/KVM virtual machines, and OpenVPN lab workflows.

Built with safe defaults (`set -euo pipefail`, double-quoted variables, dry-run mode, clean exit codes, and automatic TTY color handling).

## Structure

```text
.
├── bin/
│   ├── fed-clean     # Safe Fedora cleanup (dry-run by default)
│   ├── sys-health    # Color-coded host health snapshot
│   ├── vm-toggle     # QEMU/KVM VM management wrapper
│   └── vpn-check     # OpenVPN session and tunnel checker
└── README.md
```

## Included Scripts

| Script | Description |
| :--- | :--- |
| `bin/sys-health` | Color-coded snapshot of CPU/RAM load, disk usage (threshold alerts), failed `systemd` units, and recent boot errors. |
| `bin/fed-clean` | Safe Fedora cleanup tool (**dry-run by default**) for DNF cache, `journalctl` logs, unused Flatpak runtimes, and dangling Docker/Podman images. |
| `bin/vm-toggle` | Lightweight `virsh` wrapper to list, start, stop, reboot, or toggle QEMU/KVM virtual machines from the terminal. |
| `bin/vpn-check` | Checks currently active OpenVPN processes, `tun`/`tap` interfaces, and assigned IPv4 addresses. |

## Requirements

- **OS:** Fedora Linux (most scripts work on other systemd-based distros)
- **Optional tools** (skipped gracefully if missing): `flatpak`, `docker`, `podman`, `libvirt` / `virsh`, `openvpn`

## Installation

1. **Clone the repository:**
   ```bash
   git clone git@github.com:chrovics/Linux-Toolbox.git
   cd Linux-Toolbox
   ```

2. **Make scripts executable and symlink them to `~/.local/bin`:**
   ```bash
   chmod +x bin/*
   mkdir -p ~/.local/bin
   ln -s "$PWD"/bin/* ~/.local/bin/
   ```

3. **Ensure `~/.local/bin` is in your `$PATH`:**
   ```bash
   # For zsh (~/.zshrc) or bash (~/.bashrc)
   export PATH="$HOME/.local/bin:$PATH"
   ```
   Reload your shell:
   ```bash
   source ~/.zshrc   # or source ~/.bashrc
   ```

## Usage

### `sys-health`
```bash
sys-health
```
Displays a concise snapshot of CPU/RAM pressure, filesystem usage (highlighting >=80% in yellow and >=90% in red), failed `systemd` units, and the last 5 boot errors.

### `fed-clean`
```bash
fed-clean                  # Dry-run: preview what would be cleaned and current sizes
fed-clean --apply          # Actually perform cleanup
fed-clean -a --days 7      # Vacuum journalctl logs older than 7 days (default: 14)
```

### `vm-toggle`
```bash
vm-toggle                         # List all VMs with color-coded states
vm-toggle win11                   # Toggle VM (start if shut off, shutdown if running)
vm-toggle win11 start             # Explicitly start a VM
vm-toggle win11 stop --force      # Force stop (virsh destroy)
vm-toggle -c qemu:///session list # Use user-session libvirt
```

### `vpn-check`
```bash
vpn-check
```
Lists active OpenVPN processes and any active `tun`/`tap` tunnel interfaces with their assigned IPv4 addresses.

## Notes

- All scripts support `--help` / `-h` for quick reference.
- ANSI colors automatically disable when stdout is not a TTY or when `NO_COLOR` is set.
