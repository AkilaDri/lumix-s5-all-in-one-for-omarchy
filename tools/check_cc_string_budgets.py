#!/usr/bin/env python3
"""Check translated/edited Control Center strings against the real panel
font's pixel budget, before editing src/control_center.c.

cc_text() in src/control_center.c draws at CC_FONT_ASCII_W=12 px per ASCII
character and CC_FONT_CJK_W+1=23 px per CJK character, both at the fixed
scale=1 every on-screen call in cc_render_overlay/cc_render_lut_bar uses.
Overrunning a budget below doesn't crash anything -- cc_text() has no
clipping -- it just draws past the edge of its pill/box, readable but
untidy. Budgets here are derived directly from the x-coordinates in
cc_render_overlay()/cc_render_lut_bar() for a 960x640 panel (rail_w=176,
row_w=756, pill_w=276); see the comments next to each constant.
"""
ROW_BUDGET = 37          # row name, text at row_x+16 .. non-selected pill start
ROW_BUDGET_SEL = 30      # row name, selected row (room reserved for the "<" arrow box)
PILL_BUDGET = 21         # value pill interior, selected or not (same pill_w=276)
PAGE_TITLE_BUDGET = 28   # header, from the page-title x to the SD status chip
TAB_BUDGET = 12          # left-rail tab label
DISCLAIMER_BUDGET = 61   # page-7 disclaimer box, full row width
LEGEND_BUDGET = 73       # bottom legend bar, nearly full screen width
LUT_STR_BUDGET = 10      # LUT bar strength pill
LUT_CLOSE_BUDGET = 4     # LUT bar's small "Close"/"Off" pill -- very tight
CHIP_BUDGETS = {"stock(w=88)": 7, "stock(w=104)": 8, "stock(w=124)": 10}


def check(label: str, s: str, budget: int) -> bool:
    n = len(s)
    print(f"{'OK  ' if n <= budget else 'OVER'} {n:3d}/{budget:<3d}  {label}: {s!r}")
    return n <= budget


if __name__ == "__main__":
    import sys

    print(__doc__)
    print("Import this module and call check(label, string, BUDGET) from a one-off")
    print("script when adding or editing a Control Center string.")
    sys.exit(0)
