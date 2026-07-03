"""
renderer/canvas.py
------------------
Draws the canvas content each frame:
  - All committed shapes
  - Live dashed preview while a shape is being drawn
"""

import math
from OpenGL.GL import (
    glColor4f, glLineWidth, glPointSize,
    glBegin, glEnd, glVertex2f,
    glEnable, glDisable,
    GL_LINES, GL_LINE_STRIP, GL_LINE_LOOP, GL_POINTS,
    GL_LINE_STIPPLE, glLineStipple,
)
from core.math_utils import dist2d, regular_polygon_vertices
from .gl_utils import draw_canvas_grid, gl_setup_canvas, gl_setup_screen, draw_rect_filled
from core.constants import CANVAS_X, CANVAS_W, CANVAS_H, COLORS


def draw_canvas_background() -> None:
    """Fill the canvas rectangle (called in screen-coord mode)."""
    draw_rect_filled(CANVAS_X, 0, CANVAS_W, CANVAS_H, COLORS["canvas_bg"])


def draw_all_shapes(shapes: list) -> None:
    """Render every committed shape."""
    for shape in shapes:
        shape.draw()


def draw_preview(app_state: dict) -> None:
    """
    Draw a dashed ghost preview of the shape currently being created.

    Expected keys in *app_state*:
        drawing       bool
        mode          str
        preview_end   tuple | None
        start_wx/wy   float
        poly_points   list
        poly_sides    int
        active_color  tuple
        line_width    float
    """
    if not app_state["drawing"] or app_state["preview_end"] is None:
        return

    px, py     = app_state["preview_end"]
    color      = app_state["active_color"]
    mode       = app_state["mode"]
    line_width = app_state["line_width"]

    glColor4f(*color, 0.55)
    glLineWidth(line_width)
    glEnable(GL_LINE_STIPPLE)
    glLineStipple(2, 0xAAAA)

    if mode == "line":
        glBegin(GL_LINES)
        glVertex2f(app_state["start_wx"], app_state["start_wy"])
        glVertex2f(px, py)
        glEnd()

    elif mode == "polyline" and app_state["poly_points"]:
        glBegin(GL_LINE_STRIP)
        for pt in app_state["poly_points"]:
            glVertex2f(*pt)
        glVertex2f(px, py)
        glEnd()
        # Solid dots at committed points
        glDisable(GL_LINE_STIPPLE)
        glPointSize(5)
        glColor4f(*color, 0.9)
        glBegin(GL_POINTS)
        for pt in app_state["poly_points"]:
            glVertex2f(*pt)
        glEnd()

    elif mode == "polygon":
        r = dist2d(app_state["start_wx"], app_state["start_wy"], px, py)
        if r > 0.01:
            angle = math.atan2(py - app_state["start_wy"], px - app_state["start_wx"])
            verts = regular_polygon_vertices(
                app_state["start_wx"], app_state["start_wy"],
                r, app_state["poly_sides"], angle,
            )
            glBegin(GL_LINE_LOOP)
            for vx, vy in verts:
                glVertex2f(vx, vy)
            glEnd()

    glDisable(GL_LINE_STIPPLE)
