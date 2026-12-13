"""Plots for PSE-823 Worksheet 11 v3 (same models as the merged Lec 11 explainer). Run: python make_plots.py
Q1 to Q6: Coughanowr Ch. 17. Q7 to Q11: Cecil Smith Sec. 8.3 reactor example."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import control as ct
from scipy.optimize import curve_fit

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


# ---- Q7 to Q11: reactor MPC example (from the old Worksheet 12) ----
c = np.array([0, 1.0, 1.9, 2.5, 3.0, 3.4, 3.7, 3.9, 4.1, 4.2, 4.3, 4.4, 4.4, 4.5]); s15 = c / -20
tk = 15 * np.arange(14)


def s_at(s, k):
    k = np.asarray(k)
    return np.where(k <= 0, 0.0, s[np.clip(k, 0, len(s) - 1)])


def dyn(s, R, L):
    return np.array([[float(s_at(s, i - j + 1)) for j in range(L)] for i in range(R)])


def mg(s, R, L, k=0.0):
    A = dyn(s, R, L)
    return np.linalg.solve(A.T @ A + k ** 2 * np.eye(L), A.T)[0]


def out(s, moves, i):
    return float(np.dot(moves, s_at(s, i - np.arange(len(moves))))) if moves else 0.0


def run(Kg, sm, sp, R, n=14, lo=-np.inf, sps=5.0):
    moves, T = [], []
    for i in range(n):
        y = out(sp, moves, i)
        bias = y - out(sm, moves, i)
        free = [out(sm, moves, i + j) + bias for j in range(1, R + 1)]
        d = float(Kg @ (sps - np.array(free)))
        moves.append(max(d, lo - sum(moves))); T.append(y)
    return np.array(T), np.cumsum(moves)


def fig(name, w=3.5, h=2.0):
    f, ax = plt.subplots(figsize=(w, h)); ax.grid(alpha=0.25); return f, ax


def done(f, ax, name):
    ax.legend(fontsize=7, frameon=False); f.tight_layout(pad=0.4); f.savefig(f"plots/{name}.pdf"); plt.close(f)


# Q1 step test
f, ax = fig("q7"); ax.plot(tk, c, "k.-", label="T rise, step of $-20$ lb/min")
ax.axhline(4.5, color="gray", ls=":", lw=0.7); ax.set_xlabel("t (min)"); ax.set_ylabel("T rise (F)"); done(f, ax, "q7")
# Q2 superposition
k = np.arange(10)
a = 150 + 40 * s_at(s15, k); b = 150 - 40 * s_at(s15, k - 2); C = a + b - 150
print("C(3)", C[3])
f, ax = fig("q8")
ax.plot(15 * k, a, "--", color="k", label="+40 at k=0"); ax.plot(15 * k, b, ":", color="k", label="$-$40 at k=2")
ax.plot(15 * k, C, "k-", label="pulse"); ax.axhline(150, color="gray", lw=0.5); ax.set_xlabel("t (min)"); ax.set_ylabel("T (F)")
done(f, ax, "q8")
# Q3 square DMC
Ksq = np.linalg.inv(dyn(s15, 4, 4))[0]; Kq = mg(s15, 4, 2)
Tsq, Msq = run(Ksq, s15, s15, 4); Tq, Mq = run(Kq, s15, s15, 4)
print("square flows", (108.8 + Msq).round(1)[:6], "T", (150 + Tsq).round(1)[:4]); print("QDMC flows", (108.8 + Mq).round(1)[:6])
f, ax = fig("q9"); ax.step(tk, 108.8 + Msq, "k-", where="post", label="coolant flow"); ax.axhline(108.8, color="gray", ls=":", lw=0.7)
ax.set_xlabel("t (min)"); ax.set_ylabel("F (lb/min)"); done(f, ax, "q9")
# Q6 k sweep
(Kf, tauf, thf), _ = curve_fit(lambda t, K, tau, th: K * (1 - np.exp(-np.clip(t - th, 0, None) / tau)), tk, s15, p0=[-0.2, 50, 1])
s1 = Kf * (1 - np.exp(-np.clip(np.arange(400.0) - thf, 0, None) / tauf))
print("fit", Kf, tauf, thf)
f, ax = fig("q11", 3.5, 2.2)
for st, kk, lab in zip(STY, (0.5, 0.05, 0.17), "ABC"):
    T, M = run(mg(s1, 60, 2, kk), s1, s1, 60, n=100); F = 108.8 + M
    print(lab, kk, "first", round(M[0], 1), "min", round(F.min(), 1), "final", round(F[-1], 1))
    ax.plot(np.arange(100), F, st, color="k", label=lab)
ax.axhline(108.8, color="gray", ls=":", lw=0.7); ax.set_xlabel("t (min)"); ax.set_ylabel("F (lb/min)"); done(f, ax, "q11")
A = dyn(s15, 4, 2); K = np.linalg.solve(A.T @ A, A.T)
e = np.array([5, 4, 3, 2.0]); print("Matrix row (old Q4) moves", K @ e, "final", 5 / s15[13])
A1 = dyn(s15, 3, 1); print("Q17", np.linalg.solve(A1.T @ A1, A1.T @ np.full(3, 5.0)).item())
print("Q16", 150 + 30 * s15[3] - 10 * s15[2])
