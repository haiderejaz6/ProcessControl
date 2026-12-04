"""Manim summaries for Lec 11: cascade, feedforward, ratio.

Render (4:3):  manim -ql -r 1024,768 lec11_advanced_control.py CascadeSummary
The curves are computed with python-control from the same blocks as the
lecture notebook, so the picture and the code agree.
"""
import numpy as np
import control as ct
from manim import (Scene, Create, Write, FadeIn, FadeOut, Text, VGroup,
                   DOWN, UP, LEFT, RIGHT, ORIGIN, Line, CurvedArrow,
                   DashedLine, Transform)
from common import (INK, BLUE, RED, GREEN, GREY, title, box, arrow,
                    caption, plain_axes, label_axes)

s = ct.tf("s")
t = np.linspace(0, 25, 501)
g = 1 / (s + 1)


def PI(Kc, tauI):
    return Kc * (1 + 1 / (tauI * s))


def sim(system, size=1.0):
    return size * ct.step_response(system, t).outputs


def draw(ax, y, color, x=t):
    pts = [ax.c2p(a, b) for a, b in zip(x, y)]
    from manim import VMobject
    m = VMobject(color=color, stroke_width=5)
    m.set_points_as_corners(pts)
    return m


class CascadeSummary(Scene):
    def construct(self):
        self.add(title("Cascade control", "catch the disturbance early"))
        v, j, k = (box("Valve", 2), box("Jacket", 2), box("Kettle", 2))
        row = VGroup(v, j, k).arrange(RIGHT, buff=0.9).shift(UP * 0.6)
        a1, a2 = arrow(v.get_right(), j.get_left()), arrow(
            j.get_right(), k.get_left())
        self.play(Create(row), Create(a1), Create(a2))
        u = arrow(j.get_top() + UP * 1.1, j.get_top(), RED)
        ul = Text("load U (oil temperature)", color=RED, font_size=22
                  ).next_to(u, UP, 0.1)
        self.play(Create(u), Write(ul))
        cap1 = caption("Single loop: the kettle controller sees "
                       "it two lags later")
        self.play(Write(cap1))
        outer = CurvedArrow(k.get_bottom(), v.get_bottom(), angle=-1.2,
                            color=BLUE)
        self.play(Create(outer))
        self.wait(1)
        inner = CurvedArrow(j.get_bottom() + 0.4 * LEFT,
                            v.get_bottom() + 0.4 * RIGHT, angle=-1.5,
                            color=GREEN)
        self.play(Create(inner), FadeOut(cap1))
        self.play(Write(caption("Cascade: a fast slave loop holds the "
                                "jacket temperature", GREEN)))
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in self.mobjects[1:]])
        ax = plain_axes([0, 25], [-0.3, 4.2], w=7.5)
        ax.shift(DOWN * 0.3 + LEFT * 0.8)
        y_none = sim(g * g, 4)
        y_single = sim(ct.feedback(g * g, PI(2.84, 5) * g), 4)
        inner_l = ct.feedback(10 * g * g, 1)
        load = ct.minreal(g * ct.feedback(g, 10 * g)
                          / (1 + PI(1, 0.63) * inner_l * g), verbose=False)
        y_casc = sim(load, 4)
        self.play(Create(ax), Write(label_axes(ax, "time", "kettle C")))
        for y, c, lab in [(y_none, GREY, "no control"),
                          (y_single, BLUE, "single loop PI: peak 1.77"),
                          (y_casc, GREEN, "cascade: peak 0.42")]:
            self.play(Create(draw(ax, y, c)), run_time=1.5)
            tag = Text(lab, color=c, font_size=24)
            tag.to_corner(UP + RIGHT, 0.8).shift(DOWN * 0.9)
            self.add(tag.shift(DOWN * 0.45 * [GREY, BLUE, GREEN].index(c)))
        self.play(Write(caption("Disturbance inside the inner loop: "
                                "about 4x smaller peak")))
        self.wait(2)


class FeedforwardSummary(Scene):
    def construct(self):
        self.add(title("Feedforward control", "act before the output moves"))
        ci = Text("Ci", color=RED, font_size=32).shift(LEFT * 5.2 + UP * 0.2)
        g1 = box("G1 (disturbance path)", 4.2, color=RED, size=22
                 ).shift(UP * 1.2)
        gf = box("Gf = -G1 (feedforward)", 4.2, color=GREEN, size=22
                 ).shift(DOWN * 0.8)
        plus = Text("+", color=INK, font_size=44).shift(RIGHT * 2.2 + UP * 0.2)
        gp = box("Gp  (3 tanks)", 2.2).shift(RIGHT * 4.4 + UP * 0.2)
        self.play(Write(ci), Create(g1), Create(gf))
        self.play(Create(plus), Create(gp))
        self.play(Write(caption("The two paths cancel: G1 + Gf = 0")))
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in self.mobjects[1:]])
        ax = plain_axes([0, 25], [-3, 1.6], w=7.5)
        ax.shift(LEFT * 0.8)
        self.play(Create(ax), Write(label_axes(ax, "time", "C")))
        Gp, G1, Gc = 1 / (s + 1) ** 3, 1 / (5 * s + 1), PI(2.84, 5)
        cases = [("feedback only", 0 * s, GREY),
                 ("Gf = -G1 (perfect)", -G1, GREEN),
                 ("Gf = -1 (gain only)", -1 + 0 * s, RED),
                 ("Gf = -0.5", -0.5 + 0 * s, BLUE)]
        for i, (lab, Gf, c) in enumerate(cases):
            y = sim(ct.minreal((G1 + Gf) * Gp / (1 + Gc * Gp),
                               verbose=False), 10)
            self.play(Create(draw(ax, y, c)), run_time=1.2)
            tag = Text(lab, color=c, font_size=22)
            self.add(tag.to_corner(UP + RIGHT, 0.8).shift(DOWN * (1.0 + 0.4 * i)))
        self.play(Write(caption("Right gain, wrong dynamics: still a "
                                "large error")))
        self.wait(2)


class RatioSummary(Scene):
    def construct(self):
        self.add(title("Ratio control", "one flow follows another"))
        a = Text("Stream A (wild)", color=BLUE, font_size=26
                 ).shift(LEFT * 4.6 + UP * 1.3)
        fa = box("Flowmeter A", 2.4).shift(LEFT * 1.4 + UP * 1.3)
        kr = box("x Kr", 1.4, color=GREEN).shift(RIGHT * 1.6 + UP * 1.3)
        fc = box("PI flow loop B", 2.6, color=GREEN).shift(RIGHT * 4.3 + UP * 1.3)
        self.play(Write(a), Create(fa), Create(kr), Create(fc))
        self.play(Create(arrow(fa.get_right(), kr.get_left())),
                  Create(arrow(kr.get_right(), fc.get_left())))
        cap = caption("B is controlled to Kr times the measured A")
        self.play(Write(cap))
        self.wait(1)
        self.play(FadeOut(cap))
        ax = plain_axes([0, 25], [0, 2.4], h=3.3)
        ax.shift(DOWN * 1.1)
        self.play(Create(ax), Write(label_axes(ax, "time", "QB / QA")))
        Kr, Gm1 = 2.0, 1 / (0.2 * s + 1)
        for i, (lab, Gc, c) in enumerate([
                ("P only: ratio 0.67", 0.5 + 0 * s, RED),
                ("PI: ratio 2.0", PI(0.5, 0.2), GREEN)]):
            y = sim(ct.feedback(Gc, 1) * Kr * Gm1)
            self.play(Create(draw(ax, y, c)), run_time=1.2)
            self.add(Text(lab, color=c, font_size=24).move_to(
                ax.c2p(17, 1.0 + 0.9 * i)))
        self.play(Write(caption("Integral action makes the ratio exact")))
        self.wait(2)
