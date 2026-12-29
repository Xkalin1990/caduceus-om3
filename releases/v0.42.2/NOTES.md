# Caduceus for OM-3 v0.42.2

**Maintenance and reliability update to v0.42.1:** fixes Picture Mode arrow-button handling, the Film ISO burst guard timer, LookLab `FILMS.BIN` / `.costyle` import edge cases, and `patch.py` card-update safety, alongside the live-view Border band fixes.

**Fixes**
- **Border live-view band** (`editor.s`): clear stale live-view bands when switching custom modes to a mode without a Border, clear the stale `bz_row` flag when leaving live-picture screens, and guard against drawing bands built for another aspect ratio or display mode.
- **Picture Mode on arrow buttons** (`pmbtn.s`): fixed event bit tests for `PM_UP`-spaced arrow events (`+0/+4/+8/+12` presses, `+1/+5/+9/+13` releases) so Down and Right arrows work and Up/Left releases exit `PM_OKST` cleanly, and applied the `Direct Function` (`PM_PAD == 2`) check to Left and Right arrows too.
- **Film ISO burst guard** (`isoblock.s`): fixed the `USCLK` countdown subtraction (`pb_t0 - USCLK`) so the 4-rewrites-in-20ms guard triggers properly instead of underflowing.
- **Installer (`firmware/patch.py`)**: preserve `CURVES.BIN` when keeping custom films on the card, and remove stale `.BIN` files from `OM3MOD` before writing a new build.
- **LookLab (`webapp/src/main.ts`, `convert.ts`)**: always decode `FILMS.BIN` (`OMFS`) with v0.41+ Border rules so positive `Border` (`+1..+5`) is not misread as legacy Art Effect, and fix `.costyle` `VignettingAmount` import sign to match export.

Everything else is as in [v0.42.1](../v0.42.1/NOTES.md) and [v0.42](../v0.42/NOTES.md), the films included.

**One release, both builds.** The launcher asks which you want: the firmware build (Caduceus written into the camera's firmware) or the SD card build (only a small loader is flashed; Caduceus is read from the card at each switch-on).

**Firmware Version screen:** shows "Caduceus : 0.42.2".

**Make it and copy it:** run `python3 firmware/patch.py --release v0.42.2` (with `--sd` for the SD card build).
