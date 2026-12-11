"""PSE-823 Lec 11 concept explainer (Manim + manim-slides): advanced control strategies.

Cascade, feedforward and ratio control, then the Smith predictor and a short look at IMC
(Coughanowr & LeBlanc, Ch. 17, Sec. 17.1 to 17.5). There are no handwritten notes for this lecture,
so every GO TO BOARD cue lists the derivation steps to copy onto the board from Ch. 17.
Order inside every concept: picture -> block diagram -> BOARD cue -> boxed result -> python-control
code and its real response -> WORKSHEET cue.

    EXPLAINER_THEME=dark  manim-slides render l11_explainer.py L11Explainer
    EXPLAINER_THEME=light manim-slides render l11_explainer.py L11Explainer
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, UL, UR, DL, DR,
    Arrow, Circle, Create, DashedLine, FadeIn, FadeOut, Indicate, LaggedStart, Line, MathTex,
    Polygon, Rectangle, RoundedRectangle, Text, Transform, VGroup, Write, Dot,
)

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import (  # noqa: E402
    ExplainerBase, FW, FH, LEFT_X, BODY_W, BOTTOM, INK, MUTED, ACCENT, BLUE, GREEN, RED, PURPLE, WS,
    PANEL, BORDER, SANS, MONO, P, tex,
)

HELPERS = '''
s = ct.tf("s")
t = np.linspace(0, 25, 2501)
g = 1/(s + 1)
PI = lambda Kc, tI: Kc*(1 + 1/(tI*s))
Gc, Gc1, Kc2 = PI(2.84, 5), PI(1.0, 0.63), 10
Gp = 1/(s + 1)**3
G1 = 1/(5*s + 1)
D = lambda th: ct.tf(*ct.pade(th, 8))
'''

CASC = {"sum1", "gc1", "sum2", "gc2", "g1", "sumU", "g2", "g3", "fb2", "fb1"}
FF = {"sum1", "gc", "ci", "g1", "gf", "sumA", "gp", "fb"}
RATIO = {"qa", "gm1", "kr", "sum", "gc", "gv", "gm2"}
SMITH = {"sum1", "gc", "plant", "fb", "model", "sumf"}
IMC = {"sum1", "gi", "plant", "gm", "sum2"}


class L11Explainer(ExplainerBase):
    LECTURE = "Lec 11"
    mode = "cascade"

    def setup(self):
        super().setup()
        exec(HELPERS, self.ns)

    # ============================================================ the diagrams
    def spec(self, mode):
        lag = r"\frac{1}{s+1}"
        if mode == "single":
            return [
                ("arr", "sum1", [(-5.7, 0), (-4.9, 0)]), ("lab", "sum1", r"R", -5.4, 0.4),
                ("sum", "sum1", -4.6, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
                ("arr", "gc", [(-4.3, 0), (-4.05, 0)]), ("blk", "gc", r"G_c", "Gc", -3.4, 0, 1.3),
                ("arr", "g1", [(-2.75, 0), (-1.975, 0)]), ("blk", "g1", lag, "1/(s+1)", -1.5, 0, 0.95),
                ("arr", "sumU", [(-1.025, 0), (-0.5, 0)]),
                ("sum", "sumU", -0.2, 0, [("+", -0.45, 0.45), ("+", 0.0, 0.56)]),
                ("arr", "sumU", [(-0.2, 1.6), (-0.2, 0.3)]), ("lab", "sumU", r"U", 0.25, 1.4),
                ("arr", "g2", [(0.1, 0), (0.625, 0)]), ("blk", "g2", lag, "1/(s+1)", 1.1, 0, 0.95),
                ("arr", "g3", [(1.575, 0), (2.225, 0)]), ("blk", "g3", lag, "1/(s+1)", 2.7, 0, 0.95),
                ("arr", "fb", [(3.175, 0), (4.8, 0)]), ("lab", "fb", r"C", 4.5, 0.4),
                ("dot", "fb", 3.9, 0),
                ("arr", "fb", [(3.9, 0), (3.9, -1.7), (-4.6, -1.7), (-4.6, -0.3)]),
            ]
        if mode == "cascade":
            return [
                ("arr", "sum1", [(-5.9, 0), (-5.3, 0)]), ("lab", "sum1", r"R", -5.65, 0.4),
                ("sum", "sum1", -5.0, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
                ("arr", "gc1", [(-4.7, 0), (-4.4, 0)]), ("blk", "gc1", r"G_{c1}", "Gc1", -3.9, 0, 1.0),
                ("arr", "sum2", [(-3.4, 0), (-3.0, 0)]),
                ("sum", "sum2", -2.7, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
                ("arr", "gc2", [(-2.4, 0), (-2.1, 0)]), ("blk", "gc2", r"G_{c2}", "Gc2", -1.6, 0, 1.0),
                ("arr", "g1", [(-1.1, 0), (-0.75, 0)]), ("blk", "g1", lag, "1/(s+1)", -0.3, 0, 0.9),
                ("arr", "sumU", [(0.15, 0), (0.45, 0)]),
                ("sum", "sumU", 0.75, 0, [("+", -0.45, 0.45), ("+", 0.0, 0.56)]),
                ("arr", "sumU", [(0.75, 1.6), (0.75, 0.3)]), ("lab", "sumU", r"U", 1.2, 1.4),
                ("arr", "g2", [(1.05, 0), (1.35, 0)]), ("blk", "g2", lag, "1/(s+1)", 1.8, 0, 0.9),
                ("arr", "g3", [(2.25, 0), (2.65, 0)]), ("blk", "g3", lag, "1/(s+1)", 3.1, 0, 0.9),
                ("arr", "fb1", [(3.55, 0), (4.9, 0)]), ("lab", "fb1", r"C", 4.55, 0.4),
                ("dot", "fb2", 2.45, 0),
                ("arr", "fb2", [(2.45, 0), (2.45, -1.4), (-2.7, -1.4), (-2.7, -0.3)]),
                ("lab", "fb2", r"C_2", 1.4, -1.1),
                ("dot", "fb1", 4.1, 0),
                ("arr", "fb1", [(4.1, 0), (4.1, -2.4), (-5.0, -2.4), (-5.0, -0.3)]),
            ]
        if mode == "ff":
            return [
                ("lab", "ci", r"C_i", -5.8, 3.4), ("dot", "ci", -5.4, 3.0),
                ("arr", "ci", [(-5.4, 3.0), (-5.4, 1.7)], False),
                ("arr", "gf", [(-5.4, 3.0), (-4.6, 3.0)]), ("blk", "gf", r"G_f", "Gf", -3.9, 3.0, 1.4),
                ("arr", "gf", [(-3.2, 3.0), (-1.3, 3.0), (-1.3, 0.3)]),
                ("arr", "g1", [(-5.4, 1.7), (-4.6, 1.7)]),
                ("blk", "g1", r"G_1=\frac{1}{5s+1}", "G1", -3.9, 1.7, 1.4),
                ("arr", "g1", [(-3.2, 1.7), (-1.7, 1.7), (-1.7, 0.3)]),
                ("arr", "sum1", [(-6.0, 0), (-5.2, 0)]), ("lab", "sum1", r"R", -5.7, 0.4),
                ("sum", "sum1", -4.9, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
                ("arr", "gc", [(-4.6, 0), (-3.9, 0)]), ("blk", "gc", r"G_c", "Gc", -3.25, 0, 1.3),
                ("arr", "gc", [(-2.6, 0), (-1.8, 0)]),
                ("sum", "sumA", -1.5, 0, [("+", -0.45, 0.4), ("+", -0.3, 0.7), ("+", 0.1, 0.7)]),
                ("arr", "gp", [(-1.2, 0), (-0.3, 0)]), ("blk", "gp", r"\frac{1}{(s+1)^3}", "Gp", 0.6, 0, 1.8),
                ("arr", "fb", [(1.5, 0), (3.4, 0)]), ("lab", "fb", r"C", 3.1, 0.4),
                ("dot", "fb", 2.3, 0),
                ("arr", "fb", [(2.3, 0), (2.3, -1.9), (-4.9, -1.9), (-4.9, -0.3)]),
            ]
        if mode == "ratio":
            return [
                ("arr", "qa", [(-5.9, 0), (-4.75, 0)]), ("lab", "qa", r"Q_A", -5.4, 0.4),
                ("blk", "gm1", r"G_{m1}", "Gm1", -4.2, 0, 1.1),
                ("arr", "kr", [(-3.65, 0), (-3.2, 0)]), ("blk", "kr", r"K_r", "Kr", -2.7, 0, 1.0),
                ("arr", "sum", [(-2.2, 0), (-1.7, 0)]),
                ("sum", "sum", -1.4, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
                ("arr", "gc", [(-1.1, 0), (-0.65, 0)]), ("blk", "gc", r"G_c", "Gc", 0.0, 0, 1.3),
                ("arr", "gv", [(0.65, 0), (0.95, 0)]), ("blk", "gv", r"G_v", "Gv", 1.5, 0, 1.1),
                ("arr", "gv", [(2.05, 0), (3.9, 0)]), ("lab", "gv", r"Q_B", 3.5, 0.4),
                ("dot", "gm2", 2.9, 0),
                ("arr", "gm2", [(2.9, 0), (2.9, -1.8), (1.75, -1.8)]),
                ("blk", "gm2", r"G_{m2}", "Gm2", 1.2, -1.8, 1.1),
                ("arr", "gm2", [(0.65, -1.8), (-1.4, -1.8), (-1.4, -0.3)]),
            ]
        if mode == "smith":
            return [
                ("arr", "sum1", [(-5.9, 0), (-4.9, 0)]), ("lab", "sum1", r"R", -5.5, 0.4),
                ("sum", "sum1", -4.6, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
                ("arr", "gc", [(-4.3, 0), (-3.8, 0)]), ("blk", "gc", r"G_c", "Gc", -3.2, 0, 1.2),
                ("arr", "plant", [(-2.6, 0), (-1.0, 0)]),
                ("blk", "plant", r"G_p\,e^{-\theta s}", "Gp e^-θs", 0.3, 0, 2.6),
                ("arr", "plant", [(1.6, 0), (4.2, 0)]), ("lab", "plant", r"C", 3.8, 0.4),
                ("dot", "model", -1.8, 0),
                ("arr", "model", [(-1.8, 0), (-1.8, -3.3), (-1.2, -3.3)]),
                ("blk", "model", r"G_m(1-e^{-\theta s})", "Gm(1-e^-θs)", 0.2, -3.3, 2.8),
                ("arr", "model", [(1.6, -3.3), (1.9, -3.3), (1.9, -2.0)]),
                ("dot", "fb", 2.6, 0),
                ("arr", "fb", [(2.6, 0), (2.6, -1.7), (2.2, -1.7)]),
                ("sum", "sumf", 1.9, -1.7, [("+", 0.45, 0.4), ("+", 0.25, -0.55)]),
                ("arr", "sumf", [(1.6, -1.7), (-4.6, -1.7), (-4.6, -0.3)]),
            ]
        # imc
        return [
            ("arr", "sum1", [(-5.7, 0), (-4.9, 0)]), ("lab", "sum1", r"R", -5.4, 0.4),
            ("sum", "sum1", -4.6, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
            ("arr", "gi", [(-4.3, 0), (-3.4, 0)]), ("blk", "gi", r"G_I", "GI", -2.8, 0, 1.2),
            ("arr", "plant", [(-2.2, 0), (-1.0, 0)]), ("dot", "gm", -1.7, 0),
            ("blk", "plant", r"G_p", "Gp", -0.2, 0, 1.6),
            ("arr", "plant", [(0.6, 0), (3.6, 0)]), ("lab", "plant", r"C", 3.3, 0.4),
            ("arr", "gm", [(-1.7, 0), (-1.7, -2.9), (-0.9, -2.9)]),
            ("blk", "gm", r"G_m", "Gm", -0.2, -2.9, 1.4),
            ("arr", "gm", [(0.5, -2.9), (1.0, -2.9), (1.0, -2.0)]),
            ("dot", "sum2", 2.0, 0),
            ("arr", "sum2", [(2.0, 0), (2.0, -1.7), (1.3, -1.7)]),
            ("sum", "sum2", 1.0, -1.7, [("+", 0.45, 0.4), ("−", 0.25, -0.55)]),
            ("arr", "sum2", [(0.7, -1.7), (-4.6, -1.7), (-4.6, -0.3)]),
        ]

    def build_loop(self, *, mini=False, active=None, lag=False, colors=None, mode=None):
        return self.diagram(self.spec(mode or self.mode), active=active, mini=mini, colors=colors)

    def show_diagram(self, mode, *, scale=BODY_W, y=None, active=None):
        d = self.build_loop(mode=mode, active=active, colors={})
        self.fit(d, scale)
        d.move_to([0, (y if y is not None else self.top() - 0.15), 0], aligned_edge=UP)
        return d

    def cap_under(self, mob, markup, size=24, color=None):
        c = self.note(markup, size=size, color=color)
        self.fit(c, BODY_W)
        c.next_to(mob, DOWN, buff=0.4).set_x(0)
        self.check_fit(c, "caption")
        return c

    def walk(self, mode, items, intro_cap, h=None):
        """Show a diagram, then light one key at a time with a caption (click per item)."""
        loop = self.show_diagram(mode)
        if h is not None and loop.height > h:
            loop.scale_to_fit_height(h)
            loop.move_to([0, self.top() - 0.1, 0], aligned_edge=UP)
        self.play(FadeIn(loop), run_time=0.8)
        cap = self.cap_under(loop, intro_cap)
        self.play(FadeIn(cap), run_time=0.4)
        for keys, text, note in items:
            self.next_slide(notes=note)
            lit = self.build_loop(mode=mode, active=set(keys))
            lit.scale_to_fit_width(loop.width)
            lit.move_to(loop.get_center())
            cap2 = self.cap_under(loop, text)
            self.play(Transform(loop, lit), FadeOut(cap), FadeIn(cap2), run_time=0.6)
            cap = cap2
        return loop

    # ============================================================ the deck
    def construct(self):
        self.run_acts([("title", self.title_slides), ("A", self.act_a), ("B", self.act_b),
                       ("C", self.act_c), ("D", self.act_d), ("E", self.act_e), ("wrap", self.wrap_up)])

    def title_slides(self):
        self.intro("11", "Advanced Control Strategies",
                   ["Why wait for the output to move? (cascade)",
                    "Can we act before the disturbance arrives? (feedforward)",
                    "How do we hold two flows in a ratio?",
                    "What does dead time do, and how does a Smith predictor help?",
                    "What is IMC, in one slide?"],
                   notes="Five ideas that go beyond one measurement and one PID. Each one adds either a "
                         "second measurement or a model of the process. There are no handwritten notes for "
                         "this lecture: the board cues are derivations to copy from Chapter 17.")

    # ------------------------------------------------------------ act A: cascade
    def kettle(self):
        outer = Rectangle(width=2.6, height=2.1, stroke_color=ACCENT, stroke_width=4, fill_color=ACCENT,
                          fill_opacity=0.12)
        inner = Rectangle(width=1.9, height=1.6, stroke_color=BLUE, stroke_width=4, fill_color=BLUE,
                          fill_opacity=0.25).move_to(outer.get_center() + DOWN * 0.1)
        oil_in = Arrow(outer.get_left() + LEFT * 1.3 + DOWN * 0.5, outer.get_left() + DOWN * 0.5, buff=0,
                       stroke_width=5, color=ACCENT)
        valve = Polygon([-0.2, -0.15, 0], [0.2, 0.15, 0], [0.2, -0.15, 0], [-0.2, 0.15, 0], stroke_color=INK,
                        stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to(
            oil_in.get_start() + RIGHT * 0.6)
        feed_in = Arrow(inner.get_top() + UP * 0.9 + LEFT * 0.4, inner.get_top() + LEFT * 0.4, buff=0,
                        stroke_width=4, color=INK)
        out = Arrow(outer.get_right() + DOWN * 0.7, outer.get_right() + RIGHT * 1.1 + DOWN * 0.7, buff=0,
                    stroke_width=4, color=INK)
        tc1 = VGroup(Circle(radius=0.24, stroke_color=GREEN, stroke_width=4, fill_color=PANEL, fill_opacity=1),
                     Text("TC1", font=SANS, font_size=14, color=GREEN, weight="BOLD"))
        tc1[1].move_to(tc1[0])
        tc1.move_to(inner.get_center() + RIGHT * 0.2 + UP * 0.1)
        tc2 = VGroup(Circle(radius=0.24, stroke_color=PURPLE, stroke_width=4, fill_color=PANEL, fill_opacity=1),
                     Text("TC2", font=SANS, font_size=14, color=PURPLE, weight="BOLD"))
        tc2[1].move_to(tc2[0])
        tc2.move_to(outer.get_left() + RIGHT * 0.22 + UP * 0.45)
        u_t = Text("hot oil, supply T = U", font=SANS, font_size=18, color=ACCENT).next_to(oil_in, UP, buff=0.25)
        c_t = Text("kettle T = C", font=SANS, font_size=18, color=BLUE).next_to(out, UP, buff=0.08)
        return VGroup(outer, inner, oil_in, valve, feed_in, out, tc1, tc2, u_t, c_t)

    def act_a(self):
        self.mode = "cascade"
        self.section("A", "Cascade control",
                     notes="Coughanowr 17.1. A second measurement inside the loop.")
        S = CASC
        self.new_slide(notes="The jacketed kettle of Ex. 17.1. Hot oil flows in the jacket, the valve sets "
                             "the oil flow. If the oil supply temperature U drops, the jacket cools first, "
                             "then the kettle, and only then does the single loop notice. Cascade adds a "
                             "second thermocouple in the jacket: the slave controller fixes the jacket "
                             "before the kettle ever feels it.")
        k = self.kettle().scale(0.95).move_to([-2.3, self.top() - 1.85, 0])
        self.play(FadeIn(k), run_time=0.8)
        pts = VGroup(
            self.note("<b>Single loop</b>: TC1 only.\nThe oil supply drops, the jacket cools,\nthe kettle cools, "
                      "<b>then</b> the\ncontroller reacts.", size=20),
            self.note("<b>Cascade</b>: TC2 in the jacket too.\nA slave controller holds the jacket\ntemperature; "
                      "the master (TC1) sets\nthe slave's set point.", size=20),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        pts.move_to([2.9, self.top() - 1.7, 0])
        self.play(FadeIn(pts[0]), run_time=0.5)
        self.next_slide(notes="Same disturbance, two designs. Sketch of what to expect: the cascade dip is "
                              "small and early.")
        sk = self.sketch([(lambda x: 0.7 * (x / 0.35) * np.exp(1 - x / 0.35), RED, "single loop"),
                          (lambda x: 0.25 * (x / 0.15) * np.exp(1 - x / 0.15), GREEN, "cascade")],
                         ylab="C", ymax=1.0, w=6.2, h=2.2, center=(0, -2.3))
        lg = self.legend([("single loop", RED), ("cascade", GREEN)])
        lg.next_to(sk.ax, RIGHT, buff=0.3).align_to(sk.ax, UP)
        self.play(FadeIn(pts[1]), FadeIn(sk), run_time=0.5)
        self.play(*[Create(l) for l in sk.lines], FadeIn(lg), run_time=1.5)

        # ---- the two loops
        self.mode = "single"
        self.new_slide(notes="The single loop of Ex. 17.1: three first-order lags, 1/(s+1) each, in series: "
                             "valve, jacket, kettle. The load U enters after the first lag. One PI "
                             "controller looks at C.", strip=None)
        self.walk("single", [
            (("gc",), "<b>G<sub>c</sub></b>: one PI controller, reading C only.",
             "Single PI: Kc = 2.84, tau_I = 5 (a quarter-decay tuning)."),
            (("g1", "g2", "g3"), "<b>Three lags</b> 1/(s+1): valve, jacket, kettle, in series.",
             "Three lags of one time unit each."),
            (("sumU",), "<b>U</b>: the oil supply disturbance enters <b>after the first lag</b>, inside the jacket.",
             "U enters after the valve lag: it needs two more lags to reach C."),
        ], "Single loop, Fig. 17-3: the load U needs two lags to reach C.", h=3.8)
        self.mode = "cascade"
        self.new_slide(notes="Cascade, Fig. 17-4. The jacket temperature C2 is measured and fed back to a "
                             "second summing point. Inner (slave) loop: Gc2 around the first two lags. "
                             "Outer (master) loop: Gc1 around everything, setting the slave's set point.",
                       strip=None)
        self.walk("cascade", [
            (("sum2", "gc2", "g1", "g2", "fb2"), "<b>Inner (slave) loop</b>: P controller G<sub>c2</sub> around the "
             "first two lags. It fights U directly.", "The slave sees U one lag after it enters."),
            (("sum1", "gc1", "fb1", "g3"), "<b>Outer (master) loop</b>: PI controller G<sub>c1</sub> sets the slave's "
             "<b>set point</b> from C.", "The master output is the slave's set point, not a valve signal."),
            (("sumU",), "<b>U</b> enters <b>inside</b> the inner loop: the slave corrects it before C moves.",
             "This is exactly when cascade pays off: disturbance inside the inner loop, and the inner loop faster."),
        ], "Cascade, Fig. 17-4: two controllers, two measurements, one valve.", h=3.9)

        self.board("A: the inner loop and the load path", "derivation from Ch. 17.1 (no notes)", [
            "Slave loop, P control around the two lags: C2/C2sp = Gc2 g² / (1 + Gc2 g²), with g = 1/(s+1) and Gc2 = 10.",
            "= 10 / ((s+1)² + 10) = 10 / (s² + 2s + 11). Write it as K / (τ²s² + 2ζτ s + 1).",
            "Load to jacket with the slave closed: U to C2 = g / (1 + Gc2 g²).",
            "Whole cascade: C/U = g · [ g / (1 + Gc2 g²) ] / ( 1 + Gc1 · [Gc2 g² / (1 + Gc2 g²)] · g ).",
        ], notes="Board: write the inner loop first and put it in second-order standard form. "
                 "Then the load path. Cascade is just substitution: the inner loop becomes one block.")
        self.result("Ex. 17.2: inner loop, Kc2 = 10",
                    [r"\frac{10}{s^2+2s+11}=\frac{0.91}{0.091\,s^2+0.18\,s+1}",
                     r"\tau=0.30,\qquad \zeta=0.30"],
                    ["Open lags: τ = 1 and ζ = 1 (two real poles).",
                     "The slave loop is about three times faster than the lags it surrounds.",
                     "Faster inner loop: the jacket recovers before the kettle notices."],
                    notes="K = 10/11 = 0.91, tau = 1/sqrt(11) = 0.30, zeta = 0.30.", strip=S, sizes=0.85)

        def plot_casc(ns):
            pk = [round(float(max(abs(ns[k]))), 2) for k in ("y0", "y1", "y2")]
            curves = [(f"no control ({pk[0]})", ns["t"], ns["y0"]), (f"single PI ({pk[1]})", ns["t"], ns["y1"]),
                      (f"cascade ({pk[2]})", ns["t"], ns["y2"])]
            return self.response_plot(curves, w=7.0, h=2.2, xr=(0, 25, 5), yr=(-1, 4, 1), ref=0, ylabel="C",
                                      ynd=0)

        self.chunk('''
            g = 1/(s + 1)                           # one lag
            PI = lambda Kc, tI: Kc*(1 + 1/(tI*s))   # PI block
            Gc, Gc1, Kc2 = PI(2.84, 5), PI(1.0, 0.63), 10
            single = ct.feedback(g*g, Gc*g)         # load U -> C, one loop
            inner = ct.feedback(Kc2*g*g, 1)         # slave set point -> jacket
            Uj = ct.feedback(g, Kc2*g)              # load U -> jacket
            casc = ct.minreal(g*Uj/(1 + Gc1*inner*g), verbose=False)
            y0, y1, y2 = [4*ct.step_response(G, t).outputs
                          for G in (g*g, single, casc)]     # load step of 4
        ''', plot=plot_casc, notes="No control settles at 4. A single PI loop peaks at 1.77. Cascade peaks at "
                                   "0.42: about four times smaller, and the oscillation is faster.",
                   strip=S, code_size=16)

        def plot_sweep(ns):
            curves = [(f"Kc2 = {k}", ns["t"], y) for k, y in zip([1, 3, 10, 30], ns["ysw"])]
            return self.response_plot(curves, w=7.4, h=2.0, xr=(0, 25, 5), yr=(-1, 2, 1), ref=0, ylabel="C",
                                      unlabeled=True)

        self.chunk('''
            ysw = []
            for K2 in [1, 3, 10, 30]:               # sweep the slave gain
                inner = ct.feedback(K2*g*g, 1)
                Uj = ct.feedback(g, K2*g)
                load = ct.minreal(g*Uj/(1 + Gc1*inner*g), verbose=False)
                ysw.append(4*ct.step_response(load, t).outputs)
        ''', plot=plot_sweep, predict="Raise the slave gain Kc2 from 1 to 30. Does the peak get smaller or larger?",
                   answer_notes="Smaller: 1.57, 0.91, 0.42, 0.18. A faster slave removes the load before it "
                                "reaches the kettle. Kc2 = 1 is hardly better than the single loop (1.77).",
                   notes="Predict first. The slave gain is the knob: high Kc2 is what makes cascade work.",
                   strip=S, code_size=18)
        self.worksheet("Q1, Q2", "Q1: read the peak deviations of the three traces. Q2: which sweep curve "
                                 "is Kc2 = 1, which is Kc2 = 30?", 4,
                       notes="Both questions are plot reading from the two plots just shown.")

    # ------------------------------------------------------------ act B: feedforward
    def act_b(self):
        self.mode = "ff"
        self.section("B", "Feedforward control",
                     notes="Coughanowr 17.2. Measure the disturbance itself and act before it hurts.")
        S = FF
        self.new_slide(notes="Feedback acts on the error: the disturbance has to reach the output first. "
                             "Feedforward measures the disturbance and acts at the same time as it arrives. "
                             "Picture: composition control on three tanks in series, with the inlet "
                             "concentration Ci as the disturbance.")
        tanks = VGroup(*[VGroup(Rectangle(width=1.3, height=1.3, stroke_color=BLUE, stroke_width=4,
                                          fill_color=BLUE, fill_opacity=0.22),
                                 Text(f"tank {i + 1}", font=SANS, font_size=16, color=INK))
                         for i in range(3)])
        for tk in tanks:
            tk[1].move_to(tk[0])
        tanks.arrange(RIGHT, buff=0.55)
        pipes = VGroup(*[Arrow(tanks[i].get_right(), tanks[i + 1].get_left(), buff=0, stroke_width=4, color=INK)
                         for i in range(2)])
        cin = Arrow(tanks[0].get_left() + LEFT * 1.4, tanks[0].get_left(), buff=0, stroke_width=4, color=INK)
        cout = Arrow(tanks[2].get_right(), tanks[2].get_right() + RIGHT * 1.0, buff=0, stroke_width=4, color=INK)
        ci_t = MathTex(r"C_i", color=RED).scale(0.8).next_to(cin, UP, buff=0.1)
        c_t = MathTex(r"C", color=BLUE).scale(0.8).next_to(cout, UP, buff=0.1)
        reagent = Arrow(tanks[0].get_top() + UP * 1.0, tanks[0].get_top(), buff=0, stroke_width=5, color=ACCENT)
        rt = Text("reagent (valve)", font=SANS, font_size=16, color=ACCENT).next_to(reagent, RIGHT, buff=0.1)
        row = VGroup(tanks, pipes, cin, cout, ci_t, c_t, reagent, rt).move_to([0, self.top() - 1.6, 0])
        self.fit(row, BODY_W)
        self.play(FadeIn(row), run_time=0.8)
        a = self.note("<b>Feedback</b> waits: Ci changes, three tanks later C changes, then the controller acts.",
                      size=22).move_to([0, self.top() - 3.4, 0])
        b = self.note("<b>Feedforward</b> measures Ci at the inlet and moves the reagent valve right away.",
                      size=22, color=ACCENT).next_to(a, DOWN, buff=0.3)
        self.fit(a, BODY_W); self.fit(b, BODY_W)
        self.play(FadeIn(a), run_time=0.4)
        self.play(FadeIn(b), run_time=0.4)

        self.new_slide(notes="Block diagram, Fig. 17-12. The disturbance Ci reaches the process by two "
                             "routes: through G1, the preconditioning tank, and through Gf, the feedforward "
                             "controller. Both add at the process input. The feedback loop is still there.")
        self.walk("ff", [
            (("ci", "g1"), "<b>G1 = 1/(5s+1)</b>: how Ci reaches the process. The disturbance path.",
             "G1 is a preconditioning tank with a time constant of 5."),
            (("gf",), "<b>Gf</b>: the feedforward controller. We get to choose it.",
             "Gf is a block we design. Measure Ci, pass it through Gf, add it at the process input."),
            (("gc", "sum1", "fb"), "<b>Gc</b>: the usual feedback PI, kept in place to clean up what feedforward misses.",
             "Feedback controller PI, Kc = 2.84, tau_I = 5."),
            (("gp",), "<b>Gp = 1/(s+1)³</b>: three equal tanks. Both routes pass through it.",
             "Three tanks in series."),
        ], "Feedforward plus feedback, Fig. 17-12.", h=4.3)
        self.board("B: the ideal feedforward controller", "derivation from Ch. 17.2 (no notes)", [
            "Superposition at the process input: C = (G1 + Gf) Gp Ci + Gc Gp E, with E = R − C.",
            "With R = 0 the closed loop gives C/Ci = (G1 + Gf) Gp / (1 + Gc Gp).",
            "Ci should have no effect on C: set G1 + Gf = 0, so Gf = −G1 = −1/(5s+1).",
            "Gf = −1 has the right steady-state gain but the wrong dynamics. Realisable form: a lead-lag, "
            "K (τ1 s + 1)/(τ2 s + 1).",
        ], notes="Board: three lines of algebra. The ideal Gf is simply minus the disturbance path. "
                 "In practice Gf is a lead-lag fitted to −G1.")
        self.result("Ideal feedforward",
                    [r"\frac{C}{C_i}=\frac{(G_1+G_f)\,G_p}{1+G_cG_p}", r"G_f=-G_1=-\frac{1}{5s+1}"],
                    ["The numerator is zero, so C never moves.",
                     "Needs a model of how the disturbance reaches the output.",
                     "Is it enough to get just the gain right? Predict."],
                    notes="Boxed result.", strip=S, sizes=0.9)

        def plot_ff(ns):
            ex = [round(float(y[abs(y).argmax()]), 2) for y in ns["yff"]]
            curves = [(f"feedback only ({ex[0]})", ns["t"], ns["yff"][0]), (f"Gf = −G1 ({ex[1]})", ns["t"], ns["yff"][1]),
                      (f"Gf = −1 ({ex[2]})", ns["t"], ns["yff"][2])]
            return self.response_plot(curves, w=7.0, h=2.2, xr=(0, 25, 5), yr=(-3, 2, 1), ref=0, ylabel="C",
                                      unlabeled=True)

        self.chunk('''
            Gp = 1/(s + 1)**3                      # three tanks
            G1 = 1/(5*s + 1)                       # preconditioning tank
            Gc = PI(2.84, 5)                       # feedback controller
            def load(Gf):                          # C/Ci for a feedforward Gf
                return ct.minreal((G1 + Gf)*Gp/(1 + Gc*Gp), verbose=False)
            cases = [0*s, -G1, -1 + 0*s]           # none, ideal, gain only
            yff = [10*ct.step_response(load(Gf), t).outputs for Gf in cases]
        ''', plot=plot_ff, predict="Gf = −1 has exactly the right steady-state gain. Does C stay at zero?",
                   answer_notes="No: it dips to about −2.7, worse than feedback alone (+1.33). Right gain, wrong "
                                "timing: Gf = −1 acts at once, but the disturbance arrives through a lag.",
                   notes="Predict first. Same loop and a 10 unit step in Ci.", strip=S, code_size=16)
        self.worksheet("Q3", "Match the three traces to the three feedforward choices and read the "
                             "extreme deviation of each.", 3,
                       notes="Plot reading: the three traces just shown, with letters.")

    # ------------------------------------------------------------ act C: ratio
    def act_c(self):
        self.mode = "ratio"
        self.section("C", "Ratio control",
                     notes="Coughanowr 17.3. Hold stream B at a fixed ratio to stream A.")
        S = RATIO
        self.new_slide(notes="Blending: stream A is wild, we cannot control it, we only measure it. Stream B "
                             "is controlled to be Kr times A. The set point of the B flow loop is the "
                             "measured A flow times Kr.")
        pa = Line([-4.6, 0.6, 0], [-1.2, 0.6, 0], stroke_width=8, color=BLUE)
        pb = Line([-4.6, -1.0, 0], [-1.2, -1.0, 0], stroke_width=8, color=ACCENT)
        mix = Circle(radius=0.8, stroke_color=INK, stroke_width=4, fill_color=PANEL, fill_opacity=1).move_to([-0.4, -0.2, 0])
        pa2 = Line([-1.2, 0.6, 0], mix.get_left() + UP * 0.3, stroke_width=8, color=BLUE)
        pb2 = Line([-1.2, -1.0, 0], mix.get_left() + DOWN * 0.3, stroke_width=8, color=ACCENT)
        out = Arrow(mix.get_right(), mix.get_right() + RIGHT * 1.6, buff=0, stroke_width=5, color=INK)
        fa = Circle(radius=0.28, stroke_color=GREEN, stroke_width=4, fill_color=PANEL, fill_opacity=1).move_to([-3.5, 0.6, 0])
        fat = Text("FT", font=SANS, font_size=16, color=GREEN, weight="BOLD").move_to(fa)
        valve = Polygon([-0.25, -0.2, 0], [0.25, 0.2, 0], [0.25, -0.2, 0], [-0.25, 0.2, 0], stroke_color=INK,
                        stroke_width=3, fill_color=PANEL, fill_opacity=1).move_to([-2.0, -1.0, 0])
        ratio_b = RoundedRectangle(corner_radius=0.1, width=1.6, height=0.6, stroke_color=PURPLE, stroke_width=3,
                                   fill_color=PANEL, fill_opacity=1).move_to([-3.0, -2.15, 0])
        rbt = Text("ratio  Kr", font=SANS, font_size=18, color=PURPLE).move_to(ratio_b)
        la = self.note("<b>A</b>: wild stream, measured only", size=20, color=BLUE).move_to([-3.0, 1.3, 0])
        lb = self.note("<b>B</b>: manipulated, flow-controlled", size=20, color=ACCENT).move_to([-3.0, -3.0, 0])
        wire = Line(fa.get_bottom(), [-3.5, -1.85, 0], stroke_width=2, color=GREEN)
        wire2 = Line(ratio_b.get_right(), [-2.0, -2.15, 0], stroke_width=2, color=PURPLE)
        wire3 = Line([-2.0, -2.15, 0], valve.get_bottom(), stroke_width=2, color=PURPLE)
        pic = VGroup(pa, pb, mix, pa2, pb2, out, fa, fat, valve, ratio_b, rbt, la, lb, wire, wire2, wire3)
        pic.move_to([0, self.top() - 2.0, 0])
        self.play(FadeIn(pic), run_time=0.9)
        cap = self.note("The A flow signal times <b>Kr</b> becomes the set point of the B flow loop.",
                        size=24, color=ACCENT).to_edge(DOWN, buff=0.75)
        self.fit(cap, BODY_W)
        self.play(FadeIn(cap), run_time=0.4)

        self.new_slide(notes="Fig. 17-24 as a block diagram. The A flowmeter Gm1 feeds the ratio station "
                             "Kr, whose output is the set point of the B loop: Gc, valve Gv, flowmeter Gm2.",
                       strip=None)
        self.walk("ratio", [
            (("qa", "gm1", "kr"), "<b>Q<sub>A</sub> → G<sub>m1</sub> → K<sub>r</sub></b>: measure A, multiply by the ratio.",
             "The set point of the B loop is Kr times the measured A flow."),
            (("sum", "gc", "gv", "gm2"), "<b>B flow loop</b>: controller G<sub>c</sub>, valve G<sub>v</sub>, flowmeter G<sub>m2</sub>.",
             "An ordinary flow loop, tracking a moving set point."),
        ], "Ratio control: a flow loop whose set point follows stream A.", h=3.8)
        self.board("C: steady-state ratio", "derivation from Ch. 17.3 (no notes)", [
            "B flow loop with P control, Gv = Gm1 = Gm2 = 1: QB = Kc (Kr QA − QB), so QB (1 + Kc) = Kc Kr QA.",
            "QB/QA = Kr Kc / (1 + Kc): always below Kr. For Kr = 2 and Kc = 0.5 this is 0.67.",
            "With PI, the integral keeps acting until the error is zero: QB/QA = Kr exactly.",
        ], notes="Board: three lines. The same offset argument as P control in Lec 9: a P-only flow loop "
                 "cannot hold the ratio.")
        self.result("Ratio with a P-only flow loop",
                    [r"\frac{Q_B}{Q_A}=\frac{K_rK_c}{1+K_c}\;<\;K_r"],
                    ["Same offset as P control in Lec 9, now in a ratio.",
                     "Flow loops are PI for exactly this reason.",
                     "Kr = 2, Kc = 0.5: the ratio is 0.67, not 2."],
                    notes="Boxed result.", strip=S, sizes=0.9)

        def plot_ratio(ns):
            curves = [("P only", ns["tr"], ns["yr"][0]), ("PI", ns["tr"], ns["yr"][1])]
            return self.response_plot(curves, w=7.4, h=2.1, xr=(0, 5, 1), yr=(0, 2.5, 0.5), ref=2, ylabel="QB/QA",
                                      ynd=1)

        self.chunk('''
            Kr = 2.0                                  # desired ratio B/A
            Gm1 = 1/(0.2*s + 1)                       # meter on A
            def ratio(Gc_B):                          # QB/QA, Gv = Gm2 = 1
                return ct.feedback(Gc_B, 1)*Kr*Gm1
            tr = np.linspace(0, 5, 500)
            yr = [ct.step_response(ratio(G), tr).outputs
                  for G in (0.5 + 0*s, PI(0.5, 0.2))]     # QA steps by 1
        ''', plot=plot_ratio, notes="Illustrative numbers, as in the notebook. P only settles at 0.67, PI at 2. "
                                    "Same set point, one more mode.", strip=S, code_size=18)
        self.worksheet("Q4", "Read the final ratio of the P-only trace and the PI trace.", 2,
                       notes="Plot reading: one number from each trace.")

    # ------------------------------------------------------------ act D: Smith predictor
    def act_d(self):
        self.mode = "smith"
        self.section("D", "The Smith predictor",
                     notes="Coughanowr 17.4. Dead-time compensation.")
        S = SMITH
        self.new_slide(notes="Dead time is the enemy of feedback: nothing happens at the output for theta "
                             "minutes after the valve moves, so the controller keeps pushing. A "
                             "conventional loop has to be tuned very gently. The Smith predictor lets the "
                             "controller see what the output would be without the delay.")
        sk = self.sketch([(lambda x: (x > 0.1) * 1.0, MUTED, "valve step"),
                          (lambda x: (x > 0.4) * (1 - np.exp(-6 * np.clip(x - 0.4, 0, None))), BLUE, "output")],
                         ylab="signal", ymax=1.3, w=7.0, h=2.6, center=(0, self.top() - 2.3))
        self.play(FadeIn(sk), run_time=0.5)
        self.play(*[Create(l) for l in sk.lines], run_time=1.6)
        tl = self.note("<b>dead time θ</b>: the valve moved, the output does not know yet", size=24,
                       color=ACCENT).next_to(sk, DOWN, buff=0.4)
        self.fit(tl, BODY_W)
        self.play(FadeIn(tl), run_time=0.4)
        tl2 = self.note("The controller keeps pushing for θ minutes, then overshoots. "
                        "A Smith predictor <b>predicts</b> the output without the delay.", size=22).next_to(tl, DOWN, buff=0.25)
        self.fit(tl2, BODY_W)
        self.play(FadeIn(tl2), run_time=0.4)

        self.new_slide(notes="Smith predictor block diagram. The process is Gp e^(-theta s). We also build a "
                             "model of it, Gm, without the delay, plus a correction term Gm (1 - e^(-theta s)) "
                             "fed from the controller output. If the model is right, the feedback signal "
                             "is the delay-free output.", strip=None)
        self.walk("smith", [
            (("plant",), "<b>The process</b>: a lag G<sub>p</sub> followed by dead time e<sup>−θs</sup>.",
             "The real plant, with the delay."),
            (("model", "sumf"), "<b>The model path</b>: G<sub>m</sub>(1 − e<sup>−θs</sup>) is added to the measured C.",
             "The correction term: model with delay removed, minus model with delay."),
            (("gc", "sum1", "fb"), "<b>G<sub>c</sub></b> sees the corrected signal: with a perfect model, "
             "the output <b>without</b> the delay.", "The ordinary PI now controls a delay-free process."),
        ], "Smith predictor, Fig. 17-26: a model of the process with and without the delay.", h=4.3)
        self.board("D: why it works", "derivation from Ch. 17.4 (no notes)", [
            "Feedback signal = C + Gm (1 − e^(−θs)) m, with C = Gp e^(−θs) m.",
            "If Gm = Gp: feedback signal = Gp m, the delay-free output. The controller never sees the delay.",
            "Closed loop: C/R = Gc Gp e^(−θs) / (1 + Gc Gp). The delay is a factor outside the characteristic equation.",
            "So the loop can be tuned for Gp alone, and the response is the delay-free response, late by θ.",
        ], notes="Board: this is the whole idea. The characteristic equation has no delay in it: that is why a "
                 "high gain is safe.")
        self.result("Smith predictor, model matches the plant",
                    [r"\frac{C}{R}=\frac{G_cG_p}{1+G_cG_p}\,e^{-\theta s}"],
                    ["The characteristic equation 1 + Gc Gp has no delay.",
                     "Tune Gc for the lag alone; the response is the delay-free response, shifted by θ.",
                     "It needs a good model: what if θ is wrong?"],
                    notes="Boxed result.", strip=S, sizes=0.95)

        def plot_smith(ns):
            curves = [("ordinary loop, same PI", ns["t"], ns["ys"][0]), ("Smith, model exact", ns["t"], ns["ys"][1]),
                      ("Smith, θ model 20% high", ns["t"], ns["ys"][2])]
            return self.response_plot(curves, w=7.4, h=2.0, xr=(0, 25, 5), yr=(-1, 3, 1), ref=1, ylabel="C",
                                      unlabeled=True)

        self.chunk('''
            D = lambda th: ct.tf(*ct.pade(th, 8))   # delay e^(-th s), Pade
            Gm = 1/(2*s + 1); Gpl = Gm*D(3)         # lag; plant = lag + delay 3
            Gc = PI(1.0, 2.0)                       # tuned for the lag alone
            smith = lambda thm: ct.feedback(
                Gc/(1 + Gc*Gm*(1 - D(thm)))*Gpl, 1)  # thm = model delay
            ys = [np.clip(ct.step_response(G, t).outputs, -1, 3)
                  for G in (ct.feedback(Gc*Gpl, 1), smith(3), smith(3.6))]
        ''', plot=plot_smith, predict="Same PI controller in an ordinary loop. What happens?",
                   answer_notes="It rings with almost no damping (phase margin about 4 degrees): hopeless for "
                                "control. The same PI in the Smith structure gives a clean first-order "
                                "response, 3 minutes late, and survives a 20 percent error in the delay.",
                   notes="The delay is a Pade approximation of order 8. The PI is tuned for the lag alone: "
                         "Kc = 1, tau_I = 2 cancels the lag. Predict first.", strip=S, code_size=16)
        self.worksheet("Q5", "Name the three traces and read the delay in the Smith response.", 3,
                       notes="Plot reading: ordinary loop, Smith with exact model, Smith with a 20 percent delay error.")

    # ------------------------------------------------------------ act E: IMC
    def act_e(self):
        self.mode = "imc"
        self.section("E", "Internal model control (IMC)",
                     notes="Coughanowr 17.5. Short: the structure, the one-line design rule, and what it gives.")
        S = IMC
        self.new_slide(notes="IMC puts the model in parallel with the plant. The model sees the same "
                             "controller output; only the difference between plant and model comes back. "
                             "Design the controller as an approximate inverse of the model.", strip=None)
        self.walk("imc", [
            (("plant", "gm", "sum2"), "<b>Plant and model in parallel</b>, same input. Only the mismatch "
             "(plant output minus model output) is fed back.", "If the model is perfect, no feedback signal."),
            (("gi",), "<b>G<sub>I</sub></b>: the IMC controller. Design it as the inverse of the model, with a filter.",
             "We pick GI to be the model inverse times a first-order filter."),
        ], "IMC, Fig. 17-33.", h=4.3)
        self.board("E: IMC for a first-order model", "derivation from Ch. 17.5 (no notes)", [
            "Equivalent feedback controller: Gc = GI / (1 − GI Gm).",
            "First-order model Gm = K/(τs+1). Take GI = (τs+1) / (K(λs+1)): inverse of the model times a filter.",
            "Gc = (τs+1) / (K λ s) = (τ/(Kλ)) (1 + 1/(τ s)): a PI controller with Kc = τ/(Kλ) and τI = τ.",
            "Closed loop with a perfect model: C/R = 1/(λ s + 1). One tuning parameter, λ, sets the speed.",
        ], notes="Board: four lines. IMC gives a PI controller with a single tuning knob.")
        self.result("IMC gives PI",
                    [r"K_c=\frac{\tau}{K\lambda},\qquad \tau_I=\tau", r"\frac{C}{R}=\frac{1}{\lambda s+1}"],
                    ["You choose the closed-loop time constant λ.",
                     "Smaller λ: faster, larger Kc, less robust to model error.",
                     "Table 17.2 compares IMC settings with Ziegler-Nichols."],
                    notes="Boxed result.", strip=S, sizes=0.95)

        def plot_imc(ns):
            curves = [(f"λ = {l}", ns["ti"], y) for l, y in zip([0.5, 1, 2], ns["yimc"])]
            return self.response_plot(curves, w=7.4, h=2.0, xr=(0, 10, 2), yr=(0, 1.5, 0.5), ref=1, ylabel="C",
                                      ynd=1)

        self.chunk('''
            K, tau = 2.0, 3.0                      # first-order model = plant
            Gp1 = K/(tau*s + 1)
            ti = np.linspace(0, 10, 500)
            yimc = [ct.step_response(ct.feedback(PI(tau/(K*lam), tau)*Gp1, 1), ti).outputs
                    for lam in (0.5, 1, 2)]
        ''', plot=plot_imc, notes="Three values of lambda: the closed loop is exactly a first-order lag with "
                                  "time constant lambda. No overshoot, no oscillation.", strip=S, code_size=18)

    def wrap_up(self):
        self.new_slide(notes="One slide to take away. Each strategy adds one thing: a second measurement or "
                             "a model.")
        h = Text("What each strategy needs", font=SANS, font_size=34, color=INK, weight="SEMIBOLD")
        rows = [("Cascade", "a second measurement inside the loop", "disturbances that enter the inner loop"),
                ("Feedforward", "a measured disturbance + its model", "measurable load changes"),
                ("Ratio", "a flow measurement of the wild stream", "blending, fixed proportions"),
                ("Smith predictor", "a process model with delay", "dead-time dominated processes"),
                ("IMC", "a process model", "model-based PI with one tuning knob")]
        grid = VGroup()
        for i, (a, b, c) in enumerate(rows):
            r = VGroup(Text(a, font=SANS, font_size=24, color=ACCENT, weight="BOLD"),
                       self.note(b, size=20), self.note(c, size=20, color=MUTED))
            r[0].move_to([-3.9, 0, 0]); r[0].align_to([-4.6, 0, 0], LEFT)
            r[1].move_to([-0.2, 0, 0]); r[1].align_to([-2.6, 0, 0], LEFT)
            r[2].move_to([3.0, 0, 0]); r[2].align_to([1.5, 0, 0], LEFT)
            for m in r:
                self.fit(m, 3.3 if m is not r[0] else 2.2)
            grid.add(r.shift(DOWN * i * 0.75))
        hh = VGroup(Text("strategy", font=SANS, font_size=18, color=MUTED).move_to([-3.6, 0.65, 0]),
                    Text("adds", font=SANS, font_size=18, color=MUTED).move_to([-1.9, 0.65, 0]),
                    Text("good for", font=SANS, font_size=18, color=MUTED).move_to([2.0, 0.65, 0]))
        VGroup(h, VGroup(hh, grid)).arrange(DOWN, buff=0.4).move_to([0, 0.2, 0])
        self.play(FadeIn(h), FadeIn(hh), LaggedStart(*[FadeIn(r) for r in grid], lag_ratio=0.2), run_time=1.6)

        self.worksheet("Q6, then Part B", "Q6: read the response time of the IMC trace. Part B (Q7 to Q10) "
                                          "is a self-check, not collected.", 9,
                       notes="Close: Q6 first, then Part B in the last 8 minutes. Mark it from the key.")
