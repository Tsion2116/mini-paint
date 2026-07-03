"""
shapes/line.py
--------------
A straight line segment defined by two endpoints.
"""

from OpenGL.GL import glLineWidth, glBegin, glEnd, glVertex2f, GL_LINES
from core.math_utils import point_to_segment_dist
from .base import Shape


class Line(Shape):
    def __init__(
        self,
        x1: float, y1: float,
        x2: float, y2: float,
        color: tuple[float, float, float],
    ) -> None:
        super().__init__(color)
        self.x1, self.y1 = x1, y1
        self.x2, self.y2 = x2, y2

    # ── Shape interface ───────────────────────────────────────

    def get_vertices(self) -> list[tuple[float, float]]:
        return [(self.x1, self.y1), (self.x2, self.y2)]

    def set_vertices(self, verts: list[tuple[float, float]]) -> None:
        self.x1, self.y1 = verts[0]
        self.x2, self.y2 = verts[1]

    def hit_test(self, wx: float, wy: float, tol: float = 0.20) -> bool:
        return point_to_segment_dist(wx, wy, self.x1, self.y1, self.x2, self.y2) < tol

    def draw(self) -> None:
        self._set_draw_color()
        glLineWidth(self.line_width + (1 if self.selected else 0))
        glBegin(GL_LINES)
        glVertex2f(self.x1, self.y1)
        glVertex2f(self.x2, self.y2)
        glEnd()
        if self.selected:
            self._draw_selection_handles()
