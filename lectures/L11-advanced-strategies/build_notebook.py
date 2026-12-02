#!/usr/bin/env python3
"""Build Lec 11: Advanced Control Strategies, taught through code.

Session 4 of the final five. Follows the CHE-323 Lec11 slides: cascade,
feedforward and ratio control (Coughanowr Ch. 17, Ex. 17.1-17.2 and
Fig. 17-12). Each strategy is compared against ordinary single-loop
feedback on the same plant, and one parameter is swept at a time.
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
""")
d.notes("""
Rule for the whole session: always show the plain feedback loop first on
the same plant, then add the strategy. The class should leave with "what
problem does this solve" for each of the three, not with formulas.
Coughanowr Ch. 17 also covers the Smith predictor and IMC; they are not
in the CHE-323 slides and are left out here (the Smith predictor appears
in Cecil Sec. 8.2, linked as a resource for Lecture 12).
""")

d.sub("""
### Beyond the single loop (Lec11 slide 2)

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

d.code("The Scope helper -- `plot_sweep`", [
    "Same helper as in Lec 9: draws several labelled curves on one plot",
], """
def plot_sweep(curves, ylabel, ref=None):
    fig, ax = plt.subplots(figsize=(7, 5.25))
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
### The jacketed kettle (Lec11 slides 3-6)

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
    "`PI` builds a controller block, as in Lec 9",
], """
g = 1 / (s + 1)                        # one lag, used three times

def PI(Kc, tauI):
    return Kc * (1 + 1 / (tauI * s))   # PI controller block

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
# C/U = g g / (1 + Gc g g g)   (pi_forward / (1 + pi_loop), Lec 8)
single_load = ct.feedback(g * g, Gc * g)
y_single = 4 * ct.step_response(single_load, t).outputs   # U = 4
y_none = 4 * ct.step_response(g * g, t).outputs           # no control
plot_sweep([("no control", y_none), ("single loop PI", y_single)],
           "C", ref=0)
print("peak deviation, single loop:", round(float(y_single.max()), 2))
""", """
`ct.feedback(g*g, Gc*g)` is g g/(1 + g g Gc g): forward path from U, loop
through the controller. Without control C rises to 4. The PI loop limits
it to a peak of 1.77 and slowly pulls it back: it cannot act until the
disturbance has crossed two lags.
""")

d.sub("""
### Reduce the inner loop to one block (Ex. 11.2 callback)

- Inner loop, set point to jacket temperature:
  $\\dfrac{K_{c2}g^2}{1 + K_{c2}g^2}$
- Load to jacket temperature, master silent:
  $\\dfrac{g}{1 + K_{c2}g\\cdot g}$
- Outer loop: $\\dfrac{C}{U} = \\dfrac{g \\cdot (U\\text{-to-jacket})}
  {1 + G_{c1}\\cdot(\\text{inner})\\cdot g}$
- Exactly the reduction from session 1, Code A6
""")

d.code("Code A3 -- cascade, load response", [
    "Two `ct.feedback` calls for the inner loop, one formula for the outer",
    "`ct.minreal` cancels repeated factors so the result is clean",
], """
inner = ct.feedback(Kc2 * g * g, 1)       # slave set point -> jacket
U_to_jacket = ct.feedback(g, Kc2 * g)     # load -> jacket, inner only
cascade_load = ct.minreal(g * U_to_jacket
                          / (1 + Gc1 * inner * g), verbose=False)
y_casc = 4 * ct.step_response(cascade_load, t).outputs
plot_sweep([("single loop PI", y_single), ("cascade", y_casc)],
           "C", ref=0)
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
single_sp = ct.feedback(Gc * g**3, 1)                 # C/R single
cascade_sp = ct.feedback(Gc1 * inner * g, 1)          # C/R cascade
plot_sweep([("single loop PI",
             ct.step_response(single_sp, t).outputs),
            ("cascade", ct.step_response(cascade_sp, t).outputs)],
           "C", ref=1)
""", """
Both have a similar overshoot (1.28 and 1.15) and settle at 1, so the
set-point quality is comparable. The difference in Code A3 is therefore
due to the cascade structure, not to tuning one loop harder.
""")

d.code("Code A5 -- sweep the inner gain Kc2", [
    "Keep the master controller fixed; vary the slave gain",
    "Why does the book say 'set the inner gain high'?",
], """
curves = []
for Kc2_try in [1, 3, 10, 30]:
    inner = ct.feedback(Kc2_try * g * g, 1)
    U_to_jacket = ct.feedback(g, Kc2_try * g)
    load = ct.minreal(g * U_to_jacket / (1 + Gc1 * inner * g),
                      verbose=False)
    curves.append((f"Kc2 = {Kc2_try}",
                   4 * ct.step_response(load, t).outputs))
plot_sweep(curves, "C", ref=0)
""", """
Peaks: 1.57, 0.91, 0.42, 0.18 for Kc2 = 1, 3, 10, 30. Higher Kc2: smaller
peak, because the inner loop cancels more of the disturbance before it
leaves the jacket. Kc2 = 1 is little better than the single loop (1.77). The inner loop is P only: its offset is removed by the
integral action of the master.
""")

d.your_turn(4, """
Ex. 17.2: the inner P loop with $K_{c2} = 10$ around $\\dfrac{1}{(s+1)^2}$.

1. Show the inner closed loop is
   $\\dfrac{10/11}{\\tfrac{1}{11}s^2 + \\tfrac{2}{11}s + 1}$.
2. Find its $\\tau$ and $\\zeta$, and compare with the open lags
   ($\\tau = 1$, $\\zeta = 1$).
""", """
1. 10/((s+1)^2 + 10) = 10/(s^2 + 2s + 11); divide by 11.
2. tau^2 = 1/11, tau = 0.30; 2 zeta tau = 2/11, zeta = 0.30. The inner
   loop replaced two sluggish lags (tau = 1, critically damped) by a fast,
   underdamped second-order element: the outer loop sees much less lag.
""")

d.check("cold-call", """
The disturbance enters **after** the jacket, directly in the kettle.
Does cascade control still help?
""", """
Hardly. The inner loop only corrects disturbances it encloses. A load
that enters outside the inner loop is seen first by the master, exactly
as in a single loop. Cascade pays off when the disturbance enters inside
the inner loop and the inner loop is fast.
""")

# ===================================================================== B
d.part("B", "Feedforward Control",
       "Coughanowr & LeBlanc, Ch. 17, Sec. 17.2", "coughanowr-ch17")

d.sub("""
### Composition control (Lec11 slides 9-12)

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
- Slide 12 compared $G_f = -1/(5s+1)$, $-1$ and $-0.5$
""")

d.code("Code B1 -- the blocks and the closed loop with feedforward", [
    "One function returns $C/C_i$ for any feedforward block $G_f$",
    "$G_f = 0$ is plain feedback",
], """
Gp = 1 / (s + 1)**3                    # three tanks
G1 = 1 / (5*s + 1)                     # preconditioning tank
Gc = PI(2.84, 5.0)                     # feedback controller

def load_response(Gf):
    # C/Ci = (G1 + Gf) Gp / (1 + Gc Gp)
    return ct.minreal((G1 + Gf) * Gp / (1 + Gc * Gp), verbose=False)

print(load_response(-G1))              # perfect feedforward
""", """
The function is the book's Eq. 17.3 with R = 0, solved for C/Ci. With
Gf = -G1 the numerator is zero, so python-control prints 0: the
disturbance never reaches the output.
""")

d.code("Code B2 -- sweep the feedforward controller", [
    "Four choices from the slide, a 10-unit step in $C_i$",
], """
cases = [("feedback only", 0 * s),
         ("Gf = -1/(5s+1), perfect", -G1),
         ("Gf = -1, gain only", -1 + 0 * s),
         ("Gf = -0.5", -0.5 + 0 * s)]
curves = []
for label, Gf in cases:
    y = 10 * ct.step_response(load_response(Gf), t).outputs
    curves.append((label, y))
plot_sweep(curves, "C", ref=0)
""", """
`0 * s` and `-1 + 0 * s` turn plain numbers into transfer functions so
they add to G1. Curves match slide 12 (Fig. 17-11): feedback only peaks at
1.33; perfect feedforward stays at 0; Gf = -1 acts too early and dips to
-2.7; Gf = -0.5 dips to -1.1. The steady-state gain was right in both
cases; the dynamics were not.
""")

d.code("Code B3 -- feedforward alone, no feedback", [
    "What if the model is wrong and there is no feedback to fix it?",
    "Sweep a gain error in $G_f$: 80, 100 and 120 percent",
], """
curves = []
for frac in [0.8, 1.0, 1.2]:                  # model gain error
    Gf = -frac * G1                           # imperfect feedforward
    y = 10 * ct.step_response((G1 + Gf) * Gp, t).outputs   # no Gc
    curves.append((f"Gf = {frac} x ideal", y))
plot_sweep(curves, "C", ref=0)
""", """
Without feedback the loop is (G1 + Gf)Gp: with a 20 percent error, 20
percent of the disturbance (2 units of 10) remains at steady state, with
the opposite sign for over- and under-correction. Feedforward is only as
good as its model, so in practice it is always combined with feedback,
which removes the remainder.
""")

d.your_turn(3, """
The disturbance path is $G_1 = \\dfrac{2}{5s+1}$ (twice the gain) and
the manipulated path is still $G_p$.

1. What is the ideal $G_f$?
2. In Code B2, what single change shows it?
""", """
1. Gf = -G1 = -2/(5s + 1).
2. Redefine G1 = 2 / (5*s + 1) in Code B1; the perfect case `-G1`
   follows automatically. (Also scale the curve labels.)
""")

d.check("poll", """
Feedforward needs a measurement of (a) the controlled variable,
(b) the disturbance, (c) both?
""", """
(b) for the feedforward part. A feedforward-feedback system, the
industrial standard, uses both: (b) for the fast correction, (a) for the
feedback trim that removes model error.
""")

# ===================================================================== C
d.part("C", "Ratio Control",
       "Coughanowr & LeBlanc, Ch. 17, Sec. 17.3", "coughanowr-ch17")

d.sub("""
### Blending two streams (Lec11 slides 13-14)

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
Kr = 2.0                              # desired ratio B/A
Gm1 = 1 / (0.2*s + 1)                 # flowmeter on A, lag 0.2
Gv, Gm2 = 1, 1                        # valve and meter on B: fast

def ratio_loop(Gc_B):
    # Q_B / Q_A for a given flow controller on stream B
    return ct.feedback(Gc_B * Gv, Gm2) * Kr * Gm1

QB = ct.step_response(ratio_loop(PI(0.5, 0.2)), t).outputs  # Q_A +1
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
for label, Gc_B in [("P only, Kc = 0.5", 0.5 + 0*s),
                    ("PI, Kc = 0.5, tauI = 0.2", PI(0.5, 0.2))]:
    QB = ct.step_response(ratio_loop(Gc_B), t).outputs  # Q_A = 1
    curves.append((label, QB))
plot_sweep(curves, "Q_B / Q_A", ref=Kr)              # target: Kr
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
for Kc in [0.2, 0.5, 2.0]:
    QB = ct.step_response(ratio_loop(PI(Kc, 0.2)), t).outputs
    curves.append((f"Kc = {Kc}", QB))
plot_sweep(curves, "Q_B for unit step in Q_A", ref=Kr)
""", """
All three settle at 2 (integral action). Higher Kc follows faster; the
remaining delay at high gain is the 0.2 lag of A's flowmeter, which the B
loop cannot remove because it is in front of the loop.
""")

d.your_turn(3, """
Using the first term of the $Q_B$ equation with $G_c = K_c$ (P only),
$G_v = G_{m1} = G_{m2} = 1$:

1. Find the steady-state ratio $Q_B/Q_A$.
2. How large must $K_c$ be for the ratio to be within 5 percent of
   $K_r$?
""", """
1. Kr Kc/(1 + Kc).
2. Kc/(1 + Kc) >= 0.95 gives Kc >= 19. With PI any Kc gives the exact
   ratio, so nobody does this in practice.
""")

d.check("think-pair-share", """
A furnace burns fuel with combustion air in ratio control. Which stream
should be the wild stream A and which the controlled stream B, if the
air supply might fail?
""", """
Air as the measured (wild) stream and fuel as the controlled one: if the
air flow drops, the fuel set point drops with it, so the furnace never
runs fuel-rich (explosive). This is the safety point the book quotes from
Cooper's furnace example.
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

d.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), NB))
