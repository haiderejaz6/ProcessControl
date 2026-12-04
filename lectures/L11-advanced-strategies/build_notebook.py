#!/usr/bin/env python3
"""Build Lec 11: Advanced Control Strategies, taught through code.

Cascade, feedforward and ratio control (Coughanowr Ch. 17, Ex. 17.1-17.2
and Fig. 17-12). Each strategy is compared against ordinary single-loop
feedback on the same plant, and one parameter is swept at a time.

Code style: every cell is written in the same three labelled steps,
DEFINE (build the blocks), SIMULATE (one call), PLOT (one call), so the
class meets one pattern repeated, not a new idiom per example. Questions
for students live on the weekly worksheet, not in the deck.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

NB = "PSE-823_Lec-11_Advanced-Control-Strategies.ipynb"
d = Deck()

d.title("Lecture 11", "Advanced Control Strategies, Shown in Code",
        "Coughanowr & LeBlanc, Ch. 17, Sec. 17.1-17.3")

d.slide("""
## Agenda

**Part A** -- Cascade control: an inner loop that catches the
disturbance early (Ex. 17.1-17.2)

**Part B** -- Feedforward control: act before the output moves
(Fig. 17-12)

**Part C** -- Ratio control: one flow follows another (Fig. 17-24)

Each Part: the single loop first, then the strategy, then a sweep.
Every code cell uses the same three steps: **DEFINE, SIMULATE, PLOT**.
""")
d.notes("""
Rule for the whole session: always show the plain feedback loop first on
the same plant, then add the strategy. The class should leave with "what
problem does this solve" for each of the three, not with formulas.
Point at the DEFINE / SIMULATE / PLOT comments in every code cell: the
pattern never changes, only what is defined.
Coughanowr Ch. 17 also covers the Smith predictor and IMC; they are not
in this session (the Smith predictor appears in Cecil Sec. 8.2).
""")

d.sub("""
### Beyond the single loop

- So far: **one** controller, **one** measurement, one loop
- A single loop only reacts **after** the controlled variable has moved
- Three industrial fixes:
  - **Cascade**: measure an intermediate variable, close a fast inner loop
  - **Feedforward**: measure the disturbance itself
  - **Ratio**: hold one flow at a fixed multiple of another
""")

d.setup(["Imports, the Laplace variable and the time grid"], """
import numpy as np
import matplotlib.pyplot as plt
import control as ct
plt.rcParams.update({"font.size": 15})
s = ct.tf("s")                              # Laplace variable
t = np.linspace(0, 25, 2501)                # time grid
""")

d.sub("""
### The pattern used in every cell

- **DEFINE**: build the transfer-function blocks
- **SIMULATE**: `simulate(system, size)` returns the step response
- **PLOT**: `plot_sweep(curves, ylabel, ref)` draws labelled curves
- A sweep is the same three steps inside a `for` loop
""")

d.code("Code 0a -- the SIMULATE helper", [
    "One step of the given size through a transfer function",
    "Used in every Part, so every cell reads the same way",
], """
def simulate(system, size=1.0):
    # step of the given size; returns the output on the time grid t
    return size * ct.step_response(system, t).outputs
""", """
`ct.step_response(system, t)` simulates a unit step on the grid t. The
size multiplies the result because the system is linear. This one line
replaces a repeated call in every later cell.
""")

d.code("Code 0b -- the PLOT helper, `plot_sweep`", [
    "Draws several labelled curves on one plot",
], """
def plot_sweep(curves, ylabel, ref=None):
    fig, ax = plt.subplots(figsize=(7, 4.4))
    for label, y in curves:
        ax.plot(t, y, label=label)          # one line per case
    if ref is not None:
        ax.axhline(ref, ls="--", color="k") # set point / zero
    ax.set_xlabel("t"); ax.set_ylabel(ylabel)
    ax.legend(); ax.grid(True); plt.show()
""", """
Takes a list of (label, curve) pairs on the time grid t and an optional
dashed reference line. Pure plotting; no control content.
""")

# ===================================================================== A
d.part("A", "Cascade Control",
       "Coughanowr & LeBlanc, Ch. 17, Sec. 17.1, Ex. 17.1-17.2",
       "coughanowr-ch17")

d.sub("""
### The jacketed kettle

- Water in the kettle heated by hot oil in the jacket
- Single loop: water temperature sets the oil valve
- Oil supply temperature drops: the jacket cools, then the water, and
  **only then** does the controller notice
- Cascade: a second (slave) controller holds the **jacket** temperature;
  the master controller sets its set point
""")

d.sub("""
### The model: Ex. 17.1

- Three first-order lags, $\\dfrac{1}{s+1}$ each: valve-jacket, jacket,
  kettle
- Load $U$ (oil temperature) enters **after the first lag**
- Single loop: PI, $K_c = 2.84$, $\\tau_I = 5$ (quarter decay)
- Cascade: inner P loop $K_{c2} = 10$ around the first two lags; outer PI
  $K_{c1} = 1.0$, $\\tau_I = 0.63$
- Load step of 4 units
""")

d.code("Code A1 -- the blocks and the two controllers", [
    "`g` is one first-order lag; the plant is `g` three times",
    "`PI` builds a PI controller block from $K_c$ and $\\tau_I$",
], """
def PI(Kc, tauI):
    return Kc * (1 + 1 / (tauI * s))   # PI controller block

# DEFINE
g = 1 / (s + 1)                        # one lag, used three times
Gc = PI(2.84, 5.0)                     # single-loop controller
Gc1 = PI(1.0, 0.63)                    # cascade: master (outer)
Kc2 = 10                               # cascade: slave (inner), P
""", """
Nothing is simulated yet: five blocks are defined. The book tuned both
designs for a quarter-decay set-point response first, then compared them
on a load change. That is the fair comparison: same set-point quality,
different load rejection.
""")

d.code("Code A2 -- single loop, load response", [
    "Load enters after lag 1, so the forward path $U \\to C$ is "
    "`g*g`",
    "The loop is controller times all three lags",
], """
single_load = ct.feedback(g * g, Gc * g)    # DEFINE C/U
y_none = simulate(g * g, 4)                # SIMULATE, U = 4
y_single = simulate(single_load, 4)
plot_sweep([("no control", y_none), ("single loop PI", y_single)],
           "C", ref=0)                     # PLOT
print("peak deviation, single loop:", round(float(y_single.max()), 2))
""", """
`ct.feedback(g*g, Gc*g)` is g g/(1 + g g Gc g): forward path from U, loop
through the controller. Without control C rises to 4. The PI loop limits
it to a peak of 1.77 and slowly pulls it back: it cannot act until the
disturbance has crossed two lags.
""")

d.sub("""
### Reduce the inner loop to one block

- Inner loop, set point to jacket temperature:
  $\\dfrac{K_{c2}g^2}{1 + K_{c2}g^2}$
- Load to jacket temperature, master silent:
  $\\dfrac{g}{1 + K_{c2}g\\cdot g}$
- Outer loop: $\\dfrac{C}{U} = \\dfrac{g \\cdot (U\\text{-to-jacket})}
  {1 + G_{c1}\\cdot(\\text{inner})\\cdot g}$
- Block-diagram reduction: replace the inner loop by one transfer function
""")

d.code("Code A3 -- cascade, load response", [
    "Two `ct.feedback` calls for the inner loop, one formula for the outer",
    "`ct.minreal` cancels repeated factors so the result is clean",
], """
inner = ct.feedback(Kc2 * g * g, 1)       # DEFINE: slave loop
U_to_jacket = ct.feedback(g, Kc2 * g)     # load -> jacket, inner only
cascade_load = ct.minreal(g * U_to_jacket
                          / (1 + Gc1 * inner * g), verbose=False)
y_casc = simulate(cascade_load, 4)        # SIMULATE
plot_sweep([("single loop PI", y_single), ("cascade", y_casc)],
           "C", ref=0)                    # PLOT
print("peak deviation, cascade:", round(float(y_casc.max()), 2))
""", """
The inner loop sees the jacket temperature drop one lag after the
disturbance and corrects it before it reaches the kettle. Peak 0.42
against 1.77: a factor of about 4, and the oscillation is roughly twice
as fast, which is the book's Fig. 17-7.
""")

d.code("Code A4 -- set-point responses: was the comparison fair?", [
    "Both designs were tuned for set point first; check that",
], """
# DEFINE
single_sp = ct.feedback(Gc * g**3, 1)                 # C/R single
cascade_sp = ct.feedback(Gc1 * inner * g, 1)          # C/R cascade
# SIMULATE
y1 = simulate(single_sp)
y2 = simulate(cascade_sp)
# PLOT
plot_sweep([("single loop PI", y1), ("cascade", y2)], "C", ref=1)
""", """
Both have a similar overshoot (1.28 and 1.15) and settle at 1, so the
set-point quality is comparable. The difference in Code A3 is therefore
due to the cascade structure, not to tuning one loop harder.
""")

d.code("Code A5 -- sweep the inner gain Kc2", [
    "Keep the master controller fixed; vary the slave gain",
    "The book says to set the inner gain high",
], """
curves = []
for Kc2_try in [1, 3, 10, 30]:             # SWEEP, DEFINE:
    inner = ct.feedback(Kc2_try * g * g, 1)
    U_to_jacket = ct.feedback(g, Kc2_try * g)
    load = ct.minreal(g * U_to_jacket / (1 + Gc1 * inner * g),
                      verbose=False)
    curves.append((f"Kc2 = {Kc2_try}", simulate(load, 4)))  # SIMULATE
plot_sweep(curves, "C", ref=0)             # PLOT
""", """
Peaks: 1.57, 0.91, 0.42, 0.18 for Kc2 = 1, 3, 10, 30. Higher Kc2: smaller
peak, because the inner loop cancels more of the disturbance before it
leaves the jacket. Kc2 = 1 is little better than the single loop (1.77). The inner loop is P only: its offset is removed by the
integral action of the master.
""")



# ===================================================================== B
d.part("B", "Feedforward Control",
       "Coughanowr & LeBlanc, Ch. 17, Sec. 17.2", "coughanowr-ch17")

d.sub("""
### Composition control

- Reagent is added to tank 1 of three tanks in series: $G_p = \\dfrac{1}{(s+1)^3}$
- Inlet concentration $C_i$ passes a preconditioning tank first:
  $G_1 = \\dfrac{1}{5s+1}$, then the same three tanks
- Feedback alone: PI, $K_c = 2.84$, $\\tau_I = 5$
- Feedforward: measure $C_i$, send it through $G_f$ straight to the valve
- $C = (G_1 + G_f)G_pC_i + G_cG_pE$
""")

d.sub("""
### The ideal feedforward controller

- Choose $G_f$ so that $C_i$ has **no** effect on $C$:
  $$G_1 + G_f = 0 \\quad\\Rightarrow\\quad G_f = -G_1 = -\\dfrac{1}{5s+1}$$
- It cancels the disturbance path with the manipulated path
- Needs a **model** of how the disturbance reaches the output
- Compare $G_f = -1/(5s+1)$, $-1$ and $-0.5$
""")

d.code("Code B1 -- the blocks and the closed loop with feedforward", [
    "One function returns $C/C_i$ for any feedforward block $G_f$",
    "$G_f = 0$ is plain feedback",
], """
# DEFINE
Gp = 1 / (s + 1)**3                    # three tanks
G1 = 1 / (5*s + 1)                     # preconditioning tank
Gc = PI(2.84, 5.0)                     # feedback controller

def load_response(Gf):
    # C/Ci = (G1 + Gf) Gp / (1 + Gc Gp)
    return ct.minreal((G1 + Gf) * Gp / (1 + Gc * Gp), verbose=False)
""", """
The function is the book's Eq. 17.3 with R = 0, solved for C/Ci. With
Gf = -G1 the numerator is zero: the disturbance never reaches the
output. Gf = 0 gives plain feedback. The next cell sweeps four choices.
""")

d.code("Code B2 -- sweep the feedforward controller", [
    "Four choices from the slide, a 10-unit step in $C_i$",
], """
cases = [("feedback only", 0 * s),
         ("Gf = -1/(5s+1), perfect", -G1),
         ("Gf = -1, gain only", -1 + 0 * s),
         ("Gf = -0.5", -0.5 + 0 * s)]
curves = []
for label, Gf in cases:                              # SWEEP
    system = load_response(Gf)                       # DEFINE
    curves.append((label, simulate(system, 10)))     # SIMULATE
plot_sweep(curves, "C", ref=0)                       # PLOT
""", """
`0 * s` and `-1 + 0 * s` turn plain numbers into transfer functions so
they add to G1. Curves match Fig. 17-11: feedback only peaks at
1.33; perfect feedforward stays at 0; Gf = -1 acts too early and dips to
-2.7; Gf = -0.5 dips to -1.1. The steady-state gain was right in both
cases; the dynamics were not.
""")

d.code("Code B3 -- feedforward alone, no feedback", [
    "No feedback to fix a wrong model",
    "Sweep a gain error in $G_f$: 80, 100 and 120 percent",
], """
curves = []
for frac in [0.8, 1.0, 1.2]:                         # SWEEP
    Gf = -frac * G1                                  # DEFINE
    system = (G1 + Gf) * Gp                          # no Gc
    curves.append((f"Gf = {frac} x ideal",
                   simulate(system, 10)))            # SIMULATE
plot_sweep(curves, "C", ref=0)                       # PLOT
""", """
Without feedback the loop is (G1 + Gf)Gp: with a 20 percent error, 20
percent of the disturbance (2 units of 10) remains at steady state, with
the opposite sign for over- and under-correction. Feedforward is only as
good as its model, so in practice it is always combined with feedback,
which removes the remainder.
""")



# ===================================================================== C
d.part("C", "Ratio Control",
       "Coughanowr & LeBlanc, Ch. 17, Sec. 17.3", "coughanowr-ch17")

d.sub("""
### Blending two streams

- Stream A is wild (not controlled), only measured: $Q_A$
- Stream B is controlled to $K_r Q_A$, the desired ratio
- Flow loop on B: PI controller, valve, flowmeter
- $Q_B = \\dfrac{G_{m1}K_rG_cG_v}{1 + G_cG_vG_{m2}}Q_A +
  \\dfrac{G_p}{1 + G_cG_vG_{m2}}P_B$
- Values below are **illustrative** (the book gives none): flow loops are
  fast, seconds not minutes
""")

d.code("Code C1 -- the ratio loop", [
    "Flowmeter on A has a small lag; valve and flowmeter on B are fast",
    "`Kr = 2`: two units of B per unit of A",
], """
# DEFINE
Kr = 2.0                              # desired ratio B/A
Gm1 = 1 / (0.2*s + 1)                 # flowmeter on A, lag 0.2
Gv, Gm2 = 1, 1                        # valve and meter on B: fast

def ratio_loop(Gc_B):
    # Q_B / Q_A for a given flow controller on stream B
    return ct.feedback(Gc_B * Gv, Gm2) * Kr * Gm1

# SIMULATE  (Q_A steps by +1)
QB = simulate(ratio_loop(PI(0.5, 0.2)))
print("final Q_B for a unit step in Q_A:", round(float(QB[-1]), 3))
""", """
`ct.feedback(Gc*Gv, Gm2)` is the B flow loop; multiplying by Kr Gm1 puts
the ratio station and A's flowmeter in front of it, the first term of the
book's equation. Output: 2.0. With integral action B settles at exactly
twice the change in A.
""")

d.code("Code C2 -- P versus PI in the flow loop", [
    "Same gain, with and without integral action",
    "$Q_A$ steps by 1, so the $Q_B$ curve **is** the ratio $Q_B/Q_A$",
], """
curves = []
cases = [("P only, Kc = 0.5", 0.5 + 0*s),
         ("PI, Kc = 0.5, tauI = 0.2", PI(0.5, 0.2))]
for label, Gc_B in cases:                            # SWEEP
    system = ratio_loop(Gc_B)                        # DEFINE
    curves.append((label, simulate(system)))         # SIMULATE
plot_sweep(curves, "Q_B / Q_A", ref=Kr)              # PLOT
""", """
P only: the ratio settles at Kr Kc/(1 + Kc) = 2 x 0.33 = 0.67, far from
the desired 2. PI: within 5 percent of 2 after about two time units.
This is why the book says flow loops in ratio control are PI: the
integral mode is what makes the ratio exact.
""")

d.code("Code C3 -- sweep the flow-controller gain", [
    "PI with $\\tau_I = 0.2$; how fast does B follow A?",
], """
curves = []
for Kc in [0.2, 0.5, 2.0]:                           # SWEEP
    system = ratio_loop(PI(Kc, 0.2))                 # DEFINE
    curves.append((f"Kc = {Kc}", simulate(system)))  # SIMULATE
plot_sweep(curves, "Q_B for unit step in Q_A", ref=Kr)   # PLOT
""", """
All three settle at 2 (integral action). Higher Kc follows faster; the
remaining delay at high gain is the 0.2 lag of A's flowmeter, which the B
loop cannot remove because it is in front of the loop.
""")



d.slide("""
## Wrap-up

| Strategy | Measures | Fixes |
|---|---|---|
| Cascade | an intermediate variable | disturbances inside the inner loop |
| Feedforward | the disturbance | slow feedback, if the model is good |
| Ratio | a wild flow | keeps a blend at $K_r$ |

All three are **added** to feedback, never a replacement for it.

**Next:** Model Predictive Control (Cecil Sec. 8.3)
""")

d.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), NB),
        student_prompts=False)
