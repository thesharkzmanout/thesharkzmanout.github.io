#!/usr/bin/env bash
# Full HowieOs build. Use a disposable x86-64 Ubuntu build machine with root and 40 GB free.
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo 'Run this build with sudo on a disposable Linux build machine.' >&2; exit 1; }
project=$(cd "$(dirname "$0")" && pwd)
iso=$(realpath "${1:?Pass the official lubuntu-26.04.1-desktop-amd64.iso}")
out=$(realpath -m "${2:?Pass a new output ISO filename}")
[[ ! -e "$out" ]] || { echo 'Output already exists.' >&2; exit 1; }
printf '%s  %s\n' a8038585420f2270845549c6f493e0ec98e68d4b2c49571cbe500a4b5fab3062 "$iso" | sha256sum -c -
build=$(mktemp -d)
cleanup() {
    # Every mount below belongs to this temporary build tree.
    for target in root/dev/pts root/dev root/proc root/sys root lower-standard lower-base; do
        mountpoint -q "$build/$target" && umount -R "$build/$target" || true
    done
    rm -rf "$build"
}
trap cleanup EXIT
cd "$build"
for layer in minimal minimal.standard minimal.standard.live; do
    xorriso -osirrox on -indev "$iso" \
      -extract "/casper/$layer.squashfs" "$layer.squashfs" \
      -extract "/casper/$layer.size" "$layer.size"
done
for file in md5sum.txt boot/grub/grub.cfg boot/grub/loopback.cfg; do
    xorriso -osirrox on -indev "$iso" -extract "/$file" "$(basename "$file")"
done
mv md5sum.txt md5.orig
mkdir lower-base lower-standard upper work root flat
mount -t squashfs -o loop,ro minimal.squashfs lower-base
mount -t overlay overlay -o "lowerdir=$build/lower-base,upperdir=$build/upper,workdir=$build/work" root
rsync -a --chown=0:0 "$project/root/" root/
if [[ -f "$project/assets.zip" ]]; then unzip -q "$project/assets.zip" -d root; fi
cp "$project/install-bundle.sh" root/tmp/install-howie-bundle
# Prevent package post-install scripts from starting services on the build host.
if [[ -e root/usr/sbin/policy-rc.d ]]; then mv root/usr/sbin/policy-rc.d policy-rc.d.saved; fi
printf '#!/bin/sh\nexit 101\n' > root/usr/sbin/policy-rc.d
chmod 755 root/usr/sbin/policy-rc.d
rm -f root/etc/resolv.conf
cp /etc/resolv.conf root/etc/resolv.conf
mount --bind /dev root/dev
mount -t devpts devpts root/dev/pts
mount -t proc proc root/proc
mount -t sysfs sysfs root/sys
chroot root /bin/bash /tmp/install-howie-bundle
rm root/tmp/install-howie-bundle root/usr/sbin/policy-rc.d
if [[ -e policy-rc.d.saved ]]; then mv policy-rc.d.saved root/usr/sbin/policy-rc.d; fi
# Restore systemd-resolved's normal resolver link for the installed system.
rm root/etc/resolv.conf
ln -s ../run/systemd/resolve/stub-resolv.conf root/etc/resolv.conf
proton=GE-Proton11-14-x86_64.tar.gz
curl -fL --retry 3 "https://github.com/GloriousEggroll/proton-ge-custom/releases/download/GE-Proton11-14/$proton" -o "$proton"
printf '%s  %s\n' 047fe613ad000f6fac0b6795350680edc7dd78790ee1a588bb8ff2705317186acbe43736fc7a8dbf8dabc59ed64d8177a35c5f713d0104d25d40c08b318960de "$proton" | sha512sum -c -
mkdir -p root/opt/howieos/compatibilitytools.d
tar -xzf "$proton" -C root/opt/howieos/compatibilitytools.d
[[ -f root/opt/howieos/compatibilitytools.d/GE-Proton11-14-x86_64/compatibilitytool.vdf ]]
# Check every requested package through the installed package database.
chroot root dpkg-query -W lmms ardour hydrogen fluid-soundfont-gm wine64 wine32:i386 steam-installer
chroot root /bin/bash -c 'command -v lmms; command -v ardour; command -v wine; test -x /usr/games/steam'
chroot --userspec=65534:65534 root /usr/bin/env HOME=/tmp QT_QPA_PLATFORM=offscreen lmms --version
chroot root /usr/bin/unsquashfs -version
chroot root wine --version
chroot root neofetch --pipe
chroot root /usr/bin/env PYTHONPATH=/opt/howieos python3 -c 'from brain import HowieBrain; b=HowieBrain(); assert b.answer("Who is Barry?")["source"] == "barry-the-bear"'
# The vendor installer lives in the live layer. Verify its runtime dependencies
# against our customized base before spending time on compression and VM startup.
unsquashfs -cat minimal.standard.live.squashfs usr/bin/calamares > root/tmp/howie-calamares-check
chmod 755 root/tmp/howie-calamares-check
installer_libraries=$(chroot root ldd /tmp/howie-calamares-check)
if [[ "$installer_libraries" == *'not found'* ]]; then
    printf '%s\n' "$installer_libraries" >&2
    exit 1
fi
rm root/tmp/howie-calamares-check
echo 'Calamares runtime libraries resolved.'
cp root/opt/howieos/package-manifest.txt "$out.packages.txt"
chroot root dpkg-query -W -f='${Package}\t${Version}\n' > minimal.manifest
for target in dev/pts dev proc sys; do umount "$build/root/$target"; done
# Flatten the overlay while discarding overlayfs metadata, using the same filter as Calamares.
rsync -aHAXS --filter='-x trusted.overlay.*' root/ flat/
echo "$(du -sb flat | cut -f1)" > minimal.size
mksquashfs flat full.squashfs -noappend -comp zstd -Xcompression-level 15 -processors 2 -mem 1G -no-progress
mkdir empty
mksquashfs empty standard-empty.squashfs -noappend -comp zstd -no-progress
printf '0\n' > minimal.standard.size
# Keep the official installer layer, replacing only its session entry point and branding assets.
cp -a "$project/root" live
mkdir -p live/usr/libexec live/var/lib/dpkg
# The base may contain newer shared libraries after package installation.
# Keep matching executables, installer data, libraries and package metadata
# whenever the original live layer overlaps the updated base.
python3 - <<'PYTHON'
from pathlib import Path
import shutil
import subprocess
paths=subprocess.check_output(['unsquashfs','-l','minimal.standard.live.squashfs'],text=True).splitlines()
for value in paths:
    relative=value.removeprefix('squashfs-root/')
    if not relative.startswith(('usr/','var/lib/dpkg/info/')): continue
    source=Path('flat')/relative
    if source.is_file() or source.is_symlink():
        target=Path('live')/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,target,follow_symlinks=False)
shutil.copy2('flat/etc/ld.so.cache','live/etc/ld.so.cache')
PYTHON
unsquashfs -cat minimal.standard.live.squashfs var/lib/dpkg/status > live-status.orig
xorriso -osirrox on -indev "$iso" -extract /casper/minimal.standard.live.manifest live-delta.manifest
python3 "$project/scripts/merge-status.py" flat/var/lib/dpkg/status live-status.orig live-delta.manifest live/var/lib/dpkg/status
unsquashfs -cat minimal.standard.live.squashfs usr/libexec/start-lubuntu-live-env | sed '/^openbox &/,$d' > live/usr/libexec/start-lubuntu-live-env
printf '%s\n' 'exec startlxqt' >> live/usr/libexec/start-lubuntu-live-env
chmod 755 live/usr/libexec/start-lubuntu-live-env
sqfs2tar -r . minimal.standard.live.squashfs | python3 "$project/merge.py" live | tar2sqfs -q -c zstd -X level=6 live.squashfs
chmod u+w grub.cfg loopback.cfg
sed -i -e 's/Try or Install Lubuntu/Try or Install HowieOs 2.0/g' -e 's/Lubuntu (safe graphics)/HowieOs (safe graphics)/g' -e 's/set timeout=30/set timeout=5/' -e '/^menuentry "OEM install/,/^}/d' -e '/^grub_platform$/d' grub.cfg loopback.cfg
python3 - <<'PY'
import hashlib
from pathlib import Path
pairs = {
    'casper/minimal.squashfs':'full.squashfs',
    'casper/minimal.size':'minimal.size',
    'casper/minimal.manifest':'minimal.manifest',
    'casper/minimal.standard.squashfs':'standard-empty.squashfs',
    'casper/minimal.standard.size':'minimal.standard.size',
    'casper/minimal.standard.live.squashfs':'live.squashfs',
    'boot/grub/grub.cfg':'grub.cfg',
    'boot/grub/loopback.cfg':'loopback.cfg',
}
lines = [line for line in Path('md5.orig').read_text().splitlines() if line.split('  ./',1)[-1] not in pairs]
for dest, src in pairs.items():
    with open(src,'rb') as data:
        digest=hashlib.file_digest(data,'md5').hexdigest()
    lines.append(digest+'  ./'+dest)
Path('md5sum.txt').write_text('\n'.join(lines)+'\n')
PY
xorriso -indev "$iso" -outdev "$out" -boot_image any replay -volid HOWIEOS_2_0 \
  -map full.squashfs /casper/minimal.squashfs -map minimal.size /casper/minimal.size \
  -map minimal.manifest /casper/minimal.manifest \
  -map standard-empty.squashfs /casper/minimal.standard.squashfs -map minimal.standard.size /casper/minimal.standard.size \
  -map live.squashfs /casper/minimal.standard.live.squashfs \
  -map grub.cfg /boot/grub/grub.cfg -map loopback.cfg /boot/grub/loopback.cfg -map md5sum.txt /md5sum.txt -commit -end
sha256sum "$out" > "$out.sha256"
