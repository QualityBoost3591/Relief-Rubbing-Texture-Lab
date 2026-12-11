"""
Relief Rubbing Texture Lab
==========================
A standalone Tkinter application that simulates the art of relief rubbing —
placing paper over a raised surface and shading with a pencil to reveal
the pattern beneath.

Pure Python standard library: tkinter + math only.
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import math
import random
import os


# ─────────────────────────────────────────────────────────────────────────────
#  Relief pattern definitions
# ─────────────────────────────────────────────────────────────────────────────

class ReliefPattern:
    """Base class for artifact relief patterns drawn on a Canvas."""

    NAME = "Generic Relief"
    DESCRIPTION = "A generic raised relief surface."
    BG_COLOR = "#d4c5a9"          # warm stone
    RAISED_COLOR = "#b8a88a"      # slightly lighter raised area
    SHADOW_COLOR = "#9e8e74"      # shadow edge

    def __init__(self, canvas_width: int, canvas_height: int):
        self.w = canvas_width
        self.h = canvas_height

    def draw(self, canvas: tk.Canvas):
        """Draw the relief pattern onto *canvas*. Override in subclasses."""
        canvas.delete("relief")
        canvas.configure(bg=self.BG_COLOR)

    # ── shared helpers ──────────────────────────────────────────────────────

    def _raised_rect(self, canvas: tk.Canvas, x0, y0, x1, y1, depth=4):
        """Draw a 3-D raised rectangle with highlight/shadow borders."""
        canvas.create_rectangle(x0, y0, x1, y1,
                                fill=self.RAISED_COLOR, outline="",
                                tags="relief")
        # highlight (top-left edges)
        hl = "#cfc0a8"
        canvas.create_line(x0, y1, x0, y0, x1, y0,
                           fill=hl, width=depth, tags="relief")
        # shadow (bottom-right edges)
        canvas.create_line(x0, y1, x1, y1, x1, y0,
                           fill=self.SHADOW_COLOR, width=depth, tags="relief")

    def _raised_oval(self, canvas: tk.Canvas, x0, y0, x1, y1, depth=3):
        canvas.create_oval(x0, y0, x1, y1,
                           fill=self.RAISED_COLOR, outline=self.SHADOW_COLOR,
                           width=depth, tags="relief")


class InscribedStoneStelaPattern(ReliefPattern):
    """Simulates an ancient inscribed stone stela — border frame, horizontal
    text lines, decorative header cartouche, and a central symbolic glyph."""

    NAME = "Inscribed Stone Stela"
    DESCRIPTION = "Ancient stone monument with carved hieroglyphic inscriptions."
    BG_COLOR = "#c8b89a"
    RAISED_COLOR = "#b0a080"
    SHADOW_COLOR = "#8a7a60"

    def draw(self, canvas: tk.Canvas):
        super().draw(canvas)
        w, h = self.w, self.h
        m = 18           # margin

        # ── outer border frame ──────────────────────────────────────────────
        self._raised_rect(canvas, m, m, w - m, h - m, depth=6)

        # ── header cartouche ────────────────────────────────────────────────
        cx = w // 2
        cart_y0, cart_y1 = m + 16, m + 70
        cart_x0, cart_x1 = cx - 70, cx + 70
        self._raised_oval(canvas, cart_x0, cart_y0, cart_x1, cart_y1, depth=4)

        # sun-disk inside cartouche
        self._raised_oval(canvas, cx - 18, cart_y0 + 10, cx + 18, cart_y1 - 10, depth=3)
        canvas.create_line(cx, cart_y0 + 4, cx, cart_y1 - 4,
                           fill=self.SHADOW_COLOR, width=2, tags="relief")
        canvas.create_line(cart_x0 + 10, (cart_y0 + cart_y1) // 2,
                           cart_x1 - 10, (cart_y0 + cart_y1) // 2,
                           fill=self.SHADOW_COLOR, width=2, tags="relief")

        # ── horizontal inscription lines ─────────────────────────────────────
        line_x0, line_x1 = m + 24, w - m - 24
        y = cart_y1 + 22
        line_gap = 20
        glyph_patterns = [
            [(0.08, 0.45), (0.55, 0.45), (0.72, 0.45)],        # row 1
            [(0.05, 0.40), (0.30, 0.50), (0.60, 0.40), (0.85, 0.50)],
            [(0.10, 0.45), (0.45, 0.45), (0.80, 0.45)],
            [(0.05, 0.42), (0.25, 0.48), (0.50, 0.42), (0.75, 0.48), (0.92, 0.42)],
            [(0.08, 0.45), (0.35, 0.45), (0.62, 0.45), (0.88, 0.45)],
            [(0.06, 0.43), (0.28, 0.47), (0.52, 0.43), (0.78, 0.47)],
        ]
        row = 0
        while y + 14 < h - m - 30:
            # main rule line
            canvas.create_line(line_x0, y, line_x1, y,
                               fill=self.SHADOW_COLOR, width=2, tags="relief")
            # small glyph bumps along the line
            glyphs = glyph_patterns[row % len(glyph_patterns)]
            avail = line_x1 - line_x0
            for rel_x, rel_h_frac in glyphs:
                gx = int(line_x0 + rel_x * avail)
                gw = int(avail * 0.06)
                gh = int(line_gap * 0.55)
                self._raised_rect(canvas, gx, y - gh, gx + gw, y, depth=2)
            y += line_gap
            row += 1

        # ── central symbolic glyph (ankh-like) ──────────────────────────────
        mid_y = (cart_y1 + h - m - 30) // 2 + 20
        if mid_y + 50 < h - m - 20:
            ankh_x, ankh_y = cx, mid_y
            self._raised_oval(canvas, ankh_x - 16, ankh_y - 28,
                              ankh_x + 16, ankh_y, depth=3)
            canvas.create_line(ankh_x, ankh_y, ankh_x, ankh_y + 38,
                               fill=self.RAISED_COLOR, width=5, tags="relief")
            canvas.create_line(ankh_x - 18, ankh_y + 14,
                               ankh_x + 18, ankh_y + 14,
                               fill=self.RAISED_COLOR, width=5, tags="relief")


class CarvedWoodPanelPattern(ReliefPattern):
    """Simulates a carved wooden decorative panel — grain lines, raised
    geometric lattice, corner rosettes, and a central medallion."""

    NAME = "Carved Wood Panel"
    DESCRIPTION = "Ornate hand-carved wooden panel with geometric relief work."
    BG_COLOR = "#8b6914"
    RAISED_COLOR = "#a07820"
    SHADOW_COLOR = "#5c4510"

    def draw(self, canvas: tk.Canvas):
        super().draw(canvas)
        w, h = self.w, self.h
        m = 14

        # ── wood grain (subtle horizontal lines) ────────────────────────────
        grain_step = 7
        for gy in range(0, h, grain_step):
            canvas.create_line(0, gy, w, gy,
                               fill=self.SHADOW_COLOR,
                               width=1, tags="relief")

        # ── outer raised border ──────────────────────────────────────────────
        self._raised_rect(canvas, m, m, w - m, h - m, depth=7)
        self._raised_rect(canvas, m + 10, m + 10,
                          w - m - 10, h - m - 10, depth=3)

        # ── geometric lattice grid ───────────────────────────────────────────
        inner_x0, inner_y0 = m + 22, m + 22
        inner_x1, inner_y1 = w - m - 22, h - m - 22
        cell = 40
        cols = (inner_x1 - inner_x0) // cell
        rows = (inner_y1 - inner_y0) // cell
        for r in range(rows):
            for c in range(cols):
                cx0 = inner_x0 + c * cell + 4
                cy0 = inner_y0 + r * cell + 4
                cx1 = cx0 + cell - 8
                cy1 = cy0 + cell - 8
                self._raised_rect(canvas, cx0, cy0, cx1, cy1, depth=3)
                # diagonal cross inside
                canvas.create_line(cx0 + 3, cy0 + 3, cx1 - 3, cy1 - 3,
                                   fill=self.SHADOW_COLOR, width=1, tags="relief")
                canvas.create_line(cx1 - 3, cy0 + 3, cx0 + 3, cy1 - 3,
                                   fill=self.SHADOW_COLOR, width=1, tags="relief")

        # ── corner rosettes ──────────────────────────────────────────────────
        corners = [
            (m + 8, m + 8),
            (w - m - 8, m + 8),
            (m + 8, h - m - 8),
            (w - m - 8, h - m - 8),
        ]
        rr = 14
        for (rx, ry) in corners:
            self._raised_oval(canvas, rx - rr, ry - rr, rx + rr, ry + rr, depth=4)
            self._raised_oval(canvas, rx - 7, ry - 7, rx + 7, ry + 7, depth=3)

        # ── central medallion ────────────────────────────────────────────────
        mc_x, mc_y = w // 2, h // 2
        for radius in (38, 26, 14):
            self._raised_oval(canvas, mc_x - radius, mc_y - radius,
                              mc_x + radius, mc_y + radius, depth=3)
        # petal spokes
        for angle_deg in range(0, 360, 45):
            rad = math.radians(angle_deg)
            sx = mc_x + 16 * math.cos(rad)
            sy = mc_y + 16 * math.sin(rad)
            ex = mc_x + 34 * math.cos(rad)
            ey = mc_y + 34 * math.sin(rad)
            canvas.create_line(sx, sy, ex, ey,
                               fill=self.SHADOW_COLOR, width=2, tags="relief")


class CoinReliefPattern(ReliefPattern):
    """Simulates a struck coin — circular border with beading, portrait bust,
    legend text arc, and reverse-side laurel wreath."""

    NAME = "Coin Relief"
    DESCRIPTION = "Ancient struck coin with portrait and legend inscription."
    BG_COLOR = "#b8860b"
    RAISED_COLOR = "#d4a017"
    SHADOW_COLOR = "#8b6914"

    def draw(self, canvas: tk.Canvas):
        super().draw(canvas)
        w, h = self.w, self.h
        cx, cy = w // 2, h // 2
        R = min(w, h) // 2 - 16     # outer coin radius

        # ── coin disc ────────────────────────────────────────────────────────
        canvas.create_oval(cx - R, cy - R, cx + R, cy + R,
                           fill=self.RAISED_COLOR,
                           outline=self.SHADOW_COLOR, width=4, tags="relief")

        # ── beaded border ────────────────────────────────────────────────────
        bead_r = R - 10
        n_beads = 48
        bd = 5
        for i in range(n_beads):
            angle = math.radians(i * 360 / n_beads)
            bx = cx + bead_r * math.cos(angle)
            by = cy + bead_r * math.sin(angle)
            canvas.create_oval(bx - bd, by - bd, bx + bd, by + bd,
                               fill=self.SHADOW_COLOR, outline="",
                               tags="relief")

        # ── portrait bust (simplified profile silhouette) ────────────────────
        # head circle
        head_cx, head_cy = cx + 6, cy - 12
        head_r = 34
        canvas.create_oval(head_cx - head_r, head_cy - head_r,
                           head_cx + head_r, head_cy + head_r,
                           fill=self.RAISED_COLOR,
                           outline=self.SHADOW_COLOR, width=2, tags="relief")
        # neck/shoulder trapezoid
        canvas.create_polygon(
            head_cx - 14, head_cy + head_r - 4,
            head_cx + 14, head_cy + head_r - 4,
            head_cx + 28, head_cy + head_r + 32,
            head_cx - 28, head_cy + head_r + 32,
            fill=self.RAISED_COLOR,
            outline=self.SHADOW_COLOR, width=2, tags="relief"
        )
        # crown / laurel on head
        for petal_i in range(7):
            ang = math.radians(-60 + petal_i * 20)
            px = head_cx + (head_r - 4) * math.cos(ang)
            py = head_cy + (head_r - 4) * math.sin(ang)
            canvas.create_oval(px - 6, py - 4, px + 6, py + 4,
                               fill=self.SHADOW_COLOR, outline="", tags="relief")
        # eye dot
        canvas.create_oval(head_cx + 10, head_cy - 8,
                           head_cx + 16, head_cy - 2,
                           fill=self.SHADOW_COLOR, outline="", tags="relief")
        # nose line
        canvas.create_line(head_cx + 20, head_cy,
                           head_cx + 26, head_cy + 10,
                           fill=self.SHADOW_COLOR, width=2, tags="relief")

        # ── legend arc text (simulated as arc-arranged small rectangles) ─────
        legend_r = R - 18
        n_chars = 22
        for i in range(n_chars):
            angle = math.radians(-160 + i * (310 / n_chars))
            lx = cx + legend_r * math.cos(angle)
            ly = cy + legend_r * math.sin(angle)
            char_w, char_h = 4, 8
            canvas.create_rectangle(lx - char_w // 2, ly - char_h // 2,
                                    lx + char_w // 2, ly + char_h // 2,
                                    fill=self.SHADOW_COLOR, outline="",
                                    tags="relief")

        # ── reverse laurel wreath (bottom arc) ───────────────────────────────
        wreath_r = R - 42
        n_leaves = 14
        for i in range(n_leaves):
            angle = math.radians(20 + i * (140 / n_leaves))
            lx = cx + wreath_r * math.cos(angle)
            ly = cy + wreath_r * math.sin(angle)
            leaf_a = angle + math.pi / 2
            pts = [
                lx + 10 * math.cos(leaf_a), ly + 10 * math.sin(leaf_a),
                lx + 5 * math.cos(leaf_a - 1.2), ly + 5 * math.sin(leaf_a - 1.2),
                lx - 10 * math.cos(leaf_a), ly - 10 * math.sin(leaf_a),
                lx + 5 * math.cos(leaf_a + 1.2), ly + 5 * math.sin(leaf_a + 1.2),
            ]
            canvas.create_polygon(*pts,
                                  fill=self.SHADOW_COLOR, outline="",
                                  tags="relief")


PRESETS = [
    InscribedStoneStelaPattern,
    CarvedWoodPanelPattern,
    CoinReliefPattern,
]


# ─────────────────────────────────────────────────────────────────────────────
#  Stroke overlay renderer
# ─────────────────────────────────────────────────────────────────────────────

class StrokeRenderer:
    """
    Renders a pencil-rubbing stroke overlay on top of a relief canvas.

    angle_deg : 0  = horizontal strokes
                90 = vertical strokes
                45 = diagonal (↘)
               135 = diagonal (↙)
    pressure  : 1–10, controls stroke density and darkness
    """

    # Pencil graphite colour range (light → dark)
    _STROKE_COLORS = [
        "#e8e0d0", "#ddd5c5", "#cfc8b8", "#c2bba8",
        "#b5ae98", "#a8a188", "#9b9478", "#8e8768",
        "#817a58", "#746d48",
    ]

    def draw(self, canvas: tk.Canvas, width: int, height: int,
             angle_deg: float, pressure: int,
             relief_pattern: ReliefPattern):
        canvas.delete("stroke")

        pressure = max(1, min(10, pressure))
        color = self._STROKE_COLORS[pressure - 1]
        spacing = max(3, 18 - pressure)          # tighter lines = more pressure
        line_width = max(1, pressure // 3)
        alpha_tag = "stroke"

        rad = math.radians(angle_deg)
        dx = math.cos(rad)
        dy = math.sin(rad)

        # Perpendicular direction (to step between parallel strokes)
        px = -dy
        py = dx

        # We scan a grid of starting points perpendicular to the stroke dir.
        # Diagonal length ensures full canvas coverage regardless of angle.
        diag = math.hypot(width, height)
        cx, cy = width / 2, height / 2

        steps = int(diag / spacing) + 2
        for i in range(-steps, steps + 1):
            # Start point along the perpendicular
            ox = cx + i * spacing * px
            oy = cy + i * spacing * py

            # Extend far enough to always cross the entire canvas
            t = diag
            x0 = ox - t * dx
            y0 = oy - t * dy
            x1 = ox + t * dx
            y1 = oy + t * dy

            canvas.create_line(x0, y0, x1, y1,
                               fill=color, width=line_width,
                               tags=alpha_tag)


# ─────────────────────────────────────────────────────────────────────────────
#  Texture Canvas widget
# ─────────────────────────────────────────────────────────────────────────────

class TextureCanvas(tk.Frame):
    """
    Composite widget containing the main drawing canvas.
    Layers (bottom → top):
      1. background fill (canvas bg)
      2. relief pattern primitives  (tag "relief")
      3. pencil stroke overlay       (tag "stroke")
    """

    CANVAS_W = 640
    CANVAS_H = 700

    def __init__(self, parent, canvas_w: int = None, canvas_h: int = None, **kwargs):
        super().__init__(parent, **kwargs)
        self._preset_index = 0
        self._angle = 0.0
        self._pressure = 5

        if canvas_w is not None:
            self.CANVAS_W = canvas_w
        if canvas_h is not None:
            self.CANVAS_H = canvas_h

        self._pattern: ReliefPattern = PRESETS[0](self.CANVAS_W, self.CANVAS_H)
        self._renderer = StrokeRenderer()

        self._canvas = tk.Canvas(self,
                                 width=self.CANVAS_W,
                                 height=self.CANVAS_H,
                                 cursor="crosshair",
                                 highlightthickness=2,
                                 highlightbackground="#555")
        self._canvas.pack(fill="both", expand=True)

        self.refresh()

    # ── public API ───────────────────────────────────────────────────────────

    def set_angle(self, angle_deg: float):
        self._angle = float(angle_deg)
        self._redraw_strokes()

    def set_pressure(self, pressure: int):
        self._pressure = int(pressure)
        self._redraw_strokes()

    def set_preset(self, index: int):
        self._preset_index = index % len(PRESETS)
        self._pattern = PRESETS[self._preset_index](self.CANVAS_W, self.CANVAS_H)
        self.refresh()

    def reset(self):
        self._angle = 0.0
        self._pressure = 5
        self.refresh()

    def refresh(self):
        """Full redraw — relief + strokes."""
        self._pattern.draw(self._canvas)
        self._renderer.draw(self._canvas,
                            self.CANVAS_W, self.CANVAS_H,
                            self._angle, self._pressure,
                            self._pattern)

    def get_preset_name(self) -> str:
        return self._pattern.NAME

    def get_state(self) -> dict:
        return {
            "preset": self._pattern.NAME,
            "description": self._pattern.DESCRIPTION,
            "angle_deg": self._angle,
            "pressure": self._pressure,
            "stroke_direction": self._angle_label(),
        }

    # ── private ──────────────────────────────────────────────────────────────

    def _redraw_strokes(self):
        self._renderer.draw(self._canvas,
                            self.CANVAS_W, self.CANVAS_H,
                            self._angle, self._pressure,
                            self._pattern)

    def _angle_label(self) -> str:
        a = self._angle % 180
        if a < 22.5 or a >= 157.5:
            return "Horizontal"
        elif 22.5 <= a < 67.5:
            return "Diagonal ↘"
        elif 67.5 <= a < 112.5:
            return "Vertical"
        else:
            return "Diagonal ↙"


# ─────────────────────────────────────────────────────────────────────────────
#  Control Panel
# ─────────────────────────────────────────────────────────────────────────────

class ControlPanel(tk.Frame):
    """Right-side panel with all sliders, preset controls, and buttons.
    Content lives inside a scrollable canvas so nothing is clipped on any
    screen resolution.
    """

    _PANEL_W = 280       # fixed pixel width of the panel
    _SLIDER_LEN = 230    # slider track length in pixels

    _ANGLE_PRESETS = [
        ("Horizontal",   0),
        ("Diagonal ↘",  45),
        ("Vertical",    90),
        ("Diagonal ↙", 135),
    ]

    def __init__(self, parent, texture_canvas: TextureCanvas, **kwargs):
        kwargs.setdefault("bg", "#2b2b2b")
        super().__init__(parent, **kwargs)
        self._tc = texture_canvas
        self._preset_var = tk.StringVar(value=PRESETS[0].NAME)
        self._angle_var = tk.DoubleVar(value=0.0)
        self._pressure_var = tk.IntVar(value=5)
        self._direction_label_var = tk.StringVar(value="Horizontal")
        self._current_preset_idx = 0

        self._build_scrollable()

    # ── scrollable container ─────────────────────────────────────────────────

    def _build_scrollable(self):
        """Wrap all content in a Canvas + Scrollbar so the panel never clips."""
        bg = "#2b2b2b"

        # Outer scroll canvas (fixed width, fills available height)
        self._scroll_canvas = tk.Canvas(self, bg=bg,
                                        width=self._PANEL_W,
                                        highlightthickness=0,
                                        borderwidth=0)
        scrollbar = tk.Scrollbar(self, orient="vertical",
                                 command=self._scroll_canvas.yview)
        self._scroll_canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self._scroll_canvas.pack(side="left", fill="both", expand=True)

        # Inner frame that holds all the actual widgets
        self._inner = tk.Frame(self._scroll_canvas, bg=bg)
        self._inner_id = self._scroll_canvas.create_window(
            (0, 0), window=self._inner, anchor="nw", width=self._PANEL_W
        )

        # Update scroll-region whenever inner frame changes size
        self._inner.bind("<Configure>", self._on_inner_configure)

        # Mouse-wheel scroll support
        self._scroll_canvas.bind("<Enter>", self._bind_mousewheel)
        self._scroll_canvas.bind("<Leave>", self._unbind_mousewheel)

        self._build(self._inner)

    def _on_inner_configure(self, _event=None):
        self._scroll_canvas.configure(
            scrollregion=self._scroll_canvas.bbox("all")
        )

    def _bind_mousewheel(self, _event=None):
        self._scroll_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event=None):
        self._scroll_canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self._scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── UI construction ──────────────────────────────────────────────────────

    def _build(self, f: tk.Frame):
        """Build all widgets into frame *f* (the scrollable inner frame)."""
        bg = "#2b2b2b"
        pad = {"padx": 14, "pady": 6}

        # ── Title ─────────────────────────────────────────────────────────────
        tk.Label(f, text="Relief Rubbing\nTexture Lab",
                 bg=bg, fg="#e8d8b0",
                 font=("Georgia", 15, "bold"),
                 justify="center").pack(fill="x", pady=(18, 4))

        tk.Label(f, text="Simulate pencil rubbing over\na raised relief surface.",
                 bg=bg, fg="#aaa",
                 font=("TkSmallCaptionFont", 9),
                 justify="center").pack(fill="x", pady=(0, 12))

        self._separator(f)

        # ── Artifact Preset ───────────────────────────────────────────────────
        self._section_label(f, "Artifact Preset")
        for p in PRESETS:
            rb = tk.Radiobutton(f,
                                text=p.NAME,
                                variable=self._preset_var,
                                value=p.NAME,
                                bg=bg, fg="#d4c8a0",
                                selectcolor="#444",
                                activebackground="#3a3a3a",
                                activeforeground="#fff",
                                font=("TkDefaultFont", 10),
                                command=self._on_preset_change)
            rb.pack(anchor="w", **pad)

        # description label
        self._desc_var = tk.StringVar(value=PRESETS[0].DESCRIPTION)
        tk.Label(f,
                 textvariable=self._desc_var,
                 bg=bg, fg="#888",
                 font=("TkSmallCaptionFont", 8),
                 wraplength=self._PANEL_W - 28,
                 justify="left").pack(anchor="w", padx=14, pady=(0, 8))

        self._separator(f)

        # ── Stroke Angle ──────────────────────────────────────────────────────
        self._section_label(f, "Stroke Direction")

        # 2-row grid of quick-select buttons so they never overflow
        btn_frame = tk.Frame(f, bg=bg)
        btn_frame.pack(fill="x", padx=14, pady=(0, 4))
        for i, (label, angle) in enumerate(self._ANGLE_PRESETS):
            b = tk.Button(btn_frame, text=label,
                          bg="#3d3d3d", fg="#c8c0a0",
                          activebackground="#555",
                          font=("TkSmallCaptionFont", 9),
                          relief="flat", bd=1,
                          width=11,
                          command=lambda a=angle: self._set_angle(a))
            row, col = divmod(i, 2)
            b.grid(row=row, column=col, padx=3, pady=3, sticky="ew")
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)

        # fine-control slider
        tk.Label(f, text="Angle (0°–180°):",
                 bg=bg, fg="#aaa",
                 font=("TkSmallCaptionFont", 9)).pack(anchor="w", padx=14)

        angle_slider = tk.Scale(f,
                                variable=self._angle_var,
                                from_=0, to=180,
                                orient="horizontal",
                                resolution=1,
                                bg=bg, fg="#e8d8b0",
                                troughcolor="#444",
                                highlightthickness=0,
                                activebackground="#c8a050",
                                length=self._SLIDER_LEN,
                                command=self._on_angle_change)
        angle_slider.pack(padx=14, pady=(2, 0))

        tk.Label(f, textvariable=self._direction_label_var,
                 bg=bg, fg="#c8a050",
                 font=("TkDefaultFont", 10, "italic")).pack(anchor="w",
                                                            padx=14,
                                                            pady=(0, 8))

        self._separator(f)

        # ── Pressure ──────────────────────────────────────────────────────────
        self._section_label(f, "Pencil Pressure")

        pressure_slider = tk.Scale(f,
                                   variable=self._pressure_var,
                                   from_=1, to=10,
                                   orient="horizontal",
                                   resolution=1,
                                   bg=bg, fg="#e8d8b0",
                                   troughcolor="#444",
                                   highlightthickness=0,
                                   activebackground="#c8a050",
                                   length=self._SLIDER_LEN,
                                   label="Light → Heavy",
                                   command=self._on_pressure_change)
        pressure_slider.pack(padx=14, pady=(2, 8))

        self._separator(f)

        # ── Action Buttons ────────────────────────────────────────────────────
        self._section_label(f, "Controls")

        btn_cfg = dict(bg="#3d3d3d", fg="#e8d8b0",
                       activebackground="#5a5a5a",
                       font=("TkDefaultFont", 10),
                       relief="flat", bd=0,
                       width=24, pady=6)

        tk.Button(f, text="⟳  Reset to Defaults",
                  command=self._on_reset, **btn_cfg).pack(padx=14, pady=4,
                                                          fill="x")

        tk.Button(f, text="⇄  Next Artifact Preset",
                  command=self._on_next_preset, **btn_cfg).pack(padx=14,
                                                                 pady=4,
                                                                 fill="x")

        tk.Button(f, text="⬡  Export Rubbing Spec…",
                  command=self._on_export, **btn_cfg).pack(padx=14, pady=4,
                                                           fill="x")

        self._separator(f)

        # ── Status readout ────────────────────────────────────────────────────
        self._status_var = tk.StringVar(value="Ready.")
        tk.Label(f, textvariable=self._status_var,
                 bg=bg, fg="#708060",
                 font=("TkSmallCaptionFont", 8),
                 wraplength=self._PANEL_W - 28,
                 justify="center").pack(pady=(6, 18))

    def _separator(self, f: tk.Frame):
        tk.Frame(f, height=1, bg="#444").pack(fill="x", padx=10, pady=4)

    def _section_label(self, f: tk.Frame, text: str):
        tk.Label(f, text=text.upper(),
                 bg="#2b2b2b", fg="#888",
                 font=("TkSmallCaptionFont", 8, "bold")).pack(anchor="w",
                                                               padx=14,
                                                               pady=(6, 2))

    # ── Event handlers ────────────────────────────────────────────────────────

    def _on_preset_change(self):
        name = self._preset_var.get()
        for i, p in enumerate(PRESETS):
            if p.NAME == name:
                self._current_preset_idx = i
                self._desc_var.set(p.DESCRIPTION)
                self._tc.set_preset(i)
                self._status_var.set(f"Preset: {p.NAME}")
                break

    def _on_next_preset(self):
        self._current_preset_idx = (self._current_preset_idx + 1) % len(PRESETS)
        p = PRESETS[self._current_preset_idx]
        self._preset_var.set(p.NAME)
        self._desc_var.set(p.DESCRIPTION)
        self._tc.set_preset(self._current_preset_idx)
        self._status_var.set(f"Preset: {p.NAME}")

    def _set_angle(self, angle: float):
        self._angle_var.set(angle)
        self._tc.set_angle(angle)
        self._direction_label_var.set(self._tc._angle_label())
        self._status_var.set(f"Stroke angle: {angle}°")

    def _on_angle_change(self, val):
        angle = float(val)
        self._tc.set_angle(angle)
        self._direction_label_var.set(self._tc._angle_label())

    def _on_pressure_change(self, val):
        self._tc.set_pressure(int(float(val)))
        self._status_var.set(f"Pressure: {val}/10")

    def _on_reset(self):
        self._angle_var.set(0.0)
        self._pressure_var.set(5)
        self._direction_label_var.set("Horizontal")
        self._tc.reset()
        self._status_var.set("Reset to defaults.")

    def _on_export(self):
        state = self._tc.get_state()
        lines = [
            "═" * 44,
            "  RELIEF RUBBING TEXTURE LAB — EXPORT SPEC",
            "═" * 44,
            f"  Artifact Preset  : {state['preset']}",
            f"  Description      : {state['description']}",
            f"  Stroke Direction : {state['stroke_direction']}",
            f"  Angle (degrees)  : {state['angle_deg']:.1f}°",
            f"  Pencil Pressure  : {state['pressure']}/10",
            "─" * 44,
            "  Canvas Size      : 480 × 520 px",
            "  Rendering Engine : Tkinter Canvas (vector)",
            "  Export Format    : Specification text",
            "═" * 44,
        ]
        spec_text = "\n".join(lines)

        # Ask user where to save
        file_path = filedialog.asksaveasfilename(
            title="Export Rubbing Spec",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"rubbing_spec_{state['preset'].replace(' ', '_').lower()}.txt",
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(spec_text + "\n")
                self._status_var.set(f"Exported: {os.path.basename(file_path)}")
                messagebox.showinfo("Export Complete",
                                    f"Rubbing spec saved to:\n{file_path}")
            except OSError as e:
                messagebox.showerror("Export Failed", str(e))
        else:
            self._status_var.set("Export cancelled.")


# ─────────────────────────────────────────────────────────────────────────────
#  Application root
# ─────────────────────────────────────────────────────────────────────────────

class App(tk.Tk):
    """Root window — wires TextureCanvas and ControlPanel together."""

    _PANEL_W = 280      # control panel width (must match ControlPanel._PANEL_W)
    _CHROME  = 48       # approximate title-bar + taskbar height reserve

    def __init__(self):
        super().__init__()
        self.title("Relief Rubbing Texture Lab")
        self.resizable(True, True)
        self.configure(bg="#1e1e1e")

        # ── derive canvas size from available screen space ────────────────────
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        # Reserve: 2×12 outer pad + 12 gap + panel width + scrollbar ~16
        h_reserve = 24 + self._CHROME          # top+bottom pad
        w_reserve = 24 + 12 + self._PANEL_W + 20   # outer pads + gap + panel
        canvas_w  = max(480, sw - w_reserve)
        canvas_h  = max(480, sh - h_reserve - 40)  # 40 for label+hint rows

        # ── layout ────────────────────────────────────────────────────────────
        main = tk.Frame(self, bg="#1e1e1e")
        main.pack(fill="both", expand=True, padx=12, pady=12)

        # Canvas area (left) — expands to fill
        canvas_frame = tk.Frame(main, bg="#1e1e1e")
        canvas_frame.pack(side="left", fill="both", expand=True, padx=(0, 12))

        tk.Label(canvas_frame,
                 text="Rubbing Preview",
                 bg="#1e1e1e", fg="#888",
                 font=("TkSmallCaptionFont", 9, "bold")).pack(anchor="w",
                                                              pady=(0, 4))

        self._texture_canvas = TextureCanvas(canvas_frame,
                                             canvas_w=canvas_w,
                                             canvas_h=canvas_h,
                                             bg="#1e1e1e")
        self._texture_canvas.pack(fill="both", expand=True)

        tk.Label(canvas_frame,
                 text="Canvas shows the simulated rubbing result.",
                 bg="#1e1e1e", fg="#555",
                 font=("TkSmallCaptionFont", 8)).pack(anchor="w", pady=(4, 0))

        # Control panel (right) — fixed width, full height
        self._control_panel = ControlPanel(main, self._texture_canvas,
                                           bg="#2b2b2b",
                                           relief="flat",
                                           bd=0)
        self._control_panel.pack(side="left", fill="y")

        # ── maximize window ───────────────────────────────────────────────────
        self.after(10, lambda: self.state("zoomed"))


# ─────────────────────────────────────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────────────────────────────────────

def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
