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

Modular Bash CLI (`ltool`) for Linux host checks, disk/network inspection, VM control, VPN checks, and safe cleanup. Built with `set -euo pipefail`, dry-run defaults, explicit exit codes, and automatic `NO_COLOR`/TTY handling.

## Layout

```text
.
├── bin/ltool          # Entry point symlinked to ~/.local/bin/ltool
├── lib/
│   ├── disk.sh        # Read-only df/du threshold report
│   ├── net.sh         # Listening sockets + ufw/firewalld status
│   ├── fed-clean      # Fedora cleanup (dry-run by default)
│   ├── sys-health     # CPU, RAM, disk, and systemd snapshot
│   ├── vm-toggle      # libvirt/virsh VM lifecycle helper
│   └── vpn-check      # OpenVPN process and tunnel check
└── tests/smoke.sh     # Exit-code and routing smoke checks
```

## Install

```bash
git clone git@github.com:chrovics/Linux-Toolbox.git
cd Linux-Toolbox
chmod +x bin/ltool lib/* tests/smoke.sh
mkdir -p ~/.local/bin
ln -sf "$PWD/bin/ltool" ~/.local/bin/ltool
./tests/smoke.sh
```

Ensure `~/.local/bin` is in `PATH` (`export PATH="$HOME/.local/bin:$PATH"`).

## Usage

| Command | Purpose |
| :--- | :--- |
| `ltool health` | Host CPU/RAM, disk alerts, failed units, recent boot errors |
| `ltool disk [pct] [path]` | Read-only mount check and top directories (`80` / `/` defaults) |
| `ltool net` | TCP/UDP listeners (`ss -tulnp`) and `ufw` or `firewall-cmd` state |
| `ltool clean [--apply] [--days N]` | Preview or clean DNF, journal, Flatpak, and image caches |
| `ltool vm [name] [start\|stop\|list]` | Manage QEMU/KVM guests via `virsh` |
| `ltool vpn` | Active OpenVPN processes and `tun`/`tap` IPv4 addresses |

## Caveats

- **Fedora-first:** `clean` targets Fedora/DNF tooling; optional integrations (`flatpak`, `docker`, `podman`, `virsh`, `openvpn`) are skipped if absent.
- **Visibility limits:** Unprivileged `ss` can omit root process names, and `ufw status` does not reflect Docker-published `iptables` rules.