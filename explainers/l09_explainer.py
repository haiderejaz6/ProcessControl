"""PSE-823 Lec 9 concept explainer (Manim + manim-slides).

Transient response of simple control systems: P and PI control, load and set-point
changes, measurement lag. Order inside every concept: picture -> block diagram ->
sketch of the expected response -> BOARD cue -> boxed result -> python-control code
and its real response -> WORKSHEET cue. Code never appears before the board work.

    EXPLAINER_THEME=dark  manim-slides render l09_explainer.py L09Explainer
    EXPLAINER_THEME=light manim-slides render l09_explainer.py L09Explainer

explainers/build.py renders both themes and exports reveal.js pages. 4:3 frame.
"""

from __future__ import annotations

import contextlib
import io
import os
import textwrap
import tokenize
import traceback

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, UL, UR, DL, DR,
    Arrow, Axes, Circle, Code, Create, DashedLine, FadeIn, FadeOut, Indicate, LaggedStart,
    Line, MathTex, MarkupText, Polygon, Rectangle, RoundedRectangle, SurroundingRectangle,
    Text, Transform, VGroup, config, ReplacementTransform, Write, Dot, CurvedArrow,
)
from manim_slides import Slide

# ---------------------------------------------------------------- frame: 4:3
config.pixel_width = 1280
config.pixel_height = 960
config.frame_rate = 30
config.frame_height = 8.0
config.frame_width = 8.0 * 4 / 3

THEME = os.environ.get("EXPLAINER_THEME", "dark").lower()
PALETTES = {
    "dark": dict(bg="#14171f", panel="#1d2230", out="#0b0e14", border="#323a4d", ink="#e8eaf0",
                 muted="#8b93a7", accent="#f5a524", blue="#5ab0ff", green="#7ee787",
                 red="#ff7b72", purple="#d2a8ff", ws="#5d6680", code_style="monokai",
                 on_green="#14171f"),
    "light": dict(bg="#fbfaf7", panel="#f0f2f6", out="#ffffff", border="#c9d0db", ink="#1f2328",
                  muted="#5f6b7d", accent="#b45f00", blue="#0a5bc4", green="#1a7f37",
                  red="#cf222e", purple="#7c3aed", ws="#a3acba", code_style="default",
                  on_green="#ffffff"),
}
P = PALETTES[THEME]
BG, PANEL, OUT_BG, BORDER = P["bg"], P["panel"], P["out"], P["border"]
INK, MUTED, ACCENT, BLUE = P["ink"], P["muted"], P["accent"], P["blue"]
GREEN, RED, PURPLE, WS = P["green"], P["red"], P["purple"], P["ws"]
SANS, MONO = "Inter", "DejaVu Sans Mono"
config.background_color = BG

FW, FH = config.frame_width, config.frame_height
LEFT_X = -FW / 2 + 0.45
BODY_W = FW - 0.9
BOTTOM = -FH / 2 + 0.55
CURVES = [BLUE, ACCENT, GREEN, PURPLE, RED]

# block colours stay the same everywhere: tank, heater, controller, sensor
BLOCK = dict(tank=BLUE, a=ACCENT, gc=PURPLE, fb=GREEN)

PRELUDE = "import numpy as np\nimport control as ct\n"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def compact_comments(src, gap=3):
    comments = {}
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT:
            comments[tok.start[0]] = tok.start[1]
    lines = src.split("\n")
    ends = {}
    for ln, col in comments.items():
        code = lines[ln - 1][:col].rstrip()
        if code:
            ends[ln] = len(code)
    if not ends:
        return src
    width = max(ends.values()) + gap
    for ln, end in ends.items():
        lines[ln - 1] = lines[ln - 1][:end].ljust(width) + lines[ln - 1][comments[ln]:]
    return "\n".join(lines)


def run_cell(src, ns):
    buf = io.StringIO()
    err = False
    with contextlib.redirect_stdout(buf):
        try:
            exec(compile(src, "<cell>", "exec"), ns)
        except Exception as exc:  # noqa: BLE001
            err = True
            print(traceback.format_exception_only(type(exc), exc)[-1].rstrip())
    return buf.getvalue().rstrip("\n").split("\n"), err


def sub(m):
    """Subscripts for symbols in running text (capital I looks like l in Inter)."""
    for a, b in (("τI", "τ<sub>I</sub>"), ("τm", "τ<sub>m</sub>"), ("Kc", "K<sub>c</sub>"),
                 ("Gc", "G<sub>c</sub>"), ("T′R", "T′<sub>R</sub>"), ("T'R", "T′<sub>R</sub>"),
                 ("T′i", "T′<sub>i</sub>"), ("T'i", "T′<sub>i</sub>"), ("T′m", "T′<sub>m</sub>")):
        m = m.replace(a, b)
    return m


def tex(s, size=0.8, color=None):
    return MathTex(s, color=color or INK).scale(size)


class L09Explainer(Slide):
    skip_reversing = True

    # ============================================================ plumbing
    def setup(self):
        super().setup()
        self.ns = {}
        exec(PRELUDE, self.ns)
        self.header = VGroup()
        self.strip = VGroup()
        self._section = ("", "")
        self.footer = Text("PSE-823  ·  Lec 9  ·  Concept explainer", font=SANS, font_size=14,
                           color=MUTED).to_corner(DL, buff=0.25)
        self.add(self.footer)

    def body(self):
        keep = {id(self.header), id(self.footer), id(self.strip)}
        return [m for m in self.mobjects if id(m) not in keep]

    def clear_body(self, run_time=0.35):
        items = self.body()
        if items:
            self.play(*[FadeOut(m) for m in items], run_time=run_time)

    def drop_header(self):
        if len(self.header) or len(self.strip):
            self.play(FadeOut(self.header), FadeOut(self.strip), run_time=0.25)
            self.header, self.strip = VGroup(), VGroup()

    def set_header(self, strip=None, lag=False, gc="short"):
        number, title = self._section
        anims = []
        if not (len(self.header) and getattr(self.header, "key", None) == self._section):
            num = Text(number, font=MONO, font_size=20, color=ACCENT, weight="BOLD")
            ttl = Text(title, font=SANS, font_size=22, color=INK, weight="MEDIUM").next_to(
                num, RIGHT, buff=0.2)
            row = VGroup(num, ttl).move_to([LEFT_X, FH / 2 - 0.4, 0], aligned_edge=LEFT)
            rule = Line([-FW / 2 + 0.45, 0, 0], [FW / 2 - 0.45, 0, 0], stroke_width=1.5, color=BORDER)
            rule.next_to(row, DOWN, buff=0.15).set_x(0)
            new = VGroup(row, rule)
            new.key = self._section
            anims += [FadeOut(self.header), FadeIn(new)]
            self.header = new
        key = (tuple(sorted(strip)) if strip is not None else None, lag)
        if getattr(self.strip, "key", None) != key:
            anims.append(FadeOut(self.strip))
            new_strip = VGroup()
            if strip is not None:
                new_strip = self.build_loop(mini=True, active=set(strip), lag=lag)
                new_strip.scale_to_fit_width(2.6)
                new_strip.move_to([FW / 2 - 0.45 - 1.3, FH / 2 - 0.42, 0])
                anims.append(FadeIn(new_strip))
            new_strip.key = key
            self.strip = new_strip
        if anims:
            self.play(*anims, run_time=0.3)

    def top(self):
        return FH / 2 - 0.95

    def new_slide(self, notes="", strip=None, lag=False):
        self.next_slide(notes=notes)
        self.clear_body()
        self.set_header(strip=strip, lag=lag)

    def check_fit(self, mob, what):
        if mob.get_bottom()[1] < BOTTOM - 0.05 or mob.width > FW - 0.4 or mob.get_top()[1] > FH / 2:
            print(f"!!! LAYOUT OVERFLOW {self._section[0]} {what}: bottom={mob.get_bottom()[1]:.2f} "
                  f"width={mob.width:.2f}", flush=True)

    # ============================================================ small helpers
    def note(self, markup, size=24, color=None):
        return MarkupText(sub(markup), font=SANS, font_size=size, color=color or INK)

    def caption(self, markup, size=22):
        return self.note(markup, size=size, color=MUTED)

    def fit(self, mob, w=None):
        w = w or BODY_W
        if mob.width > w:
            mob.scale_to_fit_width(w)
        return mob

    def tag(self, label, color=None):
        return Text(label, font=MONO, font_size=16, color=color or ACCENT, weight="BOLD")

    # ============================================================ block diagram
    def build_loop(self, *, mini=False, active=None, lag=False, gc="G_c", colored=False,
                   signals=True, hide=()):
        """The control loop of the stirred-tank heater (notes p.1-2).

        parts: sum1 gc a sum2 tank ti out tr fb  (fb includes the H block when lag=True).
        active=None draws everything normally; a set greys out the keys not in it.
        gc: 'short' labels (strip) or a TeX string for the controller block.
        """
        sw = 4
        parts = {}

        def col(key, block=False):
            if active is not None:
                return ACCENT if key in active else WS
            if colored and block and key in BLOCK:
                return BLOCK[key]
            return INK

        def label(tex_s, txt):
            if mini:
                return Text(txt, font=SANS, font_size=34, color=INK)
            return MathTex(tex_s, color=INK).scale(0.8)

        def block(key, tex_s, txt, x, y, w, h=1.1):
            rect = Rectangle(width=w, height=h, stroke_color=col(key, True), stroke_width=sw,
                             fill_color=PANEL, fill_opacity=1)
            lab = label(tex_s, txt)
            if lab.width > w - 0.15:
                lab.scale_to_fit_width(w - 0.15)
            lab.move_to(rect)
            return VGroup(rect, lab).move_to([x, y, 0])

        def arr(p, q, key):
            return Arrow(np.array(p, float), np.array(q, float), buff=0, stroke_width=sw,
                         color=col(key), tip_length=0.22, max_tip_length_to_length_ratio=0.5)

        def junction(x, y, key, signs):
            c = Circle(radius=0.3, stroke_color=col(key), stroke_width=sw, fill_color=PANEL,
                       fill_opacity=1).move_to([x, y, 0])
            g = VGroup(c)
            for ch, dx, dy in signs:
                g.add(Text(ch, font=SANS, font_size=30, color=col(key)).move_to([x + dx, y + dy, 0]))
            return g

        def sig(tex_s, x, y, key):
            if mini or not signals:
                return VGroup()
            return MathTex(tex_s, color=col(key)).scale(0.7).move_to([x, y, 0])

        gcw = 1.4 if gc in ("G_c", "short") else 2.5
        x_s1 = -3.7
        x_gc = x_s1 + 0.3 + 0.9 + gcw / 2
        x_a = x_gc + gcw / 2 + 0.55 + 0.6
        x_s2 = x_a + 0.6 + 0.65
        x_t = x_s2 + 0.3 + 0.5 + 0.9
        x_out = x_t + 0.9 + 0.9
        y_fb = -1.9
        gc_tex = r"G_c" if gc in ("G_c", "short") else gc

        # sum1 + input
        parts["sum1"] = VGroup(arr([x_s1 - 1.0, 0, 0], [x_s1 - 0.3, 0, 0], "tr"),
                               junction(x_s1, 0, "sum1", [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
                               sig(r"T'_R", x_s1 - 0.8, 0.45, "tr"))
        parts["gc"] = VGroup(arr([x_s1 + 0.3, 0, 0], [x_gc - gcw / 2, 0, 0], "gc"),
                             block("gc", gc_tex, "Gc", x_gc, 0, gcw), sig(r"E", x_s1 + 0.62, 0.42, "gc"))
        parts["a"] = VGroup(arr([x_gc + gcw / 2, 0, 0], [x_a - 0.6, 0, 0], "a"),
                            block("a", r"A=\tfrac{1}{wC}", "A", x_a, 0, 1.2),
                            sig(r"m'", x_gc + gcw / 2 + 0.28, 0.42, "a"))
        parts["sum2"] = VGroup(arr([x_a + 0.6, 0, 0], [x_s2 - 0.3, 0, 0], "sum2"),
                               junction(x_s2, 0, "sum2", [("+", -0.45, 0.45), ("+", 0.0, 0.56)]))
        parts["ti"] = VGroup(arr([x_s2, 1.75, 0], [x_s2, 0.3, 0], "ti"),
                             sig(r"T'_i", x_s2 + 0.5, 1.5, "ti"))
        parts["tank"] = VGroup(arr([x_s2 + 0.3, 0, 0], [x_t - 0.9, 0, 0], "tank"),
                               block("tank", r"\dfrac{1}{\tau s+1}", "1/(τs+1)", x_t, 0, 1.8))
        parts["out"] = VGroup(arr([x_t + 0.9, 0, 0], [x_out, 0, 0], "out"),
                              sig(r"T'", x_out - 0.3, 0.42, "out"))
        # feedback path (through H when lag=True)
        x_br = x_t + 0.9 + 0.45
        fb = VGroup(Dot([x_br, 0, 0], radius=0.07, color=col("fb")),
                    Line([x_br, 0, 0], [x_br, y_fb, 0], stroke_width=sw, color=col("fb")))
        if lag:
            x_h = (x_br + x_s1) / 2
            hb = block("fb", r"H=\dfrac{1}{\tau_m s+1}", "H", x_h, y_fb, 2.1)
            fb.add(arr([x_br, y_fb, 0], [x_h + 1.05, y_fb, 0], "fb"), hb,
                   Line([x_h - 1.05, y_fb, 0], [x_s1, y_fb, 0], stroke_width=sw, color=col("fb")),
                   sig(r"T'_m", x_s1 + 0.7, y_fb + 0.4, "fb"))
        else:
            fb.add(Line([x_br, y_fb, 0], [x_s1, y_fb, 0], stroke_width=sw, color=col("fb")),
                   sig(r"H=1", (x_br + x_s1) / 2, y_fb - 0.4, "fb"))
        fb.add(arr([x_s1, y_fb, 0], [x_s1, -0.3, 0], "fb"))
        parts["fb"] = fb
        for k in hide:
            parts[k] = VGroup()
        g = VGroup(*[parts[k] for k in ("sum1", "gc", "a", "sum2", "ti", "tank", "out", "fb")])
        g.parts = parts
        g.move_to(ORIGIN)
        g.parts = parts
        return g

    def place_loop(self, loop, y):
        self.fit(loop, BODY_W)
        loop.move_to([0, y, 0], aligned_edge=UP)
        return loop

    # ============================================================ plots
    def plot_axes(self, w, h, xr, yr, *, ylabel="", xlabel="t (min)", numbers=True, ynd=0, xnd=0):
        cfg = dict(color=MUTED, stroke_width=2, include_tip=False, include_ticks=numbers)
        ax = Axes(x_range=list(xr), y_range=list(yr), x_length=w, y_length=h, axis_config=cfg,
                  x_axis_config=dict(include_numbers=numbers, font_size=18,
                                     decimal_number_config=dict(num_decimal_places=xnd, color=MUTED)),
                  y_axis_config=dict(include_numbers=numbers, font_size=18,
                                     decimal_number_config=dict(num_decimal_places=ynd, color=MUTED)))
        labs = VGroup(
            Text(ylabel, font=SANS, font_size=18, color=MUTED).next_to(ax.y_axis, UP, buff=0.12)
            .align_to(ax.y_axis, LEFT).shift(LEFT * 0.0),
            Text(xlabel, font=SANS, font_size=18, color=MUTED).next_to(ax.x_axis, RIGHT, buff=0.1)
            .shift(DOWN * 0.05))
        return ax, labs

    def line(self, ax, x, y, color, sw=4):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        step = max(1, len(x) // 160)
        return ax.plot_line_graph(x[::step], y[::step], add_vertex_dots=False, line_color=color,
                                  stroke_width=sw)["line_graph"]

    def legend(self, items, size=18):
        rows = VGroup()
        for text, c in items:
            rows.add(VGroup(Line(ORIGIN, RIGHT * 0.4, stroke_width=5, color=c),
                            MarkupText(sub(text), font=SANS, font_size=size, color=INK)).arrange(RIGHT, buff=0.12))
        return rows.arrange(DOWN, aligned_edge=LEFT, buff=0.1)

    def response_plot(self, curves, *, w=8.6, h=3.0, xr=(0, 25, 5), yr, ylabel, ref=None,
                      ynd=0, unlabeled=False, legend_title=""):
        """curves: list of (label, t, y). Returns VGroup with .lines list for animation."""
        ax, labs = self.plot_axes(w, h, xr, yr, ylabel=ylabel, ynd=ynd)
        group = VGroup(ax, labs)
        if ref is not None:
            group.add(DashedLine(ax.c2p(xr[0], ref), ax.c2p(xr[1], ref), color=MUTED, stroke_width=2))
        lines, items = [], []
        for k, (name, t, y) in enumerate(curves):
            c = CURVES[k % len(CURVES)]
            lines.append(self.line(ax, t, y, c))
            items.append((name, c))
        lg = self.legend(items)
        lg.next_to(ax, RIGHT, buff=0.2).align_to(ax, UP)
        group.lines, group.legend = lines, lg
        self.base_group = group
        return group, lg

    # ============================================================ code + output
    def make_code(self, src, size=21):
        code = Code(
            code_string=src, language="python", formatter_style=P["code_style"],
            add_line_numbers=False, background="window",
            background_config={"fill_color": PANEL, "stroke_color": BORDER, "stroke_width": 1.5,
                               "corner_radius": 0.15},
            paragraph_config={"font": MONO, "font_size": size, "line_spacing": 0.85})
        if code.width > BODY_W:
            code.scale_to_fit_width(BODY_W)
        return code

    def run_button(self, code):
        txt = Text("▶  Run", font=MONO, font_size=16, color=P["on_green"], weight="BOLD")
        pill = RoundedRectangle(corner_radius=0.15, width=txt.width + 0.4, height=txt.height + 0.2,
                                fill_color=GREEN, fill_opacity=1, stroke_width=0)
        txt.move_to(pill)
        return VGroup(pill, txt).next_to(code, DOWN, buff=0.1, aligned_edge=RIGHT)

    def text_out(self, lines, err, under, width=None):
        rows = VGroup(*[Text(l if l.strip() else " ", font=MONO, font_size=22,
                             color=RED if (err and k == len(lines) - 1) else INK)
                        for k, l in enumerate(lines)]).arrange(DOWN, aligned_edge=LEFT, buff=0.13)
        width = width or BODY_W
        if rows.width > width - 0.5:
            rows.scale_to_fit_width(width - 0.5)
        box = RoundedRectangle(corner_radius=0.12, width=width, height=rows.height + 0.45,
                               fill_color=OUT_BG, fill_opacity=1, stroke_color=RED if err else GREEN,
                               stroke_width=1.8, stroke_opacity=0.8)
        box.next_to(under, DOWN, buff=0.3).set_x(0)
        rows.move_to(box.get_left() + RIGHT * 0.25, aligned_edge=LEFT).set_y(box.get_y())
        lab = Text("Error" if err else "Out", font=MONO, font_size=14, color=RED if err else GREEN,
                   weight="BOLD").next_to(box, UP, buff=0.05, aligned_edge=LEFT)
        return VGroup(box, lab, rows)

    def chunk(self, src, *, plot=None, notes="", answer_notes="", predict="", strip=None, lag=False,
              show_text=False):
        """Code appears at once; click -> the real response is drawn.

        plot(ns) -> (group, legend) built AFTER the code ran, from the namespace.
        predict: question shown above the code, curves are drawn unlabeled until the next click.
        """
        src = textwrap.dedent(src).strip("\n")
        lines, err = run_cell(src, self.ns)
        self.new_slide(notes=notes, strip=strip, lag=lag)
        y = self.top()
        intro = []
        if predict:
            head = VGroup(self.tag("ACTIVITY · PREDICT, THEN CLICK"), self.fit(self.note(predict, size=22)))
            head.arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([LEFT_X, y, 0], aligned_edge=UL)
            intro.append(head)
            y = head.get_bottom()[1] - 0.2
        code = self.make_code(compact_comments(src))
        code.move_to([0, y, 0], aligned_edge=UP)
        btn = self.run_button(code)
        self.play(*[FadeIn(m) for m in intro], FadeIn(code, shift=UP * 0.1), FadeIn(btn), run_time=0.45)
        self.next_slide(notes=notes)
        self.play(Indicate(btn, color=GREEN, scale_factor=1.12), run_time=0.3)
        out = None
        if show_text or plot is None:
            out = self.text_out(lines, err, btn)
            self.check_fit(out, "text out")
            self.play(Create(out[0]), FadeIn(out[1]), FadeIn(out[2]), run_time=0.6)
        if plot is not None:
            group, lg = plot(self.ns)
            old_c, old_w = group[0].get_center(), group[0].width
            group.next_to(btn, DOWN, buff=0.15)
            group.set_x(-0.7)
            room = group.get_top()[1] - BOTTOM
            if group.height > room:
                group.scale(room / group.height)
            k, new_c = group[0].width / old_w, group[0].get_center()
            for ln in group.lines:
                ln.scale(k, about_point=old_c).shift(new_c - old_c)
            if len(lg):
                lg.next_to(group[0], RIGHT, buff=0.15).align_to(group[0], UP)
            self.check_fit(group, "plot")
            self.play(FadeIn(group), run_time=0.4)
            for ln in group.lines:
                self.play(Create(ln), run_time=0.6)
            if predict:
                self.next_slide(notes=answer_notes or notes)
            self.play(FadeIn(lg), run_time=0.4)
        return code, out

    # ============================================================ slide types
    def section(self, number, title, notes=""):
        self.next_slide(notes=notes)
        self.clear_body()
        self.drop_header()
        big = Text(number, font=MONO, font_size=96, color=ACCENT, weight="BOLD")
        ttl = self.fit(Text(title, font=SANS, font_size=40, color=INK, weight="SEMIBOLD"))
        VGroup(big, ttl).arrange(DOWN, buff=0.35)
        self.play(FadeIn(big, shift=DOWN * 0.3), FadeIn(ttl, shift=UP * 0.2), run_time=0.7)
        self._section = (number, title)

    def board(self, name, pages, steps, notes=""):
        """Full-screen 'go to the board' cue. steps: what to derive, in order."""
        self.next_slide(notes=notes)
        self.clear_body()
        self.drop_header()
        t1 = Text(f"GO TO BOARD  ·  {name}", font=SANS, font_size=34, color=P["on_green"], weight="BOLD")
        self.fit(t1, BODY_W - 1.0)
        pill = RoundedRectangle(corner_radius=0.2, width=t1.width + 0.9, height=1.25, fill_color=ACCENT,
                                fill_opacity=1, stroke_width=0)
        t1.move_to(pill)
        pg = Text(f"Handwritten notes, {pages}", font=SANS, font_size=24, color=MUTED)
        rows = VGroup(*[VGroup(Text(f"{i + 1}", font=MONO, font_size=22, color=ACCENT),
                               self.note(textwrap.fill(s, 64), size=22)).arrange(RIGHT, buff=0.25, aligned_edge=UP)
                        for i, s in enumerate(steps)]).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.fit(rows, BODY_W - 0.6)
        VGroup(VGroup(pill, t1), pg, rows).arrange(DOWN, buff=0.45).move_to(ORIGIN)
        self.check_fit(rows, "board steps")
        self.play(FadeIn(pill), FadeIn(t1), FadeIn(pg), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.25), run_time=0.9)
        self._section_after_board = True

    def worksheet(self, qs, task, minutes, notes=""):
        self.next_slide(notes=notes)
        self.clear_body()
        self.drop_header()
        t1 = Text(f"GO TO WORKSHEET  ·  {qs}", font=SANS, font_size=34, color=P["on_green"],
                  weight="BOLD")
        pill = RoundedRectangle(corner_radius=0.2, width=t1.width + 0.9, height=1.25, fill_color=BLUE,
                                fill_opacity=1, stroke_width=0)
        t1.move_to(pill)
        task_t = self.fit(self.note(textwrap.fill(task, 56), size=26), BODY_W - 0.6)
        mins = Text(f"about {minutes} min, pen in hand", font=SANS, font_size=22, color=MUTED)
        VGroup(VGroup(pill, t1), task_t, mins).arrange(DOWN, buff=0.5).move_to(ORIGIN)
        self.play(FadeIn(pill), FadeIn(t1), run_time=0.5)
        self.play(FadeIn(task_t), FadeIn(mins), run_time=0.6)

    def result(self, title, lines, bullets, notes="", strip=None, lag=False, sizes=None):
        """Boxed transfer-function result after the board, then what it means."""
        self.new_slide(notes=notes, strip=strip, lag=lag)
        tg = self.tag(f"RESULT  ·  {title}")
        eqs = VGroup(*[tex(l, size=(sizes or 0.9)) for l in lines]).arrange(DOWN, buff=0.35)
        self.fit(eqs, BODY_W - 0.8)
        box = SurroundingRectangle(eqs, color=ACCENT, buff=0.3, stroke_width=3, corner_radius=0.15)
        blt = VGroup(*[self.note("•  " + b, size=23) for b in bullets]).arrange(
            DOWN, aligned_edge=LEFT, buff=0.2)
        self.fit(blt, BODY_W)
        VGroup(tg, VGroup(eqs, box), blt).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(
            [LEFT_X, self.top(), 0], aligned_edge=UL)
        VGroup(eqs, box).set_x(0)
        self.check_fit(blt, "result bullets")
        self.play(FadeIn(tg), Write(eqs), Create(box), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in blt], lag_ratio=0.3), run_time=0.9)

    # ============================================================ sketches
    def sketch(self, curves, *, ylab="T′", ymax=1.3, w=7.4, h=3.0, ref=None, marks=None,
               xmax=1.0, ytick=None, center=(0, 0), loop=None):
        """Schematic curves (no numbers). curves: list of (fn(x), color, name). ref: dashed level."""
        ax, labs = self.plot_axes(w, h, (0, xmax, 1), (0 if ymax > 0 else ymax, abs(ymax) if ymax > 0 else 0.1, 1),
                                  ylabel=ylab, xlabel="time", numbers=False)
        g = VGroup(ax, labs)
        if loop is not None:
            center = self.below(loop, h)
        g.move_to([center[0], center[1], 0])
        x = np.linspace(0, xmax, 200)
        lines = []
        for fn, c, name in curves:
            ln = self.line(ax, x, fn(x), c, sw=5)
            lines.append(ln)
        g.lines = lines
        if ref is not None:
            for val, name in ref:
                d = DashedLine(ax.c2p(0, val), ax.c2p(xmax, val), color=MUTED, stroke_width=2)
                tl = Text(name, font=SANS, font_size=18, color=MUTED)
                if val == 0:
                    tl.next_to(d, UP, buff=0.05).align_to(d, RIGHT)
                else:
                    tl.next_to(d, RIGHT, buff=0.1)
                g.add(d, tl)
        g.ax = ax
        return g

    def below(self, loop, h, dx=-0.4, gap=0.55):
        """Centre for a sketch of height h placed under a loop diagram."""
        return (dx, loop.get_bottom()[1] - gap - (h + 0.5) / 2)

    def bracket(self, ax, x, y0, y1, text, color=RED, side=RIGHT):
        a = Arrow(ax.c2p(x, y0), ax.c2p(x, y1), buff=0, stroke_width=3, color=color, tip_length=0.15)
        b = Arrow(ax.c2p(x, y1), ax.c2p(x, y0), buff=0, stroke_width=3, color=color, tip_length=0.15)
        t = Text(text, font=SANS, font_size=20, color=color).next_to(VGroup(a, b), side, buff=0.1)
        return VGroup(a, b, t)

    # ============================================================ the deck
    def construct(self):
        self.title_slides()
        self.act_a_diagrams()
        self.act_b_p_control()
        self.act_c_pi_control()
        self.act_d_lag()
        self.wrap_up()

    def title_slides(self):
        big = Text("9", font=MONO, font_size=110, color=ACCENT, weight="BOLD")
        ttl = Text("Transient Response of Simple Control Systems", font=SANS, font_size=34, color=INK,
                   weight="SEMIBOLD")
        sub = Text("PSE-823  Advanced Process Dynamics and Control", font=SANS, font_size=24, color=MUTED)
        grp = VGroup(big, self.fit(ttl), sub).arrange(DOWN, buff=0.4)
        self.play(FadeIn(grp, shift=UP * 0.2), run_time=0.9)

        self.next_slide(notes="Four questions today, all on the stirred-tank heater from Lecture 8. "
                              "We start by learning to read the block diagram, because every answer "
                              "today is one more change to that picture.")
        self.clear_body()
        h = Text("Four questions about one loop", font=SANS, font_size=36, color=INK, weight="SEMIBOLD")
        items = ["1  What if the set point changes?  (servo)",
                 "2  What if the inlet temperature changes?  (regulator)",
                 "3  What does integral action add?  (PI)",
                 "4  What if the thermocouple is slow?  (measurement lag)"]
        rows = VGroup(*[Text(i, font=SANS, font_size=26, color=INK) for i in items])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        for r in rows:
            r[0].set_color(ACCENT)
        VGroup(h, rows).arrange(DOWN, aligned_edge=LEFT, buff=0.6).move_to(ORIGIN)
        self.play(FadeIn(h), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.2),
                  run_time=1.2)

    # ------------------------------------------------------------ act A
    def heater_picture(self):
        tank = Rectangle(width=2.4, height=1.8, stroke_color=BLUE, stroke_width=4, fill_color=BLUE,
                         fill_opacity=0.18)
        water = Rectangle(width=2.4, height=1.3, stroke_width=0, fill_color=BLUE, fill_opacity=0.35)
        water.align_to(tank, DOWN)
        coil = Polygon(*[[-0.8 + 0.2 * i, -0.65 + (0.18 if i % 2 else 0), 0] for i in range(9)],
                       stroke_color=ACCENT, stroke_width=4, fill_opacity=0).move_to(tank.get_center() + DOWN * 0.3)
        coil.set_fill(opacity=0)
        tank_g = VGroup(tank, water, coil)
        inlet = Arrow(tank.get_top() + LEFT * 0.7 + UP * 0.9, tank.get_top() + LEFT * 0.7, buff=0,
                      stroke_width=4, color=INK)
        outlet = Arrow(tank.get_right() + DOWN * 0.3, tank.get_right() + RIGHT * 1.4 + DOWN * 0.3, buff=0,
                       stroke_width=4, color=INK)
        ti = MathTex(r"w,\,T_i", color=INK).scale(0.65).next_to(inlet, LEFT, buff=0.1)
        to = MathTex(r"w,\,T", color=INK).scale(0.65).next_to(outlet, UP, buff=0.08)
        heat = Arrow(tank.get_bottom() + DOWN * 1.3, tank.get_bottom() + DOWN * 0.25, buff=0,
                     stroke_width=5, color=ACCENT)
        ht = MathTex(r"q", color=ACCENT).scale(0.8).next_to(heat, LEFT, buff=0.1)
        sensor = Circle(radius=0.28, stroke_color=GREEN, stroke_width=4, fill_color=PANEL, fill_opacity=1)
        sensor.move_to(tank.get_right() + RIGHT * 0.9 + DOWN * 1.5)
        st = Text("TC", font=SANS, font_size=18, color=GREEN, weight="BOLD").move_to(sensor)
        probe = Line(tank.get_right() + RIGHT * 0.5 + DOWN * 0.3, sensor.get_top(), stroke_width=3, color=GREEN)
        ctrl = Rectangle(width=1.2, height=0.7, stroke_color=PURPLE, stroke_width=4, fill_color=PANEL,
                         fill_opacity=1).move_to(tank.get_bottom() + RIGHT * 1.5 + DOWN * 1.65)
        ct_t = Text("controller", font=SANS, font_size=15, color=PURPLE).move_to(ctrl)
        w1 = Line(sensor.get_left(), ctrl.get_right(), stroke_width=3, color=GREEN)
        w2 = Arrow(ctrl.get_left(), heat.get_start() + RIGHT * 0.05 + DOWN * 0.0, buff=0.0, stroke_width=3,
                   color=PURPLE)
        g = VGroup(tank_g, inlet, outlet, ti, to, heat, ht, sensor, st, probe, ctrl, ct_t, w1, w2)
        g.parts = dict(tank=VGroup(tank_g, inlet, outlet, ti, to), a=VGroup(heat, ht),
                       fb=VGroup(sensor, st, probe, w1), gc=VGroup(ctrl, ct_t, w2))
        return g

    def act_a_diagrams(self):
        self.section("A", "Reading the block diagram",
                     notes="Everything in Lecture 9 is the same loop with one change at a time. "
                           "Take 8 minutes to read it properly.")
        # ---- scene 1: heater -> blocks, built one piece per click
        self.new_slide(notes="The tank first. It is a first-order lag: tau = V/q = 5 min in Example 12.1. "
                             "Colours stay the same from the picture to the diagram: tank blue, "
                             "heater orange, sensor green, controller purple.", strip=None)
        pic = self.heater_picture()
        self.fit(pic, 6.2)
        pic.move_to([0, 0.5, 0])
        cap = self.note("A stirred tank, heated from below.", size=24)
        cap.to_edge(DOWN, buff=1.0)
        self.play(FadeIn(pic.parts["tank"]), FadeIn(cap), run_time=0.8)
        steps = [("a", "Heat input q. We can change it, so it is what the controller moves."),
                 ("fb", "A thermocouple measures T and reports it back."),
                 ("gc", "The controller compares T with the set point and sets q.")]
        for key, txt in steps:
            self.next_slide(notes=txt)
            new = self.note(txt, size=24)
            new.move_to(cap)
            self.play(FadeIn(pic.parts[key]), Transform(cap, new), run_time=0.7)

        self.new_slide(notes="Now redraw the same thing as blocks. Each box is a transfer function, "
                             "each arrow a deviation signal. Build it left to right, tank first. "
                             "The block colours match the picture.", strip=None)
        loop = self.build_loop(colored=True)
        self.place_loop(loop, self.top() - 0.4)
        self.play(FadeIn(loop.parts["tank"]), FadeIn(loop.parts["out"]), run_time=0.6)
        cap = self.note("<b>Tank</b>: 1/(τs+1). Input: heating effect plus inlet change. Output: T′.", size=22)
        cap.to_edge(DOWN, buff=1.25)
        self.play(FadeIn(cap), run_time=0.3)
        for keys, txt in [(("sum2", "a"), "<b>Heater</b>: A = 1/wC, in °C per kW. A number, no dynamics."),
                          (("ti",), "<b>Load</b>: the inlet temperature T′i enters at a second summing point."),
                          (("gc", "sum1"), "<b>Controller</b> Gc turns the error E = T′R − T′ into heat m′."),
                          (("fb",), "<b>Feedback</b>: the measured T goes back, H = 1 for now.")]:
            self.next_slide(notes=txt)
            new = self.note(txt, size=22).to_edge(DOWN, buff=1.25)
            self.play(*[FadeIn(loop.parts[k]) for k in keys], Transform(cap, new), run_time=0.7)
        self.next_slide(notes="Primes mean deviation variables: T' = T − Ts. Zero on the diagram is the "
                              "steady state we started from.")
        eq = self.note("Primes are deviation variables:  T′ = T − T<sub>s</sub>.  Zero means \"as before\".",
                       size=22, color=MUTED).to_edge(DOWN, buff=0.62)
        self.play(FadeIn(eq), run_time=0.4)

        code_src = '''
            import numpy as np
            import control as ct
            tau, A = 5, 1/14            # min, deg C per kW
            G_tank = ct.tf(1, [tau, 1]) # the tank block
            print(G_tank.num[0][0], G_tank.den[0][0])
        '''
        self.chunk(code_src, show_text=True, strip={"tank"},
                   notes="One block, one ct.tf. num [1] over den [5 1] is 1/(5 s + 1). Nothing more.")
        self.worksheet("Q1", "Match each block on the printed diagram to its transfer function: "
                             "Gc, A, tank, H.", 3,
                       notes="Worksheet Q1: matching only. No algebra.")

        # ---- scene 2: three rules
        self.new_slide(notes="Rule 1 and 2: a block multiplies its input by its transfer function; "
                             "blocks in series multiply.")
        tg = self.tag("RULE 1 AND 2  ·  BLOCKS MULTIPLY")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        b1 = VGroup(Rectangle(width=1.4, height=1.0, stroke_color=INK, stroke_width=4, fill_color=PANEL,
                              fill_opacity=1), tex("G_1", 0.9)).move_to([-0.6, 0.8, 0])
        a_in = Arrow([-3.4, 0.8, 0], [-1.3, 0.8, 0], buff=0, stroke_width=4, color=INK)
        a_out = Arrow([0.1, 0.8, 0], [2.3, 0.8, 0], buff=0, stroke_width=4, color=INK)
        x_t, y_t = tex("X(s)", 0.8).next_to(a_in, UP, buff=0.1), tex("G_1X(s)", 0.8).next_to(a_out, UP, buff=0.1)
        self.play(FadeIn(tg), FadeIn(VGroup(b1, a_in, a_out, x_t, y_t)), run_time=0.7)
        self.next_slide(notes="Series: put a second block after the first. The two collapse into one "
                              "block whose transfer function is the product.")
        b2 = VGroup(Rectangle(width=1.4, height=1.0, stroke_color=INK, stroke_width=4, fill_color=PANEL,
                              fill_opacity=1), tex("G_2", 0.9)).move_to([3.4, -1.2, 0])
        row = VGroup(*[m.copy() for m in (a_in, b1)]).move_to([-2.6, -1.2, 0])
        b1c, b2c = b1.copy().move_to([-1.6, -1.2, 0]), b2.move_to([0.2, -1.2, 0])
        link = Arrow([-0.9, -1.2, 0], [-0.5, -1.2, 0], buff=0, stroke_width=4, color=INK)
        merged = VGroup(Rectangle(width=2.6, height=1.0, stroke_color=ACCENT, stroke_width=4,
                                  fill_color=PANEL, fill_opacity=1), tex("G_1G_2", 0.9)).move_to([3.0, -1.2, 0])
        self.play(FadeIn(b1c), FadeIn(b2c), FadeIn(link), run_time=0.6)
        self.play(FadeIn(merged, shift=LEFT * 0.3), run_time=0.6)
        eq = self.note("In series, multiply:  G<sub>total</sub> = G<sub>1</sub> G<sub>2</sub>", size=24)
        eq.to_edge(DOWN, buff=1.0)
        self.play(FadeIn(eq), run_time=0.4)

        self.new_slide(notes="Rule 3: a summing junction adds or subtracts. The sign next to each arrow "
                             "says which. Error is set point minus measurement.")
        tg = self.tag("RULE 3  ·  SUMMING JUNCTIONS")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        c = Circle(radius=0.45, stroke_color=INK, stroke_width=4, fill_color=PANEL, fill_opacity=1)
        c.move_to([-0.6, 0.2, 0])
        r_in = Arrow([-3.4, 0.2, 0], [-1.05, 0.2, 0], buff=0, stroke_width=4, color=INK)
        b_in = Arrow([-0.6, -2.0, 0], [-0.6, -0.25, 0], buff=0, stroke_width=4, color=INK)
        e_out = Arrow([-0.15, 0.2, 0], [2.4, 0.2, 0], buff=0, stroke_width=4, color=INK)
        pl = Text("+", font=SANS, font_size=30, color=INK).move_to([-1.0, 0.65, 0])
        mi = Text("−", font=SANS, font_size=30, color=RED).move_to([-0.2, -0.75, 0])
        lr, lb, le = (tex("R", 0.9).next_to(r_in, UP, buff=0.1), tex("B", 0.9).next_to(b_in, RIGHT, buff=0.2),
                      tex("E=R-B", 0.9).next_to(e_out, UP, buff=0.1))
        self.play(FadeIn(tg), FadeIn(VGroup(c, r_in, b_in, e_out, pl, mi, lr, lb, le)), run_time=0.8)
        eq = self.note("Feedback is subtracted, so a rising T′ shrinks the error.", size=24)
        eq.to_edge(DOWN, buff=1.0)
        self.play(FadeIn(eq), run_time=0.4)

        self.new_slide(notes="Rule 4: a loop collapses to forward over one plus loop gain. Derive it in "
                             "three lines. Y = G E, E = R minus H Y. Substitute. This one fraction is "
                             "behind every result today.")
        tg = self.tag("RULE 4  ·  A LOOP COLLAPSES")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        g_b = VGroup(Rectangle(width=1.3, height=0.9, stroke_color=INK, stroke_width=4, fill_color=PANEL,
                               fill_opacity=1), tex("G", 0.9)).move_to([0.2, 1.0, 0])
        h_b = VGroup(Rectangle(width=1.3, height=0.9, stroke_color=GREEN, stroke_width=4, fill_color=PANEL,
                               fill_opacity=1), tex("H", 0.9)).move_to([0.2, -0.6, 0])
        s_c = Circle(radius=0.28, stroke_color=INK, stroke_width=4, fill_color=PANEL, fill_opacity=1
                     ).move_to([-1.9, 1.0, 0])
        a1 = Arrow([-3.6, 1.0, 0], [-2.18, 1.0, 0], buff=0, stroke_width=4, color=INK)
        a2 = Arrow([-1.62, 1.0, 0], [-0.45, 1.0, 0], buff=0, stroke_width=4, color=INK)
        a3 = Arrow([0.85, 1.0, 0], [3.2, 1.0, 0], buff=0, stroke_width=4, color=INK)
        fb1 = Line([2.2, 1.0, 0], [2.2, -0.6, 0], stroke_width=4, color=GREEN)
        fb2 = Arrow([2.2, -0.6, 0], [0.85, -0.6, 0], buff=0, stroke_width=4, color=GREEN)
        fb3 = Line([-0.45, -0.6, 0], [-1.9, -0.6, 0], stroke_width=4, color=GREEN)
        fb4 = Arrow([-1.9, -0.6, 0], [-1.9, 0.72, 0], buff=0, stroke_width=4, color=GREEN)
        labs = VGroup(tex("R", 0.8).next_to(a1, UP, buff=0.05), tex("E", 0.8).next_to(a2, UP, buff=0.05),
                      tex("Y", 0.8).next_to(a3, UP, buff=0.05))
        loop = VGroup(g_b, h_b, s_c, a1, a2, a3, fb1, fb2, fb3, fb4, labs)
        self.play(FadeIn(tg), FadeIn(loop), run_time=0.8)
        eqs = VGroup(tex(r"Y = G\,E", 0.9), tex(r"E = R - H\,Y", 0.9),
                     tex(r"\frac{Y}{R}=\frac{G}{{{1+GH}}}", 1.0)).arrange(RIGHT, buff=0.8)
        eqs[2].set_color_by_tex("1+GH", ACCENT)
        eqs.to_edge(DOWN, buff=1.2)
        self.next_slide(notes="Two equations, then eliminate E.")
        self.play(FadeIn(eqs[0]), FadeIn(eqs[1]), run_time=0.6)
        self.next_slide(notes="The denominator, one plus the loop gain GH, is the characteristic "
                              "equation. It decides speed, damping and stability for every input.")
        merged = VGroup(Rectangle(width=2.8, height=1.1, stroke_color=ACCENT, stroke_width=4,
                                  fill_color=PANEL, fill_opacity=1), tex(r"\frac{G}{1+GH}", 0.9))
        merged.move_to([0, 0.2, 0])
        self.play(FadeOut(loop), FadeIn(merged), FadeIn(eqs[2]), run_time=0.9)
        cap = self.note("<b>1 + GH = 0</b> is the characteristic equation. Same for every input.",
                        size=22, color=ACCENT).to_edge(DOWN, buff=0.6)
        self.play(FadeIn(cap), run_time=0.4)

        # ---- scene 3: two inputs, one loop
        self.new_slide(notes="Two inputs enter the heater loop. Setting one to zero gives the other "
                             "problem. Servo: set point moves, load fixed. Regulator: load moves, set "
                             "point fixed.", strip=None)
        loop1 = self.build_loop(active={"sum1", "gc", "a", "sum2", "tank", "out", "fb", "tr"})
        loop2 = self.build_loop(active={"sum1", "gc", "a", "sum2", "tank", "out", "fb", "ti"})
        for lp, y in ((loop1, self.top() - 0.55), (loop2, self.top() - 3.45)):
            self.fit(lp, 6.0)
            lp.move_to([0, y, 0], aligned_edge=UP)
        l1 = self.note("<b>Servo</b>:  T′i = 0, set point moves", size=22, color=ACCENT).next_to(loop1, UP, buff=0.08)
        l2 = self.note("<b>Regulator</b>:  T′R = 0, load moves", size=22, color=ACCENT).next_to(loop2, UP, buff=0.08)
        self.play(FadeIn(loop1), FadeIn(loop2), run_time=0.8)
        self.play(FadeIn(l1), FadeIn(l2), run_time=0.4)
        self.check_fit(loop2, "scene3 loops")

        self.new_slide(notes="Collapse each copy the same way. Different numerators, the same "
                             "denominator. The loop, not the input, sets the dynamics.")
        tg = self.tag("TWO INPUTS, ONE DENOMINATOR")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        e1 = tex(r"\frac{T'}{T'_R}=\frac{G_cA\,G}{{{1+G_cAG}}}", 1.0)
        e2 = tex(r"\frac{T'}{T'_i}=\frac{G}{{{1+G_cAG}}}", 1.0)
        for e in (e1, e2):
            e.set_color_by_tex("1+G_cAG", ACCENT)
        VGroup(e1, e2).arrange(DOWN, buff=0.7).move_to([0, 0.5, 0])
        n1 = self.caption("servo: set point to T′").next_to(e1, RIGHT, buff=0.5)
        n2 = self.caption("regulator: load to T′").next_to(e2, RIGHT, buff=0.5)
        self.play(FadeIn(tg), Write(e1), FadeIn(n1), run_time=0.9)
        self.play(Write(e2), FadeIn(n2), run_time=0.9)
        cap = self.note("G = 1/(τs+1) is the tank. Today we only change <b>G<sub>c</sub></b> and <b>H</b>.",
                        size=22).to_edge(DOWN, buff=0.7)
        self.play(FadeIn(cap), run_time=0.4)
        self.worksheet("Q2", "Two plots, one servo and one regulator. Say which is which, "
                             "and which input was stepped.", 3)

    # ------------------------------------------------------------ act B
    def act_b_p_control(self):
        self.section("B", "Proportional control",
                     notes="Gc = Kc. The block collapses to a number, so the loop is one first-order "
                           "lag with a faster time constant and a plateau below the target.")
        S = {"tr", "sum1", "gc", "a", "sum2", "tank", "out", "fb"}
        # servo picture
        self.new_slide(notes="Servo with P control. T'i = 0. Gc is the number Kc. Before algebra, "
                             "look at the shape: the response rises like a first-order lag, but does "
                             "it reach the set point?", strip=S)
        loop = self.build_loop(gc="K_c", active=S)
        self.place_loop(loop, self.top() - 0.1)
        self.fit(loop, 6.4)
        loop.move_to([0, self.top() - 0.1, 0], aligned_edge=UP)
        sk = self.sketch([(lambda x: 0.62 * (1 - np.exp(-4.5 * x)), BLUE, "T′")], loop=loop, ymax=1.3,
                         w=6.2, h=2.2, ref=[(1.0, "set point")])
        self.play(FadeIn(loop), run_time=0.6)
        self.play(FadeIn(sk), run_time=0.5)
        self.play(Create(sk.lines[0]), run_time=1.3)
        br = self.bracket(sk.ax, 0.99, 0.62, 1.0, "offset")
        self.play(FadeIn(br), run_time=0.5)
        # predict
        self.new_slide(notes="Prediction 1. Let students answer aloud, then go to the board. "
                             "Answer: closer, never all the way. The board shows why.", strip=S)
        tg = self.tag("ACTIVITY · PREDICT, THEN CLICK")
        q = self.note("Double Kc. Does the plateau now reach the set point?", size=28)
        VGroup(tg, q).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([LEFT_X, self.top() - 0.3, 0], aligned_edge=UL)
        sk2 = self.sketch([(lambda x: 0.62 * (1 - np.exp(-4.5 * x)), BLUE, "Kc"),
                           (lambda x: 0.76 * (1 - np.exp(-7 * x)), ACCENT, "2Kc")], ymax=1.3,
                          w=6.6, h=2.8, ref=[(1.0, "set point")], center=(-0.3, -0.9))
        self.play(FadeIn(tg), FadeIn(q), FadeIn(sk2), run_time=0.6)
        self.play(Create(sk2.lines[0]), run_time=0.9)
        self.next_slide(notes="Closer and faster, but a gap remains for any finite Kc.")
        self.play(Create(sk2.lines[1]), run_time=0.9)
        ans = self.note("Closer and faster, but still short. Why? Go to the board.", size=24, color=ACCENT)
        ans.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(ans), run_time=0.4)

        self.board("A: servo with P control", "p. 2-3", [
            "Gc = Kc, then reduce: T′/T′R = Kc A/(τs+1) over 1 + Kc A/(τs+1)",
            "Rearrange to first-order form: A₁/(τ₁s+1)",
            "Read off τ₁ and A₁; final value of T′ against T′R = 1 gives the offset"],
            notes="Board A. About 5 minutes. Land on the boxed result on the next slide.")
        self.result("servo, P control",
                    [r"\frac{T'}{T'_R}=\frac{A_1}{\tau_1 s+1}", r"\tau_1=\frac{\tau}{1+K_cA}\quad A_1=\frac{K_cA}{1+K_cA}",
                     r"\text{offset}=1-A_1=\frac{1}{1+K_cA}"],
                    ["Same shape as the open-loop tank, but faster (τ₁ &lt; τ).",
                     "The plateau A₁ stays below 1, so an offset remains.",
                     "A bigger Kc A shrinks the offset but never removes it."],
                    strip=S, sizes=0.78, notes="This is p.3: A1, tau1 and the offset 1/(1+KcA).")
        sweep = '''
            tau, A = 5, 1/14
            G_tank = ct.tf(1, [tau, 1])
            t = np.linspace(0, 25, 501)
            resp = {Kc: ct.step_response(5*ct.feedback(Kc*A*G_tank), t)
                    for Kc in (5, 10, 20, 100)}
        '''

        def plot_servo(ns):
            curves = [(f"Kc = {k}", r.time, r.outputs) for k, r in ns["resp"].items()]
            return self.response_plot(curves, yr=(0, 5, 1), ylabel="T′ (°C)", ref=5, w=7.4, h=2.7)
        self.chunk(sweep, plot=plot_servo, strip=S,
                   notes="Example 12.1: a step of 5 C in the set point, Kc = 5, 10, 20, 100. "
                         "ct.feedback(Kc*A*G_tank) closes the loop with unity feedback. "
                         "The plateau climbs toward 5 but never reaches it.")
        self.chunk('''
            for Kc, r in resp.items():
                print(Kc, round(5 - r.outputs[-1], 2))
        ''', show_text=True, strip=S,
            notes="Offsets 3.69, 2.92, 2.06 down to 0.61. Same numbers as the board: 5/(1+Kc A).")
        self.worksheet("Q3, Q4", "Q3: rank three set-point curves by Kc and read an offset. "
                                 "Q4: read the offset-versus-Kc plot at Kc = 20.", 5)

        # regulator
        R = {"ti", "sum1", "gc", "a", "sum2", "tank", "out", "fb"}
        self.new_slide(notes="Regulator with P control: the set point is fixed, the inlet temperature "
                             "steps. We want T' to stay at zero. It dips and stays away.", strip=R)
        loop = self.build_loop(gc="K_c", active=R)
        self.fit(loop, 6.4)
        loop.move_to([0, self.top() - 0.1, 0], aligned_edge=UP)
        sk = self.sketch([(lambda x: 0.45 * (1 - np.exp(-4.5 * x)), BLUE, "T′")], loop=loop, ymax=1.0,
                         w=6.2, h=2.2, ref=[(0.0, "want 0")], ylab="T′ deviation")
        self.play(FadeIn(loop), run_time=0.6)
        self.play(FadeIn(sk), run_time=0.5)
        self.play(Create(sk.lines[0]), run_time=1.3)
        br = self.bracket(sk.ax, 0.98, 0.0, 0.45, "offset")
        self.play(FadeIn(br), run_time=0.5)
        self.board("B: regulator with P control", "p. 6-8", [
            "Reduce with T′R = 0: T′/T′i = (1/(τs+1)) over 1 + Kc A/(τs+1)",
            "Same first-order form, now with A₂ = 1/(1+Kc A)",
            "Final value theorem on a unit step: T′(∞) = 1/(1+Kc A), offset = −1/(1+Kc A)"],
            notes="Board B. About 5 minutes.")
        self.result("regulator, P control",
                    [r"\frac{T'}{T'_i}=\frac{A_2}{\tau_1 s+1}", r"A_2=\frac{1}{1+K_cA}\quad\tau_1=\frac{\tau}{1+K_cA}",
                     r"\text{offset}=-\frac{1}{1+K_cA}"],
                    ["Same loop time constant τ₁ as the servo case.",
                     "The load deviation is shrunk by 1/(1+Kc A), not removed."],
                    strip=R, sizes=0.78, notes="p.6-7 results.")
        self.new_slide(notes="Why can P control never remove the offset? Because the extra heat the "
                             "tank needs is m' = Kc E. If E went to zero the extra heat would vanish too.",
                       strip=R)
        tg = self.tag("WHY P CANNOT REACH ZERO")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        boxes = []
        for txt in ["Load: inlet gets colder", "Tank cools,\nerror E appears", "P output\nm′ = Kc E",
                    "Extra heat\nwarms the tank"]:
            r_ = RoundedRectangle(corner_radius=0.12, width=2.1, height=1.1, stroke_color=BLUE,
                                  stroke_width=3, fill_color=PANEL, fill_opacity=1)
            t_ = Text(txt, font=SANS, font_size=17, color=INK, line_spacing=0.9).move_to(r_)
            boxes.append(VGroup(r_, t_))
        row = VGroup(*boxes).arrange(RIGHT, buff=0.45).move_to([0, 0.9, 0])
        arrows = [Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.05, stroke_width=3, color=INK)
                  for i in range(3)]
        self.fit(VGroup(row, *arrows), BODY_W)
        self.play(FadeIn(tg), LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.3), run_time=1.0)
        self.play(*[Create(a) for a in arrows], run_time=0.6)
        self.next_slide(notes="Closing the circle: as the tank warms, E shrinks, and so does m'. The "
                              "loop settles where a small leftover E still supplies the needed heat.")
        back = CurvedArrow(boxes[3].get_bottom() + DOWN * 0.05, boxes[1].get_bottom() + DOWN * 0.05,
                           angle=-1.6, stroke_width=3, color=RED)
        cap = self.note("As T′ recovers, E shrinks, so m′ shrinks. The loop settles where a <b>small leftover E</b> "
                        "still supplies the extra heat. That leftover is the offset.", size=22)
        self.fit(cap, BODY_W)
        cap.to_edge(DOWN, buff=0.8)
        self.play(Create(back), FadeIn(cap), run_time=0.9)
        reg = '''
            resp = {Kc: ct.step_response(5*ct.feedback(G_tank, Kc*A), t)
                    for Kc in (5, 10, 20, 100)}
        '''

        def plot_reg(ns):
            curves = [(f"Kc = {k}", r.time, r.outputs) for k, r in ns["resp"].items()]
            return self.response_plot(curves, yr=(0, 4, 1), ylabel="T′ (°C)", ref=0, w=7.4, h=2.7)
        self.chunk(reg, plot=plot_reg, strip=R,
                   notes="Example 12.2. feedback(G_tank, Kc*A): the tank is the forward path now and "
                         "Kc A the feedback. Final values 3.69 down to 0.61. Compare p.8.")
        off = '''
            Kc = np.linspace(0, 100, 101)
            offset = -5 / (1 + Kc*A)
        '''

        def plot_off(ns):
            ax, labs = self.plot_axes(7.4, 2.7, (0, 100, 20), (-5, 0, 1), ylabel="offset (°C)", xlabel="Kc")
            g = VGroup(ax, labs)
            g.lines = [self.line(ax, ns["Kc"], ns["offset"], BLUE)]
            g.legend = VGroup()
            return g, VGroup()
        self.chunk(off, plot=plot_off, strip=R,
                   notes="Offset against Kc: steep at first, then flattening. It approaches zero but "
                         "does not reach it. Fig 12-9.")

        # ------------------------------------------------------------ act C
    def act_c_pi_control(self):
        self.section("C", "Proportional-integral control",
                     notes="Add an integral term and the offset disappears. The price is a second-order "
                           "loop that can oscillate.")
        self.new_slide(notes="The integral idea. Integrate the error: the area under E(t). While any "
                             "error remains the area keeps growing, so the controller output keeps "
                             "moving. It stops only when E is exactly zero.")
        tg = self.tag("THE INTEGRAL IDEA")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        ax, labs = self.plot_axes(7.0, 2.8, (0, 10, 2), (0, 1.2, 1), ylabel="error E", xlabel="time", numbers=False)
        x = np.linspace(0, 10, 200)
        err = lambda xx: np.exp(-0.45 * xx)
        ln = self.line(ax, x, err(x), BLUE, sw=5)
        grp = VGroup(ax, labs).move_to([0, 0.3, 0])
        self.play(FadeIn(tg), FadeIn(grp), Create(ln), run_time=1.0)
        areas = []
        for hi in (2.0, 5.0, 10.0):
            ar = ax.get_area(ax.plot(err, x_range=[0, hi], stroke_width=0), x_range=[0, hi], color=ACCENT,
                             opacity=0.35)
            areas.append(ar)
        cur = areas[0]
        self.play(FadeIn(cur), run_time=0.5)
        for ar in areas[1:]:
            self.play(Transform(cur, ar), run_time=0.8)
        cap = self.note("Shaded area = ∫E dt. It grows as long as E ≠ 0, so the output keeps pushing.",
                        size=22).to_edge(DOWN, buff=0.9)
        self.play(FadeIn(cap), run_time=0.4)
        self.new_slide(notes="The PI controller is two blocks in parallel: Kc, and Kc over tau_I s. "
                             "The sum Kc(1 + 1/tau_I s) goes in the Gc slot of the loop. Nothing else "
                             "in the diagram changes.")
        tg = self.tag("PI CONTROLLER, DRAWN AS BLOCKS")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)

        def bx(txt_tex, x, y, w=2.2, c=PURPLE):
            return VGroup(Rectangle(width=w, height=0.95, stroke_color=c, stroke_width=4, fill_color=PANEL,
                                    fill_opacity=1), tex(txt_tex, 0.8)).move_to([x, y, 0])
        p_b, i_b = bx(r"K_c", 0.3, 1.0), bx(r"\frac{K_c}{\tau_I s}", 0.3, -0.7)
        e_in = Arrow([-3.9, 0.15, 0], [-2.3, 0.15, 0], buff=0, stroke_width=4, color=INK)
        sp = Dot([-2.3, 0.15, 0], radius=0.07, color=INK)
        up = Line([-2.3, 0.15, 0], [-2.3, 1.0, 0], stroke_width=4, color=INK)
        dn = Line([-2.3, 0.15, 0], [-2.3, -0.7, 0], stroke_width=4, color=INK)
        au = Arrow([-2.3, 1.0, 0], [-0.8, 1.0, 0], buff=0, stroke_width=4, color=INK)
        ad = Arrow([-2.3, -0.7, 0], [-0.8, -0.7, 0], buff=0, stroke_width=4, color=INK)
        su = Circle(radius=0.28, stroke_color=INK, stroke_width=4, fill_color=PANEL, fill_opacity=1).move_to([2.5, 0.15, 0])
        ru = Line([1.4, 1.0, 0], [2.5, 1.0, 0], stroke_width=4, color=INK)
        rd = Line([1.4, -0.7, 0], [2.5, -0.7, 0], stroke_width=4, color=INK)
        ru2 = Arrow([2.5, 1.0, 0], [2.5, 0.43, 0], buff=0, stroke_width=4, color=INK)
        rd2 = Arrow([2.5, -0.7, 0], [2.5, -0.13, 0], buff=0, stroke_width=4, color=INK)
        m_out = Arrow([2.78, 0.15, 0], [4.4, 0.15, 0], buff=0, stroke_width=4, color=INK)
        lbl = VGroup(tex("E", 0.8).next_to(e_in, UP, buff=0.05), tex("m'", 0.8).next_to(m_out, UP, buff=0.05))
        pi = VGroup(p_b, i_b, e_in, sp, up, dn, au, ad, su, ru, rd, ru2, rd2, m_out, lbl)
        self.play(FadeIn(tg), FadeIn(pi), run_time=0.9)
        eq = tex(r"G_c=K_c\Big(1+\frac{1}{\tau_I s}\Big)", 1.0).to_edge(DOWN, buff=1.2)
        self.play(Write(eq), run_time=0.9)

        L = {"ti", "sum1", "gc", "a", "sum2", "tank", "out", "fb"}
        PI_TEX = r"K_c\!\left(1+\frac{1}{\tau_I s}\right)"
        self.new_slide(notes="PI with a load change. The only change on the diagram is the controller "
                             "block. The deviation rises, the integral acts, and T' returns to zero.",
                       strip=L)
        loop = self.build_loop(gc=PI_TEX, active=L)
        self.fit(loop, 6.8)
        loop.move_to([0, self.top() - 0.1, 0], aligned_edge=UP)
        sk = self.sketch([(lambda x: 6.0 * x * np.exp(-5 * x), BLUE, "T′")], loop=loop, ymax=1.1,
                         w=6.2, h=2.2, ref=[(0.0, "want 0")], ylab="T′ deviation")
        self.play(FadeIn(loop), run_time=0.6)
        self.play(FadeIn(sk), run_time=0.4)
        self.play(Create(sk.lines[0]), run_time=1.6)
        cap = self.note("Back to zero: <b>no offset</b>.", size=24, color=GREEN)
        cap.next_to(sk.ax, RIGHT, buff=-1.9).shift(UP * 0.5)
        self.play(FadeIn(cap), run_time=0.4)
        self.board("C: PI control, load change", "p. 9-11", [
            "Replace Gc by Kc(1 + 1/τI s) and reduce: T′/T′i = τI s over D(s)",
            "D(s) = τ τI s² + τI(1 + Kc A)s + Kc A, so there is a factor s on top",
            "Standard second-order form: τc² = τ τI/(Kc A), ζ = (1+Kc A)/2 · √(τI/(τ Kc A))",
            "Final value theorem: the s in the numerator cancels, offset = 0"],
            notes="Board C. About 7 minutes. The summary table on p.11 is the take-home.")
        self.result("regulator, PI control",
                    [r"\frac{T'}{T'_i}=\frac{\tau_I s}{\tau\tau_I s^2+\tau_I(1+K_cA)s+K_cA}",
                     r"\tau_c^2=\frac{\tau\tau_I}{K_cA}\qquad \zeta=\frac{1+K_cA}{2}\sqrt{\frac{\tau_I}{\tau K_cA}}",
                     r"\text{offset}=0"],
                    ["Second order: it can oscillate. ζ &lt; 1 means it does.",
                     "Kc up: ζ up, smaller deviation. τI down: ζ down, more oscillation."],
                    strip=L, sizes=0.72, notes="p.9-11: result and the summary table.")
        pi_load = '''
            s = ct.tf("s")
            def PI(Kc, tI): return Kc*(1 + 1/(tI*s))
            resp = {Kc: ct.step_response(5*ct.feedback(G_tank, PI(Kc, 2)*A), t)
                    for Kc in (5, 10, 20, 100)}
        '''

        def plot_pil(ns):
            curves = [(f"Kc = {k}", r.time, r.outputs) for k, r in ns["resp"].items()]
            return self.response_plot(curves, yr=(-0.5, 2.5, 1), ylabel="T′ (°C)", ref=0, w=7.4, h=2.5, ynd=1)
        self.chunk(pi_load, plot=plot_pil, strip=L,
                   notes="Example 12.3 (a), tau_I = 2 min. Every curve returns to zero. Larger Kc: "
                         "smaller deviation and less oscillation, as p.11 says.")
        tsweep = '''
            resp = {tI: ct.step_response(5*ct.feedback(G_tank, PI(20, tI)*A), t)
                    for tI in (1, 2, 5, 10)}
        '''

        def plot_ti(ns):
            curves = [(f"τI = {k}", r.time, r.outputs) for k, r in ns["resp"].items()]
            return self.response_plot(curves, yr=(-1.5, 2.0, 1), ylabel="T′ (°C)", ref=0, w=7.4, h=2.3, ynd=1)
        self.chunk(tsweep, plot=plot_ti, strip=L,
                   predict="Kc = 20 fixed. Which curve has the smallest τI?",
                   answer_notes="Smallest tau_I is the most oscillatory curve (blue, tau_I = 1): "
                                "zeta falls as tau_I falls.",
                   notes="Example 12.3 (b).")
        self.worksheet("Q5, Q6", "Q5: name three load responses (none, P, PI). "
                                 "Q6: rank three PI curves by τI.", 5)

        # servo with PI
        S = {"tr", "sum1", "gc", "a", "sum2", "tank", "out", "fb"}
        self.new_slide(notes="PI servo. The set point moves. The final value now equals the set point, "
                             "but the path to it can overshoot.", strip=S)
        loop = self.build_loop(gc=PI_TEX, active=S)
        self.fit(loop, 6.8)
        loop.move_to([0, self.top() - 0.1, 0], aligned_edge=UP)
        sk = self.sketch([(lambda x: 1 - np.exp(-4 * x) * (np.cos(11 * x) + 0.36 * np.sin(11 * x)), BLUE, "T′")],
                         loop=loop, ymax=1.5, w=6.2, h=2.2, ref=[(1.0, "set point")])
        self.play(FadeIn(loop), run_time=0.6)
        self.play(FadeIn(sk), run_time=0.4)
        self.play(Create(sk.lines[0]), run_time=1.6)
        cap = self.note("Reaches 1, with <b>overshoot</b>.", size=24, color=ACCENT)
        cap.next_to(sk.ax, RIGHT, buff=-3.2).shift(DOWN * 0.1)
        self.play(FadeIn(cap), run_time=0.4)
        self.board("D: PI control, set-point change", "p. 13-15, shortened", [
            "Reduce with T′i = 0: T′/T′R = Kc A(τI s + 1) over τ τI s² + τI(1+Kc A)s + Kc A",
            "Divide through by Kc A: (τI s + 1) over τc² s² + 2ζτc s + 1",
            "Stop there. Use the standard second-order result on p. 15 instead of inverting by hand"],
            notes="Board D. Keep this to about 5 minutes: do the first two lines and quote p.15.")
        self.result("servo, PI control",
                    [r"\frac{T'}{T'_R}=\frac{\tau_I s+1}{\tau_c^2 s^2+2\zeta\tau_c s+1}",
                     r"\text{at } s=0:\ \ \frac{T'}{T'_R}=1\ \Rightarrow\ \text{offset}=0"],
                    ["Same τc and ζ as the load case, so the same sweeps apply.",
                     "The numerator τI s + 1 is why the response overshoots."],
                    strip=S, sizes=0.82, notes="p.13-17 result.")
        cmp_ = '''
            P = ct.step_response(5*ct.feedback(20*A*G_tank), t)
            PIr = ct.step_response(5*ct.feedback(PI(20, 2)*A*G_tank), t)
            resp = {"P": P, "PI": PIr}
        '''

        def plot_cmp(ns):
            curves = [("P, Kc = 20", ns["P"].time, ns["P"].outputs),
                      ("PI, τI = 2", ns["PIr"].time, ns["PIr"].outputs)]
            return self.response_plot(curves, yr=(0, 7, 1), ylabel="T′ (°C)", ref=5, w=7.4, h=2.8)
        self.chunk(cmp_, plot=plot_cmp, strip=S,
                   notes="P control stops short; PI lands on 5 after one overshoot. Example 12.4 uses "
                         "the same Kc = 20, tau_I = 2.")
        self.worksheet("Q7", "A servo plot with two responses. Which is PI, and which one overshoots?", 3)

    # ------------------------------------------------------------ act D
    def act_d_lag(self):
        self.section("D", "Measurement lag",
                     notes="A real thermocouple is not instant. It adds a first-order block H in the "
                           "feedback path.")
        ALL = {"tr", "sum1", "gc", "a", "sum2", "tank", "out", "fb"}
        self.new_slide(notes="The only change: H becomes 1/(tau_m s + 1). The controller no longer sees "
                             "T' but the lagged reading T'm. The picture on the right shows the two "
                             "signals.", strip=ALL, lag=True)
        loop = self.build_loop(gc="K_c", lag=True, active=ALL)
        self.fit(loop, 6.6)
        loop.move_to([0, self.top() - 0.1, 0], aligned_edge=UP)
        self.play(FadeIn(loop), run_time=0.8)
        ct_ = self.ns["ct"]
        s_ = ct_.tf("s")
        tau_, A_ = 5.0, 1 / 14
        Gt = ct_.tf(1, [tau_, 1])
        tg_ = np.linspace(0, 15, 601)
        H_ = ct_.tf(1, [1.0, 1])
        true = ct_.step_response(5 * ct_.feedback(100 * A_ * Gt, H_), tg_)
        sens = ct_.forced_response(H_, T=tg_, U=true.outputs)
        ax, labs = self.plot_axes(6.0, 1.9, (0, 15, 5), (0, 7.5, 2), ylabel="T′ (°C)", xlabel="time", numbers=False)
        g = VGroup(ax, labs)
        g.move_to([-1.0, self.below(loop, 1.9, gap=0.85)[1], 0])
        lt = self.line(ax, true.time, true.outputs, BLUE, sw=5)
        lm = self.line(ax, sens.time, sens.outputs, GREEN, sw=5)
        lg = self.legend([("true T′", BLUE), ("sensor reading T′m", GREEN)], size=18)
        lg.move_to(ax.c2p(11, 6.4))
        self.check_fit(g, "lag sketch")
        self.play(FadeIn(g), run_time=0.4)
        self.play(Create(lt), run_time=1.4)
        self.play(Create(lm), FadeIn(lg), run_time=1.4)
        self.board("E: P control with measurement lag", "p. 18-19", [
            "Loop gain now includes H: reduce to T′/T′R = Kc A(τm s+1) over (τs+1)(τm s+1)+Kc A",
            "Multiply out: τ τm s² + (τ + τm)s + 1 + Kc A  (second order, even with P only)",
            "Standard form: τ₂ = √(τ τm/(1+Kc A)), ζ₂ = (τ+τm)/(2√(τ τm (1+Kc A)))",
            "H(0) = 1, so the final value and the offset are unchanged"],
            notes="Board E. About 6 minutes. The key line: the lag changes the dynamics, not the offset.")
        self.result("P control with measurement lag",
                    [r"\tau\tau_m s^2+(\tau+\tau_m)s+1+K_cA=0",
                     r"\zeta_2=\frac{\tau+\tau_m}{2\sqrt{\tau\tau_m(1+K_cA)}}\qquad \text{offset}=\frac{1}{1+K_cA}"],
                    ["More lag or higher Kc: ζ falls, the true temperature oscillates more.",
                     "The sensor reading hides part of the swing from the operator."],
                    strip=ALL, lag=True, sizes=0.82, notes="p.18-19 results.")
        lag_ = '''
            def H(tm): return 1/(tm*s + 1)
            t = np.linspace(0, 50, 1001)
            resp = {tm: ct.step_response(5*ct.feedback(PI(20, 2)*A*G_tank, H(tm)), t)
                    for tm in (0.1, 1, 2, 5)}
        '''

        def plot_lag(ns):
            curves = [(f"τm = {k}", r.time, r.outputs) for k, r in ns["resp"].items()]
            return self.response_plot(curves, xr=(0, 50, 10), yr=(0, 8, 2), ylabel="T′ (°C)", ref=5, w=7.4, h=2.5)
        self.chunk(lag_, plot=plot_lag, strip=ALL, lag=True,
                   predict="PI, Kc = 20, τI = 2. Which curve has the largest lag τm?",
                   answer_notes="The most oscillatory curve (red, tau_m = 5). More lag, lower damping, "
                                "sometimes unstable. Example 12.5.",
                   notes="Example 12.5: Kc = 20, tau_I = 2 from Example 12.4, lag swept.")
        self.worksheet("Q8", "A diagram with an extra block in the feedback path, and a plot of true "
                             "T′ against the sensor reading.", 3)

    # ------------------------------------------------------------ wrap-up
    def wrap_up(self):
        self.new_slide(notes="One table to take away. Use it for the closing self-check questions.")
        tg = self.tag("WHAT TO EXPECT")
        h = Text("What each controller leaves you with", font=SANS, font_size=28, color=INK, weight="SEMIBOLD")
        VGroup(tg, h).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        rows = [("", "Offset", "Shape of response"),
                ("P", "yes, 1/(1+Kc A)", "first order, faster with Kc"),
                ("PI", "none", "second order, can overshoot"),
                ("+ lag", "unchanged", "more oscillation, less margin")]
        cols = [2.0, 3.2, 4.4]
        table = VGroup()
        y = -0.1
        for i, r in enumerate(rows):
            x = LEFT_X
            for w, txt in zip(cols, r):
                c = MUTED if i == 0 else (ACCENT if r[0] == txt else INK)
                t_ = Text(txt, font=SANS, font_size=24, color=c, weight="BOLD" if i == 0 or r[0] == txt else "NORMAL")
                t_.move_to([x, y, 0], aligned_edge=LEFT)
                table.add(t_)
                x += w
            y -= 0.8
        ln = Line([LEFT_X, -0.45, 0], [LEFT_X + sum(cols), -0.45, 0], stroke_width=2, color=BORDER)
        self.fit(table, BODY_W)
        self.play(FadeIn(tg), FadeIn(h), FadeIn(ln), LaggedStart(*[FadeIn(t) for t in table], lag_ratio=0.05),
                  run_time=1.4)
        self.worksheet("Q9, Q10", "Self-check, not collected. Mark yourself with the key.", 12,
                       notes="The quiz is self-check only. Nobody hands it in.")
        self.next_slide(notes="End of deck.")
        self.clear_body()
        self.drop_header()
        end = Text("Self-check, then Lecture 10: stability", font=SANS, font_size=36, color=INK, weight="SEMIBOLD")
        self.play(FadeIn(end), run_time=0.7)
