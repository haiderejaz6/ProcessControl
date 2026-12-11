"""Plots for PSE-823 Worksheet 12 v2 (Cecil Smith Sec. 8.3 reactor example, same code as the Lec 12 explainer)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

plt.rcParams.update({"font.size": 9, "axes.linewidth": 0.7, "lines.linewidth": 1.6})
STY = ["-", "--", "-.", ":"]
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
f, ax = fig("q1"); ax.plot(tk, c, "k.-", label="T rise, step of $-20$ lb/min")
ax.axhline(4.5, color="gray", ls=":", lw=0.7); ax.set_xlabel("t (min)"); ax.set_ylabel("T rise (F)"); done(f, ax, "q1")
# Q2 superposition
k = np.arange(10)
a = 150 + 40 * s_at(s15, k); b = 150 - 40 * s_at(s15, k - 2); C = a + b - 150
print("C(3)", C[3])
f, ax = fig("q2")
ax.plot(15 * k, a, "--", color="k", label="+40 at k=0"); ax.plot(15 * k, b, ":", color="k", label="$-$40 at k=2")
ax.plot(15 * k, C, "k-", label="pulse"); ax.axhline(150, color="gray", lw=0.5); ax.set_xlabel("t (min)"); ax.set_ylabel("T (F)")
done(f, ax, "q2")
# Q3 square DMC
Ksq = np.linalg.inv(dyn(s15, 4, 4))[0]; Kq = mg(s15, 4, 2)
Tsq, Msq = run(Ksq, s15, s15, 4); Tq, Mq = run(Kq, s15, s15, 4)
print("square flows", (108.8 + Msq).round(1)[:6], "T", (150 + Tsq).round(1)[:4]); print("QDMC flows", (108.8 + Mq).round(1)[:6])
f, ax = fig("q3"); ax.step(tk, 108.8 + Msq, "k-", where="post", label="coolant flow"); ax.axhline(108.8, color="gray", ls=":", lw=0.7)
ax.set_xlabel("t (min)"); ax.set_ylabel("F (lb/min)"); done(f, ax, "q3")
# Q6 k sweep
(Kf, tauf, thf), _ = curve_fit(lambda t, K, tau, th: K * (1 - np.exp(-np.clip(t - th, 0, None) / tau)), tk, s15, p0=[-0.2, 50, 1])
s1 = Kf * (1 - np.exp(-np.clip(np.arange(400.0) - thf, 0, None) / tauf))
print("fit", Kf, tauf, thf)
f, ax = fig("q6", 3.5, 2.2)
for st, kk, lab in zip(STY, (0.5, 0.05, 0.17), "ABC"):
    T, M = run(mg(s1, 60, 2, kk), s1, s1, 60, n=100); F = 108.8 + M
    print(lab, kk, "first", round(M[0], 1), "min", round(F.min(), 1), "final", round(F[-1], 1))
    ax.plot(np.arange(100), F, st, color="k", label=lab)
ax.axhline(108.8, color="gray", ls=":", lw=0.7); ax.set_xlabel("t (min)"); ax.set_ylabel("F (lb/min)"); done(f, ax, "q6")
A = dyn(s15, 4, 2); K = np.linalg.solve(A.T @ A, A.T)
e = np.array([5, 4, 3, 2.0]); print("Q4 moves", K @ e, "final", 5 / s15[13])
A1 = dyn(s15, 3, 1); print("Q8", float(np.linalg.solve(A1.T @ A1, A1.T @ np.full(3, 5.0))))
print("Q7", 150 + 30 * s15[3] - 10 * s15[2])
