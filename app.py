"""
app.py
------
MiniPaintApp: the top-level application class.

Responsibilities:
  - Initialise pygame + OpenGL
  - Run the main event / render loop
  - Dispatch keyboard and mouse events
  - Maintain drawing / selection / transform state
  - Orchestrate rendering by calling renderer and ui modules
"""

import math
import pygame
from pygame.locals import (
    QUIT, KEYDOWN, MOUSEBUTTONDOWN, MOUSEBUTTONUP, MOUSEMOTION,
    DOUBLEBUF, OPENGL,
    K_l, K_p, K_g, K_s, K_t, K_r, K_e,
    K_1, K_2, K_3, K_4,
    K_PLUS, K_EQUALS, K_MINUS,
    K_RETURN, K_KP_ENTER, K_ESCAPE,
    K_DELETE, K_BACKSPACE,
    K_c, K_z, K_TAB,
    K_LEFT, K_RIGHT, K_UP, K_DOWN,
    K_COMMA, K_PERIOD,
    K_LEFTBRACKET, K_RIGHTBRACKET,
    KMOD_CTRL, KMOD_SHIFT,
)
from OpenGL.GL import (
    glClear, glClearColor,
    glEnable, glHint,
    GL_COLOR_BUFFER_BIT,
    GL_LINE_SMOOTH, GL_LINE_SMOOTH_HINT, GL_NICEST,
    GL_POINT_SMOOTH, GL_BLEND,
    GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA,
    glBlendFunc,
)

from core.constants  import (
    SCREEN_W, SCREEN_H, CANVAS_X, CANVAS_H, COLORS, DRAW_COLORS,
    MODES, TRANSFORM_MODES,
)
from core.math_utils import screen_to_world, dist2d
from shapes          import Line, Polyline, RegularPolygon
from renderer        import (
    gl_setup_canvas, gl_setup_screen,
    draw_canvas_grid, draw_canvas_background,
    draw_all_shapes, draw_preview,
)
from ui              import draw_panel


class MiniPaintApp:
    """Top-level application — owns all mutable state."""

    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), DOUBLEBUF | OPENGL)
        pygame.display.set_caption("Mini Paint — Vector Drawing (OpenGL)")

        glClearColor(*COLORS["bg"], 1.0)
        glEnable(GL_LINE_SMOOTH)
        glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
        glEnable(GL_POINT_SMOOTH)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # ── Shape list ────────────────────────────────────────
        self.shapes: list = []

        # ── Tool state ────────────────────────────────────────
        self.mode       = "line"
        self.color_idx  = 0
        self.line_width = 2.0

        # Drawing in-progress
        self.drawing    = False
        self.start_wx   = 0.0
        self.start_wy   = 0.0
        self.preview_end = None          # (wx, wy) during live preview
        self.poly_points: list = []      # accumulated polyline / polygon pts
        self.poly_sides = 5

        # ── Selection / transform state ───────────────────────
        self.selected_shape  = None
        self.transform_mode  = "translate"
        self.transform_step  = {"translate": 0.2, "rotate": 5.0, "scale": 1.05}

        # Mouse drag
        self.drag_active = False
        self.drag_last_w = (0.0, 0.0)

        # ── Misc ──────────────────────────────────────────────
        self.status_msg = "Welcome!  Choose a tool from the panel."
        self.clock      = pygame.time.Clock()
        self.running    = True

    # ── Convenience property ──────────────────────────────────

    @property
    def active_color(self) -> tuple:
        return DRAW_COLORS[self.color_idx % len(DRAW_COLORS)]

    # ── Main loop ─────────────────────────────────────────────

    def run(self) -> None:
        while self.running:
            self._handle_events()
            self._render()
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()

    # ── Event dispatch ────────────────────────────────────────

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                self._on_key(event)
            elif event.type == MOUSEBUTTONDOWN:
                self._on_mouse_down(event)
            elif event.type == MOUSEBUTTONUP:
                self._on_mouse_up(event)
            elif event.type == MOUSEMOTION:
                self._on_mouse_motion(event)

    def _on_canvas(self, sx: float, sy: float) -> bool:
        return sx >= CANVAS_X and 0 <= sy < CANVAS_H

    # ── Keyboard handling ─────────────────────────────────────

    def _on_key(self, event) -> None:
        k    = event.key
        mods = event.mod

        # Tool selection — letter and number keys are equivalent,
        # direct-jump aliases for the same four tools.
        if k in (K_l, K_1):
            self._set_mode("line");     self.status_msg = "Tool: Line — click & drag"
        elif k in (K_p, K_2):
            self._set_mode("polyline"); self.status_msg = "Tool: Polyline — click pts, Enter/RClick to finish"
        elif k in (K_g, K_3):
            self._set_mode("polygon");  self.status_msg = f"Tool: Polygon ({self.poly_sides} sides) — drag from centre"
        elif k in (K_s, K_4):
            self._set_mode("select");   self.status_msg = "Tool: Select — click a shape"

        # Context-aware cycle key: one key seamlessly steps through
        # whichever hierarchy level is currently active.
        #   - Not in Select mode, or Select with nothing picked yet:
        #     cycles the four TOOLS (Line -> Polyline -> Polygon -> Select).
        #   - Select mode with a shape selected:
        #     cycles the three TRANSFORM sub-modes instead.
        # Shift+Tab reverses the direction.
        elif k == K_TAB:
            step = -1 if (mods & KMOD_SHIFT) else 1
            if self.mode == "select" and self.selected_shape:
                self._cycle_transform_mode(step)
            else:
                self._cycle_tool(step)

        # Polygon side count
        elif k in (K_PLUS, K_EQUALS) and self.mode == "polygon":
            self.poly_sides = min(self.poly_sides + 1, 20)
            self.status_msg = f"Polygon sides: {self.poly_sides}"
        elif k == K_MINUS and self.mode == "polygon":
            self.poly_sides = max(self.poly_sides - 1, 3)
            self.status_msg = f"Polygon sides: {self.poly_sides}"

        # Finish polyline
        elif k in (K_RETURN, K_KP_ENTER):
            self._finish_polyline()

        # Cancel / deselect
        elif k == K_ESCAPE:
            self.poly_points.clear()
            self.drawing = False
            if self.selected_shape:
                self.selected_shape.selected = False
                self.selected_shape = None
            self.status_msg = "Cancelled / deselected"

        # Delete selected
        elif k in (K_DELETE, K_BACKSPACE):
            self._delete_selected()

        # Clear canvas (Ctrl+C)
        elif k == K_c and (mods & KMOD_CTRL):
            self.shapes.clear()
            self.selected_shape = None
            self.status_msg = "Canvas cleared"

        # Undo last shape (Ctrl+Z)
        elif k == K_z and (mods & KMOD_CTRL):
            if self.shapes:
                removed = self.shapes.pop()
                if self.selected_shape is removed:
                    self.selected_shape = None
                self.status_msg = "Undo: removed last shape"

        # Cycle draw colour (moved off Tab, which now drives mode/transform cycling)
        elif k == K_LEFTBRACKET:
            self.color_idx = (self.color_idx - 1) % len(DRAW_COLORS)
            self.status_msg = f"Color changed (index {self.color_idx})"
        elif k == K_RIGHTBRACKET:
            self.color_idx = (self.color_idx + 1) % len(DRAW_COLORS)
            self.status_msg = f"Color changed (index {self.color_idx})"

        # Transform mode - only meaningful once you're in Select mode;
        # elsewhere these keys are no-ops, avoiding a state change with
        # no visible effect.
        elif k == K_t and self.mode == "select":
            self.transform_mode = "translate"; self.status_msg = "Transform: Translate (arrow keys)"
        elif k == K_r and self.mode == "select":
            self.transform_mode = "rotate";    self.status_msg = "Transform: Rotate (\u2190 \u2192 keys)"
        elif k == K_e and self.mode == "select":
            self.transform_mode = "scale";     self.status_msg = "Transform: Scale (\u2190 \u2192 keys)"

        # Apply transform via arrow keys
        elif k in (K_LEFT, K_RIGHT, K_UP, K_DOWN):
            self._apply_transform_key(k)

        # Line width
        elif k == K_COMMA:
            self.line_width = max(1.0, self.line_width - 0.5)
            self.status_msg = f"Line width: {self.line_width}"
        elif k == K_PERIOD:
            self.line_width = min(8.0, self.line_width + 0.5)
            self.status_msg = f"Line width: {self.line_width}"

    def _apply_transform_key(self, k) -> None:
        if not self.selected_shape:
            self.status_msg = "No shape selected — press S to select"
            return
        sh   = self.selected_shape
        tm   = self.transform_mode
        step = self.transform_step

        if tm == "translate":
            if   k == K_LEFT:  sh.translate(-step["translate"], 0)
            elif k == K_RIGHT: sh.translate( step["translate"], 0)
            elif k == K_UP:    sh.translate(0,  step["translate"])
            elif k == K_DOWN:  sh.translate(0, -step["translate"])
            self.status_msg = "Translated shape"

        elif tm == "rotate":
            if   k == K_LEFT:  sh.rotate(-step["rotate"])
            elif k == K_RIGHT: sh.rotate( step["rotate"])
            self.status_msg = "Rotated shape"

        elif tm == "scale":
            if k in (K_RIGHT, K_UP):
                sh.scale(step["scale"], step["scale"])
            else:
                sh.scale(1 / step["scale"], 1 / step["scale"])
            self.status_msg = "Scaled shape"

    # ── Mouse handling ────────────────────────────────────────

    def _on_mouse_down(self, event) -> None:
        sx, sy = event.pos
        if not self._on_canvas(sx, sy):
            return
        wx, wy = screen_to_world(sx, sy)
        btn    = event.button

        if self.mode == "line" and btn == 1:
            self.drawing = True
            self.start_wx, self.start_wy = wx, wy
            self.preview_end = (wx, wy)

        elif self.mode == "polyline":
            if btn == 1:
                self.poly_points.append((wx, wy))
                self.drawing = True
                self.status_msg = f"Polyline: {len(self.poly_points)} pts — Enter/RClick to finish"
            elif btn == 3:
                self._finish_polyline()

        elif self.mode == "polygon" and btn == 1:
            self.drawing = True
            self.start_wx, self.start_wy = wx, wy
            self.preview_end = (wx, wy)

        elif self.mode == "select" and btn == 1:
            self._try_select(wx, wy)
            if self.selected_shape:
                self.drag_active = True
                self.drag_last_w = (wx, wy)

    def _on_mouse_up(self, event) -> None:
        sx, sy = event.pos
        wx, wy = screen_to_world(sx, sy)
        btn    = event.button
        self.drag_active = False

        if self.mode == "line" and btn == 1 and self.drawing:
            if dist2d(self.start_wx, self.start_wy, wx, wy) > 0.01:
                sh = Line(self.start_wx, self.start_wy, wx, wy, color=self.active_color)
                sh.line_width = self.line_width
                self.shapes.append(sh)
                self.status_msg = "Line added"
            self.drawing = False
            self.preview_end = None

        elif self.mode == "polygon" and btn == 1 and self.drawing:
            r = dist2d(self.start_wx, self.start_wy, wx, wy)
            if r > 0.05:
                angle = math.atan2(wy - self.start_wy, wx - self.start_wx)
                sh = RegularPolygon(
                    self.start_wx, self.start_wy, r,
                    self.poly_sides, angle, color=self.active_color,
                )
                sh.line_width = self.line_width
                self.shapes.append(sh)
                self.status_msg = f"Polygon ({self.poly_sides} sides) added"
            self.drawing = False
            self.preview_end = None

    def _on_mouse_motion(self, event) -> None:
        sx, sy = event.pos
        wx, wy = screen_to_world(sx, sy)

        if self.drawing and self.mode in ("line", "polygon", "polyline"):
            self.preview_end = (wx, wy)

        if self.drag_active and self.selected_shape and self.mode == "select":
            lx, ly = self.drag_last_w
            self.selected_shape.translate(wx - lx, wy - ly)
            self.drag_last_w   = (wx, wy)
            self.transform_mode = "translate"
            self.status_msg    = "Dragging shape"

    # ── Shape operations ──────────────────────────────────────

    def _set_mode(self, mode: str) -> None:
        self.poly_points.clear()
        self.drawing     = False
        self.preview_end = None
        self.mode        = mode

    def _cycle_tool(self, step: int) -> None:
        """Advance/retreat one step through MODES (the top-level tools)."""
        idx = (MODES.index(self.mode) + step) % len(MODES)
        new_mode = MODES[idx]
        self._set_mode(new_mode)
        self.status_msg = f"Tool: {new_mode.title()} (Tab to cycle)"

    def _cycle_transform_mode(self, step: int) -> None:
        """Advance/retreat one step through TRANSFORM_MODES.
        Only called while in Select mode with a shape selected."""
        idx = (TRANSFORM_MODES.index(self.transform_mode) + step) % len(TRANSFORM_MODES)
        self.transform_mode = TRANSFORM_MODES[idx]
        self.status_msg = f"Transform: {self.transform_mode.title()} (Tab to cycle)"

    def _finish_polyline(self) -> None:
        if len(self.poly_points) >= 2:
            sh = Polyline(self.poly_points[:], color=self.active_color)
            sh.line_width = self.line_width
            self.shapes.append(sh)
            self.status_msg = f"Polyline added ({len(self.poly_points)} pts)"
        self.poly_points.clear()
        self.drawing     = False
        self.preview_end = None

    def _try_select(self, wx: float, wy: float) -> None:
        if self.selected_shape:
            self.selected_shape.selected = False
            self.selected_shape = None
        for sh in reversed(self.shapes):
            if sh.hit_test(wx, wy):
                sh.selected      = True
                self.selected_shape = sh
                self.status_msg  = f"Selected shape #{sh.id} ({type(sh).__name__})"
                return
        self.status_msg = "No shape hit"

    def _delete_selected(self) -> None:
        if self.selected_shape:
            self.shapes.remove(self.selected_shape)
            self.selected_shape.selected = False
            self.selected_shape = None
            self.status_msg = "Shape deleted"

    # ── Rendering ─────────────────────────────────────────────

    def _render(self) -> None:
        glClear(GL_COLOR_BUFFER_BIT)

        # 1. Canvas background (screen coords)
        gl_setup_screen()
        draw_canvas_background()

        # 2. Grid + shapes + preview (world coords)
        gl_setup_canvas()
        draw_canvas_grid()
        draw_all_shapes(self.shapes)
        draw_preview(self._preview_state())

        # 3. UI panel (screen coords)
        gl_setup_screen()
        draw_panel(self)

    def _preview_state(self) -> dict:
        """Bundle the fields that canvas.draw_preview() needs."""
        return {
            "drawing":      self.drawing,
            "mode":         self.mode,
            "preview_end":  self.preview_end,
            "start_wx":     self.start_wx,
            "start_wy":     self.start_wy,
            "poly_points":  self.poly_points,
            "poly_sides":   self.poly_sides,
            "active_color": self.active_color,
            "line_width":   self.line_width,
        }
