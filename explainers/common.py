"""Shared framework for the PSE-823 concept explainers (Manim + manim-slides, 4:3, light and dark).

Lec 9's explainer keeps its own copy; Lec 10 to 12 import this. Every concept runs in the order
picture -> block diagram -> sketch -> BOARD cue -> boxed result -> python-control code and the
real response -> WORKSHEET cue. Code never appears before the board work.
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
FAST = bool(os.environ.get("EXPLAINER_FAST"))   # low-res preview render for checking layout
config.pixel_width = 640 if FAST else 1280
config.pixel_height = 480 if FAST else 960
config.frame_rate = 12 if FAST else 30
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



class ExplainerBase(Slide):
    skip_reversing = True
    LECTURE = "Lec ?"

    # ============================================================ plumbing
    def setup(self):
        super().setup()
        self.ns = {}
        exec(PRELUDE, self.ns)
        self.header = VGroup()
        self.strip = VGroup()
        self._section = ("", "")
        self.footer = Text(f"PSE-823  ·  {self.LECTURE}  ·  Concept explainer", font=SANS, font_size=14,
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

    # ============================================================ plots
    def plot_axes(self, w, h, xr, yr, *, ylabel="", xlabel="t (min)", numbers=True, ynd=0, xnd=0):
        cfg = dict(color=MUTED, stroke_width=2, include_tip=False, include_ticks=numbers)
        ax = Axes(x_range=list(xr), y_range=list(yr), x_length=w, y_length=h, axis_config=cfg,
                  x_axis_config=dict(include_numbers=numbers, font_size=18,
                                     decimal_number_config=dict(num_decimal_places=xnd, color=MUTED)),
                  y_axis_config=dict(include_numbers=numbers, font_size=18,
                                     decimal_number_config=dict(num_decimal_places=ynd, color=MUTED)))
        labs = VGroup()
        if ylabel:
            labs.add(Text(ylabel, font=SANS, font_size=18, color=MUTED).next_to(ax.y_axis, UP, buff=0.12)
                     .align_to(ax.y_axis, LEFT))
        if xlabel:
            labs.add(Text(xlabel, font=SANS, font_size=18, color=MUTED).next_to(ax.x_axis, RIGHT, buff=0.1)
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
              show_text=False, code_size=21):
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
        code = self.make_code(compact_comments(src), size=code_size)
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
            group.next_to(out if out is not None else btn, DOWN, buff=0.15)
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


    # ============================================================ generic block diagram
    def diagram(self, spec, *, active=None, mini=False, colors=None, sw=4):
        """Block diagram from a spec list; every item carries a key so parts can be lit separately.

        ("blk", key, tex, mini_text, x, y, w[, h])   box with a TeX label (plain text when mini)
        ("sum", key, x, y, [(char, dx, dy), ...])    summing junction
        ("arr", key, [(x, y), ...], head=True)       polyline, arrow head on the last segment
        ("dot", key, x, y)                           take-off point
        ("lab", key, tex, x, y)                      signal label (hidden when mini)
        active=None: every key INK (or colors[key]); a set: those keys ACCENT, the rest grey.
        """
        parts = {}

        def col(key):
            if active is not None:
                return ACCENT if key in active else WS
            return (colors or {}).get(key, INK)

        for it in spec:
            kind, key = it[0], it[1]
            g = parts.setdefault(key, VGroup())
            c = col(key)
            if kind == "blk":
                _, _, tx, mt, x, y, w = it[:7]
                h = it[7] if len(it) > 7 else 1.1
                rect = Rectangle(width=w, height=h, stroke_color=c, stroke_width=sw, fill_color=PANEL,
                                 fill_opacity=1)
                lab = Text(mt, font=SANS, font_size=34, color=INK) if mini else MathTex(tx, color=INK).scale(0.8)
                if lab.width > w - 0.15:
                    lab.scale_to_fit_width(w - 0.15)
                lab.move_to(rect)
                g.add(VGroup(rect, lab).move_to([x, y, 0]))
            elif kind == "sum":
                _, _, x, y, signs = it
                circ = Circle(radius=0.3, stroke_color=c, stroke_width=sw, fill_color=PANEL,
                              fill_opacity=1).move_to([x, y, 0])
                grp = VGroup(circ)
                for ch, dx, dy in signs:
                    grp.add(Text(ch, font=SANS, font_size=30, color=c).move_to([x + dx, y + dy, 0]))
                g.add(grp)
            elif kind == "arr":
                pts = [np.array([px, py, 0.0]) for px, py in it[2]]
                head = it[3] if len(it) > 3 else True
                for a, b in zip(pts[:-2], pts[1:-1]):
                    g.add(Line(a, b, stroke_width=sw, color=c))
                if head:
                    g.add(Arrow(pts[-2], pts[-1], buff=0, stroke_width=sw, color=c, tip_length=0.22,
                                max_tip_length_to_length_ratio=0.5))
                else:
                    g.add(Line(pts[-2], pts[-1], stroke_width=sw, color=c))
            elif kind == "dot":
                g.add(Dot([it[2], it[3], 0], radius=0.07, color=c))
            elif kind == "lab":
                if not mini:
                    g.add(MathTex(it[2], color=c).scale(0.7).move_to([it[3], it[4], 0]))
        grp = VGroup(*parts.values())
        grp.parts = parts
        grp.move_to(ORIGIN)
        grp.parts = parts
        return grp

    def swatch(self, color, text, size=22):
        """Coloured dot + text row used for pole-map and curve legends."""
        return VGroup(Dot(radius=0.09, color=color), self.note(text, size=size)).arrange(RIGHT, buff=0.15)

    def intro(self, number, title, questions, notes=""):
        big = Text(number, font=MONO, font_size=110, color=ACCENT, weight="BOLD")
        ttl = Text(title, font=SANS, font_size=34, color=INK, weight="SEMIBOLD")
        sub_t = Text("PSE-823  Advanced Process Dynamics and Control", font=SANS, font_size=24, color=MUTED)
        grp = VGroup(big, self.fit(ttl), sub_t).arrange(DOWN, buff=0.4)
        self.play(FadeIn(grp, shift=UP * 0.2), run_time=0.9)
        self.next_slide(notes=notes)
        self.clear_body()
        h = Text(f"{len(questions)} questions for today", font=SANS, font_size=36, color=INK, weight="SEMIBOLD")
        rows = VGroup(*[Text(f"{i + 1}  {q}", font=SANS, font_size=26, color=INK) for i, q in enumerate(questions)])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        for r in rows:
            r[0].set_color(ACCENT)
        self.fit(rows, BODY_W)
        VGroup(h, rows).arrange(DOWN, aligned_edge=LEFT, buff=0.6).move_to(ORIGIN)
        self.play(FadeIn(h), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.2),
                  run_time=1.2)

    def run_acts(self, acts):
        """Run the act methods; EXPLAINER_ONLY=name,name renders just those (layout checks)."""
        only = [a for a in os.environ.get("EXPLAINER_ONLY", "").split(",") if a]
        for name, fn in acts:
            if not only or name in only:
                fn()
