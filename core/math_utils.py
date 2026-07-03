"""
core/math_utils.py
------------------
Pure-Python geometry and linear-algebra helpers:
  - Screen ↔ world coordinate mapping
  - 2-D distance functions
  - 3×3 homogeneous matrix operations for affine transforms
  - Regular polygon vertex generation
"""

import math
from .constants import (
    CANVAS_X, CANVAS_W, CANVAS_H,
    WORLD_LEFT, WORLD_RIGHT, WORLD_BOTTOM, WORLD_TOP,
)


# ── Coordinate mapping ────────────────────────────────────────

def screen_to_world(sx: float, sy: float) -> tuple[float, float]:
    """Map screen pixel coords → world coords (accounts for UI panel offset)."""
    cx = sx - CANVAS_X
    wx = WORLD_LEFT + (cx / CANVAS_W) * (WORLD_RIGHT - WORLD_LEFT)
    wy = WORLD_TOP  - (sy / CANVAS_H) * (WORLD_TOP   - WORLD_BOTTOM)
    return wx, wy


def world_to_screen(wx: float, wy: float) -> tuple[float, float]:
    """Map world coords → screen pixel coords."""
    sx = CANVAS_X + (wx - WORLD_LEFT) / (WORLD_RIGHT - WORLD_LEFT) * CANVAS_W
    sy = (WORLD_TOP - wy) / (WORLD_TOP - WORLD_BOTTOM) * CANVAS_H
    return sx, sy


# ── Distance helpers ──────────────────────────────────────────

def dist2d(ax: float, ay: float, bx: float, by: float) -> float:
    return math.hypot(bx - ax, by - ay)


def point_to_segment_dist(
    px: float, py: float,
    ax: float, ay: float,
    bx: float, by: float,
) -> float:
    """Shortest distance from point P to line segment AB."""
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return dist2d(px, py, ax, ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return dist2d(px, py, ax + t * dx, ay + t * dy)


# ── Geometry ──────────────────────────────────────────────────

def regular_polygon_vertices(
    cx: float, cy: float,
    r: float,
    n: int,
    angle_offset: float = 0.0,
) -> list[tuple[float, float]]:
    """Return the n vertices of a regular polygon centred at (cx, cy)."""
    pts = []
    for i in range(n):
        a = angle_offset + 2 * math.pi * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def centroid(vertices: list[tuple[float, float]]) -> tuple[float, float]:
    if not vertices:
        return 0.0, 0.0
    cx = sum(v[0] for v in vertices) / len(vertices)
    cy = sum(v[1] for v in vertices) / len(vertices)
    return cx, cy


# ── 3×3 homogeneous matrix math ───────────────────────────────

Matrix3 = list[list[float]]


def mat3_identity() -> Matrix3:
    return [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def mat3_mul(A: Matrix3, B: Matrix3) -> Matrix3:
    C = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    for i in range(3):
        for j in range(3):
            for k in range(3):
                C[i][j] += A[i][k] * B[k][j]
    return C


def mat3_translate(tx: float, ty: float) -> Matrix3:
    return [[1, 0, tx], [0, 1, ty], [0, 0, 1]]


def mat3_rotate(angle_deg: float) -> Matrix3:
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def mat3_scale(sx: float, sy: float) -> Matrix3:
    return [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]


def apply_mat3(M: Matrix3, x: float, y: float) -> tuple[float, float]:
    nx = M[0][0] * x + M[0][1] * y + M[0][2]
    ny = M[1][0] * x + M[1][1] * y + M[1][2]
    return nx, ny


def transform_about_center(
    vertices: list[tuple[float, float]],
    cx: float, cy: float,
    M: Matrix3,
) -> list[tuple[float, float]]:
    """Apply matrix M about pivot (cx, cy): T(c) · M · T(-c)."""
    T1   = mat3_translate(-cx, -cy)
    T2   = mat3_translate( cx,  cy)
    full = mat3_mul(T2, mat3_mul(M, T1))
    return [apply_mat3(full, x, y) for x, y in vertices]
