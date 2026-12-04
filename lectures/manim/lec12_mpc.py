"""Manim summaries for Lec 12: model predictive control (Cecil Sec. 8.3).

Render (4:3):  manim -ql -r 1024,768 lec12_mpc.py StepModelSummary
The numbers are Cecil's Table 8.3 and the same NumPy controller as the
lecture notebook, so the animation shows the real results.
"""
import numpy as np
from scipy.optimize import curve_fit
from manim import (Scene, Create, Write, FadeIn, FadeOut, Text, VGroup, VMobject,
                   Rectangle, DashedVMobject, Line, DOWN, UP, LEFT, RIGHT)
from common import (INK, BLUE, RED, GREEN, GREY, title, box, arrow, caption,
                    plain_axes, label_axes)

c_test = np.array([0, 1.0, 1.9, 2.5, 3.0, 3.4, 3.7, 3.9, 4.1, 4.2,
                   4.3, 4.4, 4.4, 4.5])
s15 = c_test / -20


def s_at(s, k):
    k = np.asarray(k)
    return np.where(k <= 0, 0.0, s[np.clip(k, 0, len(s) - 1)])


def fopdt(t, K, tau, theta):
    return K * (1 - np.exp(-np.clip(t - theta, 0, None) / tau))


(K, tau, theta), _ = curve_fit(fopdt, 15 * np.arange(14), s15, p0=[-0.2, 50, 1])
s1 = fopdt(np.arange(400.0), K, tau, theta)


def dynamic_matrix(s, R, L):
    A = np.zeros((R, L))
    for i in range(R):
        for j in range(L):
            A[i, j] = s_at(s, i - j + 1)
    return A


def move_gain(s, R, L, k=0.0):
    A = dynamic_matrix(s, R, L)
    return np.linalg.solve(A.T @ A + k**2 * np.eye(L), A.T)[0]


def output(s, moves, i):
    if not moves:
        return 0.0
    return float(np.dot(moves, s_at(s, i - np.arange(len(moves)))))


def run_mpc(Kg, s_model, s_plant, R, n=150):
    moves, temps = [], []
    for i in range(n):
        c = output(s_plant, moves, i)
        bias = c - output(s_model, moves, i)
        free = [output(s_model, moves, i + j) + bias for j in range(1, R + 1)]
        moves.append(Kg @ (5.0 - np.array(free)))
        temps.append(c)
    return np.array(temps), np.cumsum(moves)


def line(ax, x, y, color, width=5):
    m = VMobject(color=color, stroke_width=width)
    m.set_points_as_corners([ax.c2p(a, b) for a, b in zip(x, y)])
    return m


class StepModelSummary(Scene):
    def construct(self):
        self.add(title("The model is a step test", "Cecil Table 8.3"))
        ax = plain_axes([0, 14], [-0.25, 0.02], w=7.5, h=3.6)
        ax.shift(DOWN * 0.3 + LEFT * 0.5)
        k = np.arange(14)
        stems = VGroup(*[Line(ax.c2p(i, 0), ax.c2p(i, s15[i]), color=BLUE,
                              stroke_width=6) for i in k])
        self.play(Create(ax), Write(label_axes(ax, "k (15 min each)", "s(k)")))
        self.play(Create(stems), run_time=2)
        cap = caption("14 numbers: response per +1 lb/min of cooling water")
        self.play(Write(cap))
        self.wait(1.5)
        self.play(FadeOut(stems), FadeOut(ax), FadeOut(cap),
                  *[FadeOut(m) for m in self.mobjects[1:]])
        ax = plain_axes([0, 9], [-10, 8], w=7.5, h=4.0)
        ax.shift(DOWN * 0.3 + LEFT * 0.5)
        kk = np.arange(10)
        a = 40 * s_at(s15, kk)
        b = -40 * s_at(s15, kk - 2)
        self.play(Create(ax), Write(label_axes(ax, "k", "change in C (F)")))
        la = Text("+40 step at k = 0", color=BLUE, font_size=22).to_corner(UP + RIGHT, 0.8).shift(DOWN * 1.0)
        lb = Text("-40 step at k = 2", color=RED, font_size=22).next_to(la, DOWN, 0.15)
        lc = Text("sum = the pulse", color=GREEN, font_size=22).next_to(lb, DOWN, 0.15)
        self.play(Create(line(ax, kk, a, BLUE)), Write(la))
        self.play(Create(line(ax, kk, b, RED)), Write(lb))
        self.play(Create(line(ax, kk, a + b, GREEN, 7)), Write(lc))
        self.play(Write(caption("Superposition: any input is a sum of steps")))
        self.wait(2)


class RecedingHorizonSummary(Scene):
    def construct(self):
        self.add(title("The receding horizon", "predict, plan, apply one move"))
        ax = plain_axes([0, 16], [0, 7], w=8.5, h=3.3)
        ax.shift(UP * 0.6)
        sp = Line(ax.c2p(0, 5), ax.c2p(16, 5), color=GREY, stroke_width=3)
        self.play(Create(ax), Create(sp),
                  Write(Text("set point", color=GREY, font_size=20
                             ).next_to(ax.c2p(16, 5), UP, 0.1)))
        past = np.array([0, 0.1, 0.4, 0.9, 1.5])
        fut = np.array([1.5, 2.3, 3.1, 3.8, 4.4, 4.8, 5.0, 5.0, 5.0])
        x_past, x_fut = np.arange(5), np.arange(4, 13)
        now = Line(ax.c2p(4, 0), ax.c2p(4, 7), color=INK, stroke_width=3)
        self.play(Create(line(ax, x_past, past, BLUE)), Create(now))
        c = caption("1. Predict the next R minutes with the model")
        self.play(Write(c), Create(line(ax, x_fut, fut, GREEN, 4)))
        self.wait(1)
        bars = VGroup(*[Rectangle(width=0.5, height=h, color=RED,
                                  fill_color=RED, fill_opacity=0.6)
                        .move_to(ax.c2p(4.5 + 1.0 * j, 0) + DOWN * (0.5 + h / 2))
                        for j, h in enumerate([1.1, 0.7])])
        blab = Text("planned moves", color=RED, font_size=20).next_to(
            bars, RIGHT, 0.3)
        c2 = caption("2. Choose L moves by least squares")
        self.play(FadeOut(c), Write(c2), Create(bars), Write(blab))
        self.wait(1)
        c3 = caption("3. Apply only the FIRST move", RED)
        self.play(FadeOut(c2), Write(c3))
        self.play(bars[0].animate.set_fill(RED, opacity=1),
                  bars[1].animate.set_fill(GREY, opacity=0.2))
        self.wait(1)
        c4 = caption("4. Measure, shift one step, repeat", GREEN)
        self.play(FadeOut(c3), Write(c4),
                  now.animate.shift(RIGHT * ax.c2p(1, 0)[0] - RIGHT * ax.c2p(0, 0)[0]))
        self.wait(2)


class TuningSummary(Scene):
    def construct(self):
        self.add(title("Tuning and the real world", "k and a wrong model"))
        ax = plain_axes([0, 150], [-0.2, 6], w=7.5, h=3.6)
        ax.shift(DOWN * 0.1 + LEFT * 0.8)
        self.play(Create(ax), Write(label_axes(ax, "time (min)",
                                               "temperature rise (F)")))
        tt = np.arange(150)
        for i, (kk, col) in enumerate([(0.05, RED), (0.17, GREEN), (0.5, BLUE)]):
            temps, flow = run_mpc(move_gain(s1, 60, 2, kk), s1, s1, 60)
            self.play(Create(line(ax, tt, temps, col)), run_time=1.3)
            self.add(Text(f"k = {kk}: first move {flow[0]:.0f} lb/min",
                          color=col, font_size=22).to_corner(UP + RIGHT, 0.5
                          ).shift(DOWN * (1.3 + 0.4 * i)))
        cap = caption("Larger k: smaller, slower moves")
        self.play(Write(cap))
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in self.mobjects[1:]])
        ax = plain_axes([0, 60], [-4, 12], w=7.5, h=3.6)
        ax.shift(DOWN * 0.1 + LEFT * 0.8)
        self.play(Create(ax), Write(label_axes(ax, "time (min)", "temperature rise (F)")))
        s_true = fopdt(np.arange(400.0), 1.5 * K, tau, theta + 4)
        tt = np.arange(60)
        for i, (kk, col) in enumerate([(0.0, RED), (0.05, BLUE), (0.17, GREEN)]):
            temps, _ = run_mpc(move_gain(s1, 60, 2, kk), s1, s_true, 60, n=60)
            self.play(Create(line(ax, tt, np.clip(temps, -4, 12), col)), run_time=1.3)
            self.add(Text(f"k = {kk}", color=col, font_size=24
                          ).to_corner(UP + RIGHT, 0.8).shift(DOWN * (1.0 + 0.4 * i)))
        self.play(Write(caption("Plant gain +50%: move suppression buys robustness")))
        self.wait(2)
