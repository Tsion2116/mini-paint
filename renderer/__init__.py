"""renderer package — OpenGL drawing utilities."""
from .gl_utils import (
    gl_setup_canvas, gl_setup_screen,
    draw_rect_filled, draw_rect_outline,
    render_text_gl, draw_canvas_grid,
)
from .canvas import draw_canvas_background, draw_all_shapes, draw_preview

__all__ = [
    "gl_setup_canvas", "gl_setup_screen",
    "draw_rect_filled", "draw_rect_outline",
    "render_text_gl", "draw_canvas_grid",
    "draw_canvas_background", "draw_all_shapes", "draw_preview",
]
