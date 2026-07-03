"""
ui/panel.py
-----------
Draws the left-side control panel using OpenGL primitives and
pygame-based text rendering.  Reads application state but does
not mutate it.
"""

from OpenGL.GL import (
    glColor3f, glLineWidth,
    glBegin, glEnd, glVertex2f,
    GL_LINES,
)
from core.constants import (
    SCREEN_W, SCREEN_H, UI_PANEL_W, CANVAS_X,
    COLORS, DRAW_COLORS,
)
from renderer.gl_utils import (
    draw_rect_filled, draw_rect_outline, render_text_gl,
)


def draw_panel(app) -> None:
    """
    Render the full UI panel.  *app* is the MiniPaintApp instance,
    accessed read-only for its current state.
    """
    pw  = UI_PANEL_W
    pad = 10
    lh  = 20     # base line height

    # ── Background ────────────────────────────────────────────
    draw_rect_filled(0, 0, pw, SCREEN_H, COLORS["panel"])
    draw_rect_outline(0, 0, pw, SCREEN_H, COLORS["panel_border"], 1.0)

    # Vertical separator between panel and canvas
    glColor3f(*COLORS["panel_border"])
    glLineWidth(1.5)
    glBegin(GL_LINES)
    glVertex2f(pw, 0)
    glVertex2f(pw, SCREEN_H)
    glEnd()

    # ── Layout state (mutable within this function only) ──────
    y = [12]   # wrapped in list so nested helpers can mutate it

    def txt(text, color=COLORS["text"], size=13):
        render_text_gl(text, pad, y[0], color, size)
        y[0] += lh

    def sep():
        glColor3f(*COLORS["panel_border"])
        glLineWidth(1)
        glBegin(GL_LINES)
        glVertex2f(4,      y[0] + 4)
        glVertex2f(pw - 4, y[0] + 4)
        glEnd()
        y[0] += 8

    # ── Title ─────────────────────────────────────────────────
    render_text_gl("MINI PAINT", pad, y[0], COLORS["accent"], 16)
    y[0] += 24

    # ── Breadcrumb — one line showing the whole state hierarchy ─
    if app.mode == "select" and app.selected_shape:
        crumb = f"Select \u25b8 {app.transform_mode.title()}"
    else:
        crumb = app.mode.title()
    txt(f"MODE: {crumb}", COLORS["sel"], 12)
    sep()

    # ── Tools ────────────────────────────────────────────────
    txt("TOOLS   [Tab] cycle", COLORS["accent_hi"], 12)
    for num, (key, name) in enumerate([("L", "Line"), ("P", "Polyline"), ("G", "Polygon"), ("S", "Select")], 1):
        active = app.mode == name.lower()
        col    = COLORS["accent"] if active else COLORS["text_dim"]
        prefix = "▶ " if active else "  "
        txt(f"{prefix}[{num}/{key}]  {name}", col, 13)
    sep()

    # ── Polygon sides (only in polygon mode) ─────────────────
    if app.mode == "polygon":
        txt(f"POLYGON SIDES: {app.poly_sides}", COLORS["text"], 13)
        txt("[+/-] to change", COLORS["text_dim"], 11)
        sep()

    # ── Colour palette ────────────────────────────────────────
    txt("COLOR  [ [ / ] ] cycle", COLORS["accent_hi"], 12)
    _draw_color_swatches(app.color_idx, y[0], pw, pad)

    sw_size = 20
    sw_gap  = 4
    # How many swatches per row?
    per_row = (pw - 2 * pad) // (sw_size + sw_gap)
    rows    = (len(DRAW_COLORS) + per_row - 1) // per_row
    y[0]   += rows * (sw_size + sw_gap) + 6
    sep()

    # ── Transforms — only truly active in Select mode ─────────
    transform_ready = app.mode == "select"
    header_col = COLORS["accent_hi"] if transform_ready else COLORS["text_dim"]
    txt("TRANSFORM   [Tab] cycle", header_col, 12)

    if not transform_ready:
        txt("Press [S] or [4] to Select", COLORS["text_dim"], 11)
        txt("a shape and enable this",    COLORS["text_dim"], 11)
    else:
        for key, tm in [("T", "translate"), ("R", "rotate"), ("E", "scale")]:
            active = app.transform_mode == tm
            col    = COLORS["accent"] if active else COLORS["text_dim"]
            prefix = "\u25b6 " if active else "  "
            txt(f"{prefix}[{key}]  {tm.title()}", col, 13)
        if app.selected_shape:
            txt("Arrow keys to apply", COLORS["text_dim"], 11)
            txt("Drag shape to move",  COLORS["text_dim"], 11)
        else:
            txt("Click a shape first", COLORS["text_dim"], 11)
    sep()

    # ── Line width ───────────────────────────────────────────
    txt(f"LINE WIDTH: {app.line_width:.1f}", COLORS["text"], 13)
    txt("[,] thinner  [.] wider", COLORS["text_dim"], 11)
    sep()

    # ── Actions ──────────────────────────────────────────────
    txt("ACTIONS", COLORS["accent_hi"], 12)
    txt("[Del]  Delete selected",   COLORS["text_dim"], 12)
    txt("[Ctrl+Z] Undo last",       COLORS["text_dim"], 12)
    txt("[Ctrl+C] Clear all",       COLORS["text_dim"], 12)
    txt("[Esc]  Cancel / Deselect", COLORS["text_dim"], 12)
    sep()

    # ── Shape count / selection info ─────────────────────────
    txt(f"Shapes: {len(app.shapes)}", COLORS["text_dim"], 12)
    if app.selected_shape:
        sh = app.selected_shape
        txt(f"Sel: #{sh.id} {type(sh).__name__}", COLORS["sel"], 12)

    # ── Status bar at panel bottom ────────────────────────────
    status_y = SCREEN_H - 36
    draw_rect_filled(0, status_y - 4, pw, 40, (0.10, 0.10, 0.14))
    glColor3f(*COLORS["panel_border"])
    glLineWidth(1)
    glBegin(GL_LINES)
    glVertex2f(0,  status_y - 4)
    glVertex2f(pw, status_y - 4)
    glEnd()
    msg = app.status_msg if len(app.status_msg) <= 26 else app.status_msg[:25] + "…"
    render_text_gl(msg, pad, status_y, COLORS["text"], 11)

    # ── Keyboard cheat-sheet at the bottom of the canvas ─────
    # draw_canvas_hints(app)


def _draw_color_swatches(active_idx: int, top_y: int, pw: int, pad: int) -> None:
    """Draw the colour swatch grid; highlight the active swatch."""
    sw_size = 20
    sw_gap  = 4
    per_row = (pw - 2 * pad) // (sw_size + sw_gap)

    from OpenGL.GL import (
        glColor3f, glBegin, glEnd, glVertex2f, glLineWidth,
        GL_QUADS, GL_LINE_LOOP,
    )

    for i, c in enumerate(DRAW_COLORS):
        col = i % per_row
        row = i // per_row
        bx  = pad + col * (sw_size + sw_gap)
        by  = top_y + 2 + row * (sw_size + sw_gap)
        gy  = by   # ortho already maps y=0 -> top directly; no flip needed

        glColor3f(*c)
        glBegin(GL_QUADS)
        glVertex2f(bx,          gy)
        glVertex2f(bx + sw_size, gy)
        glVertex2f(bx + sw_size, gy + sw_size)
        glVertex2f(bx,          gy + sw_size)
        glEnd()

        if i == active_idx:
            glColor3f(*COLORS["sel"])
            glLineWidth(2.5)
            glBegin(GL_LINE_LOOP)
            glVertex2f(bx - 1,          gy - 1)
            glVertex2f(bx + sw_size + 1, gy - 1)
            glVertex2f(bx + sw_size + 1, gy + sw_size + 1)
            glVertex2f(bx - 1,          gy + sw_size + 1)
            glEnd()

