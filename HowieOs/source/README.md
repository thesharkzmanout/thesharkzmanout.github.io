# HowieOs 2.0 — Nerith Night

HowieOs is an independent 64-bit Lubuntu 26.04.1 LTS remix for Intel and AMD PCs,
with a silver desktop, an offline Howie Wiki and an ELIZA-style Howie chatbot.
The project targets a 2012 Intel MacBook Pro and other x86-64 machines.

The extended build adds Howie Studio, powered by LMMS, plus Ardour, Hydrogen,
instrument sounds, audio effects, Wine, Steam's bootstrap client and Proton GE.
Release images are published after automated package and virtual-machine checks.
Physical MacBook validation is pending.

## Included software

| Purpose | Software |
| --- | --- |
| Desktop | LXQt, Openbox, HowieGlass window theme, generated night-lake wallpaper |
| Beat making | LMMS with its instruments, sample library, piano roll, song editor and mixer |
| Recording and editing | Ardour |
| Drum programming | Hydrogen and its packaged drum library |
| Piano and instruments | FluidR3 General MIDI SoundFont, loadable in LMMS's SF2 Player |
| Effects | Calf, LSP and x42 LV2 plugins for compatible hosts such as Ardour |
| Everyday apps | Falkon browser, LibreOffice, VLC, PCManFM-Qt, FeatherPad, QTerminal |
| Windows applications | Ubuntu Wine packages, 32-bit support and Winetricks |
| Windows games | Steam bootstrap client and GE-Proton11-14 compatibility tool |
| Howie | Offline GTK wiki reader, keyword retrieval and ELIZA-style chat |
| System info | `neofetch` / `howiefetch`, powered by Fastfetch with a Unicode Howie logo |

LMMS and Ardour provide the audio engines. Howie Studio is a project launcher and
integration around LMMS. It does not replace the upstream authors' credits.
Ardour provides recording and waveform editing alongside LMMS's composition tools.

Steam downloads and updates its client on first run. A Steam login is required for
account features and games. Steam also manages its Linux runtime downloads. The
bundled Proton GE files are linked into the user's Steam compatibility-tools folder
when the Steam launcher runs. Select GE-Proton11-14 in a game's Compatibility panel.
Individual Windows applications and games require their own compatibility testing.

## Hardware targets

| Component | Minimum target | Recommended |
| --- | --- | --- |
| CPU | Dual-core x86-64 | Intel Core i5 or similar |
| RAM | 4 GB | 8 GB or more |
| Storage | 40 GB free | 80 GB+ on an SSD, plus game/sample space |
| Display | 1024 × 768 | 1280 × 800 or higher |
| Boot USB | 16 GB | USB 3 where supported |
| Firmware | BIOS or x86-64 UEFI | UEFI on an Intel Mac |

These are project targets. Validation on the user's physical MacBook is pending.
The released image passed a QEMU live-session check with an Ivy Bridge CPU, two
cores and 4 GB RAM. Checks covered the desktop processes, NetworkManager, DHCP,
an HTTP request, package versions, offline Howie lookup, Wiki and LMMS startup,
and the Calamares installer process. The published parts were also downloaded,
joined with the assembly kit and checked against the release SHA-256 sums.
The first desktop revision also booted through UEFI. A complete disk installation,
physical MacBook devices, audio recording and individual games still need testing.
The release includes the package manifest and VM transcript for review.

## Boot and install

Read [the guide](GUIDE.md). Assemble and verify all ISO parts before flashing.
Choose Normal Installation in the live Calamares wizard. Review its disk-change
summary. Back up existing data before using an erase option.

On an Intel Mac, hold Option at startup and choose EFI Boot. Check your keyboard,
graphics, audio, networking, brightness and suspend in the live session first.
Many 2012 models use BCM4331 Wi-Fi. The kernel driver is included, but its firmware
may need `sudo apt install firmware-b43-installer` over Ethernet or USB tethering.
The Howie Network Check launcher reports the network adapters and drivers.

## Build from source

Use a disposable x86-64 Ubuntu build machine with root access, network access,
and at least 40 GB free. The build mounts temporary filesystems, installs packages
inside a temporary Ubuntu root, and cleans up its own mounts at exit.

```sh
sudo apt update
sudo apt install xorriso squashfs-tools squashfs-tools-ng rsync curl unzip python3
curl -fL https://cdimage.ubuntu.com/lubuntu/releases/26.04/release/lubuntu-26.04.1-desktop-amd64.iso -o lubuntu.iso
sudo bash build.sh lubuntu.iso HowieOs-2.0-amd64.iso
```

The upstream image and Proton archive are checksum-pinned in the script. Ubuntu
package versions are resolved from the signed repositories during each build and
recorded in the image and accompanying package manifest. Build output hashes can
vary as package updates become available. The release checksums identify each
published image.

The build uses Lubuntu's minimal filesystem as its foundation and installs native
applications. The stock desktop, kernel, firmware and distribution metadata remain
Ubuntu/Lubuntu packages. The original BIOS and UEFI boot images are replayed by
xorriso. Calamares installs the complete customized filesystem.

## Source layout

- `build.sh` assembles the full image.
- `install-bundle.sh` installs the music and compatibility packages inside it.
- `root/` contains Howie-specific application code, configuration and launchers.
- `assets.zip` contains the wiki snapshot, its images, icons and wallpaper assets
  when the source is published to GitHub.
- `merge.py` preserves vendor metadata when customizing the live installer layer.
- The parent `HowieOs/` directory in the GitHub repository contains the project
  page and local browser chat demo.
- `assembly/` contains ISO download assembly helpers.

The source wiki is https://widemouth-howie-universe.obndev.chatgpt.site.
Its version 10 snapshot from November 28, 2026 contains 43 articles, 120 blog posts
and 32 music release records. Music recordings are available through their original
services. See [THIRD_PARTY.md](THIRD_PARTY.md) and [LICENSE](LICENSE) for credits.
