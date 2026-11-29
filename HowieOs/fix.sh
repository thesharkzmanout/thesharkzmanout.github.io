#!/bin/bash
set -euo pipefail
if [[ $(dpkg --print-architecture) != amd64 ]]; then
  echo 'This repair is for the x86-64 HowieOs 2.0 live image.' >&2
  exit 1
fi
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
chmod 755 "$work"
base=https://thesharkzmanout.github.io/HowieOs/repair
version=3.3.14-0ubuntu25.26.04.1
fetch() {
  local file=$1 hash=$2
  curl -4 -fL --connect-timeout 15 --max-time 120 --retry 2 "$base/$file" -o "$work/$file"
  printf '%s  %s\n' "$hash" "$work/$file" | sha256sum -c -
  chmod 644 "$work/$file"
}
fetch squashfs-tools_4.7.5-1_amd64.deb 3d4bf31f24105c4cc44da6b69ec130ed1784236059185f6d85bdd592c37a7bca
fetch "calamares_${version}_amd64.deb" b54be42dbc6b0c4035fa5845bddcac3d7af67db9ccaa77432779719b0204cc08
fetch "calamares-data_${version}_all.deb" faf35f3bc6d5162bd06d1e72d720b49554d75710a27848ddad184d489cedd8ef
sudo apt-get --no-remove --fix-broken -o Dpkg::Options::=--force-confold install "$work/"*.deb "libcalamares3.3=$version" "libcalamaresui3.3=$version"
sudo apt-get check
command -v unsquashfs
unsquashfs -version
dpkg-query -W -f='${Package}: ${Version} (${db:Status-Status})\n' calamares calamares-data libcalamares3.3 libcalamaresui3.3 squashfs-tools
echo 'Repair commands completed. Close any old installer and reopen Install > Normal Installation.'
echo 'Do not reboot before retrying: this repair is in the live session.'
