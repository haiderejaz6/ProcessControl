#!/usr/bin/env python3
"""Build the Python companion for Lec 8 (end) and Lec 9 (start).

Session 1 of the final five: closed-loop transfer functions (Coughanowr
Ch. 11, the second half of the Lec 8 notes) and proportional control of
the stirred-tank heater for a set-point change (Sec. 12.1, Ex. 12.1, the
first pages of the Lec 9 notes).

Format: the instructor states the system and its model, then runs short,
fully commented cells and sweeps one parameter at a time. Students do not
type code.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

NB = "PSE-823_Lec-08-09_Closed-Loop-and-P-Control.ipynb"
d = Deck()

d.title("Lec 8-9 in Python",
        "Closed-Loop Transfer Functions and Proportional Control",
        "Coughanowr & LeBlanc, Ch. 11 and Sec. 12.1")

d.slide("""
## Agenda

**Part A** -- From block diagram to one transfer function (Lec 8 notes,
Ch. 11)

**Part B** -- The stirred-tank heater under P control: set-point change
and offset (Lec 9 notes, Ex. 12.1)

**Part C** -- Sweeping $K_c$: what the gain buys and what it costs
""")
d.notes("""
How to run this session: nobody types. State the system and its model
from the notes, then run each cell. Before every cell, read the explain
slide aloud; after it, ask what the class expected. Cells tagged
'predict' have their output cleared in the exported slides so the class
can call out the answer first.
""")

d.sub("""
### How to read the code in this course

- Every cell does **one** job, stated on the slide before it
- `# ...` comments on the right say what each line means
- The numbers come from **your notes**, not from thin air
- One list of values, one loop, one plot: the **parameter sweep**
- Change a number, re-run, compare -- that is the whole method
""")

d.sub("""
### Simulink, translated

| Simulink block | python-control |
|---|---|
| Transfer Fcn block | `ct.tf(num, den)` or build from `s` |
| Blocks in a line | multiply: `G1 * G2` |
| Sum + feedback path | `ct.feedback(G, H)` |
| Step + Scope | `ct.step_response(sys, t)` + `plt.plot` |
| Run again with a new gain | a `for` loop over a list of gains |
""")

d.setup(["Imports: NumPy, Matplotlib, SymPy and python-control",
         "Run once at the start; every later cell uses these names"], """
import numpy as np                 # arrays of numbers
import matplotlib.pyplot as plt    # plotting
import sympy as sp                 # symbolic algebra (block diagrams)
import control as ct               # transfer functions and responses
plt.rcParams.update({"font.size": 15})   # readable in class
""")

# ===================================================================== A
d.part("A", "From Block Diagram to One Transfer Function",
       "Coughanowr & LeBlanc, Ch. 11, Sec. 11.2-11.3", "coughanowr-ch11")

d.sub("""
### The single loop (Fig. 11-6, Lec 8 notes p. 23)

- Signals: $R$ set point, $E$ error, $M$ manipulated variable,
  $U$ load, $C$ output
- One equation per block or comparator:

$$E = R - HC,\\qquad M = G_cG_1E,\\qquad C = G_2(M + U)$$

- On the board we eliminated $E$ and $M$ by hand. SymPy does the same
  elimination.
""")

d.code("Code A1 -- write the block equations as SymPy equations", [
    "One `sp.Eq` per block: exactly the three lines from the notes",
    "Symbols are **names**, not numbers: $G_c$ stays $G_c$",
], """
# every signal and every block becomes a symbol
Gc, G1, G2, H = sp.symbols("G_c G_1 G_2 H")   # the blocks
R, U, C, E, M = sp.symbols("R U C E M")       # the signals

eqs = [sp.Eq(E, R - H*C),        # comparator: error = R - feedback
       sp.Eq(M, Gc*G1*E),        # controller then valve
       sp.Eq(C, G2*(M + U))]     # load U adds, then the process
eqs
""", """
Line 2-3 create symbols; nothing is numeric yet. The list `eqs` holds the
three block equations from p. 23 of the Lec 8 notes. Displaying `eqs`
typesets them so the class can check them against the diagram before we
solve. Common mistake: writing `C = G2*M + U`, which puts the load after
the process instead of before it.
""")

d.code("Code A2 -- eliminate E and M, keep C", [
    "`sp.solve(eqs, [C, E, M])` solves the three equations together",
    "We keep only the answer for $C$ and collect it on $R$ and $U$",
], """
sol = sp.solve(eqs, [C, E, M], dict=True)[0]   # solve all three
C_expr = sp.collect(sp.expand(sol[C]), [R, U]) # group R and U terms
C_expr
""", """
`dict=True` returns a list with one dictionary of answers; `[0]` takes it.
`sol[C]` is the output in terms of R and U only. `collect` groups it so it
reads like the boxed result in the notes:
C = Gc G1 G2 R/(1 + Gc G1 G2 H) + G2 U/(1 + Gc G1 G2 H).
""")

d.code("Code A3 -- servo and regulator transfer functions", [
    "Servo problem: $U = 0$, so $C/R$",
    "Regulator problem: $R = 0$, so $C/U$",
    "Same denominator in both: $1 + G$ with $G = G_cG_1G_2H$",
], """
servo = sp.simplify(sol[C].subs(U, 0) / R)   # set U = 0, divide by R
regulator = sp.simplify(sol[C].subs(R, 0) / U)  # set R = 0, divide by U
print("C/R =", servo)
print("C/U =", regulator)
""", """
`.subs(U, 0)` switches the load off; dividing by R gives C/R. Output:
C/R = G1*G2*Gc/(G1*G2*Gc*H + 1) and C/U = G2/(G1*G2*Gc*H + 1). This is the
pi_forward/(1 + pi_loop) rule: the forward path changes, the loop does not.
""")

d.sub("""
### The shortcut rule (Lec 8 notes p. 24)

$$\\frac{Y}{X} = \\frac{\\pi_{\\text{forward}}}{1 + \\pi_{\\text{loop}}}$$

- $\\pi_{\\text{forward}}$: product of blocks from $X$ to $Y$
- $\\pi_{\\text{loop}}$: product of **all** blocks around the loop
- Ex. 11.1 next: two loads, two measuring blocks -- let SymPy confirm
  the rule
""")

d.code("Code A4 -- Ex. 11.1: two loads, H1 and H2 in series", [
    "Five equations, one per block or junction in Fig. 11-7",
    "We ask for $C/R$, $C/U_1$ and $B/U_2$ together",
], """
G3, H1, H2, U1, U2, B, X1, X2 = sp.symbols(
    "G_3 H_1 H_2 U_1 U_2 B X_1 X_2")
eqs = [sp.Eq(E, R - B),               # comparator
       sp.Eq(B, H2*H1*C),             # two measuring elements
       sp.Eq(X1, Gc*G1*E + U1),       # load U1 after G1
       sp.Eq(X2, G2*X1 + U2),         # load U2 after G2
       sp.Eq(C, G3*X2)]               # last process block
sol = sp.solve(eqs, [C, B, E, X1, X2], dict=True)[0]
loads_off = {U1: 0, U2: 0}            # servo: both loads zero
print("C/R  =", sp.simplify(sol[C].subs(loads_off) / R))
""", """
X1 and X2 are the signals after each load junction. Output:
C/R = G1 G2 G3 Gc/(G1 G2 G3 Gc H1 H2 + 1), the notes' answer
Gc G1 G2 G3/(1 + G).
""")

d.code("Code A5 -- the two load transfer functions", [
    "Same solution, different input switched on",
], """
print("C/U1 =", sp.simplify(sol[C].subs({R: 0, U2: 0}) / U1))
print("B/U2 =", sp.simplify(sol[B].subs({R: 0, U1: 0}) / U2))
""", """
C/U1 = G2 G3/(1 + G) and B/U2 = G3 H1 H2/(1 + G), matching p. 25 of the
notes. Point out: the denominator never changes; only the forward path
from the chosen input to the chosen output does.
""", predict=True)

d.sub("""
### Ex. 11.2 -- cascade: reduce the inner loop first

- Inner loop: $G_{c2}$, $G_1$ with its own measurement $H_2$
- Replace it by one block: $G_a = \\dfrac{G_{c2}G_1}{1 + G_{c2}G_1H_2}$
- Then the outer loop is an ordinary single loop with $G_a G_2 G_3$
- This is the same reduction we will **simulate** in the advanced
  strategies lecture
""")

d.code("Code A6 -- Ex. 11.2 by solving, not by reducing", [
    "Write every junction, let SymPy do the reduction in one go",
    "Then compare with the reduced form from the notes",
], """
Gc1, Gc2, Y1, E2 = sp.symbols("G_c1 G_c2 Y_1 E_2")
eqs = [sp.Eq(E, R - H1*C),            # outer comparator
       sp.Eq(E2, Gc1*E - H2*Y1),      # inner comparator
       sp.Eq(Y1, Gc2*G1*E2),          # inner loop blocks
       sp.Eq(C, G3*(G2*(Y1 + U1) + U2))]   # rest of the plant
sol = sp.solve(eqs, [C, E, E2, Y1], dict=True)[0]
CR = sol[C].subs({U1: 0, U2: 0}) / R
Ga = Gc2*G1 / (1 + Gc2*G1*H2)          # inner loop as one block
book = Gc1*Ga*G2*G3 / (1 + Gc1*Ga*G2*G3*H1)
print("difference:", sp.simplify(CR - book))   # 0 means identical
""", """
The four equations follow Fig. 11-8a. CR is SymPy's answer; `book` is the
reduced form from p. 27-28 of the notes. Their difference simplifies to 0,
so reducing the inner loop first is correct. This is the habit to build:
derive by hand, confirm by computer.
""")

d.your_turn(4, """
For the single loop with $G_c = K_c$, $G_1 = 1$, $G_2 = \\dfrac{1}{2s+1}$,
$H = 1$:

1. Write $C/R$ and $C/U$ using the shortcut rule.
2. What is the denominator that both share?
3. Which line of Code A3 would you change to check your answer?
""", """
1. C/R = Kc/(2s + 1 + Kc); C/U = 1/(2s + 1 + Kc).
2. 2s + 1 + Kc (the characteristic polynomial, after clearing fractions).
3. None of the solving lines: substitute numbers with
   servo.subs({Gc: Kc, G1: 1, G2: 1/(2*s + 1), H: 1}) after defining
   s and Kc as symbols.
""")

d.check("cold-call", """
A load enters **after** the process block instead of before it. Which
changes: the numerator of $C/U$, the denominator, or both?
""", """
Only the numerator (the forward path from U to C). The loop, and so the
denominator 1 + G, is unchanged.
""")

# ===================================================================== B
d.part("B", "The Stirred-Tank Heater under P Control",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.1, Ex. 12.1", "coughanowr-ch12")

d.sub("""
### The system (Lec 9 notes p. 1 and 4)

- Tank: $V = 1000$ L, flow 200 L/min: $\\tau = V/v = 5$ min
- Heater gain: $A = 1/wC = 1/14 = 0.0714$ C/kW
- Thermocouple fast: $H = 1$; valve/heater gain 1; P controller $K_c$
- Block diagram: $T_R' \\to K_c \\to A \\to \\dfrac{1}{\\tau s+1} \\to T'$
- Set point raised by 5 C ($T_R$: 80 to 85 C)
""")

d.code("Code B1 -- build each block", [
    "`ct.tf('s')` is the Laplace variable; blocks are built from it",
    "Typing `1/(tau*s + 1)` is exactly the box in the notes",
], """
s = ct.tf("s")                  # the Laplace variable s
tau = 1000 / 200                # V / v = 5 min
A = 1 / 14                      # 1/wC = 0.0714 C per kW
G_tank = 1 / (tau*s + 1)        # the tank block
print("tau =", tau, "min,  A =", round(A, 4), "C/kW")
print(G_tank)                   # python-control prints the fraction
""", """
`s` is a transfer-function object, so ordinary algebra on it builds new
transfer functions. Output: tau = 5.0 min, A = 0.0714 C/kW, then
1/(5 s + 1). Nothing has been simulated yet; we only built the box.
""")

d.code("Code B2 -- close the loop for one gain", [
    "Open loop $G = K_c \\cdot A \\cdot G_{tank}$ (multiply blocks in line)",
    "`ct.feedback(G, 1)` is $G/(1 + G)$ with $H = 1$",
], """
Kc = 5                            # controller gain, kW per C
G = Kc * A * G_tank               # open-loop transfer function
T_servo = ct.feedback(G, 1)       # closed loop T'/T'_R, H = 1
print(T_servo)                    # one first-order transfer function
print("A1   =", round(ct.dcgain(T_servo), 4))   # steady-state gain
print("tau1 =", round(tau / (1 + Kc*A), 3), "min")  # notes' formula
""", """
`ct.dcgain` evaluates the transfer function at s = 0, i.e. the final value
for a unit step. Output: 0.3571/(5 s + 1.357); A1 = 0.2632 and
tau1 = 3.684 min. Compare: A1 = KcA/(1 + KcA) = 0.357/1.357. Feedback has
made the response faster (3.7 min instead of 5) but it settles at only 26
percent of the request.
""")

d.code("Code B3 -- simulate the 5 C set-point step", [
    "`ct.step_response` = Step block + Scope",
    "Multiply by 5: the set-point change is 5 C, not 1 C",
], """
t = np.linspace(0, 25, 501)                 # 0 to 25 min
resp = ct.step_response(T_servo, t)         # unit step response
T_dev = 5 * resp.outputs                    # scale to a 5 C step

fig, ax = plt.subplots(figsize=(7, 5.25))
ax.plot(t, T_dev, label=f"Kc = {Kc}")       # tank temperature T'
ax.axhline(5, ls="--", color="k", label="set point")
ax.set_xlabel("t (min)"); ax.set_ylabel("T' (C)")
ax.legend(); ax.grid(True); plt.show()
""", """
`resp.outputs` is the response array; `5 *` scales it because the system
is linear. The curve rises like a first-order response and flattens near
1.32 C, far below the dashed 5 C line. That gap is the offset.
""")

d.sub("""
### Offset: read it from the model

- Final value: $T'(\\infty) = 5A_1 = 5\\,\\dfrac{K_cA}{1 + K_cA}$
- Offset $= 5 - T'(\\infty) = \\dfrac{5}{1 + K_cA}$
- $K_c = 5$: offset $= 5/1.357 = 3.69$ C (notes p. 5)
- So P control **always** leaves an offset for a step in set point
""")

d.your_turn(4, """
Same tank, $K_c = 20$:

1. Compute $A_1$, $\\tau_1$ and the offset for the 5 C step by hand.
2. Is the response faster or slower than with $K_c = 5$?
""", """
KcA = 20/14 = 1.4286, so 1 + KcA = 2.4286.
A1 = 1.4286/2.4286 = 0.588; tau1 = 5/2.4286 = 2.06 min;
offset = 5/2.4286 = 2.06 C. Faster: tau1 drops from 3.68 to 2.06 min.
""")

d.check("poll", """
With P control, can **any finite** $K_c$ make the offset exactly zero for
a step in set point? (a) yes, a large enough one (b) no
""", """
(b). Offset = 1/(1 + KcA) per unit step: it shrinks as Kc grows but is
zero only in the limit Kc to infinity. Integral action (next session)
removes it.
""")

# ===================================================================== C
d.part("C", "Sweeping Kc: What the Gain Buys",
       "Coughanowr & LeBlanc, Ch. 12, Ex. 12.1", "coughanowr-ch12")

d.sub("""
### Ex. 12.1 as a parameter sweep

- Same system, $K_c = 5, 10, 20, 100$
- One loop does what four Simulink runs did
- Look for two things: **how fast** and **how close** to 5 C
""")

d.code("Code C1 -- one loop, four gains, one plot", [
    "The list `Kc_values` is the only thing to edit",
    "Inside the loop: build, close, simulate, plot -- B1 to B3 again",
], """
Kc_values = [5, 10, 20, 100]                   # the sweep
fig, ax = plt.subplots(figsize=(7, 5.25))
for Kc in Kc_values:
    loop = ct.feedback(Kc * A * G_tank, 1)     # closed loop
    y = 5 * ct.step_response(loop, t).outputs  # 5 C set-point step
    ax.plot(t, y, label=f"Kc = {Kc}")
ax.axhline(5, ls="--", color="k")              # the set point
ax.set_xlabel("t (min)"); ax.set_ylabel("T' (C)")
ax.legend(); ax.grid(True); plt.show()
""", """
Each pass rebuilds the loop with a new Kc. The four curves reproduce the
Simulink scopes on p. 5 of the notes: Kc = 100 gets to about 4.4 C within
two minutes; Kc = 5 is slow and stops at 1.3 C.
""")

d.sub("""
### What the sweep shows

- Higher $K_c$: **faster** ($\\tau_1 = \\tau/(1 + K_cA)$ falls)
- Higher $K_c$: **smaller offset** ($1/(1 + K_cA)$ falls)
- But never zero offset, and diminishing returns past $K_c \\approx 50$
- For a first-order process P control cannot go unstable. That changes
  when the loop has more lags (measurement lag, Lec 10)
""")

d.code("Code C2 -- the offset table", [
    "Offset from the final simulated value and from the formula",
    "They should agree to the last digit shown",
], """
print(" Kc  offset_sim  offset_formula   tau1")
for Kc in Kc_values:
    loop = ct.feedback(Kc * A * G_tank, 1)
    final = 5 * ct.dcgain(loop)              # T'(inf) for 5 C
    formula = 5 / (1 + Kc*A)                 # notes p. 3
    tau1 = tau / (1 + Kc*A)                  # closed-loop lag
    print(f"{Kc:3d}  {5 - final:10.3f}  {formula:14.3f}  {tau1:6.3f}")
""", """
Expected output (offset in C, tau1 in min):
Kc 5: 3.684, 3.684, 3.684; 10: 2.917, 2.917, 2.917; 20: 2.059, 2.059,
2.059; 100: 0.614, 0.614, 0.614. Note the 2.06 C at Kc = 20 matches the
Your Turn. (The notes round 3.684 to 3.69.)
""", predict=True)

d.code("Code C3 -- offset against gain, continuously", [
    "`np.linspace(1, 100, 200)`: 200 gains instead of 4",
    "No simulation needed: the formula is vectorized by NumPy",
], """
Kc_range = np.linspace(1, 100, 200)        # many gains at once
offset = 5 / (1 + Kc_range * A)            # formula, whole array

fig, ax = plt.subplots(figsize=(7, 5.25))
ax.plot(Kc_range, offset)
ax.plot(Kc_values, [5/(1 + k*A) for k in Kc_values], "o")  # the 4
ax.set_xlabel("Kc (kW/C)"); ax.set_ylabel("offset (C)")
ax.grid(True); plt.show()
""", """
The curve is a hyperbola: steep at low gain, flat at high gain. The dots
are the four gains of Ex. 12.1. This plot answers "how much gain is
enough?": past about 50 the offset barely improves, while real valves and
noisy measurements punish large gains.
""")

d.your_turn(3, """
Look at the line `offset = 5 / (1 + Kc_range * A)`.

1. If the heater gain $A$ doubled, what happens to the offset at
   $K_c = 20$?
2. Which **one** number in Code C1 would you change to simulate a 10 C
   set-point step?
""", """
1. KcA doubles from 1.43 to 2.86: offset = 5/3.86 = 1.30 C (down from
   2.06). A and Kc only appear as the product KcA.
2. The 5 in `y = 5 * ct.step_response(...)` (and the dashed line).
""")

d.check("think-pair-share", """
Two students tune the same tank. One uses $K_c = 20$, the other doubles
$A$ by buying a bigger heater and keeps $K_c = 10$. Whose response is
faster, and whose offset is smaller?
""", """
Identical: both have KcA = 1.43, so the same tau1 = 2.06 min and the same
2.06 C offset. Only the loop gain KcA matters for this system.
""")

d.slide("""
## Wrap-up

- A block diagram is a set of equations; SymPy solves them, python-control
  simulates them
- $C/R$ and $C/U$ share the denominator $1 + G$
- P control on the heater: faster with $K_c$, offset $1/(1 + K_cA)$ never
  zero

**Next:** load changes, PI control and measurement lag (rest of Lec 9)
""")

d.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), NB))
