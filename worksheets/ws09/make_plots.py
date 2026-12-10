"""Plots for PSE-823 Worksheet 9, drawn with python-control (same model as the Lec 9 explainer).

    python make_plots.py     # writes plots/*.pdf and prints the numbers used in the key
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import control as ct

tau, A = 5.0, 1 / 14
G = ct.tf(1, [tau, 1])
s = ct.tf("s")
PI = lambda Kc, tI: Kc * (1 + 1 / (tI * s))
t = np.linspace(0, 25, 1001)
plt.rcParams.update({"font.size": 9, "axes.linewidth": 0.7, "lines.linewidth": 1.6})
STY = ["-", "--", "-."]


def step(sys, T=t, k=5.0):
    r = ct.step_response(k * sys, T)
    return np.asarray(r.time, float), np.asarray(np.ravel(r.outputs), float)


def base(figsize=(3.4, 2.1)):
    f, ax = plt.subplots(figsize=figsize)
    ax.grid(True, lw=0.3, alpha=0.6)
    ax.set_xlabel("t (min)")
    ax.set_ylabel("T' (°C)")
    return f, ax


def tag(ax, x, y, text):
    ax.text(x, y, text, fontsize=10, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="circle,pad=0.15", fc="white", ec="black", lw=0.7))


def save(f, name):
    f.tight_layout(pad=0.4)
    f.savefig(f"plots/{name}.pdf")
    plt.close(f)


# Q2: servo vs regulator, same P loop Kc = 20 (two panels)
Kc = 20
for name, kind in (("q2a", "servo"), ("q2b", "reg")):
    f, ax = base((2.6, 1.9))
    if kind == "servo":
        tt, y = step(ct.feedback(Kc * A * G))
        ax.step([0, 25], [5, 5], where="post", color="gray", ls=":", lw=1.4)
        ax.text(14, 5.25, "target T'_R", fontsize=8, color="gray")
        ax.set_ylim(-0.3, 6.2)
    else:
        tt, y = step(ct.feedback(G, Kc * A))
        ax.axhline(0, color="gray", ls=":", lw=1.4)
        ax.text(14, 0.2, "target = 0", fontsize=8, color="gray")
        ax.set_ylim(-0.3, 6.2)
    ax.plot(tt, y, "k")
    ax.set_title("(a)" if kind == "servo" else "(b)", fontsize=9, loc="left")
    save(f, name)
    print(name, "final", round(y[-1], 2))

# Q3: P servo, three Kc values, labels shuffled
f, ax = base()
shuffle = {"A": 20, "B": 100, "C": 5}
for (lab, Kc), ls in zip(shuffle.items(), STY):
    tt, y = step(ct.feedback(Kc * A * G))
    ax.plot(tt, y, "k", ls=ls)
    tag(ax, 18 + {"A": 0, "B": 0, "C": 0}[lab], y[-1] + 0.45, lab)
    print("q3", lab, "Kc", Kc, "final", round(y[-1], 2), "offset", round(5 - y[-1], 2))
ax.axhline(5, color="gray", ls=":", lw=1.2)
ax.set_ylim(0, 6)
save(f, "q3")

# Q4: offset versus Kc (regulator, step 5)
f, ax = base((3.4, 2.1))
Kcs = np.linspace(0, 100, 401)
ax.plot(Kcs, -5 / (1 + Kcs * A), "k")
ax.set_xlabel("$K_c$")
ax.set_ylabel("offset (°C)")
ax.set_ylim(-5.3, 0.3)
ax.set_xticks(range(0, 101, 10)), ax.set_yticks(range(-5, 1))
ax.tick_params(labelsize=7)
save(f, "q4")
print("q4 offset at Kc=20", round(-5 / (1 + 20 * A), 2))

# Q5: load step, three controllers, labels shuffled
f, ax = base()
none = step(G)
Pc = step(ct.feedback(G, 20 * A))
PIc = step(ct.feedback(G, PI(20, 2) * A))
for (lab, d), ls in zip((("1", Pc), ("2", none), ("3", PIc)), STY):
    ax.plot(d[0], d[1], "k", ls=ls)
tag(ax, 21.5, Pc[1][-1] + 0.5, "1")
tag(ax, 21.5, none[1][-1] - 0.5, "2")
i = np.argmax(PIc[1])
tag(ax, PIc[0][i] + 2.2, PIc[1][i] + 0.1, "3")
ax.axhline(0, color="gray", ls=":", lw=1.2)
ax.set_ylim(-0.4, 5.6)
save(f, "q5")
print("q5 none", round(none[1][-1], 2), "P", round(Pc[1][-1], 2), "PI max", round(PIc[1].max(), 2), "final", round(PIc[1][-1], 3))

# Q6: three PI curves, Kc = 20, tau_I = 1, 3, 10, labels shuffled
f, ax = base()
cases = {"a": 10, "b": 1, "c": 3}
for (lab, tI), ls in zip(cases.items(), STY):
    tt, y = step(ct.feedback(G, PI(20, tI) * A))
    ax.plot(tt, y, "k", ls=ls)
    k = np.argmax(y)
    tag(ax, tt[k] + {"a": 4.0, "b": 1.8, "c": 3.0}[lab], y[k] + {"a": 0.1, "b": 0.12, "c": 0.0}[lab], lab)
    print("q6", lab, "tauI", tI, "peak", round(y.max(), 2), "min", round(y.min(), 2))
ax.axhline(0, color="gray", ls=":", lw=1.2)
ax.set_ylim(-0.9, 2.4)
save(f, "q6")

# Q7: servo, P vs PI at Kc = 20
f, ax = base()
Pc = step(ct.feedback(20 * A * G))
PIc = step(ct.feedback(PI(20, 2) * A * G))
ax.plot(*Pc, "k", ls="--")
ax.plot(*PIc, "k", ls="-")
ax.axhline(5, color="gray", ls=":", lw=1.2)
k = np.argmax(PIc[1])
tag(ax, PIc[0][k] + 3.3, PIc[1][k] + 0.2, "1")
tag(ax, 20, Pc[1][-1] - 0.7, "2")
ax.set_ylim(0, 6.6)
save(f, "q7")
print("q7 P plateau", round(Pc[1][-1], 2), "PI peak", round(PIc[1].max(), 2))

# Q8: true T' versus sensor reading, P control, Kc = 100, tau_m = 1
tm = 1.0
H = ct.tf(1, [tm, 1])
tt = np.linspace(0, 15, 800)
true = ct.step_response(5 * ct.feedback(100 * A * G, H), tt)
y = np.asarray(np.ravel(true.outputs), float)
meas = np.asarray(np.ravel(ct.forced_response(H, T=tt, U=y).outputs), float)
f, ax = base()
ax.plot(tt, y, "k", ls="-")
ax.plot(tt, meas, "k", ls="--")
ax.axhline(5, color="gray", ls=":", lw=1.2)
ax.set_xlabel("t (min)")
kt, km = np.argmax(y), np.argmax(meas)
tag(ax, tt[kt] - 0.9, y[kt] + 0.1, "a")
tag(ax, tt[km] + 1.0, meas[km] + 0.05, "b")
ax.set_ylim(0, max(y.max(), meas.max()) * 1.18)
save(f, "q8")
print("q8 true peak", round(y.max(), 2), "at", round(tt[kt], 2), "sensor peak", round(meas.max(), 2), "at", round(tt[km], 2), "final", round(y[-1], 2))
