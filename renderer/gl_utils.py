"""
renderer/gl_utils.py
--------------------
Low-level OpenGL helpers:
  - Viewport / projection setup for canvas vs full-screen UI
  - Filled / outlined rectangle primitives
  - Text rendering via pygame surface → OpenGL texture
  - Canvas background and grid drawing
"""

import math
import pygame
from OpenGL.GL import (
    glViewport, glMatrixMode, glLoadIdentity,
    GL_PROJECTION, GL_MODELVIEW,
    glColor3f, glColor4f,
    glBegin, glEnd, glVertex2f, glTexCoord2f, glLineWidth,
    GL_QUADS, GL_LINE_LOOP, GL_LINES,
    glEnable, glDisable, GL_TEXTURE_2D, GL_BLEND,
    glBlendFunc, GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA,
    glGenTextures, glBindTexture, glTexImage2D, glTexParameteri,
    GL_RGBA, GL_UNSIGNED_BYTE, GL_LINEAR,
    GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER,
    glDeleteTextures,
)
from OpenGL.GLU import gluOrtho2D

from core.constants import (
    SCREEN_W, SCREEN_H,
    CANVAS_X, CANVAS_W, CANVAS_H,
    WORLD_LEFT, WORLD_RIGHT, WORLD_BOTTOM, WORLD_TOP,
    COLORS,
)


# ── Viewport / projection helpers ─────────────────────────────

def gl_setup_canvas() -> None:
    """Viewport + ortho projection for the drawing canvas (world coords)."""
    glViewport(CANVAS_X, 0, CANVAS_W, CANVAS_H)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(WORLD_LEFT, WORLD_RIGHT, WORLD_BOTTOM, WORLD_TOP)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def gl_setup_screen() -> None:
    """Viewport + ortho projection for the full screen (pixel coords, y-down)."""
    glViewport(0, 0, SCREEN_W, SCREEN_H)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, SCREEN_W, SCREEN_H, 0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


# ── 2-D primitive helpers ─────────────────────────────────────

def draw_rect_filled(
    x: float, y: float, w: float, h: float,
    color: tuple[float, float, float],
) -> None:
    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x,     y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x,     y + h)
    glEnd()


def draw_rect_outline(
    x: float, y: float, w: float, h: float,
    color: tuple[float, float, float],
    lw: float = 1.0,
) -> None:
    glColor3f(*color)
    glLineWidth(lw)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x,     y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x,     y + h)
    glEnd()


# ── Text rendering ────────────────────────────────────────────

_font_cache: dict[int, pygame.font.Font] = {}


def _get_font(size: int) -> pygame.font.Font:
    if size not in _font_cache:
        _font_cache[size] = pygame.font.SysFont("consolas,monospace", size, bold=False)
    return _font_cache[size]


def render_text_gl(
    text: str,
    x: float, y: float,
    color: tuple[float, float, float] = (0.9, 0.9, 0.95),
    size: int = 14,
) -> tuple[int, int]:
    """
    Render *text* at screen-pixel position (x, y) (y measured from the top).
    Returns (width, height) of the rendered surface in pixels.
    """
    font = _get_font(size)
    r8, g8, b8 = int(color[0] * 255), int(color[1] * 255), int(color[2] * 255)
    surf      = font.render(text, True, (r8, g8, b8), None)
    surf_data = pygame.image.tostring(surf, "RGBA", True)
    w, h      = surf.get_size()

    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, surf_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    glEnable(GL_TEXTURE_2D)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(1, 1, 1, 1)

    # gl_setup_screen()'s ortho already maps y=0 -> top, y=SCREEN_H -> bottom
    # directly, so (x, y) is used as-is; no extra flip needed here.
    # pygame.image.tostring(..., flipped=True) puts the glyph's BOTTOM row
    # first in the byte buffer, i.e. texture v=0 = glyph bottom, v=1 = glyph
    # top -- so the quad's top edge gets v=1 and its bottom edge gets v=0.
    glBegin(GL_QUADS)
    glTexCoord2f(0, 1); glVertex2f(x,     y)
    glTexCoord2f(1, 1); glVertex2f(x + w, y)
    glTexCoord2f(1, 0); glVertex2f(x + w, y + h)
    glTexCoord2f(0, 0); glVertex2f(x,     y + h)
    glEnd()

    glDisable(GL_TEXTURE_2D)
    glDisable(GL_BLEND)
    glDeleteTextures(1, [tex])
    return w, h


# ── Canvas background and grid ────────────────────────────────

def draw_canvas_grid() -> None:
    """Draw the world-coordinate grid on the canvas viewport."""
    glColor3f(*COLORS["grid"])
    glLineWidth(0.5)

    step = 1.0
    x = WORLD_LEFT
    while x <= WORLD_RIGHT + 0.001:
        glBegin(GL_LINES)
        glVertex2f(x, WORLD_BOTTOM)
        glVertex2f(x, WORLD_TOP)
        glEnd()
        x += step

    y = WORLD_BOTTOM
    while y <= WORLD_TOP + 0.001:
        glBegin(GL_LINES)
        glVertex2f(WORLD_LEFT,  y)
        glVertex2f(WORLD_RIGHT, y)
        glEnd()
        y += step

    # Highlight the x=0 and y=0 axes
    glColor3f(0.30, 0.30, 0.35)
    glLineWidth(1.0)
    glBegin(GL_LINES)
    glVertex2f(0,           WORLD_BOTTOM); glVertex2f(0,          WORLD_TOP)
    glVertex2f(WORLD_LEFT,  0);            glVertex2f(WORLD_RIGHT, 0)
    glEnd()
