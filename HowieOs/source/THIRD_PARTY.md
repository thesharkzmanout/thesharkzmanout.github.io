# Components and credits

HowieOs 2.0 is an independent remix of the official Lubuntu 26.04.1 LTS amd64
installation image. The upstream Ubuntu package database, repository definitions,
licenses, and copyright notices are included. Ubuntu and Lubuntu marks belong to
their respective owners. The underlying system and installer identify the upstream
distribution so its tools can follow the correct update path.

Original Howie application and build code uses the MIT license in LICENSE.
The offline wiki text, pictures, names, music metadata, and artwork retain their
original rights. The Howie Wiki source is
https://widemouth-howie-universe.obndev.chatgpt.site and the included snapshot is
version 10, dated November 28, 2026. The two new desktop photos were generated for
this project. They are stored as nerith-night.jpg and howie-workstation.jpg.

## Upstream software

- Lubuntu downloads and source information — https://lubuntu.me/downloads/
- Official image and package manifests — https://cdimage.ubuntu.com/lubuntu/releases/26.04/release/
- Ubuntu source archive — https://archive.ubuntu.com/ubuntu/
- Ubuntu package source lookup — https://launchpad.net/ubuntu
- Linux kernel — https://kernel.org/ — GPL-2.0-only with syscall exception
- LXQt — https://lxqt-project.org/ — component-specific GPL/LGPL licenses
- Openbox — http://openbox.org/ — GPL-2.0-or-later
- GTK and PyGObject — https://www.gtk.org/ and https://pygobject.gnome.org/ — LGPL
- Python — https://www.python.org/ — PSF license
- Calamares — https://calamares.io/ — GPL-3.0-or-later
- NetworkManager — https://networkmanager.dev/ — GPL-2.0-or-later
- Firmware — package-specific licenses in /usr/share/doc and /usr/lib/firmware

The original image manifests are in /cdrom/casper, with the exact installed
package records in /var/lib/dpkg. Inspect /usr/share/doc/<package>/copyright for
individual licenses. Source for installed Ubuntu packages can be obtained from
the matching Ubuntu source package in Launchpad or with apt source after enabling
source repositories. Build scripts in this repository contain all Howie-specific
modifications. Source archives contain these modifications and the wiki snapshot.
They do not duplicate the upstream multi-gigabyte distribution source archive.

Broadcom BCM4331 Wi-Fi requires b43 firmware that is fetched by Ubuntu's
firmware-b43-installer package. Use an Ethernet connection or USB tethering for
that installation. The remix includes the kernel driver and a Network Check
launcher to identify the device and display the command.

## Studio and compatibility bundle

The extended image installs Ubuntu packages for LMMS, Ardour, Hydrogen,
FluidR3 General MIDI sounds, Calf, LSP and x42 plugins, Wine, Winetricks,
Falkon, LibreOffice, VLC and Fastfetch. Their individual copyright and license
files are included in /usr/share/doc. Ubuntu package source versions are recorded
in the image's package manifest. Packaged samples and sounds retain their upstream
licenses.

- LMMS — https://lmms.io/ and https://github.com/LMMS/lmms
- Ardour — https://ardour.org/
- Hydrogen — https://hydrogen-music.org/
- Wine — https://www.winehq.org/
- Fastfetch — https://github.com/fastfetch-cli/fastfetch
- Steam installer package — https://packages.ubuntu.com/resolute/steam-installer
- Steam client — https://store.steampowered.com/about/
- GE-Proton11-14 — https://github.com/GloriousEggroll/proton-ge-custom/releases/tag/GE-Proton11-14

The Steam component is Ubuntu's bootstrap installer. The proprietary client is
downloaded and updated by Steam at first launch. Steam's own terms and account
requirements apply. Proton GE is redistributed with its original license and
source references in /opt/howieos/compatibilitytools.d. It is a community Proton
build. Wine and Proton do not guarantee compatibility with individual applications.

The Howie Unicode logo and launcher integrations are original project code/art.
The neofetch command uses Fastfetch with a custom configuration and text logo.
