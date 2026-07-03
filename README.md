# Mini Paint — 2D Vector Drawing Application

An interactive OpenGL-based vector drawing program in Python.
Shapes are stored as **mathematical objects** (vertices, colors, properties)
and redrawn every frame — no pixel manipulation.

---

## Project Structure

```
mini_paint/
│
├── main.py                  ← Entry point — run this
├── app.py                   ← MiniPaintApp: event loop, state, render orchestration
├── requirements.txt
│
├── core/                    ← Shared constants and math
│   ├── __init__.py
│   ├── constants.py         ← Window sizes, world bounds, colour palettes
│   └── math_utils.py        ← Coord mapping, distance, 3×3 matrix math
│
├── shapes/                  ← Vector shape classes
│   ├── __init__.py
│   ├── base.py              ← Abstract Shape (translate/rotate/scale via matrices)
│   ├── line.py              ← Line segment
│   ├── polyline.py          ← Open polyline (N points)
│   └── polygon.py           ← Regular polygon (centre + radius + N sides)
│
├── renderer/                ← OpenGL drawing helpers
│   ├── __init__.py
│   ├── gl_utils.py          ← Viewport setup, primitives, text rendering, grid
│   └── canvas.py            ← draw_all_shapes(), draw_preview()
│
└── ui/                      ← User interface
    ├── __init__.py
    └── panel.py             ← Left-side control panel (tools, colours, transforms)
```

---

## Install & Run

```bash
pip install -r requirements.txt
python main.py
```

---

## Controls

The controls follow one hierarchy: pick a **tool** (Line / Polyline / Polygon
/ Select), and only inside Select mode, once a shape is picked, a
**transform sub-mode** (Translate / Rotate / Scale) becomes active. The
panel's `MODE:` line and the canvas hint bar always show exactly where you
are in that hierarchy — e.g. `MODE: Select ▸ Rotate`.

### One key to rule them all: `Tab`

`Tab` is context-aware and always cycles "the thing you're currently doing":

- **Anywhere except an active selection** → cycles the four tools:
  Line → Polyline → Polygon → Select → (back to Line).
- **Select mode with a shape selected** → cycles the three transform
  sub-modes instead: Translate → Rotate → Scale → (back to Translate).
- **`Shift+Tab`** runs the same cycle backwards.

This means you never need to remember a letter to explore what's available —
just tap Tab and watch the panel breadcrumb update. Direct-jump keys (below)
are there for speed once you know what you want.

### Drawing Tools (direct jump)

| Key | Tool | How to use |
|---|---|---|
| `1` / `L` | **Line** | Click and drag |
| `2` / `P` | **Polyline** | Click points; Enter or Right-Click to finish |
| `3` / `G` | **Regular Polygon** | Click centre, drag for radius |
| `4` / `S` | **Select** | Click a shape to select it; drag to move |

### Polygon Sides (polygon mode only)
| Key | Action |
|---|---|
| `+` / `=` | More sides (up to 20) |
| `-` | Fewer sides (min 3) |

### Transforms (direct jump — only take effect in Select mode)

| Key | Switch to |
|---|---|
| `T` | Translate mode |
| `R` | Rotate mode |
| `E` | Scale mode |

Then use **arrow keys** to apply the active transform.
You can also **drag** a selected shape to translate it with the mouse.
Outside Select mode these keys do nothing — the panel greys out the
Transform section and tells you to select a shape first, so it's always
clear why.

### Colour & Style

| Key | Action |
|---|---|
| `[` / `]` | Cycle through 8 draw colours (previous / next) |
| `,` | Decrease line width |
| `.` | Increase line width |

### Editing

| Key | Action |
|---|---|
| `Del` / `Backspace` | Delete selected shape |
| `Ctrl+Z` | Undo (removes last shape added) |
| `Ctrl+C` | Clear entire canvas |
| `Esc` | Cancel in-progress draw / deselect |

---

## Key Technical Details

| Concept | Implementation |
|---|---|
| **Vector storage** | Shapes store world-coord vertices, never pixels |
| **Coord mapping** | `screen_to_world()` / `world_to_screen()` in `core/math_utils.py` |
| **Affine transforms** | Explicit 3×3 matrices; pivot-about-centroid: `T(c)·M·T(-c)` |
| **Dual viewport** | `glViewport` + `gluOrtho2D` called twice per frame (canvas / UI) |
| **Live preview** | Dashed `GL_LINE_STIPPLE` ghost drawn each frame during input |
| **Hit testing** | Point-to-segment distance for lines/polylines; radius check for polygons |
| **Text rendering** | pygame surfaces → OpenGL textures via `render_text_gl()` |
