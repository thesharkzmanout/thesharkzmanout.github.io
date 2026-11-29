#!/usr/bin/env bash
# Runs inside the temporary Ubuntu filesystem during the image build.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
# Use the distribution's signed repositories for native software and 32-bit Windows/Steam support.
# The original image has an installer-only CD source. Builds use signed online mirrors.
rm -f /etc/apt/sources.list.d/cdrom.sources
dpkg --add-architecture i386
apt-get update
apt-get install -y --no-install-recommends \
  falkon libreoffice vlc lmms lmms-common ardour hydrogen hydrogen-data fluid-soundfont-gm \
  calf-plugins lsp-plugins-lv2 x42-plugins \
  wine wine64 wine32:i386 winetricks steam-installer \
  libgl1-mesa-dri:amd64 libgl1-mesa-dri:i386 mesa-vulkan-drivers:amd64 mesa-vulkan-drivers:i386 \
  pipewire-jack fastfetch squashfs-tools \
  calamares calamares-data libcalamares3.3 libcalamaresui3.3 libappstreamqt3 libkf6package6
apt-get check
apt-get clean
rm -rf /var/lib/apt/lists/*
dpkg-query -W -f='${Package}\t${Version}\n' > /opt/howieos/package-manifest.txt
