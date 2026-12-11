"""PSE-823 Lec 12 concept explainer (Manim + manim-slides): model predictive control.

Source: Cecil L. Smith, Advanced Process Control, Ch. 8, Sec. 8.3 (Table 8.3 p. 401; QDMC pp. 420-422),
the reactor-temperature example. Order inside every concept: picture -> block diagram -> BOARD cue ->
boxed result -> python code and its real response -> WORKSHEET cue.

    EXPLAINER_THEME=dark  manim-slides render l12_explainer.py L12Explainer
    EXPLAINER_THEME=light manim-slides render l12_explainer.py L12Explainer
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, LaggedStart, Line, Rectangle,
    RoundedRectangle, Text, Transform, VGroup, Write,
)

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import (  # noqa: E402
    ExplainerBase, FW, FH, LEFT_X, BODY_W, BOTTOM, INK, MUTED, ACCENT, BLUE, GREEN, RED, PURPLE, WS,
    PANEL, SANS, MONO, tex,
)

HELPERS = '''
c = np.array([0, 1.0, 1.9, 2.5, 3.0, 3.4, 3.7, 3.9, 4.1, 4.2, 4.3, 4.4, 4.4, 4.5])
s15 = c / -20
tk = 15*np.arange(14)
def s_at(s, k):
    k = np.asarray(k)
    return np.where(k <= 0, 0.0, s[np.clip(k, 0, len(s) - 1)])
def dynamic_matrix(s, R, L):
    return np.array([[float(s_at(s, i - j + 1)) for j in range(L)] for i in range(R)])
def move_gain(s, R, L, k=0.0):
    A = dynamic_matrix(s, R, L)
    return np.linalg.solve(A.T@A + k**2*np.eye(L), A.T)[0]
def output(s, moves, i):
    return float(np.dot(moves, s_at(s, i - np.arange(len(moves))))) if moves else 0.0
def run_mpc(Kg, s_model, s_plant, R, n=14, lo=-np.inf, sp=5.0):
    moves, T = [], []
    for i in range(n):
        y = output(s_plant, moves, i)
        bias = y - output(s_model, moves, i)
        free = [output(s_model, moves, i + j) + bias for j in range(1, R + 1)]
        d = float(Kg @ (sp - np.array(free)))
        moves.append(max(d, lo - sum(moves)))
        T.append(y)
    return np.array(T), np.cumsum(moves)
from scipy.optimize import curve_fit
def fopdt(t, K, tau, th):
    return K*(1 - np.exp(-np.clip(t - th, 0, None)/tau))
(Kf, tauf, thf), _ = curve_fit(fopdt, tk, s15, p0=[-0.2, 50, 1])
s1 = fopdt(np.arange(400.0), Kf, tauf, thf)
tg = np.arange(100)
'''

MPC = {"sp", "sum1", "e", "mpc", "u", "plant", "y", "fb", "model", "m1", "m2"}


class L12Explainer(ExplainerBase):
    LECTURE = "Lec 12"

    def setup(self):
        super().setup()
        exec(HELPERS, self.ns)

    # ============================================================ the diagram
    def spec(self):
        return [
            ("arr", "sp", [(-5.9, 0), (-5.1, 0)]), ("lab", "sp", r"T_{sp}", -5.55, 0.4),
            ("sum", "sum1", -4.8, 0, [("+", -0.17, 0.5), ("−", 0.35, -0.5)]),
            ("arr", "e", [(-4.5, 0), (-3.95, 0)]),
            ("blk", "mpc", r"\mathrm{MPC}", "MPC", -2.95, 0, 2.0, 1.2),
            ("arr", "u", [(-1.95, 0), (-0.95, 0)]), ("lab", "u", r"F", -1.45, 0.4),
            ("blk", "plant", r"G_p", "Gp", 0.0, 0, 1.8),
            ("arr", "y", [(0.9, 0), (4.4, 0)]), ("lab", "y", r"T", 4.0, 0.4),
            ("dot", "fb", 3.0, 0),
            ("arr", "fb", [(3.0, 0), (3.0, -1.9), (-4.8, -1.9), (-4.8, -0.3)]),
            ("blk", "model", r"\hat G:\ s(1),\dots,s(N)", "model s(k)", -2.95, 2.1, 3.4, 1.0),
            ("arr", "m1", [(-3.2, 0.6), (-3.2, 1.6)]),
            ("arr", "m2", [(-2.7, 1.6), (-2.7, 0.6)]),
        ]

    def build_loop(self, *, mini=False, active=None, lag=False, colors=None):
        spec = self.spec()
        if mini:      # the corner strip omits the model box so it stays inside the slide
            spec = [it for it in spec if it[1] not in ("model", "m1", "m2")]
        return self.diagram(spec, active=active, mini=mini, colors=colors)

    def cap_under(self, mob, markup, size=24):
        c = self.note(markup, size=size)
        self.fit(c, BODY_W)
        c.next_to(mob, DOWN, buff=0.4).set_x(0)
        self.check_fit(c, "caption")
        return c

    def walk(self, items, intro_cap, h=None):
        loop = self.build_loop(colors={})
        self.fit(loop, BODY_W)
        if h is not None and loop.height > h:
            loop.scale_to_fit_height(h)
        loop.move_to([0, self.top() - 0.15, 0], aligned_edge=UP)
        self.play(FadeIn(loop), run_time=0.8)
        cap = self.cap_under(loop, intro_cap)
        self.play(FadeIn(cap), run_time=0.4)
        for keys, text, note in items:
            self.next_slide(notes=note)
            lit = self.build_loop(active=set(keys))
            lit.scale_to_fit_width(loop.width)
            lit.move_to(loop.get_center())
            cap2 = self.cap_under(loop, text)
            self.play(Transform(loop, lit), FadeOut(cap), FadeIn(cap2), run_time=0.6)
            cap = cap2
        return loop

    # ============================================================ the deck
    def construct(self):
        self.run_acts([("title", self.title_slides), ("M1", self.m1), ("M2", self.m2), ("M3", self.m3),
                       ("M4", self.m4), ("M5", self.m5), ("M6", self.m6), ("M7", self.m7),
                       ("M8", self.m8), ("M9", self.m9)])

    def title_slides(self):
        self.intro("12", "Model Predictive Control",
                   ["What does 'predict, plan, apply the first move' mean?",
                    "How does a step test become a model of the process?",
                    "How do we predict the output of many moves at once?",
                    "How are the moves computed, and why only the first one?",
                    "Which knobs tune MPC, and what do constraints add?"],
                   notes="One idea: use a model to look ahead, plan several moves, apply only the first, "
                         "then repeat. Source: Cecil Smith, Advanced Process Control, Sec. 8.3 "
                         "(the book's reactor example, Table 8.3 p. 401). Worksheet 12 follows the same numbers.")

    # ------------------------------------------------------------ M1 the idea
    def m1(self):
        self.section("1", "Predict, plan, apply",
                     notes="The picture first: no equations until the board.")
        self.new_slide(notes="Driving a car: you look ahead along the road, imagine steering moves, and apply "
                             "only the first bit of steering. A second later you look again. MPC does this "
                             "with a process model. Here the output is a reactor temperature and the move is "
                             "a coolant flow. The dashed curve is the prediction if we do nothing; the "
                             "green curve is the prediction with a planned set of moves.")
        sk = self.sketch([(lambda x: 0.2 + 0.25 * x + 0.65 * np.where(x > 0.3, 1 - np.exp(-(x - 0.3) / 0.18), 0),
                           GREEN, "planned moves"),
                          (lambda x: 0.2 + 0.25 * x, RED, "do nothing")],
                         ylab="T", ymax=1.2, w=5.0, h=3.0, ref=[(0.95, "set point")], center=(-2.2, self.top() - 1.9))
        steps = VGroup(
            self.note("<b>1  Predict</b>: with the model, where will T go\nover the next R samples?", size=20),
            self.note("<b>2  Plan</b>: choose the next L moves so that\nthe prediction reaches the set point.", size=20),
            self.note("<b>3  Apply</b> only the <b>first</b> move.\nNext sample: measure, then repeat.", size=20),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        steps.move_to([3.1, self.top() - 1.9, 0])
        self.fit(steps, 3.6)
        self.check_fit(steps, "steps")
        self.play(FadeIn(sk), run_time=0.5)
        self.play(*[Create(ln) for ln in sk.lines], run_time=1.6)
        self.play(LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.5), run_time=1.5)

        self.new_slide(notes="Bridge from what they know. The D term of a PID is already a tiny predictor: "
                             "it extrapolates the output one step ahead using the slope. MPC extrapolates "
                             "many steps ahead using a model of the whole response, and it chooses several "
                             "moves, not one.")
        rows = VGroup(
            self.note("<b>PID</b>: acts on the error <b>now</b>. The D term guesses ahead\nusing one slope.", size=26),
            self.note("<b>MPC</b>: uses a <b>model</b> to see R samples ahead and\nplans L moves to fix the whole path.",
                      size=26),
            self.note("It is the same loop idea: measure, compare, act.\nWhat changes is <b>how the action is chosen</b>.",
                      size=26, color=MUTED),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        rows.move_to([0, self.top() - 2.0, 0])
        self.fit(rows, BODY_W)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.5), run_time=1.6)

    # ------------------------------------------------------------ M2 block diagram
    def m2(self):
        self.section("2", "Where MPC sits in the loop",
                     notes="Block diagram act, as in Lecs 9 to 11. The loop is the familiar one with "
                           "the controller replaced by MPC.")
        self.new_slide(notes="Same loop as always: set point, comparison, controller, process, feedback. "
                             "Only the controller block changes. Light the pieces one at a time.")
        S = MPC
        self.walk([
            (("mpc",), "<b>MPC</b>: not a formula in s. A small program run at every sample.",
             "The controller is a calculation, repeated every sampling period Δt = 15 min in the book."),
            (("model", "m1", "m2"), "<b>Model</b>: the step-response coefficients s(1) … s(N). The MPC asks it "
             "\u201cwhat if?\u201d", "The model is just the step-test numbers you will get in the next scene."),
            (("plant", "u", "y"), "<b>Process</b>: coolant flow <b>F</b> in, reactor temperature <b>T</b> out.",
             "The plant in the book is the reactor; the move is the coolant flow in lb/min."),
            (("fb", "sum1", "sp", "e"), "<b>Feedback</b>: measured T, compared to the model's own prediction "
             "and to T<sub>sp</sub>.", "The measurement corrects the model every sample: scene 5."),
        ], "MPC in the loop: the controller block is a model plus a calculation.", h=4.0)

    # ------------------------------------------------------------ M3 step test
    def m3(self):
        self.section("3", "The model is a step test",
                     notes="Cecil Table 8.3: a step of -20 lb/min of coolant, temperature recorded every 15 min.")
        S = MPC
        self.new_slide(notes="Picture: the reactor is at steady state at 150 F. Cut the coolant by 20 lb/min "
                             "and record T every 15 minutes. This is the entire process model.", strip=S)
        sk = self.sketch([(lambda x: 0.95 * (1 - np.exp(-x / 0.3)), BLUE, "T rises, then levels off")],
                         ylab="ΔT", ymax=1.2, w=6.8, h=2.8, ref=[(0, "baseline")], center=(-0.7, self.top() - 1.7))
        txt = VGroup(self.note("Coolant down by <b>20 lb/min</b> at t = 0.", size=22),
                     self.note("Record T every <b>15 min</b>.", size=22),
                     self.note("Result: a table of 14 temperature rises\nc(0) … c(13). Nothing else is assumed.",
                               size=22)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        txt.move_to([3.4, self.top() - 1.7, 0])
        self.fit(txt, 3.3)
        self.play(FadeIn(sk), run_time=0.5)
        self.play(*[Create(l) for l in sk.lines], run_time=1.2)
        self.play(FadeIn(txt), run_time=0.7)

        self.board("3: from step test to s(k)", "Cecil Sec. 8.3, Table 8.3 (p. 401)", [
            "Step test: input steps by Δu = −20 lb/min at k = 0; record c(k) = T(k) − 150 every 15 min.",
            "Normalize: s(k) = c(k) / Δu = c(k) / (−20). Units: °F per (lb/min), per unit step.",
            "So s(k) is the response to a UNIT step. Write the first few: s(1) = −0.05, s(2) = −0.095, s(3) = −0.125.",
            "Final value s(13) = 4.5 / (−20) = −0.225: the process gain. Keep N = 13 coefficients.",
            "Sign: cut the coolant, T rises, so s(k) is negative.",
        ], notes="Do the normalization on the board and keep the table visible: c(k) from Table 8.3.")

        def plot_step(ns):
            return self.response_plot([("c(k) (°F rise)", ns["tk"], ns["c"])], w=7.0, h=2.2,
                                      xr=(0, 195, 45), yr=(0, 5, 1), ylabel="ΔT", ynd=0, unlabeled=True)

        self.chunk('''
            c = np.array([0, 1.0, 1.9, 2.5, 3.0, 3.4, 3.7, 3.9,
                          4.1, 4.2, 4.3, 4.4, 4.4, 4.5])   # Table 8.3, °F
            s15 = c / -20                         # unit-step coefficients
            tk = 15*np.arange(14)                 # minutes
        ''', plot=plot_step, strip=S, code_size=19,
                   predict="The step was −20 lb/min and T went UP. Is s(k) positive or negative?",
                   answer_notes="Negative: s(13) = −0.225 °F per lb/min. Cut the coolant, T rises, "
                                "so the gain is negative.",
                   notes="Predict first. The sign matters: it appears in every later matrix.")
        self.worksheet("Q1", "Read the step-test plot: how long until T is within 10% of its final rise, and what "
                             "is the gain s(13)?", 4,
                       notes="Plot reading only: the plot is the one just shown.")

    # ------------------------------------------------------------ M4 superposition
    def m4(self):
        self.section("4", "Predicting any move sequence",
                     notes="Superposition: a move at k=0 and a move at k=2 simply add. This is the engine.")
        S = MPC
        self.new_slide(notes="A pulse is a step up followed by a step down. A linear process answers each "
                             "step with a shifted copy of s(k), and the answers add.", strip=S)
        sk = self.sketch([(lambda x: np.where(x < 0.5, 0.9 * (1 - np.exp(-x / 0.25)), 0.9 * (1 - np.exp(-x / 0.25))
                                              - 0.9 * (1 - np.exp(-(x - 0.5) / 0.25))), GREEN, "pulse response"),
                          (lambda x: 0.9 * (1 - np.exp(-x / 0.25)), BLUE, "step up at k = 0"),
                          (lambda x: np.where(x < 0.5, 0, -0.9 * (1 - np.exp(-(x - 0.5) / 0.25))), RED,
                           "step down at k = 2")],
                         ylab="ΔT", ymax=1.2, w=6.8, h=2.8, ref=[(0, "baseline")], center=(-0.6, self.top() - 1.7))
        lg = self.legend([("pulse = sum", GREEN), ("step up at k = 0", BLUE), ("step down at k = 2", RED)])
        lg.move_to([3.4, self.top() - 1.2, 0])
        self.play(FadeIn(sk[0]), run_time=0.4)
        self.play(*[Create(l) for l in sk.lines], FadeIn(lg), run_time=1.6)

        self.board("4: superposition of moves", "Cecil Sec. 8.3 (flow pulse example)", [
            "Pulse: +40 lb/min for 30 min = a +40 step at k = 0 plus a −40 step at k = 2.",
            "Response at sample k: C(k) = 150 + 40·s(k) + (−40)·s(k − 2).  Delayed step: shift the index.",
            "At k = 3: C(3) = 150 + 40·s(3) − 40·s(1) = 150 + 40(−0.125) − 40(−0.05).",
            "= 150 − 5.0 + 2.0 = 147.0 °F.  Check: the +40 step alone gives 145, the −40 step gives back +2.",
            "General: C(k) = Σ s(k − j + 1) Δu(j): a convolution of the moves with the step coefficients.",
        ], notes="Do the C(3) arithmetic on the board. The answer matches the plot to be shown.")

        def plot_super(ns):
            return self.response_plot([("+40 step", ns["tk2"], ns["a"]), ("−40 step (k = 2)", ns["tk2"], ns["b"]),
                                       ("pulse = sum", ns["tk2"], ns["C"])], w=7.0, h=2.2, xr=(0, 135, 45),
                                      yr=(140, 160, 5), ylabel="T", ref=150)

        self.chunk('''
            k = np.arange(10)
            a = 150 + 40*s_at(s15, k)             # +40 step at k = 0
            b = 150 - 40*s_at(s15, k - 2)         # −40 step at k = 2
            C = 150 + 40*s_at(s15, k) - 40*s_at(s15, k - 2)
            tk2 = 15*k                            # C[3] is the board answer
        ''', plot=plot_super, strip=S, code_size=19,
                   notes="C(3) = 147.0. Superposition is just adding the shifted copies.")
        self.worksheet("Q2", "Read C(3) from the superposition plot. Then say why the pulse response ends back at "
                             "150.", 4, notes="Plot reading. The pulse returns to 150 because the two steps cancel.")

    # ------------------------------------------------------------ M5 model error
    def m5(self):
        self.section("5", "Fixing the model with measurements",
                     notes="Prediction is only as good as the model. The measurement is used once per sample, "
                           "to correct the whole prediction.")
        S = MPC
        self.new_slide(notes="At each sample the model says one temperature, the thermocouple says another. "
                             "The difference is the model error. The simplest fix: assume it stays "
                             "constant and add it to every future prediction.", strip=S)
        sk = self.sketch([(lambda x: 0.3 + 0.5 * (1 - np.exp(-x / 0.3)), BLUE, "model"),
                          (lambda x: np.where(x < 0.35, 0.3 + 0.5 * (1 - np.exp(-x / 0.3)) + 0.12 * x / 0.35,
                                              0.3 + 0.5 * (1 - np.exp(-x / 0.3)) + 0.12), RED, "plant"),
                          (lambda x: 0.3 + 0.5 * (1 - np.exp(-x / 0.3)) + 0.12, GREEN,
                           "model + error")],
                         ylab="T", ymax=1.2, w=6.8, h=2.8, ref=None, center=(-0.6, self.top() - 1.7))
        lg = self.legend([("model alone", BLUE), ("plant (measured)", RED), ("model + error: used for planning", GREEN)])
        lg.move_to([3.5, self.top() - 3.3, 0])
        self.fit(lg, 3.0)
        self.play(FadeIn(sk[0]), run_time=0.4)
        self.play(*[Create(l) for l in sk.lines], FadeIn(lg), run_time=1.6)
        self.board("5: model error and the free response", "Cecil Sec. 8.3, Table 8.6",
                   [
                       "Free response: the model's prediction if no new move is made, from moves already made.",
                       "Model error: E = (measured T) − (model prediction now).  Convention: add it, do not subtract it.",
                       "Corrected prediction: Ĉ(k + j) = free response(k + j) + E for every future j = 1 … R.",
                       "Target error vector: e = T_sp − Ĉ.  This is what the planned moves must remove.",
                       "If the model were perfect, E = 0 and the loop would never need feedback.",
                   ],
                   notes="Pick one sign convention and keep it. The book's text and its Table 8.6 differ here; "
                         "the worksheet states the convention used: measured minus model, added.")

    # ------------------------------------------------------------ M6 dynamic matrix
    def m6(self):
        self.section("6", "Choosing the moves",
                     notes="Dynamic matrix, least squares, and the QDMC variant with fewer moves than predictions.")
        S = MPC
        self.new_slide(notes="With R predictions and L moves the model is a matrix equation. "
                             "A is R by L, built from s(k).", strip=S)
        eq = tex(r"\hat{C}-\text{free}\;=\;A\,\Delta u,\qquad A_{ij}=s(i-j+1)", size=0.9)
        eq.move_to([0, self.top() - 0.8, 0])
        self.fit(eq, BODY_W - 0.4)
        pts = VGroup(self.note("<b>Rows</b> i = 1 … R: the sample being predicted.", size=24),
                     self.note("<b>Columns</b> j = 1 … L: the move being made.", size=24),
                     self.note("Entry: how much of move j still shows at sample i.", size=24)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.3)
        pts.next_to(eq, DOWN, buff=0.7).set_x(0)
        self.fit(pts, BODY_W)
        self.play(Write(eq), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.2) for p in pts], lag_ratio=0.5), run_time=1.5)

        self.board("6: dynamic matrix and least squares", "Cecil Sec. 8.3, QDMC pp. 420-422", [
            "R = 4, L = 2: A = [[s1, 0], [s2, s1], [s3, s2], [s4, s3]] = [[−.05, 0], [−.095, −.05], [−.125, −.095], [−.15, −.125]].",
            "Want A·Δu = e (e = target error vector). More equations than unknowns: least squares.",
            "Δu = (AᵀA)⁻¹ Aᵀ e.  AᵀA = [[0.04965, 0.035375], [0.035375, 0.02715]]  (off-diagonal is +).",
            "K = (AᵀA)⁻¹Aᵀ.  Row 1 = [−14.05, −8.39, −0.343, 3.617]: apply only Δu₁ = row 1 · e.  Square R = L = 4 (A⁻¹): hits the target at once, huge moves.",
        ], notes="Compute AᵀA on the board if time allows; otherwise give the numbers and have them check "
                 "one entry. The off-diagonal is positive.")

        def plot_moves(ns):
            return self.response_plot([("flow, square DMC", ns["tk"], ns["Fsq"]),
                                       ("flow, QDMC R4 L2", ns["tk"], ns["Fq"])], w=7.0, h=2.4,
                                      xr=(0, 195, 45), yr=(0, 120, 40), ylabel="F", ref=108.8)

        self.chunk('''
            A = dynamic_matrix(s15, 4, 2)         # rows R = 4, columns L = 2
            Kg = np.linalg.solve(A.T@A, A.T)      # (AᵀA)⁻¹ Aᵀ
            print(Kg @ np.full(4, 5.0))           # first two moves for e = +5 °F
        ''', show_text=True, strip=S, code_size=19,
                   predict="To raise T by 5 °F, does the first move go up or down, and is it bigger "
                           "or smaller than the 20 lb/min of the step test?",
                   answer_notes="Down, and 4 to 5 times larger: −95.8 then +75.1 lb/min. "
                                "The first move overshoots on purpose, the second takes some back.",
                   notes="Predict, then answer: −95.8 and +75.1.")

    # ------------------------------------------------------------ M7 receding horizon
    def m7(self):
        self.section("7", "The loop, every sample",
                     notes="Receding horizon: plan L moves, apply one, repeat. Compare square DMC and QDMC.")
        S = MPC

        def plot_moves(ns):
            return self.response_plot([("flow, square DMC (R = L = 4)", ns["tk"], ns["Fsq"]),
                                       ("flow, QDMC (R = 4, L = 2)", ns["tk"], ns["Fq"])], w=6.4, h=2.3,
                                      xr=(0, 195, 45), yr=(0, 120, 40), ylabel="F", ref=108.8)

        self.chunk('''
            Ksq = np.linalg.inv(dynamic_matrix(s15, 4, 4))[0]   # square: R = L = 4
            Kq = move_gain(s15, 4, 2)                            # QDMC: L = 2
            Tsq, Msq = run_mpc(Ksq, s15, s15, 4)                 # 14 samples, +5 °F
            Tq, Mq = run_mpc(Kq, s15, s15, 4)
            Fsq, Fq = 108.8 + Msq, 108.8 + Mq                    # coolant flow, lb/min
        ''', plot=plot_moves, strip=S, code_size=18,
                   notes="Square DMC: first move −100, then the flow swings 8.8, 98.8, 77.8, 92.7 … "
                         "QDMC settles smoothly near 87 lb/min. Both put T on 155 at the next sample, "
                         "but only QDMC is gentle on the valve.")
        self.new_slide(notes="Only the first move of the plan is applied, then the whole calculation is "
                             "repeated with a new measurement. The horizon recedes.", strip=S)
        steps = ["Measure T now.", "Compute the model error E and correct the free response.",
                 "Form the error vector e = T_sp − corrected prediction over R samples.",
                 "Move vector Δu = K · e (least squares, within limits).",
                 "Apply only the first move Δu₁ to the valve.",
                 "Wait Δt; go back to step 1."]
        rows = VGroup(*[VGroup(Text(str(i + 1), font=MONO, font_size=26, color=ACCENT, weight="BOLD"),
                               self.note(s, size=24)).arrange(RIGHT, buff=0.3, aligned_edge=UP)
                        for i, s in enumerate(steps)]).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fit(rows, BODY_W - 0.6)
        rows.move_to([0, self.top() - 2.0, 0])
        self.check_fit(rows, "steps")
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.3), run_time=2.0)
        self.worksheet("Q3, Q4, Q5", "Q3: first move and flow peak of the square-DMC plot. Q4: first move from the "
                                     "2×4 controller matrix. Q5: put the six receding-horizon steps in order.", 8,
                       notes="Three plot-and-matrix questions on what was just shown.")

    # ------------------------------------------------------------ M8 tuning
    def m8(self):
        self.section("8", "Tuning knobs",
                     notes="Three knobs: sampling time, horizons R and L, and the move-suppression factor k.")
        S = MPC
        self.new_slide(notes="Sampling time Δt: shorter is smoother but needs more coefficients N. "
                             "R sets how far ahead you look; L how many moves you plan. "
                             "Move suppression k adds a penalty on the size of the moves.", strip=S)
        rows = VGroup(
            self.note("<b>Δt</b>  sample time: about one tenth of the settling time or shorter.", size=24),
            self.note("<b>R</b>  prediction horizon: long enough to see the output settle.", size=24),
            self.note("<b>L</b>  number of moves: small L means smoother moves.", size=24),
            self.note("<b>k</b>  move suppression: penalty on Δu. Bigger k, smaller moves, slower.", size=24),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        rows.move_to([0, self.top() - 1.7, 0])
        self.fit(rows, BODY_W)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.4), run_time=1.6)
        self.board("8: move suppression", "Cecil Sec. 8.3, QDMC pp. 420-422", [
            "Penalize moves: minimize Σ(error)² + k² Σ(Δu)².",
            "Result: Δu = (AᵀA + k² I)⁻¹ Aᵀ e.  Same A, one extra term on the diagonal.",
            "k = 0 is plain least squares. Large k shrinks every move toward zero.",
            "Model here: 1-minute sampling, first-order + dead time fitted to the step test (K = −0.231, τ = 55.5 min, θ = 1.3 min).",
        ], notes="One line on the board. Then run the sweep.")

        def plot_k(ns):
            return self.response_plot(
                [(f"k = {k}: first move {m}", ns["tg"], ns["F"][k]) for k, m in
                 zip((0.05, 0.17, 0.5), ns["first"])], w=6.6, h=2.3, xr=(0, 100, 20), yr=(0, 120, 40),
                ylabel="F", ref=108.8, unlabeled=True)

        self.chunk('''
            F = {}                      # R = 60, L = 2, 1-min samples
            for k in (0.05, 0.17, 0.5):
                Kg = move_gain(s1, 60, 2, k)
                T, M = run_mpc(Kg, s1, s1, 60, n=100)
                F[k] = 108.8 + M
            first = [round(F[k][0] - 108.8, 1) for k in F]
        ''', plot=plot_k, strip=S, code_size=15,
                   predict="Increase the move-suppression k. Does the first move get larger or smaller?",
                   answer_notes="Smaller: −67.8, −26.5, −19.4. k = 0.05 drives the flow almost to zero; "
                                "k = 0.17 is a good compromise; k = 0.5 is slow but gentle. "
                                "All end near 87 lb/min.",
                   notes="Predict k. Then identify which curve is which.")
        self.worksheet("Q6", "Q6: rank the three flow curves by k. Then do Part B as a self-check, "
                             "not collected.", 8,
                       notes="Rank by first move: smallest first move is largest k.")

    # ------------------------------------------------------------ M9 constraints + wrap
    def m9(self):
        self.section("9", "Constraints",
                     notes="The reason industry uses MPC: limits are part of the calculation.")
        S = MPC
        self.new_slide(notes="Without a limit, k = 0 asks for a coolant flow of about -1125 lb/min: "
                             "impossible. QDMC puts the limit inside the least-squares problem: "
                             "the move is cut so the flow stays at zero or above.", strip=S)
        self.chunk('''
            Kg0 = move_gain(s1, 60, 2, 0.0)               # k = 0: no suppression
            T, Mfree = run_mpc(Kg0, s1, s1, 60, n=100)
            T, Mlim = run_mpc(Kg0, s1, s1, 60, n=100, lo=-108.8)
            print(round((108.8 + Mfree).min(), 1))        # no limit
            print(round((108.8 + Mlim).min(), 1))         # flow ≥ 0
        ''', show_text=True, strip=S, code_size=19,
                   notes="Unconstrained minimum flow −1124.8 lb/min: not physical. With the floor at "
                         "zero it stays at 0. This is where MPC beats PID: limits are in the plan.")
        self.new_slide(notes="One slide to take away.")
        h = Text("MPC in one slide", font=SANS, font_size=34, color=INK, weight="SEMIBOLD")
        rows = VGroup(*[self.note(s, size=24) for s in [
            "<b>Model</b>: a step test, s(k) = c(k)/Δu.",
            "<b>Predict</b>: superposition of shifted steps.",
            "<b>Correct</b>: add the measured model error to every prediction.",
            "<b>Plan</b>: least squares for L moves; QDMC adds limits.",
            "<b>Apply</b>: first move only, then repeat.",
            "<b>Tune</b>: Δt, R, L and k.",
        ]]).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        VGroup(h, rows).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to([0, 0.1, 0])
        self.fit(rows, BODY_W)
        self.play(FadeIn(h), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.25),
                  run_time=1.8)
        self.worksheet("Part B", "Q7 to Q10 are a self-check, not collected. Mark them from the key.", 8,
                       notes="Close the lecture. Part B is optional practice.")
