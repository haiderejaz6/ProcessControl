"""Plots for PSE-823 Worksheet 11 v2 (same models as the Lec 11 explainer). Run: python make_plots.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import control as ct

s = ct.tf("s")
g = 1 / (s + 1)
PI = lambda Kc, tI: Kc * (1 + 1 / (tI * s))
D = lambda th: ct.tf(*ct.pade(th, 8))
plt.rcParams.update({"font.size": 9, "axes.linewidth": 0.7, "lines.linewidth": 1.6})
STY = ["-", "--", "-.", ":"]
t = np.linspace(0, 25, 2501)


def panel(name, t, ys, labels, ylab, w=3.5, h=2.0, ref=None, ylim=None):
    f, ax = plt.subplots(figsize=(w, h))
    for y, lab, st in zip(ys, labels, STY):
        ax.plot(t, y, st, color="k", label=lab)
    if ref is not None:
        ax.axhline(ref, color="gray", lw=0.7, ls=":")
    ax.axhline(0, color="gray", lw=0.4)
    ax.set_xlabel("t"); ax.set_ylabel(ylab)
    if ylim: ax.set_ylim(*ylim)
    ax.legend(fontsize=7, frameon=False)
    ax.grid(alpha=0.25)
    f.tight_layout(pad=0.4); f.savefig(f"plots/{name}.pdf"); plt.close(f)


def cascade(K2):
    Gc1 = PI(1.0, 0.63)
    inner = ct.feedback(K2 * g * g, 1)
    Uj = ct.feedback(g, K2 * g)
    return ct.minreal(g * Uj / (1 + Gc1 * inner * g), verbose=False)


# Q1: no control, single PI, cascade (letters shuffled: A cascade, B none, C single)
Gc = PI(2.84, 5)
single = ct.feedback(g * g, Gc * g)
ys = {k: 4 * ct.step_response(G, t).outputs for k, G in
      {"none": g * g, "single": single, "casc": cascade(10)}.items()}
print("Q1 peaks", {k: round(float(np.abs(v).max()), 2) for k, v in ys.items()})
panel("q1", t, [ys["casc"], ys["none"], ys["single"]], ["A", "B", "C"], "C (load step 4)", ylim=(-1, 4.3))
# Q2: sweep, A=3, B=30, C=1, D=10
ks = [3, 30, 1, 10]
y2 = [4 * ct.step_response(cascade(k), t).outputs for k in ks]
print("Q2 peaks", [round(float(np.abs(y).max()), 2) for y in y2])
panel("q2", t, y2, list("ABCD"), "C", ylim=(-1.8, 1.0))
# Q3: feedforward, A Gf=-1, B feedback only, C Gf=-G1
Gp = 1 / (s + 1) ** 3; G1 = 1 / (5 * s + 1); Gcf = PI(2.84, 5)
load = lambda Gf: ct.minreal((G1 + Gf) * Gp / (1 + Gcf * Gp), verbose=False)
y3 = [10 * ct.step_response(load(Gf), t).outputs for Gf in (-1 + 0 * s, 0 * s, -G1)]
print("Q3 extremes", [round(float(y[np.abs(y).argmax()]), 2) for y in y3])
panel("q3", t, y3, list("ABC"), "C (Ci step 10)", ylim=(-3.5, 2))
# Q4: ratio P only vs PI
tr = np.linspace(0, 5, 500)
ratio = lambda Gc_B: ct.feedback(Gc_B, 1) * 2.0 / (0.2 * s + 1)
y4 = [ct.step_response(ratio(G), tr).outputs for G in (PI(0.5, 0.2), 0.5 + 0 * s)]
print("Q4 finals", [round(float(y[-1]), 3) for y in y4])
panel("q4", tr, y4, ["A", "B"], "$Q_B/Q_A$", ref=2.0)
# Q5: Smith, A theta_m=3, B ordinary PI, C theta_m=3.6
Gm = 1 / (2 * s + 1); Gpl = Gm * D(3); Gc5 = PI(1.0, 2.0)
smith = lambda th: ct.feedback(Gc5 / (1 + Gc5 * Gm * (1 - D(th))) * Gpl, 1)
y5 = [np.clip(ct.step_response(G, t).outputs, -1, 3) for G in (smith(3), ct.feedback(Gc5 * Gpl, 1), smith(3.6))]
print("Q5 peaks", [round(float(y.max()), 2) for y in y5])
panel("q5", t[:1200], [y[:1200] for y in y5], list("ABC"), "C", ref=1.0, ylim=(-0.5, 2.5))
# Q6: IMC lambda 2, 0.5, 1
K, tau = 2.0, 3.0; Gp1 = K / (tau * s + 1); ti = np.linspace(0, 10, 500)
y6 = [ct.step_response(ct.feedback(PI(tau / (K * l), tau) * Gp1, 1), ti).outputs for l in (2, 0.5, 1)]
panel("q6", ti, y6, list("ABC"), "C", ref=1.0)
