"""
shapes/base.py
--------------
Abstract base class for all vector shapes.
Stores color, selection state, and line width.
Provides default translate / rotate / scale via matrix math.
"""

from OpenGL.GL import (
    glPointSize, glColor3f, glBegin, glEnd, glVertex2f, GL_POINTS,
)
from core.constants  import COLORS
from core.math_utils import (
    mat3_translate, mat3_rotate, mat3_scale,
    apply_mat3, transform_about_center, centroid,
)


class Shape:
    """Abstract vector shape stored as world-coordinate vertices."""

    _id_counter: int = 0

    def __init__(self, color: tuple[float, float, float]) -> None:
        Shape._id_counter += 1
        self.id         = Shape._id_counter
        self.color      = color
        self.selected   = False
        self.line_width = 2.0

    # ── Abstract interface ────────────────────────────────────

    def hit_test(self, wx: float, wy: float, tol: float = 0.15) -> bool:
        raise NotImplementedError

    def draw(self) -> None:
        raise NotImplementedError

    def get_vertices(self) -> list[tuple[float, float]]:
        raise NotImplementedError

    def set_vertices(self, verts: list[tuple[float, float]]) -> None:
        raise NotImplementedError

    # ── Affine transforms ─────────────────────────────────────

    def translate(self, tx: float, ty: float) -> None:
        M = mat3_translate(tx, ty)
        self.set_vertices([apply_mat3(M, x, y) for x, y in self.get_vertices()])

    def rotate(self, angle_deg: float) -> None:
        verts      = self.get_vertices()
        cx, cy     = centroid(verts)
        M          = mat3_rotate(angle_deg)
        self.set_vertices(transform_about_center(verts, cx, cy, M))

    def scale(self, sx: float, sy: float) -> None:
        verts      = self.get_vertices()
        cx, cy     = centroid(verts)
        M          = mat3_scale(sx, sy)
        self.set_vertices(transform_about_center(verts, cx, cy, M))

    # ── Shared draw helpers ───────────────────────────────────

    def _set_draw_color(self) -> None:
        r, g, b       = self.color
        if self.selected:
            sr, sg, sb = COLORS["sel"]
            glColor3f(r * 0.5 + sr * 0.5, g * 0.5 + sg * 0.5, b * 0.5 + sb * 0.5)
        else:
            glColor3f(r, g, b)

    def _draw_selection_handles(self) -> None:
        """Draw an orange dot at each vertex to indicate selection."""
        glPointSize(8.0)
        glColor3f(*COLORS["handle"])
        glBegin(GL_POINTS)
        for x, y in self.get_vertices():
            glVertex2f(x, y)
        glEnd()
