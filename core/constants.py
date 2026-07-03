"""
core/constants.py
-----------------
All shared constants: window dimensions, world coordinate bounds,
UI colours, and available draw colours.
"""

# ── Window / layout ───────────────────────────────────────────
SCREEN_W, SCREEN_H = 1100, 750
UI_PANEL_W  = 220           # left panel width in pixels
CANVAS_X    = UI_PANEL_W    # canvas starts after the panel
CANVAS_W    = SCREEN_W - UI_PANEL_W
CANVAS_H    = SCREEN_H

# ── World coordinate window (logical drawing space) ───────────
WORLD_LEFT   = -10.0
WORLD_RIGHT  =  10.0
WORLD_BOTTOM =  -7.5
WORLD_TOP    =   7.5

# ── Tool / mode names ─────────────────────────────────────────
MODES = ["line", "polyline", "polygon", "select"]
MODE_KEYS = {"line": "L", "polyline": "P", "polygon": "G", "select": "S"}

# Transform sub-modes, only meaningful while MODES == "select"
TRANSFORM_MODES = ["translate", "rotate", "scale"]
TRANSFORM_KEYS  = {"translate": "T", "rotate": "R", "scale": "E"}

# ── UI colour palette ─────────────────────────────────────────
COLORS = {
    "bg":           (0.12, 0.12, 0.16),
    "panel":        (0.16, 0.16, 0.20),
    "panel_border": (0.30, 0.30, 0.35),
    "text":         (0.90, 0.90, 0.95),
    "text_dim":     (0.50, 0.50, 0.58),
    "accent":       (0.25, 0.60, 1.00),
    "accent_hi":    (0.35, 0.75, 1.00),
    "sel":          (1.00, 0.75, 0.10),
    "grid":         (0.20, 0.20, 0.25),
    "canvas_bg":    (0.10, 0.10, 0.13),
    "handle":       (1.00, 0.40, 0.10),
}

# ── Draw colours available to the user ───────────────────────
DRAW_COLORS = [
    (1.00, 0.35, 0.35),  # red
    (0.35, 0.85, 0.45),  # green
    (0.35, 0.55, 1.00),  # blue
    (1.00, 0.85, 0.25),  # yellow
    (0.85, 0.35, 1.00),  # purple
    (0.25, 0.95, 0.95),  # cyan
    (1.00, 0.55, 0.15),  # orange
    (1.00, 1.00, 1.00),  # white
]
