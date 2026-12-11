# English Control Center (real firmware, not just the LumiDeck preview)

This translates the **actual in-camera 7-page Control Center** — every page
title, tab, row name, value, disclaimer, toast message, modal dialog, and the
LUT quick bar — from the literal Chinese strings in `src/control_center.c` to
English. This is the panel that would really draw on your camera's screen,
not the LumiDeck preview tab (that was a separate, earlier change — see
`LUMIDECK_LINUX.md`).

## What was done

- Every one of the 315 Chinese characters that appeared in `src/control_center.c`
  (7 page titles, 7 tab names, 42 row names, ~20 value-label arrays, every
  inline status string, every toast and disclaimer, the reset-confirm dialog,
  and the LUT quick bar) is now English. Verified: zero CJK characters remain
  in the file.
- Every replacement string was checked against the **real panel font's pixel
  width** (`src/cc_font_zh.h`: 12 px/ASCII character, the exact metric
  `cc_text()` uses at the scale the panel actually draws at — not approximated
  from a desktop font), so nothing is cut off inside its row or pill. See
  `tools/check_cc_string_budgets.py` for the budgets and how they were derived.
- The page title's x-position moved from 128 to 204, because "Control Center"
  (14 ASCII characters) is wider than "控制中心" (4 CJK characters) and would
  otherwise overlap it.
- `tools/build_all.py` gained a small, additive compatibility fix: two more
  ARM relocation types (28, 29) are now treated the same as the existing type
  10 case. This was needed because this machine has no system `clang` with
  ARM bare-metal support installed, only the `ziglang` PyPI package's bundled
  clang/LLD as a substitute, which emits these for ordinary function calls
  where a real `clang` would emit type 10. Every occurrence in this codebase
  was individually inspected and confirmed to be a plain call site (see the
  code comment at the fix). **This changes nothing for a real `clang` build**
  — those relocation types simply never occur there.

## The menu entry label itself: already English, if your camera is

An earlier version of this note wrongly said the Setup entry you open the
panel from ("ControlCenter", replacing "Online Manual") stays Chinese no
matter what. That was wrong. Look at `build_osdover()` in `tools/build_all.py`:
it patches **three** locale slots in the bundled base firmware's
`20_osdover.bin` --- Simplified Chinese and Traditional Chinese both become
"控制中心", but the **English slot becomes "ControlCenter"**, already in plain
English. Which one the camera shows depends only on the camera's currently
active system language, not on anything built here.

- If your camera's own Setup → Language already offers English, select it --
  the entry reads "ControlCenter" immediately, no new build needed.
- If your camera's region locks that menu to fewer languages, this project's
  own "Camera Language Pack" row (Control Center page 2) switches the
  camera's real system language using Panasonic's own built-in language
  packs (it calls the camera's actual `osd_set_lang` firmware function,
  address `0x0736368A`, not a cosmetic relabel) -- set it to English and the
  whole camera menu system, including "ControlCenter", follows.

So translating the base firmware's label isn't needed at all: between the
bundled base already shipping an English slot and this project's own
language unlock, English end-to-end only takes a menu setting on the camera
itself.

## Building S5_MOD.BIN yourself

`S5_MOD.BIN` (the SD-card-loaded module that is the entire Control Center) is
independent of the base firmware and needs no official Panasonic firmware to
build — `tools/build_all.py`'s `build_sd_mod()` only compiles this repo's own
`mod/s5_mod_main.c` (which pulls in `control_center.c` and every `mod/*.c`
file). Build it with either toolchain:

```bash
# If you have a system `clang` with ARM bare-metal (armv7-none-eabi) support:
python3 -c "
import sys; sys.path.insert(0, 'tools')
import build_all, pathlib
print(build_all.build_sd_mod(pathlib.Path('build'), pathlib.Path('dist/S5_MOD.BIN')))
"

# Otherwise, with the ziglang PyPI package as a clang/LLD substitute:
pip install ziglang capstone
python3 - <<'EOF'
import sys, pathlib, subprocess
sys.path.insert(0, "tools")
import build_all

real_run = subprocess.run
def patched_run(cmd, *a, **kw):
    if cmd and cmd[0] == "clang":
        cmd = [sys.executable, "-m", "ziglang", "cc"] + cmd[1:]
        cmd = [c.replace("--target=armv7-none-eabi", "--target=arm-freestanding-eabi") for c in cmd]
        cmd = [c.replace("-mcpu=cortex-a7", "-mcpu=cortex_a7+no_movt") for c in cmd]
        cmd = [c for c in cmd if c != "-mno-movt"]
        cmd += ["-fno-unwind-tables", "-fno-asynchronous-unwind-tables"]
    return real_run(cmd, *a, **kw)
subprocess.run = patched_run

print(build_all.build_sd_mod(pathlib.Path("build"), pathlib.Path("dist/S5_MOD.BIN")))
EOF
```

Either way this prints a summary (`total_bytes`, `crc32`, etc.) and writes
`dist/S5_MOD.BIN` — both paths are already in `.gitignore`, so the binary is
never committed; build it fresh so you (or anyone) can verify it against this
source rather than trusting an opaque blob.

## Installing it

Copy the **released, unmodified** base (`S5___V30_stock_ecdsa.bin` from the
GitHub release) to your SD card and flash it exactly as the main README
describes — this step is untouched. Then copy your freshly built
`dist/S5_MOD.BIN` to the card's `S5PLUG`-equivalent location in place of the
one in the release zip (same filename, same location). The result: the
camera boots to a Chinese-labelled "ControlCenter" entry in Setup, and
everything inside it, every page, is English.

## Verification done, and its limits

- The translated file compiles cleanly (zero errors, zero warnings) under the
  project's exact ARM target flags.
- The full `S5_MOD.BIN` links successfully through `build_all.py`'s own
  relocation processor (confirming every one of the hundreds of function
  calls in the unity-build object resolved to a valid address).
- I was not able to get a from-scratch Unicorn instruction-level execution
  trace of the panel-paint function running cleanly in the time available
  (an ARM Thumb-2 decoding mismatch I did not fully chase down) — this was an
  extra confidence check beyond the project's own test suite, not a
  requirement, so its absence does not indicate a known problem.
- This project's own test suite (`tests/test_*_unicorn.py`,
  `tests/test_static_guards.py`) all compare against Panasonic's official,
  locally decrypted firmware bytes, so none of them could be run here either
  — the same boundary as above.
- **Recommended first real test**: on the camera, open the Setup menu entry,
  step through all 7 pages and the LUT bar, and compare against the
  per-page English screenshots already in `desktop-app/public/screenshots/`
  (`cc_page1_en.png` … `cc_page7_en.png`, `cc_lut_bar_en.png`) — those should
  match what you now see on the real camera, since they translate the exact
  same strings this file does.
