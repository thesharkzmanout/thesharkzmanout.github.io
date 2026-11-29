#!/bin/bash
set -euo pipefail
if [[ $(dpkg --print-architecture) != amd64 ]]; then
  echo 'This repair is for the x86-64 HowieOs 2.0 live image.' >&2
  exit 1
fi
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
base=https://thesharkzmanout.github.io/HowieOs/repair
file=squashfs-tools_4.7.5-1_amd64.deb
curl -4 -fL --connect-timeout 15 --max-time 90 --retry 2 "$base/$file" -o "$work/$file"
printf '%s  %s\n' 3d4bf31f24105c4cc44da6b69ec130ed1784236059185f6d85bdd592c37a7bca "$work/$file" | sha256sum -c -
sudo apt-get --fix-broken install "$work/$file" calamares calamares-data libcalamares3.3 libcalamaresui3.3
sudo apt-get check
command -v unsquashfs
unsquashfs -version
echo 'Repair commands completed. Close any old installer and reopen Install > Normal Installation.'
echo 'Do not reboot before retrying: this repair is in the live session.'
