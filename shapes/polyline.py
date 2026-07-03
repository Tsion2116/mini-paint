"""
shapes/polyline.py
------------------
An open polyline: an ordered sequence of world-coordinate points
connected by straight segments.
"""

from OpenGL.GL import glLineWidth, glBegin, glEnd, glVertex2f, GL_LINE_STRIP
from core.math_utils import point_to_segment_dist
from .base import Shape


class Polyline(Shape):
    def __init__(
        self,
        points: list[tuple[float, float]],
        color: tuple[float, float, float],
    ) -> None:
        super().__init__(color)
        self.points = list(points)

    # ── Shape interface ───────────────────────────────────────

    def get_vertices(self) -> list[tuple[float, float]]:
        return list(self.points)

    def set_vertices(self, verts: list[tuple[float, float]]) -> None:
        self.points = list(verts)

    def hit_test(self, wx: float, wy: float, tol: float = 0.20) -> bool:
        for i in range(len(self.points) - 1):
            ax, ay = self.points[i]
            bx, by = self.points[i + 1]
            if point_to_segment_dist(wx, wy, ax, ay, bx, by) < tol:
                return True
        return False

    def draw(self) -> None:
        if len(self.points) < 2:
            return
        self._set_draw_color()
        glLineWidth(self.line_width + (1 if self.selected else 0))
        glBegin(GL_LINE_STRIP)
        for x, y in self.points:
            glVertex2f(x, y)
        glEnd()
        if self.selected:
            self._draw_selection_handles()
