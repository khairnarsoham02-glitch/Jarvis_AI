"""
overlay.py
A thin, dark-toned RGB glow that continuously travels around the laptop
screen border - like gaming RGB chase lighting. No blur is used (Windows'
simple transparency trick renders any blurred/blended pixel as solid opaque
black instead of see-through, which caused the "thick black border" bug) -
instead, a soft-glow illusion is faked using several stacked hard-edged
strokes of decreasing width and brightness.
"""

import math
import threading

from PIL import Image, ImageDraw, ImageTk
import tkinter as tk

from app.utils.logger import logger


class ScreenModeOverlay:

    def __init__(self):
        self._thread = None
        self._stop_event = threading.Event()

    def show(self):
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def hide(self):
        self._stop_event.set()

    def _rounded_rect_path(self, w, h, margin, radius, n_points):

        r = radius
        L1 = w - 2 * margin - 2 * r
        L2 = h - 2 * margin - 2 * r
        arc_len = (math.pi / 2) * r
        perimeter = 2 * L1 + 2 * L2 + 4 * arc_len

        points = []

        def add_line(p0, p1, length):
            n = max(2, int(n_points * (length / perimeter)))
            for i in range(n):
                t = i / n
                points.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))

        def add_arc(cx, cy, start_deg, end_deg, length):
            n = max(2, int(n_points * (length / perimeter)))
            for i in range(n):
                a = math.radians(start_deg + (end_deg - start_deg) * (i / n))
                points.append((cx + r * math.cos(a), cy + r * math.sin(a)))

        add_line((margin + r, margin), (w - margin - r, margin), L1)
        add_arc(w - margin - r, margin + r, -90, 0, arc_len)
        add_line((w - margin, margin + r), (w - margin, h - margin - r), L2)
        add_arc(w - margin - r, h - margin - r, 0, 90, arc_len)
        add_line((w - margin - r, h - margin), (margin + r, h - margin), L1)
        add_arc(margin + r, h - margin - r, 90, 180, arc_len)
        add_line((margin, h - margin - r), (margin, margin + r), L2)
        add_arc(margin + r, margin + r, 180, 270, arc_len)

        return points

    def _hsv_to_rgb(self, h, s, v):
        h = h % 1.0
        i = int(h * 6.0)
        f = h * 6.0 - i
        p = v * (1.0 - s)
        q = v * (1.0 - s * f)
        t = v * (1.0 - s * (1.0 - f))
        i %= 6
        r, g, b = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]
        return (int(r * 255), int(g * 255), int(b * 255))

    def _draw_frame(self, w, h, path, n, offset, saturation, brightness):

        img = Image.new("RGB", (w, h), (0, 0, 0))
        draw = ImageDraw.Draw(img)

        # (width, brightness multiplier) - outer layers wide+dim, inner thin+bright.
        # No blur anywhere, so every pixel is either the exact background color
        # (fully transparent) or a solid drawn color (fully opaque) - reliable.
        layers = [
            (9, 0.22),
            (6, 0.40),
            (3, 0.65),
            (1, 1.00),
        ]

        for width, b_mult in layers:
            for i in range(n):
                t = (i / n + offset) % 1.0
                color = self._hsv_to_rgb(t, saturation, brightness * b_mult)
                x0, y0 = path[i]
                x1, y1 = path[(i + 1) % n]
                draw.line([x0, y0, x1, y1], fill=color, width=width)

        return img

    def _run(self):

        try:
            root = tk.Tk()
            root.overrideredirect(True)
            root.attributes("-topmost", True)

            w = root.winfo_screenwidth()
            h = root.winfo_screenheight()
            root.geometry(f"{w}x{h}+0+0")

            transparent_key = "#000000"
            root.configure(bg=transparent_key)
            root.attributes("-transparentcolor", transparent_key)

            label = tk.Label(root, bg=transparent_key, bd=0, highlightthickness=0)
            label.place(x=0, y=0, width=w, height=h)

            path = self._rounded_rect_path(w, h, margin=6, radius=34, n_points=380)
            n = len(path)

            saturation = 0.9
            brightness = 0.55   # dark, moody tone rather than full-bright neon

            offset = {"val": 0.0}

            def animate():

                if self._stop_event.is_set():
                    root.destroy()
                    return

                img = self._draw_frame(w, h, path, n, offset["val"], saturation, brightness)

                photo = ImageTk.PhotoImage(img)
                label.configure(image=photo)
                label.image = photo

                offset["val"] = (offset["val"] + 0.0018) % 1.0
                root.after(40, animate)

            animate()
            root.mainloop()

        except Exception as e:
            logger.error(f"Overlay failed to display: {e}")
            import traceback
            traceback.print_exc()


screen_overlay = ScreenModeOverlay()