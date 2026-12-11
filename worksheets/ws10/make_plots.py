"""Plots for PSE-823 Worksheet 10 v2, drawn with python-control (same loop as the Lec 10 explainer).

    python make_plots.py     # writes plots/*.pdf and prints the numbers used in the key
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import control as ct

s = ct.tf("s")
G2 = 1 / ((s + 1) * (0.5 * s + 1))     # valve + process: two lags
H = 1 / (s / 3 + 1)                    # sensor lag
plt.rcParams.update({"font.size": 9, "axes.linewidth": 0.7, "lines.linewidth": 1.6})
STY = ["-", "--", "-.", ":"]


def save(f, name):
    f.tight_layout(pad=0.4)
    f.savefig(f"plots/{name}.pdf")
    plt.close(f)


def tag(ax, x, y, text):
    ax.text(x, y, text, fontsize=10, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="circle,pad=0.15", fc="white", ec="black", lw=0.7))


def loop(Gc):
    return ct.feedback(Gc * G2, H)


# ---- Q1: four pole maps (numbers) and four responses (letters), shuffled
poles = {1: [(-2, 0)], 2: [(-1, 3), (-1, -3)], 3: [(0, 2), (0, -2)], 4: [(0.5, 2), (0.5, -2)]}
resp = {"A": lambda t: np.exp(-t) * np.cos(3 * t), "B": lambda t: np.exp(0.5 * t) * np.cos(2 * t),
        "C": lambda t: np.exp(-2 * t), "D": lambda t: np.cos(2 * t)}
key_q1 = {1: "C", 2: "A", 3: "D", 4: "B"}
f, axs = plt.subplots(2, 4, figsize=(7.2, 2.0))
for k in range(4):
    ax = axs[0, k]
    for re, im in poles[k + 1]:
        ax.plot(re, im, "kx", ms=8, mew=2)
    ax.axhline(0, color="gray", lw=0.7); ax.axvline(0, color="gray", lw=0.7)
    ax.set_xlim(-3, 1.5); ax.set_ylim(-3.5, 3.5); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"pole map {k + 1}", fontsize=9)
    ax.set_xlabel("Re", fontsize=8, labelpad=1); ax.set_ylabel("Im", fontsize=8, labelpad=1)
tt = np.linspace(0, 5, 400)
for k, name in enumerate("ABCD"):
    ax = axs[1, k]
    ax.plot(tt, np.clip(resp[name](tt), -3, 3), "k")
    ax.axhline(0, color="gray", lw=0.6); ax.set_ylim(-3, 3)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel("t", fontsize=8, labelpad=1)
    ax.set_title(f"response {name}", fontsize=9)
save(f, "q1")

# ---- Q4: Kc sweep, shuffled labels. Curves are Kc = 3, 6, 10, 12.
t = np.linspace(0, 12, 2400)
order = {"A": 12, "B": 3, "C": 10, "D": 6}      # letter -> Kc (the key)
f, ax = plt.subplots(figsize=(3.7, 2.0))
for (name, Kc), st in zip(order.items(), STY):
    y = ct.step_response(loop(Kc + 0 * s), t).outputs
    ax.plot(t, np.clip(y, -1.2, 3.2), st, color="k", label=name)
ax.axhline(1, color="gray", ls=":", lw=1.0)
ax.set_xlim(0, 8); ax.set_ylim(-1.2, 3.2)
ax.set_xticks(range(0, 9)); ax.grid(True, lw=0.3, alpha=0.6)
ax.set_xlabel("t"); ax.set_ylabel("C"); ax.legend(ncol=4, fontsize=8, loc="upper right")
save(f, "q4")
y10 = ct.step_response(loop(10 + 0 * s), t).outputs
pk = [t[i] for i in range(1, len(t) - 1) if y10[i] > y10[i - 1] and y10[i] >= y10[i + 1]]
print("Q4 Kc=10 peak times", np.round(pk[:4], 2), "period", round(float(np.mean(np.diff(pk[:5]))), 2),
      "theory", round(2 * np.pi / np.sqrt(11), 3))

# ---- Q5: P, PD, PI, PID, Kc = 3, shuffled letters
Kc, tI, tD = 3, 2.0, 0.4
D = tD * s / (0.1 * tD * s + 1)
ctrl = {"P": Kc + 0 * s, "PD": Kc * (1 + D), "PI": Kc * (1 + 1 / (tI * s)), "PID": Kc * (1 + 1 / (tI * s) + D)}
letters = {"A": "PI", "B": "P", "C": "PID", "D": "PD"}
t5 = np.linspace(0, 12, 2400)
f, ax = plt.subplots(figsize=(3.7, 1.5))
ys = {}
for (name, kind), st in zip(letters.items(), STY):
    y = ct.step_response(loop(ctrl[kind]), t5).outputs
    ys[kind] = y
    ax.plot(t5, y, st, color="k", label=name)
ax.axhline(1, color="gray", ls=":", lw=1.0)
ax.set_xlim(0, 12); ax.set_ylim(0, 1.5); ax.grid(True, lw=0.3, alpha=0.6)
ax.set_xlabel("t"); ax.set_ylabel("C"); ax.legend(ncol=4, fontsize=8, loc="upper right")
save(f, "q5")
for kind, y in ys.items():
    idx = np.where(abs(y - y[-1]) > 0.05 * abs(y[-1]))[0].max()
    print("Q5", kind, "final", round(float(y[-1]), 2), "peak", round(float(y.max()), 2), "ts5%", round(float(t5[idx]), 1))

# ---- Q6: ISE / IAE / ITAE bars for the four controllers (names visible)
crit = {}
for kind, y in ys.items():
    e = y[-1] - y
    crit[kind] = [np.trapezoid(e ** 2, t5), np.trapezoid(abs(e), t5), np.trapezoid(t5 * abs(e), t5)]
f, ax = plt.subplots(figsize=(3.9, 1.55))
w = 0.2
for k, (kind, v) in enumerate(crit.items()):
    ax.bar(np.arange(3) + (k - 1.5) * w, v, w, label=kind, color=["0.15", "0.4", "0.65", "0.88"][k], edgecolor="k", lw=0.5)
ax.set_xticks(range(3)); ax.set_xticklabels(["ISE", "IAE", "ITAE"])
ax.set_ylabel("value"); ax.legend(ncol=4, fontsize=8, loc="upper left"); ax.grid(True, axis="y", lw=0.3, alpha=0.6)
ax.set_ylim(0, 3.8)
save(f, "q6")
print("Q6", {k: np.round(v, 2).tolist() for k, v in crit.items()})

# ---- Q9: a recorder trace at sustained oscillation (Ku = 8, Pu = 4)
tt = np.linspace(0, 14, 700)
f, ax = plt.subplots(figsize=(3.7, 1.4))
ax.plot(tt, 0.5 * np.sin(2 * np.pi * (tt - 0.0) / 4.0) + 1.0, "k")
ax.axhline(1, color="gray", ls=":", lw=1.0)
ax.set_xlim(0, 14); ax.set_ylim(0, 2); ax.set_xticks(range(0, 15, 2)); ax.set_xticks(range(0, 15), minor=True)
ax.grid(True, which="both", lw=0.3, alpha=0.6)
ax.set_xlabel("t (min)"); ax.set_ylabel("C")
ax.text(13.8, 1.82, "Kc = 8, loop just oscillates", fontsize=8, ha="right")
save(f, "q9")

# ---- numbers for the key
print("Ex 13.3: roots at Kc=10", np.round(np.roots([1, 6, 11, 66]), 3), " Pu", round(2 * np.pi / np.sqrt(11), 3))
print("Ex 13.3 ZN PI: Kc", 0.45 * 10, "tI", round(2 * np.pi / np.sqrt(11) / 1.2, 2))
print("Part B Q7: char eq s^3+9s^2+23s+15+Kc -> Kcu", 9 * 23 - 15, "w", round(np.sqrt(23), 3),
      "Pu", round(2 * np.pi / np.sqrt(23), 3), "ZN PI", 0.45 * 192, round(2 * np.pi / np.sqrt(23) / 1.2, 2))
a = [1, 2, 3, 4, 5]
print("Part B Q8 roots", np.round(np.roots(a), 2), "RHP:", int(sum(np.roots(a).real > 0)))
