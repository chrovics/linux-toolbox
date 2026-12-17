# Linux-Toolbox

A collection of daily-driver Bash and Python automation scripts for Fedora Linux, QEMU/KVM virtual machines, and OpenVPN lab workflows.

Built with safe defaults (`set -euo pipefail`, double-quoted variables, dry-run mode, clean exit codes, and automatic TTY color handling).

## Included Scripts

| Script | Language | Description |
| :--- | :--- | :--- |
| `sys-health` | Bash | Color-coded snapshot of CPU/RAM load, disk usage (threshold alerts), failed `systemd` units, and recent boot errors. |
| `fed-clean` | Bash | Safe Fedora cleanup tool (**dry-run by default**) for DNF cache, `journalctl` logs, unused Flatpak runtimes, and dangling Docker/Podman images. |
| `vm-toggle` | Bash | Lightweight `virsh` wrapper to list, start, stop, reboot, or toggle QEMU/KVM virtual machines from the terminal. |
| `vpn_check.py` | Python | Checks currently active OpenVPN sessions. |

## Requirements

- **OS:** Fedora Linux (most scripts work on other systemd-based distros)
- **Optional tools** (skipped gracefully if missing): `flatpak`, `docker`, `podman`, `libvirt` / `virsh`, `python3`

## Installation

1. **Clone the repository:**
   ```bash
   git clone git@github.com:chrovics/Linux-Toolbox.git
   cd Linux-Toolbox
   ```

2. **Make scripts executable and symlink them to `~/.local/bin`:**
   ```bash
   chmod +x sys-health fed-clean vm-toggle
   mkdir -p ~/.local/bin
   ln -s "$PWD"/{sys-health,fed-clean,vm-toggle} ~/.local/bin/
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

### `vpn_check.py`
```bash
python3 vpn_check.py
```

## Notes

- All Bash scripts support `--help` / `-h` for quick reference.
- ANSI colors automatically disable when stdout is not a TTY or when `NO_COLOR` is set.