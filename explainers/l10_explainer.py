"""PSE-823 Lec 10 concept explainer (Manim + manim-slides): stability and controller tuning.

Stability (BIBO, roots of 1+G, Routh test, Ex. 13.1 to 13.4), then the step that follows from it:
Ku and Pu from the Routh test give Ziegler-Nichols settings, and P / PD / PI / PID are compared
with ISE, IAE, ITAE. Order inside every concept: picture -> block diagram -> sketch -> BOARD cue
-> boxed result -> python-control code and its real response -> WORKSHEET cue.

    EXPLAINER_THEME=dark  manim-slides render l10_explainer.py L10Explainer
    EXPLAINER_THEME=light manim-slides render l10_explainer.py L10Explainer

Board cues name the pages of the handwritten notes "Lec 10 - Stability" (S) and
"Lec 12 - Controller Tuning" (T). explainers/build.py renders both themes.
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, UL, UR, DL, DR,
    Arrow, Circle, Create, DashedLine, FadeIn, FadeOut, Indicate, LaggedStart, Line, MathTex,
    Polygon, Rectangle, RoundedRectangle, SurroundingRectangle, Text, Transform, VGroup, Write, Dot,
    FunctionGraph, ValueTracker, always_redraw, VMobject, Axes,
)

from common import (  # noqa: E402  (common.py sits beside this file)
    ExplainerBase, FW, FH, LEFT_X, BODY_W, BOTTOM, INK, MUTED, ACCENT, BLUE, GREEN, RED, PURPLE, WS,
    PANEL, BORDER, SANS, MONO, P, tex, sub,
)

# Silent helper, as in the lecture notebook: builds the Routh array exactly like the board.
HELPERS = '''
s = ct.tf("s")
t = np.linspace(0, 12, 1200)
G2 = 1/((s + 1)*(0.5*s + 1))
H = 1/(s/3 + 1)

def routh(a):
    n = len(a); cols = (n + 1) // 2
    R = np.zeros((n, cols))
    R[0, :len(a[0::2])] = a[0::2]
    R[1, :len(a[1::2])] = a[1::2]
    for i in range(2, n):
        for j in range(cols - 1):
            R[i, j] = (R[i-1, 0]*R[i-2, j+1] - R[i-2, 0]*R[i-1, j+1]) / R[i-1, 0]
    return R
'''

S_ALL = {"r", "sum1", "g1", "m", "sum2", "g2", "out", "h"}


class L10Explainer(ExplainerBase):
    LECTURE = "Lec 10"

    def setup(self):
        super().setup()
        exec(HELPERS, self.ns)

    # ============================================================ the loop of Fig. 13-1
    def build_loop(self, *, mini=False, active=None, lag=False, g1="K_c", g1m="Gc", colors=None):
        spec = [
            ("arr", "r", [(-5.4, 0), (-4.2, 0)]), ("lab", "r", r"R", -4.9, 0.42),
            ("sum", "sum1", -3.9, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
            ("arr", "g1", [(-3.6, 0), (-2.85, 0)]), ("lab", "g1", r"\epsilon", -3.25, 0.42),
            ("blk", "g1", g1, g1m, -2.2, 0, 1.3),
            ("arr", "m", [(-1.55, 0), (-0.7, 0)]), ("lab", "m", r"m", -1.3, 0.42),
            ("sum", "sum2", -0.4, 0, [("+", -0.45, 0.45), ("+", 0.0, 0.56)]),
            ("arr", "sum2", [(-0.4, 1.7), (-0.4, 0.3)]), ("lab", "sum2", r"U", 0.0, 1.5),
            ("arr", "g2", [(-0.1, 0), (0.3, 0)]),
            ("blk", "g2", r"\dfrac{1}{(\tau_1 s+1)(\tau_2 s+1)}", "G2", 1.7, 0, 2.8),
            ("arr", "out", [(3.1, 0), (5.4, 0)]), ("lab", "out", r"C", 5.0, 0.42),
            ("dot", "h", 4.0, 0),
            ("arr", "h", [(4.0, 0), (4.0, -1.9), (1.2, -1.9)]),
            ("blk", "h", r"\dfrac{1}{\tau_3 s+1}", "H", 0.0, -1.9, 2.4),
            ("arr", "h", [(-1.2, -1.9), (-3.9, -1.9), (-3.9, -0.3)]), ("lab", "h", r"B", -2.6, -1.5),
        ]
        return self.diagram(spec, active=active, mini=mini, colors=colors)

    def caption_under(self, mob, markup, color=None, size=24):
        c = self.note(markup, size=size, color=color)
        self.fit(c, BODY_W)
        c.next_to(mob, DOWN, buff=0.45).set_x(0)
        self.check_fit(c, "caption")
        return c

    # ============================================================ the deck
    def construct(self):
        self.run_acts([("title", self.title_slides), ("A", self.act_a), ("B", self.act_b),
                       ("C", self.act_c), ("D", self.act_d), ("wrap", self.wrap_up)])

    def title_slides(self):
        self.intro("10", "Stability and Controller Tuning",
                   ["What does a stable loop mean?",
                    "What do the roots of 1 + G tell us?",
                    "How high can Kc go? (the Routh test)",
                    "How do Ku and Pu give us controller settings?"],
                   notes="One loop all lecture, Fig. 13-1 of Coughanowr. Stability first, then the Routh test "
                         "gives Ku and Pu, and those are exactly what Ziegler-Nichols tuning needs.")

    # ------------------------------------------------------------ act A: picture, diagram, board
    def surface(self, kind, cx):
        if kind == "bowl":
            f, col = (lambda x: 0.32 * x * x), GREEN
        elif kind == "flat":
            f, col = (lambda x: 0.0 * x), ACCENT
        else:
            f, col = (lambda x: -0.32 * x * x), RED
        g = FunctionGraph(f, x_range=[-1.3, 1.3], color=col, stroke_width=5)
        g.move_to([cx, 1.05, 0])
        x0 = -0.8
        ball = Circle(radius=0.17, stroke_width=0, fill_color=INK, fill_opacity=1)
        ball.move_to(g.get_center() + np.array([x0, f(x0) - f(0) + 0.25, 0]))
        return g, ball

    def resp_axes(self, kind, cx):
        ax, labs = self.plot_axes(2.7, 1.55, (0, 1, 1), (-1.3, 1.3, 1), ylabel="", xlabel="",
                                  numbers=False)
        grp = VGroup(ax, labs).move_to([cx, -1.55, 0])
        x = np.linspace(0, 1, 200)
        if kind == "bowl":
            y, col = np.exp(-4 * x) * np.cos(16 * x), GREEN
        elif kind == "flat":
            y, col = 0.8 * np.cos(14 * x), ACCENT
        else:
            y, col = 0.12 * np.exp(3.6 * x) * np.cos(14 * x), RED
        ln = self.line(ax, x, np.clip(y, -1.25, 1.25), col, sw=5)
        return grp, ln

    def act_a(self):
        self.section("A", "What stable means",
                     notes="Picture first, then the loop we will study all lecture, then the board.")
        # ---- picture
        self.new_slide(notes="A ball is pushed a little. Bowl: it comes back. Flat table: it stays wherever "
                             "it was pushed (here: oscillates forever). Hill: it runs away. A control loop "
                             "has the same three behaviours.")
        panels = []
        for kind, cx, name, say, col in (("bowl", -3.3, "Stable", "pushed, it returns", GREEN),
                                         ("flat", 0.0, "Marginal", "pushed, it never settles", ACCENT),
                                         ("hill", 3.3, "Unstable", "pushed, it runs away", RED)):
            g, ball = self.surface(kind, cx)
            ttl = Text(name, font=SANS, font_size=26, color=col, weight="BOLD").move_to([cx, 2.35, 0])
            txt = self.caption(say, size=20).move_to([cx, 0.15, 0])
            ax, ln = self.resp_axes(kind, cx)
            panels.append((g, ball, ttl, txt, ax, ln))
        self.play(*[FadeIn(m) for p in panels for m in (p[0], p[1], p[2], p[3])], run_time=0.7)
        self.play(*[FadeIn(p[4]) for p in panels], run_time=0.4)
        self.play(*[Create(p[5]) for p in panels], run_time=1.6)
        cap = self.note("Same idea for the loop: a small change in set point or load, then what does "
                        "<b>C</b> do?", size=24, color=ACCENT).to_edge(DOWN, buff=0.75)
        self.fit(cap, BODY_W)
        self.play(FadeIn(cap), run_time=0.4)

        # ---- block diagram, one block at a time
        self.new_slide(notes="Fig. 13-1. The same kind of loop as Lecture 9, now with a controller, two lags "
                             "and a measurement lag. Walk through each block and say what it is, because every "
                             "result today is built from these four transfer functions.")
        loop = self.build_loop(colors={})
        self.fit(loop, BODY_W)
        loop.move_to([0, self.top() - 0.2, 0], aligned_edge=UP)
        self.play(FadeIn(loop), run_time=0.8)
        cap = self.caption_under(loop, "Fig. 13-1: a set point <b>R</b>, a load <b>U</b>, the output <b>C</b>.")
        self.play(FadeIn(cap), run_time=0.4)
        for key, text, note in (
                ("g1", "<b>G1 = Kc</b>: the controller, here just a gain. Error in, valve signal out.",
                 "Controller block. A pure gain for now; PI and PID come later in the lecture."),
                ("g2", "<b>G2 = 1 / ((τ1 s+1)(τ2 s+1))</b>: valve and process, two first-order lags in series.",
                 "Two lags: this is the process side. We use tau1 = 1 and tau2 = 0.5 in the numbers."),
                ("h", "<b>H = 1 / (τ3 s+1)</b>: the sensor lag. The controller sees a delayed copy of C.",
                 "H is the thermocouple or analyser lag. tau3 = 1/3 in the numbers."),
                ("sum2", "<b>U</b>: a load disturbance. For stability we leave it at zero.",
                 "U will not matter for stability: stability is a property of the loop itself.")):
            self.next_slide(notes=note)
            lit = self.build_loop(active={key})
            self.fit(lit, BODY_W)
            lit.move_to(loop.get_center())
            cap2 = self.caption_under(lit, text)
            self.play(Transform(loop, lit), FadeOut(cap), FadeIn(cap2), run_time=0.6)
            cap = cap2

        # ---- board
        self.board("A: BIBO and the overall transfer function", "Stability p. 1-2, 5-6", [
            "Bounded inputs: step, sinusoid. Unbounded input: f(t) = t.",
            "Stable system: bounded input gives bounded output (BIBO). Unbounded response to a bounded input: unstable.",
            "From Fig. 13-1:  C/R = G1 G2 / (1 + G1 G2 H),  with G = G1 G2 H the open-loop transfer function.",
            "Put G1 = Kc, G2 = 1/((τ1s+1)(τ2s+1)), H = 1/(τ3s+1) and multiply through: a third-order denominator.",
        ], notes="Board: p. 5 for the BIBO definition, p. 1-2 and 6 for the algebra. Take it slowly; "
                 "everything after this is a property of that denominator.")
        self.result("Fig. 13-1 loop",
                    [r"\frac{C}{R}=\frac{G_1G_2}{1+G_1G_2H}",
                     r"=\frac{K_c(\tau_3 s+1)}{(\tau_1 s+1)(\tau_2 s+1)(\tau_3 s+1)+K_c}"],
                    ["Third order: the denominator has three roots.",
                     "Denominator = 1 + G, where G = G1 G2 H is the open loop.",
                     "Next: what those roots do to the response."],
                    notes="Boxed result, with the loop strip in the corner for the rest of the lecture.",
                    strip=S_ALL, sizes=0.95)

    # ------------------------------------------------------------ act B: roots decide
    def splane(self, w=4.2, h=4.0):
        ax, labs = self.plot_axes(w, h, (-3, 1.5, 1), (-3.5, 3.5, 1), ylabel="Im", xlabel="Re",
                                  numbers=False)
        return ax, VGroup(ax, labs)

    def act_b(self):
        self.section("B", "The roots decide",
                     notes="Where the roots of 1 + G sit in the s-plane decides everything.")
        poles = [("a", "−2", [(-2, 0)], BLUE, lambda t: np.exp(-2 * t)),
                 ("b", "−1 ± 3i", [(-1, 3), (-1, -3)], GREEN, lambda t: np.exp(-t) * np.cos(3 * t)),
                 ("c", "±2i", [(0, 2), (0, -2)], PURPLE, lambda t: np.cos(2 * t)),
                 ("d", "+0.5 ± 2i", [(0.5, 2), (0.5, -2)], RED, lambda t: np.exp(0.5 * t) * np.cos(2 * t))]
        S = S_ALL
        self.new_slide(notes="Prediction 1. Four root locations, one term of the response each. Ask: which "
                             "is the worst? Take answers, then click. Answer: d, the roots in the right "
                             "half-plane: the term grows. c is marginal: it never decays.", strip=S)
        tg = self.tag("ACTIVITY · PREDICT, THEN CLICK")
        q = self.note("Four pairs of roots of 1 + G = 0. Which is the <b>worst</b>?", size=24)
        VGroup(tg, q).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([LEFT_X, self.top() - 0.05, 0],
                                                                         aligned_edge=UL)
        ax, plane = self.splane(4.0, 3.9)
        plane.move_to([-2.9, -1.05, 0])
        dots = VGroup()
        for _, _, pts, col, _ in poles:
            for (re, im) in pts:
                dots.add(Dot(ax.c2p(re, im), radius=0.11, color=col))
        key = VGroup(*[VGroup(Text(nm, font=MONO, font_size=22, color=col, weight="BOLD"),
                              Text(lbl, font=SANS, font_size=22, color=INK)).arrange(RIGHT, buff=0.2)
                       for nm, lbl, _, col, _ in poles]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        key.move_to([1.3, -0.4, 0])
        self.play(FadeIn(tg), FadeIn(q), FadeIn(plane), FadeIn(dots), FadeIn(key), run_time=0.8)
        self.next_slide(notes="Each term is e to the power r t. Real part sets decay or growth, imaginary "
                              "part sets the oscillation.")
        grid = VGroup()
        lines = []
        tt = np.linspace(0, 5, 300)
        pos = [(0.8, -0.1), (3.65, -0.1), (0.8, -2.1), (3.65, -2.1)]
        for (nm, lbl, pts, col, fn), (px, py) in zip(poles, pos):
            axk, labk = self.plot_axes(2.45, 1.25, (0, 5, 1), (-3, 3, 1), ylabel="", xlabel="t", numbers=False)
            cell = VGroup(axk, labk).move_to([px, py, 0])
            grid.add(cell)
            lines.append(self.line(axk, tt, np.clip(fn(tt), -2.9, 2.9), col, sw=5))
            grid.add(Text(f"{nm}  {lbl}", font=MONO, font_size=18, color=col, weight="BOLD")
                     .next_to(axk, UP, buff=0.05).align_to(axk, LEFT))
        self.play(FadeOut(key), FadeIn(grid), run_time=0.5)
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.3), run_time=1.8)
        cap = self.note("a decays · b rings and decays · c rings forever · <b>d grows</b>", size=22,
                        color=ACCENT).to_edge(DOWN, buff=0.5)
        self.fit(cap, BODY_W)
        self.play(FadeIn(cap), run_time=0.4)

        self.board("B: the response is a sum of e^(r t)", "Stability p. 6-8", [
            "Step in set point: C(s) = G1 G2 / (1 + G) · 1/s.",
            "Roots of 1 + G = 0 are r1, r2, r3, so 1 + G = (s − r1)(s − r2)(s − r3) up to a constant.",
            "C(s) = G1 G2 F(s) / ( s (s − r1)(s − r2)(s − r3) ): partial fractions give terms e^(r1 t), e^(r2 t), e^(r3 t).",
            "A term decays only if Re(r) &lt; 0. Table 3.1 / Fig. 13-4: left half-plane stable, imaginary axis and right half-plane not.",
        ], notes="Board: p. 6-7 for the algebra, p. 8 for the picture of the s-plane. "
                 "Stability is decided by the roots of the characteristic equation, not by the input.")
        self.new_slide(notes="The stability criterion. Left half-plane is stable, imaginary axis is marginal "
                             "(sustained oscillation), right half-plane is unstable.", strip=S)
        tg = self.tag("RESULT  ·  STABILITY CRITERION")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        ax, plane = self.splane(4.6, 3.6)
        plane.move_to([-2.6, -1.35, 0])
        left = Rectangle(width=ax.c2p(0, 0)[0] - ax.c2p(-3, 0)[0], height=3.6, stroke_width=0,
                         fill_color=GREEN, fill_opacity=0.18).move_to(
            [(ax.c2p(0, 0)[0] + ax.c2p(-3, 0)[0]) / 2, ax.c2p(0, 0)[1], 0])
        right = Rectangle(width=ax.c2p(1.5, 0)[0] - ax.c2p(0, 0)[0], height=3.6, stroke_width=0,
                          fill_color=RED, fill_opacity=0.18).move_to(
            [(ax.c2p(0, 0)[0] + ax.c2p(1.5, 0)[0]) / 2, ax.c2p(0, 0)[1], 0])
        lt = Text("stable", font=SANS, font_size=24, color=GREEN, weight="BOLD").move_to(left.get_center() + UP * 1.2)
        rt = Text("unstable", font=SANS, font_size=22, color=RED, weight="BOLD").move_to(right.get_center() + UP * 1.2)
        it = Text("marginal", font=SANS, font_size=18, color=ACCENT).next_to(ax.c2p(0, 2.9), UP, buff=0.02)
        rules = VGroup(
            self.note("<b>Stable</b> if every root of 1 + G = 0\nhas a <b>negative</b> real part.", size=22),
            self.note("Roots on the imaginary axis:\nsustained oscillation, <b>marginal</b>.", size=22),
            self.note("Any root with a positive real part:\n<b>unstable</b>.", size=22)
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        rules.move_to([2.6, -1.3, 0])
        self.play(FadeIn(tg), FadeIn(plane), FadeIn(left), FadeIn(right), FadeIn(lt), FadeIn(rt), FadeIn(it),
                  run_time=0.8)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rules], lag_ratio=0.3), run_time=1.0)

        # ---- Example 13.1
        self.board("B2: Example 13.1, find the roots", "Stability p. 9", [
            "PI controller G1 = 10(0.5s+1)/s, tank G2 = 1/(2s+1), H = 1.",
            "1 + G = 0 gives 2s² + 6s + 10 = 0, that is s² + 3s + 5 = 0.",
            "s = −3/2 ± i √11 / 2: the real part is negative, so the loop is stable.",
        ], notes="Board p. 9. Short: one quadratic, read off the sign of the real part.")
        self.chunk('''
            Gc = 10*(0.5*s + 1)/s              # PI controller
            Gt = 1/(2*s + 1)                   # tank, H = 1
            print(np.roots([1, 3, 5]).round(3))    # board: s^2 + 3s + 5
            print(ct.feedback(Gc*Gt, 1).poles().round(3))   # python-control
        ''', notes="The same roots from the board and from python-control: both have real part -1.5. "
                   "Stable. Never trust code before you have seen it on the board.", strip=S_ALL,
                   show_text=True)
        self.worksheet("Q1, Q2", "Q1: match each pole map to its response. Q2: name the blocks of Fig. 13-1 "
                                 "and write C/R.", 4,
                       notes="Worksheet Q1 and Q2: plot reading and the block diagram, tied to Acts A and B.")

    # ------------------------------------------------------------ act C: Routh
    def act_c(self):
        self.section("C", "The Routh test",
                     notes="Finding the roots of a third-order polynomial by hand is painful and impossible "
                           "for higher orders. Routh tells us the sign of the real parts without finding them.")
        S = S_ALL
        # ---- picture: roots move as Kc rises
        self.new_slide(notes="Picture first. Same loop, Kc increases from 0 to 14. Watch the three roots of "
                             "s^3 + 6 s^2 + 11 s + 6(1+Kc). Two of them head for the imaginary axis and cross "
                             "it at Kc = 10. The response on the right is the closed loop step response at the "
                             "current Kc.", strip=S)
        ax, plane = self.splane(4.4, 4.0)
        ax2, labs2 = self.plot_axes(3.9, 2.6, (0, 12, 4), (-1, 4, 1), ylabel="C", xlabel="t", numbers=False)
        # re-range the s-plane for this loop: roots from -6 to +1
        axs, labs = self.plot_axes(4.4, 3.2, (-7, 2, 1), (-4, 4, 1), ylabel="Im", xlabel="Re", numbers=False)
        sp = VGroup(axs, labs).move_to([-2.7, -1.15, 0])
        rp = VGroup(ax2, labs2).move_to([2.9, -1.15, 0])
        kc = ValueTracker(0.0)
        G2 = (lambda s_: 1 / ((s_ + 1) * (0.5 * s_ + 1)))
        tt = np.linspace(0, 12, 240)

        def roots_now():
            return np.roots([1, 6, 11, 6 * (1 + kc.get_value())])

        def dots():
            g = VGroup()
            for z in roots_now():
                g.add(Dot(axs.c2p(z.real, z.imag), radius=0.1, color=GREEN if z.real < -1e-6 else RED))
            return g

        def resp():
            import control as ct
            s = ct.tf("s")
            k = kc.get_value()
            T = ct.feedback(k * 1 / ((s + 1) * (0.5 * s + 1)), 1 / (s / 3 + 1))
            y = ct.step_response(T, tt).outputs
            col = GREEN if k < 10 - 1e-6 else (ACCENT if abs(k - 10) < 0.15 else RED)
            return self.line(ax2, tt, np.clip(y, -0.95, 3.95), col, sw=4)

        def label():
            return Text(f"Kc = {kc.get_value():4.1f}", font=MONO, font_size=26, color=ACCENT,
                        weight="BOLD").move_to([0, self.top() - 0.15, 0])

        dots_m = always_redraw(dots)
        resp_m = always_redraw(resp)
        lab_m = always_redraw(label)
        self.play(FadeIn(sp), FadeIn(rp), FadeIn(dots_m), FadeIn(resp_m), FadeIn(lab_m), run_time=0.6)
        self.play(kc.animate.set_value(14.0), run_time=7.0, rate_func=lambda x: x)
        cap = self.note("Two roots cross the imaginary axis at a particular Kc. <b>Which Kc?</b> That is "
                        "what the Routh test finds.", size=24, color=ACCENT).to_edge(DOWN, buff=0.62)
        self.fit(cap, BODY_W)
        self.play(FadeIn(cap), run_time=0.4)
        self.remove(dots_m, resp_m, lab_m)

        self.board("C1: the Routh array", "Stability p. 10-11, 17", [
            "Characteristic equation a0 sⁿ + a1 sⁿ⁻¹ + … + an = 0. Necessary: every coefficient positive. Not sufficient.",
            "Rows 1 and 2: a0, a2, a4, … and a1, a3, a5, …",
            "Row 3: b1 = (a1 a2 − a0 a3)/a1,  b2 = (a1 a4 − a0 a5)/a1.  Row 4: c1 = (b1 a3 − a1 b2)/b1. Keep going.",
            "Theorem 13.1: stable if and only if the whole first column is positive.",
            "Theorem 13.2: the number of sign changes in the first column = the number of roots in the right half-plane.",
        ], notes="Board p. 10-11 for the construction, p. 17 for the theorems. Example 13.2 (p. 12) is on the "
                 "worksheet (Part B), not at the board, to save time.")
        self.board("C2: Example 13.3, the limit on Kc", "Stability p. 13-17", [
            "τ1 = 1, τ2 = 1/2, τ3 = 1/3. 1 + G = 0 gives s³ + 6s² + 11s + 6(1 + Kc) = 0.",
            "Array: row 1 = 1, 11.  Row 2 = 6, 6(1 + Kc).  Row 3 = (66 − 6(1 + Kc))/6 = 10 − Kc.  Row 4 = 6(1 + Kc).",
            "First column stays positive only if 10 − Kc &gt; 0, so Kc &lt; 10. Kcu = 10 is the ultimate gain.",
            "At Kc = 10 row 3 vanishes. Theorem 13.3: the row above gives C s² + D = 0, i.e. 6s² + 66 = 0, so s = ± i √11.",
            "Divide out (s² + 11): the third root is s = −6. Period of the oscillation Pu = 2π / √11 = 1.89.",
        ], notes="Board p. 13-16: get the characteristic equation, the array, then the limit and the "
                 "imaginary roots. Stop and let them see that Kcu and the oscillation period fall out of one "
                 "array. These two numbers are what we use for tuning later today.")
        self.result("Example 13.3",
                    [r"K_c<10", r"K_{cu}=10,\quad s=\pm i\sqrt{11},\quad s_3=-6",
                     r"P_u=\frac{2\pi}{\sqrt{11}}=1.89"],
                    ["Row 3 is the one that goes first: 10 − Kc.",
                     "At Kcu two roots sit on the imaginary axis: sustained oscillation of period Pu.",
                     "Keep Ku = 10 and Pu = 1.89: Ziegler-Nichols uses them in Part D."],
                    notes="Boxed result. Underline Kcu and Pu: they come back after the break.",
                    strip=S, sizes=0.85)

        self.chunk('''
            for Kc in [2, 9, 11, 12]:
                col = routh([1, 6, 11, 6*(1 + Kc)])[:, 0]   # first column
                flips = np.sum(np.diff(np.sign(col)) != 0)  # sign changes
                print(f"Kc={Kc:2d}", col.round(1), "RHP roots:", flips)
        ''', notes="routh(a) is the helper from the notebook: it builds the same array you built on the "
                   "board. Kc = 10 itself is skipped because row 3 would be zero. Two sign changes at 11 "
                   "and 12: two roots in the right half-plane.", strip=S, show_text=True)

        def plot_sweep(ns):
            curves = [(f"Kc = {k}", ns["tt"], y) for k, y in zip([3, 6, 10, 12], ns["ys"])]
            return self.response_plot(curves, w=7.6, h=1.7, xr=(0, 12, 2), yr=(-3, 4, 1), ref=1,
                                      ylabel="C", unlabeled=True)

        self.chunk('''
            G2 = 1/((s + 1)*(0.5*s + 1))      # two lags
            H = 1/(s/3 + 1)                   # sensor lag
            tt = t; ys = []
            for Kc in [3, 6, 10, 12]:
                T = ct.feedback(Kc*G2, H)     # closed loop C/R
                ys.append(np.clip(ct.step_response(T, tt).outputs, -3, 4))
        ''', plot=plot_sweep, predict="At exactly Kc = 10, what does the response do?",
                   answer_notes="At Kc = 10 the roots sit on the imaginary axis: a sustained oscillation "
                                "of period 1.89, neither growing nor decaying. Kc = 12 grows.",
                   notes="Fig. 13-2 from your notes, reproduced. Predict before clicking: what does Kc = 10 do?",
                   strip=S, code_size=17)

        self.board("C3: Example 13.4, PI control", "Stability p. 18-19", [
            "PI controller, Kc = 5, τI = 0.25: 1 + G = 0 gives s⁴ + 6s³ + 11s² + 36s + 120 = 0.",
            "Array: row 1 = 1, 11, 120. Row 2 = 6, 36. Row 3 = 5, 120. Row 4 = −108. Row 5 = 120.",
            "First column: 1, 6, 5, −108, 120: two sign changes, so two roots with positive real parts.",
            "The loop is unstable at Kc = 5, even though Kc = 5 was fine without integral action.",
        ], notes="Board p. 18-19. Quick: one new idea, counting sign changes in the first column.")

        def plot_pi(ns):
            return self.response_plot([("Kc = 5, τI = 0.25", ns["tt5"], ns["y5"])], w=7.6, h=2.0,
                                      xr=(0, 5, 1), yr=(-8, 8, 4), ref=1, ylabel="C")

        self.chunk('''
            Gc = 5*(1 + 1/(0.25*s))               # PI controller
            T = ct.feedback(Gc*G2, H)             # closed loop
            print(np.roots([1, 6, 11, 36, 120]).round(1))   # board
            tt5 = np.linspace(0, 5, 500)
            y5 = np.clip(ct.step_response(T, tt5).outputs, -8, 8)
        ''', plot=plot_pi, notes="Two roots with positive real part (+0.8 ± 2.7i), so an oscillation that "
                                 "grows. The step response confirms what the array said.", strip=S,
                   show_text=True)
        self.worksheet("Q3, Q4", "Q3: fill in the Routh array for Example 13.3. Q4: find the Kc = 10 curve, "
                                 "read Pu off it, and compute the Z-N PI settings.", 5,
                       notes="Q3 uses the board values. Q4 needs Pu from the plot: the time between two peaks.")

    # ------------------------------------------------------------ act D: from Routh to tuning
    def act_d(self):
        self.section("D", "From stability to tuning",
                     notes="Kcu and Pu are exactly what Ziegler-Nichols needs. Then we compare the four "
                           "controller types and three ways to score a response.")
        S = S_ALL
        self.new_slide(notes="At Kc = Kcu the loop oscillates forever with period Pu. That is the "
                             "Ziegler-Nichols closed-loop test: raise Kc until the oscillation is sustained, "
                             "then read Ku and Pu off the recorder.", strip=S)
        ax, labs = self.plot_axes(7.0, 2.6, (0, 1, 1), (-1.4, 1.4, 1), ylabel="C", xlabel="time", numbers=False)
        g = VGroup(ax, labs).move_to([-0.2, -1.2, 0])
        x = np.linspace(0, 1, 400)
        w = 2 * np.pi * 3
        ln = self.line(ax, x, 0.9 * np.sin(w * x), ACCENT, sw=5)
        self.play(FadeIn(g), run_time=0.4)
        self.play(Create(ln), run_time=1.5)
        p1, p2 = ax.c2p(0.0, 1.15), ax.c2p(1 / 3, 1.15)
        pu = Arrow(p1, p2, buff=0, stroke_width=3, color=RED, tip_length=0.15)
        pu2 = Arrow(p2, p1, buff=0, stroke_width=3, color=RED, tip_length=0.15)
        put = Text("Pu", font=SANS, font_size=24, color=RED, weight="BOLD").next_to(VGroup(pu, pu2), UP, buff=0.05)
        kt = self.note("Sustained oscillation at <b>Kc = Ku</b>", size=26, color=ACCENT).move_to([0, self.top() - 0.3, 0])
        self.play(FadeIn(VGroup(pu, pu2, put)), FadeIn(kt), run_time=0.6)

        self.board("D1: Ziegler-Nichols closed-loop rules", "Controller Tuning p. 5", [
            "Developed from the transients of many types of processes. Closed loop: the controller stays in automatic.",
            "Ultimate gain Ku and ultimate period Pu come from a closed-loop test of the real process, "
            "or from a model by the Routh test or frequency response.",
            "Settings: P: Kc = 0.5 Ku.  PI: Kc = 0.45 Ku, τI = Pu/1.2.  PID: Kc = 0.6 Ku, τI = Pu/2, τD = Pu/8.",
            "Example 13.3: Ku = 10, Pu = 1.89, so PI: Kc = 4.5, τI = 1.58;  PID: Kc = 6, τI = 0.95, τD = 0.24.",
        ], notes="Board: p. 5 of the tuning notes for the idea. The settings table is not in your notes, so "
                 "write it on the board. Insert your table if yours differs.")
        self.result("Ziegler-Nichols and Example 13.3",
                    [r"\text{PI: }K_c=0.45K_u=4.5,\quad \tau_I=P_u/1.2=1.58",
                     r"\text{PID: }K_c=0.6K_u=6,\ \tau_I=P_u/2=0.95,\ \tau_D=P_u/8=0.24"],
                    ["Ku and Pu come straight out of the Routh array.",
                     "These are starting settings: aggressive, quarter-decay style.",
                     "Now compare what P, PD, PI and PID actually do."],
                    notes="Boxed result.", strip=S, sizes=0.8)

        def plot_zn(ns):
            curves = [("P", ns["t"], ns["yzn"][0]), ("PI", ns["t"], ns["yzn"][1]),
                      ("PID", ns["t"], ns["yzn"][2])]
            return self.response_plot(curves, w=7.4, h=1.6, xr=(0, 12, 2), yr=(0, 2, 1), ref=1, ylabel="C",
                                      ynd=0)

        self.chunk('''
            Ku, Pu = 10, 2*np.pi/np.sqrt(11)       # from the Routh test
            D = (Pu/8)*s/((Pu/80)*s + 1)           # filtered D term
            zn = [5 + 0*s, 4.5*(1 + 1/((Pu/1.2)*s)),
                  6*(1 + 1/((Pu/2)*s) + D)]        # P, PI, PID
            yzn = [ct.step_response(ct.feedback(Gc*G2, H), t).outputs
                   for Gc in zn]
            print("PI:", 0.45*Ku, round(Pu/1.2, 2))
        ''', plot=plot_zn, notes="The settings are applied to the same loop. They are aggressive: PI rings and "
                                 "overshoots about 80 percent. Ziegler-Nichols is a starting point, then you "
                                 "detune. Keep that in mind for the next comparison.", strip=S, show_text=True,
                   code_size=17)

        # ---- what each mode does
        self.new_slide(notes="Schematic first: what each controller mode does to the same loop. P overshoots "
                             "and rings and stops short. Adding D damps. Adding I removes the offset but "
                             "overshoots more. PID combines both.", strip=S)
        curves = [(lambda x: 0.78 * (1 - np.exp(-5 * x) * np.cos(15 * x)), BLUE, "P"),
                  (lambda x: 0.78 * (1 - np.exp(-8 * x) * np.cos(11 * x)), GREEN, "PD"),
                  (lambda x: 1 - np.exp(-3 * x) * np.cos(8 * x) * 1.1, ACCENT, "PI"),
                  (lambda x: 1 - np.exp(-7 * x) * np.cos(10 * x), PURPLE, "PID")]
        sk = self.sketch(curves, ylab="C", ymax=1.5, w=6.0, h=3.0, ref=[(1.0, "set point")], center=(-1.2, -0.9))
        lg = self.legend([(n, c) for _, c, n in curves])
        lg.next_to(sk.ax, RIGHT, buff=1.0).align_to(sk.ax, UP)
        self.play(FadeIn(sk), run_time=0.5)
        self.play(*[Create(l) for l in sk.lines], run_time=2.0)
        self.play(FadeIn(lg), run_time=0.4)
        self.board("D2: P, PD, PI, PID", "Controller Tuning p. 2-3", [
            "P: overshoot, then an oscillating response, with an offset at the end.",
            "PD: smaller overshoot and a shorter period. PI: same overshoot as PD but a longer period, "
            "long settling, and no offset. PID: the benefits of both, lower overshoot and a quick return.",
            "Integral action eliminates offset. Derivative action speeds up the response.",
            "PID has more parameters to tune, and D makes the output jittery if the measurement has noise.",
        ], notes="Board: tuning notes p. 2-3. One caution for the comparison that follows: in this loop "
                 "D does not change the steady-state offset, because at steady state de/dt is zero. "
                 "Your note says PD has less offset than P; the plot shows the same offset with a much "
                 "smaller overshoot.")

        def plot_four(ns):
            names = ["P", "PD", "PI", "PID"]
            curves = [(n, ns["t"], y) for n, y in zip(names, ns["ys4"])]
            return self.response_plot(curves, w=7.4, h=1.8, xr=(0, 12, 2), yr=(0, 1.5, 0.5), ref=1, ylabel="C",
                                      ynd=1, unlabeled=True)

        self.chunk('''
            Kc, tI, tD = 3, 2, 0.4
            D = tD*s/(0.1*tD*s + 1)                # D with a small filter
            ctrl = [Kc + 0*s, Kc*(1 + D), Kc*(1 + 1/(tI*s)),
                    Kc*(1 + 1/(tI*s) + D)]         # P, PD, PI, PID
            ys4 = [ct.step_response(ct.feedback(Gc*G2, H), t).outputs
                   for Gc in ctrl]
        ''', plot=plot_four, predict="Which controllers keep an offset, and which one settles first?",
                   answer_notes="P and PD keep the offset (final value 0.75). PI and PID return to 1. "
                                "PD settles first, PID is the fastest of the two that remove offset.",
                   notes="Same loop, Kc = 3 for all four. Predict before the curves are labelled.", strip=S,
                   code_size=18)

        def plot_noise(ns):
            curves = [("PI", ns["t"], ns["unoise"][0]), ("PID", ns["t"], ns["unoise"][1])]
            return self.response_plot(curves, w=7.4, h=1.6, xr=(0, 12, 2), yr=(-2, 2, 1), ylabel="u", ynd=0)

        self.chunk('''
            rng = np.random.default_rng(1)
            n = 0.02*rng.standard_normal(len(t))     # sensor noise
            unoise = []
            for Gc in [ctrl[2], ctrl[3]]:            # PI, PID
                U = -ct.feedback(Gc, G2*H)           # noise -> controller output
                unoise.append(np.clip(ct.forced_response(U, t, n).outputs, -2, 2))
            print("output spread:", [round(float(u.std()), 2) for u in unoise])
        ''', plot=plot_noise, notes="Same loop, a little sensor noise, and we look at the controller output "
                                    "rather than C. The derivative term turns small measurement wiggles into a "
                                    "jittery valve signal. That is the price of the extra speed.",
                   strip=S, show_text=True, code_size=18)
        self.worksheet("Q5", "Name the four controllers from the plot, and say which keep an offset.", 2,
                       notes="Q5 is the same four curves as the prediction, now with letters.")

        # ---- error criteria
        self.new_slide(notes="How to score a response with one number. Same idea, three integrals of the "
                             "error. Squaring punishes large errors, the absolute value treats all alike, and "
                             "multiplying by time punishes errors that last.", strip=S)
        tg = self.tag("THREE WAYS TO SCORE A RESPONSE")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        panels = VGroup()
        x = np.linspace(0, 1, 200)
        e = np.exp(-3 * x) * np.cos(14 * x)
        for k, (nm, w_, col, sh) in enumerate((("ISE", e ** 2, BLUE, "∫ e² dt"), ("IAE", np.abs(e), GREEN, "∫ |e| dt"),
                                               ("ITAE", x * np.abs(e), ACCENT, "∫ t |e| dt"))):
            ax, labs = self.plot_axes(2.7, 1.9, (0, 1, 1), (0, 1.1, 1), ylabel="", xlabel="t", numbers=False)
            cell = VGroup(ax, labs)
            ys = w_ / max(w_.max(), 1e-9) * 0.95
            poly = Polygon(*([ax.c2p(0, 0)] + [ax.c2p(xx, yy) for xx, yy in zip(x, ys)] + [ax.c2p(1, 0)]),
                           stroke_width=0, fill_color=col, fill_opacity=0.4)
            ln = self.line(ax, x, ys, col, sw=4)
            ttl = Text(nm, font=MONO, font_size=24, color=col, weight="BOLD").next_to(ax, UP, buff=0.1)
            sub_t = Text(sh, font=SANS, font_size=20, color=INK).next_to(ax, DOWN, buff=0.15)
            panels.add(VGroup(cell, poly, ln, ttl, sub_t))
        panels.arrange(RIGHT, buff=0.3).move_to([0, -0.6, 0])
        self.fit(panels, BODY_W)
        self.play(LaggedStart(*[FadeIn(p) for p in panels], lag_ratio=0.25), run_time=1.5)
        cap = self.note("ISE punishes large errors · IAE treats all errors alike · ITAE punishes errors that "
                        "<b>persist</b>", size=22, color=ACCENT).to_edge(DOWN, buff=0.7)
        self.fit(cap, BODY_W)
        self.play(FadeIn(cap), run_time=0.4)

        self.board("D3: ISE, ITAE, IAE", "Controller Tuning p. 4", [
            "ISE = ∫ e² dt gives one number as a figure of merit. For a stable loop with e(∞) = 0 there is no offset.",
            "With P or PD the offset stays, so the integral never converges. Use e = c(∞) − c(t) instead of r − c(t).",
            "ISE penalises large errors. ITAE penalises errors that persist for a long time.",
            "IAE is less severe in penalising large errors and treats all errors more or less the same.",
        ], notes="Board: tuning notes p. 4.")
        self.chunk('''
            def criteria(y):
                e = y[-1] - y                       # c(inf) - c(t)
                return [np.trapezoid(e**2, t),      # ISE
                        np.trapezoid(abs(e), t),    # IAE
                        np.trapezoid(t*abs(e), t)]  # ITAE
            for n, y in zip(["P", "PD", "PI", "PID"], ys4):
                print(f"{n:4s}", np.round(criteria(y), 2))
        ''', notes="Read the three columns: ISE, IAE, ITAE. PD wins all three because it settles quickest, "
                   "although it has an offset (we measured from c(inf)). PI scores worst: it overshoots "
                   "and takes long to return.", strip=S, show_text=True)

        self.new_slide(notes="Precautions for any step test from your notes: do not hit the plant with one "
                             "big step; use a pulse or alternating steps around the set point.", strip=S)
        tg = self.tag("PRECAUTIONS WHEN TESTING THE PLANT")
        tg.move_to([LEFT_X, self.top(), 0], aligned_edge=UL)
        pulse = Polygon([-1.2, -0.3, 0], [-1.2, 0.5, 0], [-0.3, 0.5, 0], [-0.3, -0.3, 0], [-1.2, -0.3, 0],
                        stroke_color=BLUE, stroke_width=5, fill_opacity=0)
        base = Line([-2.2, -0.3, 0], [0.7, -0.3, 0], stroke_width=3, color=MUTED)
        pu_g = VGroup(base, pulse)
        alt_pts = [(-2.2, 0), (-1.8, 0), (-1.8, 0.6), (-1.2, 0.6), (-1.2, -0.6), (-0.6, -0.6), (-0.6, 0.6),
                   (0.0, 0.6), (0.0, 0), (0.7, 0)]
        alt = VMobject(stroke_color=ACCENT, stroke_width=5)
        alt.set_points_as_corners([np.array([a, b, 0.0]) for a, b in alt_pts])
        t1 = self.note("<b>Impulse or pulse</b> input for testing", size=24)
        t2 = self.note("<b>or alternating steps</b> around the set point", size=24)
        r1 = VGroup(pu_g, t1).arrange(RIGHT, buff=0.5)
        r2 = VGroup(alt, t2).arrange(RIGHT, buff=0.5)
        VGroup(r1, r2).arrange(DOWN, aligned_edge=LEFT, buff=0.8).move_to([0, -0.4, 0])
        self.play(FadeIn(tg), FadeIn(r1), run_time=0.5)
        self.play(FadeIn(r2), run_time=0.5)

    def wrap_up(self):
        self.worksheet("Q6, then Part B", "Q6: read the ISE, IAE, ITAE bars. Part B (Q7 to Q10) is a "
                                          "self-check, not collected.",
                       9, notes="Close: Q6 first, then Part B in the last 8 minutes. "
                                "Mark it from the key; nothing is collected.")
