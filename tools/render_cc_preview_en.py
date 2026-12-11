#!/usr/bin/env python3
"""Render English-translated previews of the in-camera Control Center.

What this is: every string below is a direct, line-for-line translation of
the literal Chinese text in src/control_center.c (PAGE_TITLES, TAB_NAMES,
ROW_NAMES, and every value-label array such as VID_V2_LABELS, BITRATE_LABELS,
etc.), with layout, colours and geometry copied from the same file's drawing
code (cc_render_overlay, cc_render_lut_bar): header bar at y=0..50, left rail
176px wide with 7 tabs at y=56 + 64px steps, rows at y=56 + 74px steps,
68px tall, value pills 276x40 aligned to the row's right edge, and the same
#000000/#0A0A0C/#FFB316 colour constants. The per-row values shown are the
same demo state the project's own QEMU captures show (docs/screenshots/).

What this is NOT: a byte-identical capture. The real cc_page*.png screenshots
in docs/screenshots/ are rendered by tools/capture_emulator_ui.py, which runs
the actual compiled S5_MOD.BIN inside QEMU against Panasonic's real decrypted
firmware and replays its literal OpenVG draw calls. That needs the official
S5 firmware decrypted locally, which this script deliberately does not do.
If byte-accurate captures are wanted later, translate the string tables in
src/control_center.c itself (same arrays, same indices), rebuild, and run
that pipeline — this script's text and layout already match what that would
produce.

Usage:
    .venv/bin/python tools/render_cc_preview_en.py
Writes <name>_en.png next to each existing docs/screenshots/<name>.png, and
copies them into desktop-app/public/screenshots/ for LumiDeck to serve.
"""
from __future__ import annotations

import pathlib
import shutil

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DOCS = ROOT / "docs" / "screenshots"
OUT_APP = ROOT / "desktop-app" / "public" / "screenshots"

W, H = 960, 640

# Colours, copied from the COL_* constants in src/control_center.c (their
# RGBA32F words decoded to 0..255 bytes).
BG = (0, 0, 0)
HEADER = (10, 10, 12)
RAIL = (12, 12, 14)
ROW_EVEN = (8, 8, 8)
ROW_ALT = (17, 17, 17)
ROW_SEL = (255, 179, 22)   # Lumix amber
BORDER = (60, 60, 60)
WHITE = (220, 220, 220)
MUTED = (140, 140, 140)
DARK_TXT = (8, 8, 8)
PILL_OFF = (30, 30, 32)
GREEN = (52, 199, 89)
AMBER = (255, 179, 22)
RED = (255, 59, 48)
SCRIM = (0, 0, 0)

FONT_PATH = "/usr/share/fonts/noto/NotoSansMono-Regular.ttf"
if not pathlib.Path(FONT_PATH).exists():
    FONT_PATH = "/usr/share/fonts/noto/NotoSansMono-Light.ttf"


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


F_HEAD = font(16)
F_ROW = font(19)
F_VAL = font(18)
F_SMALL = font(15)
F_TAB = font(18)


def text(d: ImageDraw.ImageDraw, xy, s, fill, f=F_ROW):
    d.text(xy, s, fill=fill, font=f)


def rect(d: ImageDraw.ImageDraw, x, y, w, h, fill):
    if w <= 0 or h <= 0:
        return
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=fill)


TAB_NAMES = ["1 Video", "2 Photo", "3 LUT", "4 Flash", "5 Monitor", "6 System", "7 Experimental"]
PAGE_TITLES = [
    "Video Quality", "Photo & Computational", "LUT & Film", "Flash & Sound",
    "Monitor & Hardware", "System & Settings", "Experimental (Caution)",
]

# Each page: list of (row_name, value_text, pill_colour, selected?)
# Values and colours are taken straight from the switch(i) block in
# cc_render_overlay for the same demo state shown in the project's own
# docs/screenshots/cc_page*.png.
PAGES: list[list[tuple[str, str, tuple[int, int, int], bool]]] = [
    [  # 1 Video
        ("Video Format Unlock", "Full Cinema (True24p)", ROW_SEL, True),
        ("Widescreen Aspect", "24p/25p Widescreen", GREEN, False),
        ("ALL-I Intra Codec", "On (NTSC, 13 presets)", GREEN, False),
        ("S&Q 10-bit 1080", "Off", PILL_OFF, False),
        ("HEVC High Bitrate", "265 Mbps (High Bitrate)", AMBER, False),
        ("HDMI & Rec Time", "No Drop + Unlimited", GREEN, False),
        ("Cinema Mode (Zero Proc.)", "On (Zero Sharpen/NR)", GREEN, False),
    ],
    [  # 2 Photo
        ("Handheld 96MP", "On (8-frame, 60s)", ROW_SEL, True),
        ("Live Electronic ND", "ND4 (-2EV)", GREEN, False),
        ("Timelapse AE Priority", "Shutter Priority (up to 30s)", GREEN, False),
        ("Dual Native ISO Lock", "Locked High Gain (HCG)", AMBER, False),
        ("Camera Language Pack", "Simplified Chinese", GREEN, False),
    ],
    [  # 3 LUT
        ("Live LUT Slot", "SD01: Kodak_2383_Print", ROW_SEL, True),
        ("Bind LUT to Style", "Follow Global", PILL_OFF, False),
        ("LUT Blend Strength", "100% Full Strength", GREEN, False),
        ("LUT Hotkey Mapping", "Fn: Live LUT Select", GREEN, False),
        ("In-Camera Format Factory", "Live Photo 3s", GREEN, False),
        ("Film & Date Stamp", "Date Frame Stamp", GREEN, False),
        ("Apply to All Photo Styles", "V-Log/Custom Only", AMBER, False),
    ],
    [  # 4 Flash
        ("TTL Flash Latency Cut", "Adaptive Flash", ROW_SEL, True),
        ("Flash-In Auto 120fps", "EVF 120fps", GREEN, False),
        ("M-Mode Burst Speedup", "On (Full-speed 6.66fps)", GREEN, False),
        ("Legacy 3rd-Party Flash", "Standard (Pre-flash OK)", PILL_OFF, False),
        ("Fn2 Live Flash Preview", "Fn2 Preview On", GREEN, False),
        ("Camera Sounds & FX", "Mute AF Beep", GREEN, False),
        ("Custom Menu Background", "Off", PILL_OFF, False),
    ],
    [  # 5 Monitor
        ("Hardware WFM / Vectorscope", "Hardware Waveform (WFM)", ROW_SEL, True),
        ("WFM Position & Size", "Bottom-Right / Medium", AMBER, False),
        ("Cinema Monitor HUD", "Top NTC Temperature", GREEN, False),
        ("Safe-Area Frame Guide", "2.39:1 Widescreen", AMBER, False),
        ("Power-Off Shutter Guard", "On (Batt. Check + Curtain)", GREEN, False),
        ("SD/Album Lag Fix", "High-Speed Anti-Lag (600mA)", GREEN, False),
    ],
    [  # 6 System
        ("Control Center Theme", "Stock Amber", AMBER, True),
        ("Playback Double-LUT Fix", "On (Prevents Double-LUT)", GREEN, False),
        ("96MP Frame-Drop Guard", "On (Stability Guard)", GREEN, False),
        ("Rescan SD & Config", "[SET: Rescan SD]", AMBER, False),
        ("Save Config & Exit", "[Save Config & Exit]", GREEN, False),
        ("Factory Reset (Full Rollback)", "[Factory Reset]", RED, False),
    ],
    [  # 7 Experimental
        ("AI Focus Tracking Boost", "Off", ROW_SEL, True),
        ("LiDAR Focus Toggle", "Off", PILL_OFF, False),
        ("Wi-Fi Keep UHS-II", "Off", PILL_OFF, False),
        ("Disable All Experimental", "[SET: Disable All]", RED, False),
    ],
]

LEGEND = "Tap/D-pad: select & switch   Left/Right <>: adjust   SET: confirm/opacity   Play: exit"
LEGEND_P7 = "Disclaimer: every item on this page is experimental — enable with caution, at your own risk"
DISCLAIMER_1 = "Disclaimer: this page is experimental, not fully validated on hardware"
DISCLAIMER_2 = "Off by default. Enable at your own risk; one tap disables all."


def render_page(page: int) -> Image.Image:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # Header
    rect(d, 0, 0, W, 50, HEADER)
    rect(d, 0, 50, W, 1, BORDER)
    rect(d, 14, 12, 6, 26, AMBER if page != 6 else AMBER)
    text(d, (28, 13), "Control Center", WHITE, F_HEAD)
    text(d, (190, 13), PAGE_TITLES[page], AMBER, F_HEAD)

    sd_w = 104
    rect(d, W - 418, 11, sd_w, 28, GREEN)
    text(d, (W - 410, 13), "[Loaded]", DARK_TXT, F_SMALL)
    text(d, (W - 282, 13), "LUT:", MUTED, F_SMALL)
    text(d, (W - 234, 13), "4", AMBER, F_SMALL)
    text(d, (W - 196, 13), "H:", MUTED, F_SMALL)
    text(d, (W - 170, 13), "7", AMBER, F_SMALL)
    text(d, (W - 122, 13), f"{page + 1}/7", MUTED, F_SMALL)
    rect(d, W - 72, 9, 58, 32, PILL_OFF)
    text(d, (W - 50, 13), "X", WHITE, F_SMALL)

    # Left rail
    rail_w = 176
    rect(d, 0, 51, rail_w, H - 105, RAIL)
    rect(d, rail_w, 51, 1, H - 105, BORDER)
    tab_y0, tab_h, tab_gap = 56, 58, 64
    for t, name in enumerate(TAB_NAMES):
        ty = tab_y0 + t * tab_gap
        is_cur = t == page
        rect(d, 6, ty, rail_w - 12, tab_h, PILL_OFF if is_cur else RAIL)
        if is_cur:
            rect(d, 6, ty, 6, tab_h, AMBER)
        text(d, (22, ty + 16), name, AMBER, F_TAB)

    # Rows
    row_x = rail_w + 8
    row_w = W - rail_w - 28
    row_y0, row_h, row_gap = 56, 68, 74
    rows = PAGES[page]
    for i, (name, val, pill, selected) in enumerate(rows):
        ry = row_y0 + i * row_gap
        bg = ROW_SEL if selected else (ROW_ALT if i % 2 else ROW_EVEN)
        rect(d, row_x, ry, row_w, row_h, bg)
        if not selected:
            rect(d, row_x, ry + row_h - 1, row_w, 1, BORDER)
        text(d, (row_x + 16, ry + 20), name, DARK_TXT if selected else WHITE, F_ROW)

        pill_w, pill_h = 276, 40
        if selected:
            px = row_x + row_w - pill_w - 58
            py = ry + (row_h - pill_h) // 2
            rect(d, px - 46, py, 40, pill_h, HEADER)
            text(d, (px - 32, py + 7), "<", AMBER, F_VAL)
            rect(d, px, py, pill_w, pill_h, BG)
            text(d, (px + 12, py + 7), val, WHITE, F_VAL)
            rect(d, px + pill_w + 6, py, 40, pill_h, HEADER)
            text(d, (px + pill_w + 20, py + 7), ">", AMBER, F_VAL)
        else:
            px = row_x + row_w - pill_w - 14
            py = ry + (row_h - pill_h) // 2
            rect(d, px, py, pill_w, pill_h, pill)
            fg = DARK_TXT if pill != PILL_OFF else WHITE
            text(d, (px + 12, py + 7), val, fg, F_VAL)

    if page == 6:
        dy = row_y0 + len(rows) * row_gap + 14
        dh = 140
        rect(d, row_x, dy, row_w, dh, HEADER)
        rect(d, row_x, dy, row_w, 1, BORDER)
        rect(d, row_x, dy + dh - 1, row_w, 1, BORDER)
        rect(d, row_x, dy, 6, dh, AMBER)
        text(d, (row_x + 22, dy + 28), DISCLAIMER_1, AMBER, F_ROW)
        text(d, (row_x + 22, dy + 78), DISCLAIMER_2, WHITE, F_ROW)

    # Scrollbar
    sb_x, sb_y, sb_h = W - 14, 56, 512
    thumb_h = sb_h // 7
    rect(d, sb_x, sb_y, 6, sb_h, (36, 36, 36))
    rect(d, sb_x, sb_y + page * thumb_h, 6, thumb_h, MUTED)

    # Bottom legend
    rect(d, 0, 586, W, 54, HEADER)
    rect(d, 0, 586, W, 1, BORDER)
    text(d, (20, 600), LEGEND_P7 if page == 6 else LEGEND, AMBER if page == 6 else MUTED, F_SMALL)

    return im


def render_lut_bar() -> Image.Image:
    im = Image.new("RGB", (W, H), (90, 90, 90))  # stand-in live-view grey
    d = ImageDraw.Draw(im)
    bw, bh = 920, 148
    bx, by = (W - bw) // 2, H - bh - 12
    rect(d, bx - 1, by - 1, bw + 2, bh + 2, BORDER)
    rect(d, bx, by, bw, bh, SCRIM)
    rect(d, bx, by, bw, 3, AMBER)
    text(d, (bx + 18, by + 11), "Live LUT", AMBER, F_ROW)

    rect(d, bx + 148, by + 8, 134, 30, PILL_OFF)
    rect(d, bx + 148, by + 8, 134, 1, BORDER)
    text(d, (bx + 158, by + 11), "Strength 100%", WHITE, F_SMALL)

    text(d, (bx + bw - 228, by + 11), "SD LUT:", MUTED, F_SMALL)
    text(d, (bx + bw - 142, by + 11), "4", AMBER, F_SMALL)
    rect(d, bx + bw - 82, by + 8, 66, 30, ROW_ALT)
    text(d, (bx + bw - 68, by + 11), "Close", WHITE, F_SMALL)

    cy, ch = by + 48, 52
    side_w = 228
    mid_w = bw - side_w * 2 - 48
    rect(d, bx + 16, cy + 4, side_w, ch - 8, ROW_ALT)
    text(d, (bx + 26, cy + 14), "SD04: Portra_400", MUTED, F_SMALL)

    mx = bx + 16 + side_w + 8
    rect(d, mx - 1, cy - 1, mid_w + 2, ch + 2, BORDER)
    rect(d, mx, cy, mid_w, ch, AMBER)
    text(d, (mx + 14, cy + 14), "<", DARK_TXT, F_ROW)
    text(d, (mx + 40, cy + 14), "SD01: Kodak_2383_Print", DARK_TXT, F_ROW)
    text(d, (mx + mid_w - 28, cy + 14), ">", DARK_TXT, F_ROW)

    rx = mx + mid_w + 8
    rect(d, rx, cy + 4, side_w, ch - 8, ROW_ALT)
    text(d, (rx + 12, cy + 14), "SD02: Phantom_Neo", MUTED, F_SMALL)

    text(d, (bx + 18, by + bh - 34), "◀▶/Tap: switch LUT   ▲▼: ±10   SET/Play/Close: exit", MUTED, F_SMALL)
    return im


def render_hud() -> Image.Image:
    im = Image.new("RGB", (W, H), (60, 60, 60))
    d = ImageDraw.Draw(im)
    cx, cy = W // 2, H // 2
    d.line([(cx, 80), (cx, H - 80)], fill=WHITE, width=2)
    d.line([(80, cy), (W - 80, cy)], fill=WHITE, width=2)
    text(d, (24, 24), "38.5°C", GREEN, F_HEAD)
    text(d, (W - 160, 24), "2.39:1", AMBER, F_HEAD)
    return im


def render_overview(page_imgs: list[Image.Image], lut_bar_img: Image.Image) -> Image.Image:
    tiles = page_imgs + [lut_bar_img]
    tw, th, pad = 468, 312, 16
    gw = tw * 4 + pad * 5
    gh = th * 2 + pad * 3
    grid = Image.new("RGB", (gw, gh), (8, 10, 14))
    for idx, im in enumerate(tiles):
        col, row = idx % 4, idx // 4
        resized = im.resize((tw, th), Image.Resampling.LANCZOS)
        grid.paste(resized, (pad + col * (tw + pad), pad + row * (th + pad)))
    return grid


def main() -> None:
    OUT_DOCS.mkdir(parents=True, exist_ok=True)
    OUT_APP.mkdir(parents=True, exist_ok=True)

    page_imgs = [render_page(p) for p in range(7)]
    lut_bar_img = render_lut_bar()
    hud_img = render_hud()
    overview_img = render_overview(page_imgs, lut_bar_img)

    named = (
        [(f"cc_page{p + 1}_en.png", page_imgs[p]) for p in range(7)]
        + [("cc_lut_bar_en.png", lut_bar_img), ("cc_hud_overlay_en.png", hud_img),
           ("cc_overview_grid_en.png", overview_img)]
    )
    for name, im in named:
        im.save(OUT_DOCS / name, format="PNG", optimize=True)
        shutil.copyfile(OUT_DOCS / name, OUT_APP / name)
        print("wrote", name)


if __name__ == "__main__":
    main()
