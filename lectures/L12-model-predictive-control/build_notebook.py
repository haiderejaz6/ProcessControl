#!/usr/bin/env python3
"""Build Lec 12: Model Predictive Control, taught through code.

Session 5 of the final five. Follows Cecil Smith Sec. 8.3 on the reactor
with a once-through jacket (Table 8.3): the finite step-response model,
superposition, the dynamic matrix and least-squares moves, then the
receding-horizon loop with sweeps of move suppression, number of moves,
constraints and model error. Plain NumPy, no optimization package, so
every step of the controller is visible.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

NB = "PSE-823_Lec-12_Model-Predictive-Control.ipynb"
d = Deck()

d.title("Lecture 12", "Model Predictive Control, Shown in Code",
        "Cecil Smith, Ch. 8, Sec. 8.3")

d.slide("""
## Agenda

**Part A** -- The model: a step test becomes a list of numbers
(Table 8.3)

**Part B** -- Predict, then choose the moves: the dynamic matrix

**Part C** -- The MPC loop: move suppression and number of moves

**Part D** -- The real world: constraints and a wrong model
""")
d.notes("""
No derivation on the board today beyond one matrix equation. The whole
controller is about 25 lines of NumPy spread over Parts B and C; the
class should be able to point at the line that does each of: predict,
compare with the set point, choose the moves, apply only the first one.
All numbers are Cecil's reactor (Table 8.3, Sec. 8.3).
""")

d.sub("""
### Why MPC? (Cecil Sec. 8.3)

- PID looks at the error **now**. MPC looks at the errors it **expects**
  over the next hour
- It needs a **model**: how the temperature responds to the cooling water
- Every sampling instant: predict, choose a plan of moves, apply only
  the **first** move, measure, repeat (the *receding horizon*)
- Industrial MPC (DMC, from Shell) is built on a **step-response**
  model. So is this lecture
""")

d.setup(["Imports: NumPy for everything, SciPy only to fit a curve"], """
import numpy as np                       # arrays and matrices
import matplotlib.pyplot as plt          # plots
from scipy.optimize import curve_fit     # fit the smooth model (Part C)
plt.rcParams.update({"font.size": 15})
""")

# ===================================================================== A
d.part("A", "The Model: a Step Test Becomes a List of Numbers",
       "Cecil Smith, Ch. 8, Sec. 8.3", "cecil-8.3")

d.sub("""
### The reactor with a once-through jacket (Fig. 8.21)

- Controlled variable: reactor temperature $C$, starts at 150 F
- Manipulated variable: cooling-water flow $M$, starts at 108.8 lb/min
- Step test: flow cut by 20 lb/min, temperature read every 15 min
- Step response per **+1** lb/min: $s(k) = c(k)/(-20)$
- Impulse response: $g(k) = s(k) - s(k-1)$
""")

d.code("Code A1 -- Table 8.3 as two arrays", [
    "The temperature changes from the step test, copied from the table",
    "Divide by the flow change to get the model $s(k)$",
], """
# change in reactor temperature (F) every 15 min after the flow cut
c_test = np.array([0, 1.0, 1.9, 2.5, 3.0, 3.4, 3.7, 3.9, 4.1, 4.2,
                   4.3, 4.4, 4.4, 4.5])
s15 = c_test / -20        # step response per +1 lb/min: s(0) ... s(13)
g15 = np.diff(s15)        # impulse response g(1) ... g(13)
print("s(k):", s15.round(3))
print("g(k):", g15.round(3))
print("process gain s(13) =", s15[-1], "F per lb/min")
""", """
s(k) is negative: more cooling water lowers the temperature. Output
matches the last columns of Table 8.3: s = 0, -0.05, -0.095, ... -0.225;
g = -0.05, -0.045, -0.03, ... The model is just these 14 numbers: no
transfer function, no differential equation.
""")

d.code("Code A2 -- the model, plotted", [
    "A stem plot: one value per sampling instant",
], """
k = np.arange(len(s15))                          # sample index 0..13
fig, ax = plt.subplots(figsize=(7, 5.25))
ax.stem(15 * k, s15)                             # time = 15 k min
ax.set_xlabel("time after the step (min)")
ax.set_ylabel("s(k), F per lb/min")
ax.grid(True); plt.show()
""", """
The response takes about 3 hours to line out (k = 13, 195 min). This is
typical: process plants are slow, which is why MPC can afford to solve
an optimization every sampling instant.
""")

d.sub("""
### Superposition: any input is a sum of steps

- Pulse test (Fig. 8.23): flow **+40** lb/min for 30 min, then back
- As steps: $+40$ at $k = 0$, $-40$ at $k = 2$
- $C(k) = 150 + 40\\,s(k) - 40\\,s(k-2)$
- With $s(k) = 0$ for $k \\le 0$ and $s(k) = s(13)$ for $k > 13$
""")

d.code("Code A3 -- `s_at` and the pulse response", [
    "`s_at(s, k)` returns $s(k)$ with the two rules on the slide",
    "Then the pulse is two lines of arithmetic",
], """
def s_at(s, k):
    # s(k): zero before the move, last value after the model ends
    k = np.asarray(k)
    return np.where(k <= 0, 0.0, s[np.clip(k, 0, len(s) - 1)])

k = np.arange(10)                                # 0 ... 9 (0-135 min)
C = 150 + 40 * s_at(s15, k) - 40 * s_at(s15, k - 2)
print(C.round(1))
""", """
`np.clip` keeps the index inside the array, which repeats s(13) for large
k; `np.where` sets s = 0 for k <= 0. Output: 150.0, 148.0, 146.2, 147.0,
147.8, 148.2, 148.6, ... The temperature drops while extra water flows, then
recovers towards 150. This is Table 8.4 / Fig. 8.24(b).
""", predict=True)

d.your_turn(3, """
Using $s(1) = -0.05$, $s(2) = -0.095$, $s(3) = -0.125$:

1. Compute $C(3)$ for the pulse by hand.
2. If the pulse were $+40$ for **45** min, which number in Code A3
   changes?
""", """
1. C(3) = 150 + 40(-0.125) - 40(-0.05) = 150 - 5.0 + 2.0 = 147.0 F.
2. The 2 in `k - 2` becomes 3 (45 min = 3 sampling instants).
""")

d.check("cold-call", """
The step test cut the flow by 20 lb/min. Why divide by $-20$ instead of
just using $c(k)$ as the model?
""", """
The model must be per unit change in the input (+1 lb/min). Dividing by
the actual change, with its sign, makes s(k) usable for any move size
and direction through superposition.
""")

# ===================================================================== B
d.part("B", "Predict, then Choose the Moves",
       "Cecil Smith, Ch. 8, Sec. 8.3", "cecil-8.3")

d.sub("""
### The dynamic matrix (Cecil, QDMC)

- $R$ future errors we care about (the **horizon**), $L$ future moves we
  may make
- Effect of the moves on the next $R$ outputs: $\\mathbf{x} = \\mathbf{A}\\,\\Delta\\mathbf{m}$
- Column $j$ of $\\mathbf{A}$ is the step response, shifted down by $j$
- We want $\\mathbf{A}\\,\\Delta\\mathbf{m} = \\hat{\\mathbf{e}}$ (the
  predicted errors). $R > L$: solve in the **least-squares** sense
""")

d.code("Code B1 -- build the dynamic matrix", [
    "Row $i$ = future sampling instant $i+1$; column $j$ = move $j$",
    "Entry: $s(i - j + 1)$, zero if the move has not happened yet",
], """
def dynamic_matrix(s, R, L):
    A = np.zeros((R, L))               # R rows (future), L columns
    for i in range(R):                 # future instant i + 1
        for j in range(L):             # move made at instant j
            A[i, j] = s_at(s, i - j + 1)
    return A

A = dynamic_matrix(s15, R=4, L=2)      # Cecil's small example
print(A)
""", """
Output: rows [-0.05, 0], [-0.095, -0.05], [-0.125, -0.095],
[-0.15, -0.125]. The first column is s(1) to s(4); the second is the same
response one step later, because the second move is made one sampling
instant later.
""")

d.sub("""
### Least squares: the best moves

- Minimize the sum of squared remaining errors
  $\\;\\Phi = \\lVert\\hat{\\mathbf{e}} - \\mathbf{A}\\Delta\\mathbf{m}\\rVert^2$
- Solution:
  $$\\Delta\\mathbf{m} = (\\mathbf{A}^T\\mathbf{A})^{-1}\\mathbf{A}^T\\,\\hat{\\mathbf{e}}$$
- The matrix in front of $\\hat{\\mathbf{e}}$ **is** the controller.
  It is computed once, offline
""")

d.code("Code B2 -- the controller matrix, and Cecil's numbers", [
    "`A.T @ A` is $\\mathbf{A}^T\\mathbf{A}$; `@` is matrix multiplication",
    "Compare with the matrix printed in Sec. 8.3",
], """
Kmat = np.linalg.inv(A.T @ A) @ A.T     # (A^T A)^-1 A^T, 2 x 4
print(Kmat.round(3))

e_hat = np.array([5.0, 5.0, 5.0, 5.0])  # set point +5 F, no moves yet
dm = Kmat @ e_hat                       # the two best moves
print("moves (lb/min):", dm.round(1))
print("what they achieve:", (A @ dm).round(2))
""", """
Kmat = [[-14.05, -8.39, -0.343, 3.617], [18.31, 9.09, -3.052, -9.316]],
exactly Cecil's matrix. Moves: -95.8 then +75.1 lb/min. Effect: 4.79,
5.35, 4.84, 4.98 F: close to 5 at all four instants, not exact, because
two moves cannot fix four errors.
""", predict=True)

d.your_turn(3, """
From the first row of `Kmat`:
$\\Delta m(i) = -14.05\\,\\hat e(1) - 8.39\\,\\hat e(2) - 0.343\\,\\hat e(3)
+ 3.617\\,\\hat e(4)$.

1. With all four errors $= 5$ F, compute $\\Delta m(i)$ by hand.
2. With errors $[1, 1, 1, 1]$, what is it? (No new arithmetic needed.)
""", """
1. 5 x (-14.05 - 8.39 - 0.343 + 3.617) = 5 x (-19.17) = -95.8 lb/min.
2. -19.17 lb/min: the controller is linear, so it scales with the error.
""")

d.check("poll", """
The first move is $-95.8$ lb/min from 108.8 lb/min. Is that a sensible
move for a real cooling-water valve? (a) yes (b) no
""", """
(b). It cuts the water to 13 lb/min to gain 5 F, a huge, aggressive move
because the model says the response is slow. Parts C and D show the two
fixes: move suppression and constraints.
""")

# ===================================================================== C
d.part("C", "The MPC Loop",
       "Cecil Smith, Ch. 8, Sec. 8.3", "cecil-8.3")

d.sub("""
### Sample every minute, not every 15

- Cecil smooths the noisy $s(k)$ by fitting a first-order-plus-dead-time
  curve, then reads $s(k)$ off it every 1 min
- $s(t) = K\\left(1 - e^{-(t-\\theta)/\\tau}\\right)$ for $t > \\theta$
- 1-min model: 400 values instead of 14
""")

d.code("Code C1 -- fit the smooth model, resample at 1 min", [
    "`curve_fit` finds $K$, $\\tau$, $\\theta$ that best match Table 8.3",
], """
def fopdt(t, K, tau, theta):
    # first-order-plus-dead-time step response
    return K * (1 - np.exp(-np.clip(t - theta, 0, None) / tau))

t15 = 15 * np.arange(len(s15))               # times of the data, min
(K, tau, theta), _ = curve_fit(fopdt, t15, s15, p0=[-0.2, 50, 1])
print(f"K = {K:.4f} F/(lb/min), tau = {tau:.1f} min, "
      f"theta = {theta:.2f} min")
s1 = fopdt(np.arange(400.0), K, tau, theta)  # model every 1 min
""", """
`p0` is the starting guess. Output: K = -0.2311, tau = 55.5 min,
theta = 1.31 min. Cecil notes that a second time constant is not needed.
`s1` is the model the controller uses from now on.
""")

d.code("Code C2 -- two building blocks of the controller", [
    "`move_gain`: first row of the least-squares solution, computed once",
    "`output`: superposition of all past moves at instant $i$",
    "`k` is move suppression, explained after the first run",
], """
def move_gain(s, R, L, k=0.0):
    A = dynamic_matrix(s, R, L)
    big = A.T @ A + k**2 * np.eye(L)          # k = 0: plain QDMC
    return np.linalg.solve(big, A.T)[0]       # we only use the 1st move

def output(s, moves, i):
    if not moves:
        return 0.0                            # nothing done yet
    ago = i - np.arange(len(moves))           # instants since each move
    return float(np.dot(moves, s_at(s, ago)))  # sum of shifted steps
""", """
`np.linalg.solve(big, A.T)` is (A^T A + k^2 I)^-1 A^T without forming an
inverse; `[0]` keeps the first row, because only the first move is ever
applied. `output` is Code A3 generalized: each past move times the step
response from the time it was made.
""")

d.code("Code C3 -- the receding-horizon loop", [
    "Six numbered steps, one line each, repeated every minute",
    "`s_model` is what the controller believes; `s_plant` is the reactor",
], """
def run_mpc(Kg, s_model, s_plant, R, n=150, lo=-np.inf):
    moves, temps = [], []
    for i in range(n):                         # every sampling instant
        c = output(s_plant, moves, i)          # 1. measure the plant
        bias = c - output(s_model, moves, i)   # 2. model error E_M
        free = [output(s_model, moves, i + j) + bias
                for j in range(1, R + 1)]      # 3. predict, no new move
        dm = Kg @ (5.0 - np.array(free))       # 4. best first move
        dm = max(dm, lo - sum(moves))          # 5. keep M above limit
        moves.append(dm); temps.append(c)      # 6. apply, next minute
    return np.array(temps), np.cumsum(moves)
""", """
This is the algorithm of Sec. 8.3 (Table 8.5). Step 2 is Cecil's model
error: the difference between measured and predicted temperature is added
to all predictions. Step 3 predicts the next R minutes assuming no further
moves. Step 4 applies the controller row to the predicted errors (set
point +5 F). Step 5 is a simple constraint (Part D). Returns the
temperature and flow changes.
""")

d.code("Code C4 -- a two-panel plot for temperature and flow", [
    "Top: reactor temperature. Bottom: cooling-water flow",
], """
def plot_mpc(runs):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 5.6), sharex=True)
    for label, temps, flow in runs:
        a1.plot(150 + temps, label=label)      # back to actual F
        a2.plot(108.8 + flow)                  # back to actual lb/min
    a1.axhline(155, ls="--", color="k"); a1.set_ylabel("T (F)")
    a2.set_ylabel("flow (lb/min)"); a2.set_xlabel("t (min)")
    a1.legend(fontsize=11); a1.grid(True); a2.grid(True); plt.show()
""", """
Adds the steady-state values back (150 F, 108.8 lb/min) so the axes read
in real units. `sharex=True` lines up the two time axes.
""")

d.code("Code C5 -- first run: R = 60, L = 2, no suppression", [
    "Horizon 60 min, two moves, perfect model",
    "Predict: what will the flow do?",
], """
Kg = move_gain(s1, R=60, L=2)                 # the controller row
temps, flow = run_mpc(Kg, s1, s1, R=60)       # model = plant
plot_mpc([("R = 60, L = 2, k = 0", temps, flow)])
print("lowest flow:", round(108.8 + flow.min(), 1), "lb/min")
""", """
The temperature jumps to 155 F almost at once. The flow goes to about
-1125 lb/min: a negative flow, physically impossible. With a perfect model
and no limits, MPC asks for whatever move gives the best prediction.
""")

d.sub("""
### Move suppression

- Penalize large moves as well as errors:
  $$\\Phi = \\lVert\\hat{\\mathbf{e}} - \\mathbf{A}\\Delta\\mathbf{m}\\rVert^2
  + k^2\\lVert\\Delta\\mathbf{m}\\rVert^2$$
- Solution: $\\Delta\\mathbf{m} = (\\mathbf{A}^T\\mathbf{A} + k^2\\mathbf{I})^{-1}
  \\mathbf{A}^T\\hat{\\mathbf{e}}$ -- the `k**2 * np.eye(L)` term in
  `move_gain`
- $k$ is the main **tuning knob** of the controller (Cecil uses 0.17)
""")

d.code("Code C6 -- sweep the move suppression k", [
    "Same horizon and moves; only `k` changes",
], """
runs = []
for k in [0.05, 0.17, 0.5]:
    Kg = move_gain(s1, R=60, L=2, k=k)
    temps, flow = run_mpc(Kg, s1, s1, R=60)
    runs.append((f"k = {k}", temps, flow))
plot_mpc(runs)
""", """
k = 0.05: first move about -68 lb/min, 155 F reached in about 34 min.
k = 0.17 (Cecil's Fig. 8.33): first move -26.5, gentle, about 90 min.
k = 0.5: slower still. All settle at 155 F with the flow 21.6 lb/min
lower (5/0.231): the steady state is fixed by the model gain, only the
path changes.
""")

d.code("Code C7 -- sweep the number of moves L", [
    "No suppression; L is the other way to calm the controller",
], """
runs = []
for L in [1, 2, 10]:
    Kg = move_gain(s1, R=60, L=L)
    temps, flow = run_mpc(Kg, s1, s1, R=60)
    runs.append((f"L = {L}", temps, flow))
plot_mpc(runs)
""", """
L = 1: one move must serve the whole hour, so it is moderate (lowest flow
about 64 lb/min) and the approach is slow. L = 2 and 10: huge moves again.
More freedom means more aggressive moves; the flow axis is dominated by
L = 2 and 10.
""")

d.your_turn(4, """
1. In Code C3, which numbered step would you change to make the set
   point +3 F instead of +5 F?
2. Why does the controller compute a **plan** of $L$ moves but apply only
   the first?
""", """
1. Step 4: `5.0 - np.array(free)` becomes `3.0 - ...` (and the dashed line
   in plot_mpc).
2. Next minute there is a new measurement. Re-planning with fresh
   information corrects for model error and disturbances: the receding
   horizon is what makes MPC a feedback controller.
""")

d.check("think-pair-share", """
Your operators complain the cooling-water valve moves too much. Name two
settings in this notebook you could change, and what each costs you.
""", """
Raise k (move suppression) or reduce L (number of moves). Both give
smaller, smoother moves at the cost of a slower approach to the set
point. (A longer sampling time also works but makes the response
coarser.)
""")

# ===================================================================== D
d.part("D", "The Real World: Constraints and a Wrong Model",
       "Cecil Smith, Ch. 8, Sec. 8.3", "cecil-8.3")

d.sub("""
### Constraints

- A flow cannot be negative; a valve cannot open past 100 percent
- Commercial MPC puts limits **inside** the optimization
- Here, the simplest version: clip the move so $M \\ge M_{\\min}$
  (step 5 of `run_mpc`)
- Sweep the lower limit: $M \\ge 0$ (physical) and $M \\ge 80$ lb/min
  (an assumed minimum cooling flow, for illustration)
""")

d.code("Code D1 -- the same controller, with a floor on the flow", [
    "$k = 0$ (the aggressive controller) with two different floors",
    "`lo` is the floor as a **change** from 108.8 lb/min",
], """
Kg = move_gain(s1, R=60, L=2)                  # aggressive, k = 0
runs = []
for M_min in [0.0, 80.0]:                      # lb/min
    temps, flow = run_mpc(Kg, s1, s1, R=60, lo=M_min - 108.8)
    runs.append((f"flow >= {M_min:.0f}", temps, flow))
plot_mpc(runs)
""", """
Floor 0: the flow slams to zero for a few minutes and 155 F is reached in
about 14 min. Floor 80: the flow sits on 80 lb/min and the temperature
takes about 76 min. The controller is now limited by the plant, not by
its tuning: constraints, not k, set the speed.
""")

d.sub("""
### A wrong model

- The model came from one step test. The real reactor drifts (Cecil:
  gain changes with flow)
- Test it: the plant gain is **50 percent higher** and the dead time
  **4 min longer** than the model believes
- Which controllers survive?
""")

d.code("Code D2 -- model error: sweep k again", [
    "Controller built on `s1`; plant uses `s_true`",
], """
s_true = fopdt(np.arange(400.0), 1.5 * K, tau, theta + 4)   # reality
runs = []
for k in [0.0, 0.05, 0.17]:
    Kg = move_gain(s1, R=60, L=2, k=k)                  # on the model
    temps, flow = run_mpc(Kg, s1, s_true, R=60, n=60)   # on the plant
    runs.append((f"k = {k}", np.clip(temps, -5, 15),
                 np.clip(flow, -150, 150)))
plot_mpc(runs)
""", """
k = 0: unstable, the temperature swings grow without bound (the curve is
clipped to keep the plot readable). k = 0.05: survives with an overshoot
to about 156.9 F. k = 0.17: no overshoot, 155 F in about 35 min. Move
suppression buys robustness to model error: the reason it is set well
above zero in practice.
""")

d.your_turn(3, """
1. In Code D2, the controller with $k = 0$ was the best one in Part C
   (perfect model). Why is it the worst here?
2. Which line would you change to test a plant gain 20 percent
   **lower** than the model?
""", """
1. It trusts the model completely and makes huge moves; with 50 percent
   more gain and extra dead time each move overshoots, and the next one
   overcorrects: the same mechanism as too much gain in Lec 10.
2. `s_true = fopdt(np.arange(400.0), 0.8 * K, tau, theta + 4)` (or keep
   theta for a gain-only test).
""")

d.check("cold-call", """
MPC and PID both use feedback. What does MPC use that a PID controller
does not?
""", """
An explicit process model, used to predict the future errors and plan
moves over a horizon, plus the ability to respect constraints while doing
so. PID only uses the current (and integrated, differentiated) error.
""")

d.slide("""
## Wrap-up

- Model: the step response $s(k)$, from a step test (Table 8.3)
- Prediction: superposition of past moves, corrected by the model error
- Moves: least squares, $(\\mathbf{A}^T\\mathbf{A} + k^2\\mathbf{I})^{-1}
  \\mathbf{A}^T\\hat{\\mathbf{e}}$; apply only the first
- Tuning: $k$ and $L$ trade speed against valve movement and robustness
- Limits: constraints often decide the speed, not the tuning
""")

d.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), NB))
