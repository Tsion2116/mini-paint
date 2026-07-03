"""
shapes/polygon.py
-----------------
A regular polygon defined by centre, radius, side count, and
an angular offset.  Vertices are computed on construction and
updated after every transformation.
"""

from OpenGL.GL import glLineWidth, glBegin, glEnd, glVertex2f, GL_LINE_LOOP
from core.math_utils import (
    regular_polygon_vertices, point_to_segment_dist,
    dist2d, centroid,
)
from .base import Shape


class RegularPolygon(Shape):
    def __init__(
        self,
        cx: float, cy: float,
        radius: float,
        sides: int,
        angle_offset: float,
        color: tuple[float, float, float],
    ) -> None:
        super().__init__(color)
        self.cx           = cx
        self.cy           = cy
        self.radius       = radius
        self.sides        = sides
        self.angle_offset = angle_offset
        self._recompute()

    # ── Internal ──────────────────────────────────────────────

    def _recompute(self) -> None:
        self._verts = regular_polygon_vertices(
            self.cx, self.cy, self.radius, self.sides, self.angle_offset
        )

    # ── Shape interface ───────────────────────────────────────

    def get_vertices(self) -> list[tuple[float, float]]:
        return list(self._verts)

    def set_vertices(self, verts: list[tuple[float, float]]) -> None:
        self._verts    = list(verts)
        self.cx, self.cy = centroid(self._verts)
        if self._verts:
            self.radius = dist2d(self.cx, self.cy, self._verts[0][0], self._verts[0][1])

    def hit_test(self, wx: float, wy: float, tol: float = 0.25) -> bool:
        if abs(dist2d(wx, wy, self.cx, self.cy) - self.radius) < tol:
            return True
        n = len(self._verts)
        for i in range(n):
            ax, ay = self._verts[i]
            bx, by = self._verts[(i + 1) % n]
            if point_to_segment_dist(wx, wy, ax, ay, bx, by) < tol:
                return True
        return False

    def draw(self) -> None:
        self._set_draw_color()
        glLineWidth(self.line_width + (1 if self.selected else 0))
        glBegin(GL_LINE_LOOP)
        for x, y in self._verts:
            glVertex2f(x, y)
        glEnd()
        if self.selected:
            self._draw_selection_handles()
