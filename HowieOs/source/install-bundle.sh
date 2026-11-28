#!/usr/bin/env bash
# Runs inside the temporary Ubuntu filesystem during the image build.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
# Use the distribution's signed repositories for native software and 32-bit Windows/Steam support.
# The original image has an installer-only CD source. Builds use signed online mirrors.
python3 - <<'PYTHON'
from pathlib import Path
paths=[Path('/etc/apt/sources.list')]+list(Path('/etc/apt/sources.list.d').glob('*.list'))+list(Path('/etc/apt/sources.list.d').glob('*.sources'))
for path in paths:
    if not path.exists(): continue
    text=path.read_text()
    if path.suffix == '.sources':
        text='\n\n'.join(block for block in text.split('\n\n') if 'file:/cdrom' not in block and 'cdrom:' not in block)
    else:
        text='\n'.join(line for line in text.splitlines() if 'file:/cdrom' not in line and 'cdrom:' not in line)
    path.write_text(text+'\n')
PYTHON
dpkg --add-architecture i386
apt-get update
apt-get install -y --no-install-recommends \
  falkon libreoffice vlc lmms lmms-common ardour hydrogen hydrogen-data fluid-soundfont-gm \
  calf-plugins lsp-plugins-lv2 x42-plugins \
  wine wine64 wine32:i386 winetricks steam-installer \
  libgl1-mesa-dri:amd64 libgl1-mesa-dri:i386 mesa-vulkan-drivers:amd64 mesa-vulkan-drivers:i386 \
  pipewire-jack fastfetch
apt-get clean
rm -rf /var/lib/apt/lists/*
dpkg-query -W -f='${Package}\t${Version}\n' > /opt/howieos/package-manifest.txt
