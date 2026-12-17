Linux Toolbox

A small collection of daily-driver Bash (and Python) automation scripts for Fedora Linux, QEMU/KVM virtual machines, and OpenVPN lab sessions.

Scripts

Script

Description

sys-health

Color-coded snapshot of CPU/RAM load, disk usage (threshold alerts), failed systemd units, and recent boot errors.

fed-clean

Safe Fedora cleanup tool (dry-run by default) for DNF cache, journalctl logs, unused Flatpak runtimes, and dangling Docker/Podman images.

vm-toggle

Lightweight virsh wrapper to list, start, stop, reboot, or toggle QEMU/KVM virtual machines from the terminal.

vpn_check.py

Checks currently active OpenVPN sessions.

Installation

Clone the repository:

git clone https://github.com/<YOUR_USERNAME>/linux-toolbox.git
cd linux-toolbox


Make sure the scripts are executable and symlink them into ~/.local/bin:

chmod +x sys-health fed-clean vm-toggle
mkdir -p ~/.local/bin
ln -s "$PWD"/{sys-health,fed-clean,vm-toggle} ~/.local/bin/


Ensure ~/.local/bin is in your $PATH (add to ~/.zshrc or ~/.bashrc):

export PATH="$HOME/.local/bin:$PATH"


Then reload your shell:

source ~/.zshrc   # or source ~/.bashrc


Usage

# System health snapshot
sys-health

# Fedora cleanup (dry-run by default)
fed-clean
fed-clean --apply
fed-clean -a --days 7

# QEMU/KVM VM management
vm-toggle                            # List VMs
vm-toggle win11                      # Toggle VM (start if off, shutdown if running)
vm-toggle win11 start                # Start VM
vm-toggle win11 stop --force         # Force stop VM
vm-toggle -c qemu:///session list    # User-session libvirt


Notes

All Bash scripts use set -euo pipefail, double-quoted variables, clean exit codes, and a --help flag.

Colors automatically disable when stdout is not a TTY or when NO_COLOR is set.
