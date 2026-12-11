# Running LumiDeck on Linux (Omarchy / Arch)

LumiDeck (`desktop-app/`) only shipped Mac and Windows installers. Its own code
already had working Linux logic underneath (the USB bridge uses `pyusb`/`libusb`
on any non-Windows OS, and SD-card eject already had a `udisksctl` path) — only
the packaging was missing a Linux target. This has now been built, run, and
verified on this machine:

- `desktop-app/electron-builder.yml` gained a `linux:` target (AppImage, x64).
- `desktop-app/package.json` gained a `dist:linux` script.
- Three `winusbStatus` call sites (`src/core/usbBridge.ts`,
  `src/core/webUsbS5.ts`, `electron/main.ts`) now report `linux_native` on
  Linux instead of mislabelling it `macos_native`; the USB guidance text
  mentions the udev rule below instead of Zadig.
- `linux/99-lumix-s5-service.rules`: a udev rule, the Linux equivalent of
  installing Zadig's WinUSB driver on Windows.
- `build/icon.png`: a plain, brand-neutral app icon (the repo shipped none;
  the Mac/Windows builds reference icon files that also don't exist in the
  repo and must be supplied before building those).

Verified on this machine: `npm run typecheck`, `npm test` (all 8 suites,
including the SD-eject test), `npm run build`, a live `npm start`-equivalent
run with a real window on Wayland, and a packaged
`LumiDeck-1.0.1-linux-x86_64.AppImage` that launched and rendered correctly
(auto-detected the system's Chinese locale). Nothing was connected to a
camera — this only proves the app itself runs on Linux.

## One-time setup

```bash
cd "desktop-app"
npm install --no-audit --no-fund

# This environment's npm install didn't actually unpack Electron's own
# binary (dist/ had only a locales/ folder) despite downloading it fine.
# If `node_modules/.bin/electron --version` fails with "Electron failed
# to install correctly", re-extract it from npm's own cache by hand:
EDIR="node_modules/electron"
VER=$(node -p "require('$EDIR/package.json').version")
CACHE=$(find ~/.cache/electron -name "electron-v${VER}-linux-x64.zip" | head -1)
unzip -q "$CACHE" -d /tmp/electron-extract
cp -a /tmp/electron-extract/. "$EDIR/dist/"
chmod +x "$EDIR/dist/electron" "$EDIR/dist/chrome-sandbox" "$EDIR/dist/chrome_crashpad_handler"
printf 'electron' > "$EDIR/path.txt"
rm -rf /tmp/electron-extract
node_modules/.bin/electron --version   # should print the version, not throw
```

## Run it without packaging (fastest, for development)

```bash
cd "desktop-app"
npm run build
node_modules/.bin/electron .
```

## Build the AppImage

```bash
cd "desktop-app"
npm run dist:linux
# -> release/LumiDeck-1.0.1-linux-x86_64.AppImage
```

AppImages need FUSE to mount and run directly. Omarchy doesn't install it by
default:

```bash
sudo pacman -S fuse2
chmod +x release/LumiDeck-1.0.1-linux-x86_64.AppImage
./release/LumiDeck-1.0.1-linux-x86_64.AppImage
```

Without `fuse2`, it still runs via its built-in extraction mode (slower to
start, no installation needed):

```bash
./release/LumiDeck-1.0.1-linux-x86_64.AppImage --appimage-extract-and-run
```

## USB access for Step 1 (service-mode bypass)

The camera's service-mode interface (`04DA:2370`) needs a udev rule so a
normal user account can open it — this is the Linux equivalent of running
Zadig to install WinUSB on Windows:

```bash
sudo cp linux/99-lumix-s5-service.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger
```

Then power the camera into service mode (Single drive + P mode, hold
PLAY + AF-ON while switching on) and plug it in; replug if it was already
connected when the rule was installed.

LumiDeck's Step 1 shells out to `python3 tools/s5svc.py`, which needs `pyusb`:

```bash
# from the repo root (research/lumix-s5-all-in-one/)
python3 -m venv .venv
.venv/bin/pip install pyusb
```

`libusb` itself (`pacman -Q libusb`) is already present on a default Omarchy
install.

## What this does not change

- No camera has been touched. Nothing here flashes, bypasses, or writes to a
  real DC-S5 — only the desktop app was built and run.
- The project's own status is unchanged: `hardware_tested: false` for the
  firmware itself, and the one real-camera tester (GitHub issue #1) reports
  the JPEG LUT still saves grey photos. See `../NOTES-all-in-one.md`.
- Build-your-own icons are still missing for the Mac (`build/icon.icns`) and
  Windows (`build/icon.ico`) targets; only the Linux one was created here.
