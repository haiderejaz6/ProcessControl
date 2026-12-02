#!/usr/bin/env python3
"""Build the Python companion for the rest of Lec 9.

Session 2 of the final five: the stirred-tank heater under P and PI
control for load and set-point changes, and the effect of measurement lag
(Coughanowr Sec. 12.2-12.5, Ex. 12.2-12.5). This is Homework 7 of the
CHE-323 notes, done in Python instead of Simulink.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

NB = "PSE-823_Lec-09_PI-Control-and-Measurement-Lag.ipynb"
d = Deck()

d.title("Lec 9 in Python",
        "Load Changes, PI Control and Measurement Lag",
        "Coughanowr & LeBlanc, Sec. 12.2-12.5")

d.slide("""
## Agenda

**Part A** -- P control for a load change: the regulator problem
(Ex. 12.2)

**Part B** -- PI control for a load change: sweeping $K_c$ and $\\tau_I$
(Ex. 12.3)

**Part C** -- PI control for a set-point change: offset disappears
(Ex. 12.4)

**Part D** -- Measurement lag: when the thermocouple is slow (Ex. 12.5)
""")
d.notes("""
Same tank as last session, so the model cell is a callback: tau = 5 min,
A = 1/14 C/kW, H = 1 unless stated. Every Part is one sweep. The five
bullets of Homework 7 in the Lec 9 notes map onto Parts A to D.
""")

d.setup(["Imports and the stirred-tank heater from last session",
         "Run once; every later cell reuses `s`, `tau`, `A`, `G_tank`, `t`"],
        """
import numpy as np                 # arrays
import matplotlib.pyplot as plt    # plots
import control as ct               # transfer functions
plt.rcParams.update({"font.size": 15})

s = ct.tf("s")                     # Laplace variable
tau, A = 5.0, 1 / 14               # tank lag (min), heater gain (C/kW)
G_tank = 1 / (tau*s + 1)           # the tank block
t = np.linspace(0, 25, 1001)       # time grid, min
""")

d.code("A helper used all session -- `plot_sweep`", [
    "Every Part draws several curves on one figure",
    "This function does the plotting so each sweep cell stays short",
    "Read it once; afterwards treat it as a Scope block",
], """
def plot_sweep(curves, ylabel, ref=None):
    # curves: list of (label, y-array) pairs, all on the grid t
    fig, ax = plt.subplots(figsize=(7, 5.25))
    for label, y in curves:
        ax.plot(t, y, label=label)            # one line per case
    if ref is not None:
        ax.axhline(ref, ls="--", color="k")   # set point or zero
    ax.set_xlabel("t (min)"); ax.set_ylabel(ylabel)
    ax.legend(); ax.grid(True); plt.show()
""", """
`curves` is a list of pairs; the loop draws each one with its label. `ref`
draws the dashed reference line (5 C for a set point, 0 for a load).
Nothing is simulated here; this only saves repeating six plotting lines in
every Part.
""")

# ===================================================================== A
d.part("A", "P Control for a Load Change",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.2, Ex. 12.2", "coughanowr-ch12")

d.sub("""
### The regulator problem (Lec 9 notes p. 6-8)

- Set point fixed: $T_R' = 0$. Inlet temperature rises 5 C: $T_i' = 5/s$
- We want $T'(\\infty) = 0$
- $\\dfrac{T'}{T_i'} = \\dfrac{1/(\\tau s+1)}{1 + K_cA/(\\tau s+1)}$:
  forward path is the tank only, the loop is $K_cA \\cdot G_{tank}$
- In python-control: `ct.feedback(G_tank, Kc*A)` -- forward block, then
  the rest of the loop
""")

d.code("Code A1 -- sweep Kc for a 5 C inlet disturbance", [
    "$K_c = 0$ is the no-control case, for comparison",
    "Note the change from last session: the tank is now the forward path",
], """
Kc_values = [0, 5, 10, 20, 100]            # 0 = no control
curves = []
for Kc in Kc_values:
    load_loop = ct.feedback(G_tank, Kc*A)  # T'/T_i' = G/(1 + KcA G)
    y = 5 * ct.step_response(load_loop, t).outputs   # 5 C step in T_i
    curves.append((f"Kc = {Kc}", y))
plot_sweep(curves, "T' (C)", ref=0)
""", """
`ct.feedback(sys1, sys2)` returns sys1/(1 + sys1*sys2): here
G_tank/(1 + KcA G_tank), the regulator transfer function. Kc = 0 gives the
open tank: T' rises to the full 5 C. Kc = 100 holds it to about 0.6 C.
Same shape as the textbook's Fig. 12-8.
""")

d.code("Code A2 -- offset for each gain", [
    "Regulator offset $= 0 - T'(\\infty) = -5/(1 + K_cA)$",
], """
for Kc in Kc_values:
    load_loop = ct.feedback(G_tank, Kc*A)
    T_inf = 5 * ct.dcgain(load_loop)          # final temperature
    print(f"Kc = {Kc:3d}:  T'(inf) = {T_inf:5.3f} C,"
          f"  offset = {-T_inf:6.3f} C")
""", """
Output: Kc 0: 5.000 / -5.000; 5: 3.684 / -3.684; 10: 2.917 / -2.917;
20: 2.059 / -2.059; 100: 0.614 / -0.614. These are the same magnitudes as
the servo offsets in session 1, with the sign reversed: both come from
1/(1 + KcA).
""", predict=True)

d.your_turn(3, """
1. For $K_c = 20$, what fraction of the 5 C disturbance still reaches
   the tank at steady state?
2. Without running it: what does `ct.feedback(G_tank, 0)` return?
""", """
1. 1/(1 + 20/14) = 0.41, i.e. 41 percent (2.06 C of the 5 C).
2. G_tank itself: with no loop, G/(1 + 0) = G. This is why Kc = 0 is the
   no-control curve.
""")

d.check("cold-call", """
Servo offset (session 1) and regulator offset (Part A) for the same $K_c$:
same size, or different? Why?
""", """
Same size, opposite sign. Both closed-loop transfer functions have the
denominator tau s + 1 + KcA; the final values are KcA/(1 + KcA) and
1/(1 + KcA), and 1 - KcA/(1 + KcA) = 1/(1 + KcA).
""")

# ===================================================================== B
d.part("B", "PI Control for a Load Change",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.3, Ex. 12.3", "coughanowr-ch12")

d.sub("""
### Adding integral action (Lec 9 notes p. 9-11)

- $G_c = K_c\\left(1 + \\dfrac{1}{\\tau_I s}\\right)$
- The closed loop becomes **second order**:
  $\\dfrac{T'}{T_i'} = \\dfrac{A_2 s}{\\tau_1^2s^2 + 2\\zeta\\tau_1s + 1}$
- $\\tau_1 = \\sqrt{\\dfrac{\\tau\\tau_I}{K_cA}}$,
  $\\;\\zeta = \\dfrac12\\sqrt{\\dfrac{\\tau_I}{\\tau}}\\,
  \\dfrac{1 + K_cA}{\\sqrt{K_cA}}$
- The $s$ in the numerator: final value **zero**, no offset
""")

d.code("Code B1 -- the PI controller as a block", [
    "Build $G_c$ exactly as written: $K_c(1 + 1/(\\tau_I s))$",
    "Check the closed loop is second order with $s$ on top",
], """
def PI(Kc, tauI):
    return Kc * (1 + 1 / (tauI * s))       # PI controller block

Kc, tauI = 20, 2.0                          # Ex. 12.3(b) base case
load_loop = ct.feedback(G_tank, PI(Kc, tauI) * A)
print(ct.minreal(load_loop, verbose=False)) # cancel common factors
print("final value:", ct.dcgain(load_loop)) # zero: no offset
""", """
`PI` returns a transfer function, so it drops into feedback() like any
block. `minreal` cancels a common factor so the result reads
0.2 s/(s^2 + 0.4857 s + 0.1429). The s on top is the integral mode at
work. dcgain is 0.0: the integral
mode has removed the offset.
""")

d.code("Code B2 -- predict zeta before plotting", [
    "The formula from the notes, for both sweeps of Ex. 12.3",
    "Which settings will oscillate the most?",
], """
def zeta(Kc, tauI):
    KA = Kc * A                                   # loop gain
    return 0.5 * np.sqrt(tauI / tau) * (1 + KA) / np.sqrt(KA)

for Kc in [5, 10, 20, 100]:                       # part (a): tauI = 2
    print(f"tauI = 2,  Kc = {Kc:3d}: zeta = {zeta(Kc, 2):.2f}")
for tauI in [1, 2, 5, 10]:                        # part (b): Kc = 20
    print(f"Kc = 20, tauI = {tauI:2d}: zeta = {zeta(20, tauI):.2f}")
""", """
Output, part (a): 0.72, 0.64, 0.64, 0.96 (Kc 5, 10, 20, 100). Part (b):
0.45, 0.64, 1.02, 1.44 (tauI 1, 2, 5, 10). Check against minreal in B1:
s^2 + 0.4857 s + 0.1429 gives zeta = 0.4857/(2 sqrt(0.1429)) = 0.64.
Prediction: tauI = 1 oscillates most; tauI = 5 and 10 do not oscillate.
""", predict=True)

d.code("Code B3 -- Ex. 12.3(a): sweep Kc, tauI = 2 min", [
    "Same loop as A1, with `PI(Kc, 2)` in place of `Kc`",
], """
curves = []
for Kc in [5, 10, 20, 100]:
    loop = ct.feedback(G_tank, PI(Kc, 2.0) * A)
    y = 5 * ct.step_response(loop, t).outputs     # 5 C load step
    curves.append((f"Kc = {Kc}", y))
plot_sweep(curves, "T' (C)", ref=0)
""", """
Every curve rises, peaks and returns to zero. Peaks: 2.39, 1.80, 1.27,
0.45 C for Kc 5, 10, 20, 100. Larger Kc: smaller peak and faster return.
Compare with Part A: there the curves stayed up (offset); here they all
come back.
""")

d.code("Code B4 -- Ex. 12.3(b): sweep tauI, Kc = 20", [
    "Now hold $K_c$ and vary the integral time",
], """
curves = []
for tauI in [1, 2, 5, 10]:
    loop = ct.feedback(G_tank, PI(20, tauI) * A)
    y = 5 * ct.step_response(loop, t).outputs
    curves.append((f"tauI = {tauI} min", y))
plot_sweep(curves, "T' (C)", ref=0)
""", """
Small tauI (strong integral action): smaller peak (1.07 C), quick return,
and an undershoot to -0.22 C (zeta = 0.45). Large tauI: bigger peak
(1.68 C at tauI = 10) and the deviation lingers; at 25 min tauI = 10 is
still 0.5 C away. Max deviation and oscillation trade against each
other, exactly the second row of the table that follows.
""")

d.sub("""
### The summary table (Lec 9 notes p. 11), now seen

| Change | $\\zeta$ | Max deviation | Oscillation |
|---|---|---|---|
| $K_c \\uparrow$ ($\\tau_I$ fixed) | up | down | down |
| $\\tau_I \\downarrow$ ($K_c$ fixed) | down | down | up |

PI: **no offset** for a load step.
""")

d.your_turn(4, """
Using the `zeta` formula, with $K_c = 20$ ($K_cA = 1.43$):

1. Find $\\tau_I$ for $\\zeta = 0.5$.
2. Which line of Code B4 do you change to show it?
""", """
1. zeta = 0.5 sqrt(tauI/5) (2.43/1.195) = 1.016 sqrt(tauI/5). Setting
   this to 0.5: sqrt(tauI/5) = 0.492, so tauI = 5 x 0.242 = 1.21 min.
2. The list: `for tauI in [1.21]:` (or add 1.21 to the list).
""")

d.check("poll", """
Your PI loop is too oscillatory after a load step. Do you (a) increase
$\\tau_I$, (b) decrease $\\tau_I$, or (c) decrease $K_c$?
""", """
(a): larger tauI raises zeta. (c) does not help here: zeta is
proportional to (1 + KcA)/sqrt(KcA), which is smallest at KcA = 1
(Kc = 14), so lowering Kc from 20 toward 14 makes it slightly worse, and
it raises the maximum deviation.
""")

# ===================================================================== C
d.part("C", "PI Control for a Set-Point Change",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.4, Ex. 12.4", "coughanowr-ch12")

d.sub("""
### The servo problem with PI (Lec 9 notes p. 13-17)

- $\\dfrac{T'}{T_R'} = \\dfrac{\\tau_I s + 1}{\\tau_1^2 s^2 + 2\\zeta\\tau_1 s + 1}$,
  same $\\tau_1$ and $\\zeta$ as Part B
- Final value for a unit step: $1$. **Offset $= 1 - 1 = 0$**
- The $(\\tau_I s + 1)$ zero gives extra overshoot compared with Part B
- Ex. 12.4: 5 C set-point step, same two sweeps
""")

d.code("Code C1 -- Ex. 12.4(a): sweep Kc, tauI = 2", [
    "Back to the servo form: `ct.feedback(Gc*A*G_tank, 1)`",
], """
curves = []
for Kc in [5, 10, 20, 100]:
    loop = ct.feedback(PI(Kc, 2.0) * A * G_tank, 1)   # T'/T'_R
    y = 5 * ct.step_response(loop, t).outputs         # 5 C step
    curves.append((f"Kc = {Kc}", y))
plot_sweep(curves, "T' (C)", ref=5)
""", """
All curves head for the dashed 5 C line: no offset, unlike session 1's
Kc sweep. Peaks are modest (5.2 to 5.6 C). Kc = 5 is slow and is still
settling at 25 min; Kc = 100 is almost a fast first-order rise. Matches
the left plot on p. 17 of the notes.
""")

d.code("Code C2 -- Ex. 12.4(b): sweep tauI, Kc = 20", [
    "Same loop, integral time varied",
], """
curves = []
for tauI in [1, 2, 5, 10]:
    loop = ct.feedback(PI(20, tauI) * A * G_tank, 1)
    y = 5 * ct.step_response(loop, t).outputs
    curves.append((f"tauI = {tauI} min", y))
plot_sweep(curves, "T' (C)", ref=5)
""", """
Small tauI overshoots most (tauI = 1 reaches 6.2 C); large tauI rises
quickly to the P-only level and then creeps up as the integral catches
up (tauI = 10 is still at 4.7 C after 25 min). Every curve ends at 5 C.
""")

d.code("Code C3 -- P versus PI, side by side", [
    "Kc = 20 with and without the integral mode",
    "The single picture that explains why PI is the default controller",
], """
P_loop = ct.feedback(20 * A * G_tank, 1)            # session 1
PI_loop = ct.feedback(PI(20, 2.0) * A * G_tank, 1)  # this session
plot_sweep([("P,  Kc = 20", 5 * ct.step_response(P_loop, t).outputs),
            ("PI, Kc = 20, tauI = 2",
             5 * ct.step_response(PI_loop, t).outputs)],
           "T' (C)", ref=5)
""", """
P alone settles at 2.94 C (offset 2.06 C). PI with the same Kc overshoots
slightly and then sits on 5 C. The integral keeps pushing as long as any
error remains.
""")

d.your_turn(3, """
Look at Code C1. Without running anything:

1. What will `ct.dcgain(loop)` print for every $K_c$ in the list?
2. What would it print if the line used `Kc` instead of `PI(Kc, 2.0)`?
""", """
1. 1.0 for all of them (no offset with integral action).
2. KcA/(1 + KcA): 0.263, 0.417, 0.588, 0.877.
""")

d.check("think-pair-share", """
Integral action removes offset for **both** a load step and a set-point
step. Why does the set-point response overshoot more than the load
response for the same $K_c$, $\\tau_I$?
""", """
Same denominator, different numerator. The servo transfer function has the
zero (tauI s + 1), which adds a derivative-like kick at the start; the
load transfer function has tauI s/K_cA, which starts at zero. Same poles,
so the same zeta and decay; the zero changes the overshoot.
""")

# ===================================================================== D
d.part("D", "Measurement Lag",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.5, Ex. 12.5", "coughanowr-ch12")

d.sub("""
### A slow thermocouple (Lec 9 notes p. 18-20)

- The measured temperature lags the true one:
  $H = \\dfrac{1}{\\tau_m s + 1}$
- The controller acts on **old** information
- $\\dfrac{T'}{T_R'} = \\dfrac{G}{1 + GH}$, now with $H \\ne 1$:
  `ct.feedback(G, H)`
- P only: second order,
  $\\zeta_2 = \\dfrac{\\tau + \\tau_m}{2\\sqrt{\\tau\\tau_m(1+K_cA)}}$
""")

d.code("Code D1 -- P control with measurement lag", [
    "Kc = 20, P only; sweep the thermocouple lag",
    "`tau_m = 0` is the ideal sensor from session 1",
], """
curves = []
for tau_m in [0, 0.33, 1, 2, 5]:                  # sensor lag, min
    H = 1 / (tau_m*s + 1)                         # measuring element
    loop = ct.feedback(20 * A * G_tank, H)        # G/(1 + G H)
    y = 5 * ct.step_response(loop, t).outputs
    curves.append((f"tau_m = {tau_m}", y))
plot_sweep(curves, "T' (C)", ref=5)
""", """
tau_m = 0 makes H = 1 (the session 1 response). As tau_m grows the
response overshoots more: zeta_2 drops from 1.33 (tau_m = 0.33) to 0.64
(tau_m = 5), and the peak rises from 2.94 to 3.89 C. All settle at the
same 2.94 C: the lag changes dynamics, not
the steady state, because H(0) = 1.
""")

d.code("Code D2 -- Ex. 12.5: PI with measurement lag", [
    "Kc = 20, tauI = 2: the good settings from Part C",
    "Sweep the sensor lag again",
], """
t_long = np.linspace(0, 50, 2001)                 # longer window
fig, ax = plt.subplots(figsize=(7, 5.25))
for tau_m in [0.33, 1, 2, 5]:
    H = 1 / (tau_m*s + 1)
    loop = ct.feedback(PI(20, 2.0) * A * G_tank, H)
    y = 5 * ct.step_response(loop, t_long).outputs
    ax.plot(t_long, y, label=f"tau_m = {tau_m}")
ax.axhline(5, ls="--", color="k"); ax.set_xlabel("t (min)")
ax.set_ylabel("T' (C)"); ax.legend(); ax.grid(True); plt.show()
""", """
Same plot as the Simulink scope on p. 20 of the notes. tau_m = 0.33: barely
any change. tau_m = 5: large, slow oscillation, peaking near 11 C on a 5 C
step. With PI the loop is third order and a slow sensor drives it toward
instability: the bridge to Lec 10.
""")

d.code("Code D3 -- true temperature versus what the sensor shows", [
    "For tau_m = 5: compare $T'$ with the measured signal $B = HT'$",
    "This is what the operator sees on the screen",
], """
H = 1 / (5*s + 1)                                    # slow sensor
loop = ct.feedback(PI(20, 2.0) * A * G_tank, H)      # T'/T'_R
T_true = 5 * ct.step_response(loop, t_long).outputs
B_meas = 5 * ct.step_response(loop * H, t_long).outputs  # B = H T'
fig, ax = plt.subplots(figsize=(7, 5.25))
ax.plot(t_long, T_true, label="true T'")
ax.plot(t_long, B_meas, label="measured B")
ax.axhline(5, ls="--", color="k"); ax.set_xlabel("t (min)")
ax.legend(); ax.grid(True); plt.show()
""", """
`loop * H` puts the sensor block after the closed loop, giving B/T_R. The
measured curve is smaller and later than the true one: the true peak
(about 11 C) is never shown to the controller or the operator. This is why
sensor dynamics matter.
""")

d.your_turn(4, """
P control, $K_c = 20$, $\\tau = 5$, $\\tau_m = 1$:

1. Compute $\\zeta_2$ from the formula on the Part D slide.
2. Will the response overshoot? Check against the Code D1 plot.
""", """
1. 1 + KcA = 2.43; tau tau_m (1 + KcA) = 12.14; sqrt = 3.485;
   zeta_2 = 6/(2 x 3.485) = 0.86.
2. Yes, slightly (zeta_2 < 1): the tau_m = 1 curve peaks at 2.97 C,
   about 1 percent above its final 2.94 C.
""")

d.check("cold-call", """
Measurement lag did **not** change the final value of the P-only
response. Which property of $H = 1/(\\tau_m s + 1)$ guarantees that?
""", """
Its steady-state gain is 1 (H(0) = 1): at steady state the sensor reads
the true temperature, so the final-value theorem gives the same result
as H = 1. A sensor with a gain error would shift the final value.
""")

d.slide("""
## Wrap-up

- Regulator: `ct.feedback(G_tank, Kc*A)`; servo: `ct.feedback(G, 1)`
- P: offset $1/(1 + K_cA)$ for both; PI: no offset for either
- $K_c \\uparrow$ or $\\tau_I \\uparrow$ raise $\\zeta$; small $\\tau_I$
  oscillates
- A slow sensor makes the loop oscillate: same final value, worse ride

**Next:** when does a loop go **unstable**? (Lec 10, Stability)
""")

d.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), NB))
