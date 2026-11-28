# HowieOs installation and first use

HowieOs 2.0 is a 64-bit Lubuntu remix with music tools and Windows compatibility
software. It is a new project with physical MacBook validation still pending.

## Downloads

Download every ISO part and the assembly kit for the same release. Extract the
assembly kit beside the parts. On macOS or Linux, open a terminal in that folder
and run `bash Assemble.command`. On Windows, use `Assemble.ps1` in PowerShell.
The script joins parts in numerical order and verifies SHA-256 against the release
checksums. Keep at least twice the ISO's size free while joining it.

A complete `.iso` file is what the USB writer needs. Keep the release checksum
file with it. Use an image-writing utility to write the ISO to a 16 GB or larger
USB stick. Writing the image replaces the USB stick's contents.

## Intel MacBook Pro

1. Connect the boot USB and an Ethernet cable if available.
2. Turn on the Mac while holding Option. Choose EFI Boot.
3. Start the live desktop. If graphics fail, retry the safe-graphics menu entry.
4. Check the keyboard, trackpad, display, sound, network, brightness and suspend.
5. Open Install from the welcome app or desktop. Choose Normal Installation.
6. Pick the target disk layout and create your account. Review the final changes.
7. After installation, restart and remove the USB when requested.
8. Install the available Ubuntu updates through the package manager.

An erase option removes data from the selected disk. Back up the existing disk
before installation. The installer also offers other layouts depending on what
it detects. Review its actual partition summary on the machine.

## Networking

Use the network icon in the top panel to select a connection. Howie Network Check
shows detected Ethernet and wireless adapters, their active drivers and radio
blocking state.

If the Mac's Wi-Fi card is Broadcom BCM4331, connect Ethernet or USB tethering,
then run the following from a terminal on the installed system.

```sh
sudo apt update
sudo apt install firmware-b43-installer
sudo reboot
```

The package downloads the device firmware. Other MacBook variants can have different
wireless cards. Use the diagnostic output to identify yours before changing drivers.

## Howie Studio and recording

Open Howie Studio (LMMS) from the dock or menu. Its instrument sidebar provides
synthesizers, sample players and SF2 Player. Use the Beat/Bassline Editor for drums,
the Piano Roll for notes and chords, the Song Editor for arrangement, and the FX
Mixer for levels and effects. Save projects in `Music/Howie Studio` or another folder.

For piano, strings and other sampled instruments, add SF2 Player and choose the
installed FluidR3 General MIDI SoundFont from `/usr/share/sounds/sf2`. Select the
instrument patch inside SF2 Player. LMMS's packaged samples and Hydrogen's bundled
library supply drum sounds.

Use Ardour for microphone/instrument recording and waveform editing. The included
Calf, LSP and x42 LV2 plugins appear in compatible hosts such as Ardour. Pick the
correct audio device in each application. Start with a 512-sample or 1024-sample
buffer on the 4 GB MacBook and lower it if playback and recording stay clean.

## Steam, Proton and Wine

Open Steam + Proton GE. The first launch downloads or updates Steam's client.
Sign in with your Steam account. Download a game, open its Properties, then
Compatibility, and select GE-Proton11-14 when a Windows title needs it. Steam may
also download the corresponding Linux runtime.

GE-Proton is a community build of Proton. Valve's Proton versions are also
available through Steam. They can be selected per game.

Older MacBook GPUs may lack the Vulkan features required by newer translation
paths. For a compatible older game, the following per-game launch option selects
Wine's OpenGL renderer. Performance and compatibility vary by title and GPU.

```text
PROTON_USE_WINED3D=1 %command%
```

Wine handles Windows applications outside Steam. Run `winecfg` to create and
configure your Wine environment, or use `wine /path/to/program.exe` for a program.
Application installers and plugins have their own licenses. Compatibility testing
of individual games and commercial Windows audio plugins is still needed.

## Wiki, chat and files

Howie Wiki and Howie AI use the bundled November 28, 2026 snapshot. The wiki reader
searches page titles and includes the house blogs and music catalogue. The chatterbot
uses keyword lookup and ELIZA-style rules. Its lore replies identify a source page.

Live-session changes disappear on reboot unless you deliberately set up persistence.
Files saved after installing to the hard disk persist normally. Audio projects and
game downloads can be large, so leave disk space available for them and system updates.

## Upstream information

- Lubuntu downloads and support dates — https://lubuntu.me/downloads/
- Lubuntu manual — https://manual.lubuntu.me/
- LMMS manual — https://docs.lmms.io/user-manual/
- Ardour manual — https://manual.ardour.org/
- Proton GE source and installation notes — https://github.com/GloriousEggroll/proton-ge-custom
- Ubuntu MacBook networking notes — https://help.ubuntu.com/community/MacBookPro9-2/Utopic
