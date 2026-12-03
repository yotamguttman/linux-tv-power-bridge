# Linux TV Power Bridge

**Status: Beta.** Syntax and mock tests pass. The published package still needs a live retest on the original hardware, and compatibility with other setups is unverified.

Follow GNOME's display power state with HDMI-CEC TV standby and wake. GNOME owns the idle timer and playback inhibition. The optional shortcut sets display standby and uses GNOME's idle monitor to restore display power on input.

The original setup used a Raspberry Pi 5, Raspberry Pi OS Lite 64-bit (Debian 13), GNOME Wayland and a Philips TV with EasyLink. Its migration notes record automatic and manual standby, mouse wake, post-wake audio recovery and a playback inhibition check before the account rename. The packaged scripts have mock coverage. Other TVs, adapters, desktops and Mutter versions need hardware testing.

## Install

Install Bash, systemd user tools (including `busctl`) and `cec-ctl` (Debian's `v4l-utils`). Work from the running GNOME session with permission to access the CEC adapter. Enable CEC on the TV. Use `cec-ctl --list-devices` to identify the adapter. Stop any previous bridge before enabling this one.

Create `~/.config/linux-tv-power-bridge.env` if you need to change these defaults:

```ini
CEC_DEVICE=/dev/cec0
CEC_STANDBY_TARGET=15
WAKE_RESTART_DELAY=5
# WAKE_RESTART_SERVICE=sonos-volume.service
```

Standby defaults to CEC broadcast (15), which can also power off other devices. Set the target to 0 for TV-only standby if supported. Wake sends Image View On to the TV at logical address 0. Enable the optional restart only after installing the named user service.

From this repository:

```sh
mkdir -p ~/.local/bin ~/.config/systemd/user
install -m 755 linux-tv-power linux-tv-standby ~/.local/bin/
install -m 644 linux-tv-power.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now linux-tv-power.service
```

Set the desired Screen Blank interval in GNOME. If you want input to wake the TV while the computer remains running, configure automatic suspend separately. To use manual standby, add a GNOME custom keyboard shortcut with the full path to your installed `linux-tv-standby` executable. Allow the standby transition to finish before moving the mouse. The bridge acts on state transitions after startup. GNOME applications need to inhibit idle for playback to keep the picture on. The scripts use Mutter-specific interfaces and require adaptation for KDE and other desktops.

Check with `journalctl --user -u linux-tv-power.service -b`. Run mock checks with `python3 -m unittest discover` and check syntax with `bash -n linux-tv-power && bash -n linux-tv-standby`.

## Uninstall

Remove the custom shortcut, if configured. Disable and stop the service with `systemctl --user disable --now linux-tv-power.service`. Remove the two installed executables and the installed unit listed above, then run `systemctl --user daemon-reload`. Keep or remove your local environment file as desired.

## License

Copyright (c) 2026 yotamguttman. This project is licensed under the GNU General Public License, version 3 only (GPL-3.0-only). See [LICENSE](LICENSE).
