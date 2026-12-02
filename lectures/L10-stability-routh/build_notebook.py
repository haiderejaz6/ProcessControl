#!/usr/bin/env python3
"""Build the Python companion for Lec 10 (Stability).

Session 3 of the final five: the third-order loop of Fig. 13-1 driven to
instability by its gain, poles as the test of stability, the Routh array
as a function, and the PI example 13.4 (Coughanowr Ch. 13).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

NB = "PSE-823_Lec-10_Stability-and-Routh.ipynb"
d = Deck()

d.title("Lec 10 in Python", "Stability and the Routh Test",
        "Coughanowr & LeBlanc, Ch. 13")

d.slide("""
## Agenda

**Part A** -- Watching a loop go unstable: the Fig. 13-1 system, sweeping
$K_c$

**Part B** -- Poles decide: roots of $1 + G = 0$ and the $s$-plane
(Ex. 13.1)

**Part C** -- The Routh array as a function (Ex. 13.2, 13.3)

**Part D** -- PI control can destabilize: Ex. 13.4 and a $\\tau_I$ sweep
""")
d.notes("""
Session 2 ended with measurement lag making the PI loop oscillate badly.
This session asks the general question: when does the oscillation grow
instead of decay? The answer (roots of the characteristic equation in
the right half-plane) is shown three ways: simulation, poles, Routh.
""")

d.setup(["Imports and the time grid"], """
import numpy as np                 # arrays, polynomial roots
import matplotlib.pyplot as plt    # plots
import control as ct               # transfer functions
plt.rcParams.update({"font.size": 15})
s = ct.tf("s")                     # Laplace variable
t = np.linspace(0, 10, 1001)       # time grid
""")

# ===================================================================== A
d.part("A", "Watching a Loop Go Unstable",
       "Coughanowr & LeBlanc, Ch. 13, Sec. 13.1", "coughanowr-ch13")

d.sub("""
### The system (Fig. 13-1, Lec 10 notes p. 1-3)

- P controller $G_1 = K_c$
- Process: two lags, $G_2 = \\dfrac{1}{(s+1)(0.5s+1)}$
- Measuring element: $H = \\dfrac{1}{s/3 + 1}$ ($\\tau_3 = 1/3$)
- $\\dfrac{C}{R} = \\dfrac{G_1G_2}{1 + G_1G_2H}$: **third order**
- Simulink in the notes: $K_c = 2$ settles, $K_c = 5$ grew. Let us
  sweep
""")

d.code("Code A1 -- build the loop for one gain", [
    "Three blocks, then `ct.feedback(forward, H)`",
], """
G2 = 1 / ((s + 1) * (0.5*s + 1))     # process: two first-order lags
H = 1 / (s/3 + 1)                    # thermocouple, tau_3 = 1/3
Kc = 2                               # controller gain
loop = ct.feedback(Kc * G2, H)       # C/R = Kc G2 / (1 + Kc G2 H)
print(loop)
print("final value:", round(ct.dcgain(loop), 3))   # Kc/(1 + Kc)
""", """
The printed denominator is third order (s^3 ...). The final value
Kc/(1 + Kc) = 0.667 for Kc = 2: P control still leaves an offset, as in
Lec 9.
""")

d.code("Code A2 -- sweep Kc = 3, 6, 9, 12 (Fig. 13-2)", [
    "Same loop, four gains, one plot",
    "Watch the oscillation: does it **decay** or **grow**?",
], """
fig, ax = plt.subplots(figsize=(7, 5.25))
for Kc in [3, 6, 9, 12]:
    loop = ct.feedback(Kc * G2, H)
    y = ct.step_response(loop, t).outputs        # unit set-point step
    ax.plot(t, y, label=f"Kc = {Kc}")
ax.axhline(1, ls="--", color="k")                # set point
ax.set_ylim(-1.5, 3.5)                           # keep Kc = 12 in view
ax.set_xlabel("t"); ax.set_ylabel("C(t)")
ax.legend(); ax.grid(True); plt.show()
""", """
Reproduces Fig. 13-2. Kc = 3: one overshoot, settles. Kc = 6 and 9: more
and slower-decaying oscillation. Kc = 12: the oscillation grows without
bound. Somewhere between 9 and 12 the loop crosses from stable to
unstable. Parts B and C find exactly where (Kc = 10).
""")

d.sub("""
### Stability, defined (Lec 10 notes p. 5)

- **Bounded input, bounded output (BIBO):** every bounded input
  gives a bounded output
- A step is bounded; $K_c = 12$ turned it into an unbounded output
- Nothing in the loop "broke": the same three blocks, a bigger gain
- Higher gain: faster and more aggressive, until the loop
  overcorrects itself
""")

d.your_turn(3, """
1. From the Code A2 plot, estimate the period of oscillation for
   $K_c = 9$.
2. Using `Kc/(1 + Kc)`, what final value would $K_c = 9$ settle to, and
   does the plot agree?
""", """
1. Peaks about 2 time units apart: period about 2 (exact 2 pi/3.2 = 1.97).
2. 9/10 = 0.9. The curve oscillates around 0.9 while decaying slowly,
   so yes, though it has not settled by t = 10.
""")

d.check("poll", """
The loop is unstable at $K_c = 12$. Would a **slower** thermocouple
($\\tau_3 = 1$ instead of $1/3$) make it (a) more stable, (b) less stable,
(c) no difference?
""", """
(b). More lag in the loop means the controller acts on older information,
so instability arrives at a lower gain. Session 2's measurement-lag
sweep showed the same trend.
""")

# ===================================================================== B
d.part("B", "Poles Decide",
       "Coughanowr & LeBlanc, Ch. 13, Sec. 13.2-13.3, Ex. 13.1",
       "coughanowr-ch13")

d.sub("""
### Why the gain matters (Lec 10 notes p. 6-8)

- $C(s) = \\dfrac{G_1G_2}{1 + G}\\cdot\\dfrac1s$, with $G = G_1G_2H$
- The response is built from terms $e^{r_i t}$, one per root $r_i$ of
  $$1 + G = 0 \\quad \\text{(characteristic equation)}$$
- Root with positive real part: $e^{r t}$ grows. **Unstable**
- Criterion: stable if **all** roots lie in the left half-plane
""")

d.code("Code B1 -- the poles for each gain", [
    "`ct.poles(loop)`: roots of the closed-loop denominator",
    "A complex pair gives oscillation; its real part decides decay",
], """
for Kc in [2, 3, 6, 9, 12]:
    loop = ct.feedback(Kc * G2, H)
    p = np.sort_complex(ct.poles(loop))          # three poles
    stable = np.all(p.real < 0)                  # the criterion
    print(f"Kc = {Kc:2d}: poles {np.round(p, 2)}  stable: {stable}")
""", """
Output: one real pole moving left (-4.4 to -6.2) and a complex pair whose
real part rises: -0.78, -0.63, -0.30, -0.07, then +0.12 at Kc = 12. The
pair crosses the imaginary axis between 9 and 12, which is exactly when
the plot in A2 changed from decaying to growing.
""", predict=True)

d.code("Code B2 -- the pole map: where the roots travel", [
    "Many gains, one dot per pole, on the $s$-plane",
    "A preview of the root locus",
], """
fig, ax = plt.subplots(figsize=(7, 5.25))
for Kc in np.linspace(0.5, 15, 60):                  # 60 gains
    p = ct.poles(ct.feedback(Kc * G2, H))
    col = "tab:red" if np.any(p.real > 0) else "tab:blue"
    ax.plot(p.real, p.imag, ".", color=col)          # one dot per pole
ax.axvline(0, color="k")                             # imaginary axis
ax.set_xlabel("real part"); ax.set_ylabel("imaginary part")
ax.grid(True); plt.show()
""", """
Blue dots: stable gains; red: unstable. The complex pair leaves the real
axis, curves up and crosses the imaginary axis near +-3.3j. The third pole
runs out to the left and never matters. This is the root locus of Ch. 14,
drawn by brute force.
""")

d.sub("""
### Ex. 13.1 (Lec 10 notes p. 9)

- $G_1 = 10\\,\\dfrac{0.5s + 1}{s}$ (PI), $\\;G_2 = \\dfrac{1}{2s+1}$,
  $\\;H = 1$
- By hand: $1 + G = 0 \\Rightarrow s^2 + 3s + 5 = 0$
- $s = -\\tfrac32 \\pm i\\tfrac{\\sqrt{11}}{2}$: real part negative,
  **stable**
""")

d.code("Code B3 -- check Ex. 13.1 two ways", [
    "Way 1: closed-loop poles from python-control",
    "Way 2: `np.roots` on the polynomial from the board",
], """
G1 = 10 * (0.5*s + 1) / s              # controller
G2_ex = 1 / (2*s + 1)                  # tank
loop = ct.feedback(G1 * G2_ex, 1)      # H = 1
print("python-control:", np.round(ct.poles(loop), 4))
print("np.roots      :", np.round(np.roots([1, 3, 5]), 4))
print("sqrt(11)/2    :", round(np.sqrt(11) / 2, 4))
""", """
Both give -1.5 +- 1.6583j, and sqrt(11)/2 = 1.6583. `np.roots` takes the
coefficients highest power first: [1, 3, 5] is s^2 + 3s + 5.
""", predict=True)

d.your_turn(3, """
For Ex. 13.1, replace $K_c = 10$ by a general $K_c$ (same $\\tau_I = 0.5$).

1. Write the characteristic equation.
2. Is there any $K_c > 0$ that makes it unstable?
""", """
1. 1 + Kc(0.5s + 1)/(s(2s + 1)) = 0 gives 2s^2 + (1 + 0.5Kc)s + Kc = 0.
2. No: for a second-order polynomial all coefficients positive means both
   roots in the left half-plane. Any Kc > 0 is stable.
""")

d.check("cold-call", """
A pole sits exactly at $s = 0 \\pm 3.3i$. What does the response look
like?
""", """
A sustained oscillation of constant amplitude with frequency 3.3 rad per
time unit (period about 1.9): the threshold between stable and unstable.
By the book's definition it counts as unstable (root on the axis).
""")

# ===================================================================== C
d.part("C", "The Routh Array as a Function",
       "Coughanowr & LeBlanc, Ch. 13, Sec. 13.4, Ex. 13.2-13.3",
       "coughanowr-ch13")

d.sub("""
### Why Routh, if computers find roots?

- Roots need **numbers**. Routh works with a symbol like $K_c$ still in
  the polynomial and gives the **range** of stable $K_c$
- Rows 1-2: the coefficients, alternating (notes p. 11)
- Each new entry:
  $b_1 = \\dfrac{a_1a_2 - a_0a_3}{a_1}$, and so on
- Stable if the first column has **no sign change**
""")

d.code("Code C1 -- `routh`: the array from p. 11 of the notes", [
    "Input: coefficients, highest power first",
    "Output: the full array; each row uses the two rows above it",
], """
def routh(a):
    n = len(a)                            # rows needed
    cols = (n + 1) // 2                   # width of the array
    R = np.zeros((n, cols + 1))           # extra zero column on right
    R[0, :len(a[0::2])] = a[0::2]         # row 1: a0, a2, a4, ...
    R[1, :len(a[1::2])] = a[1::2]         # row 2: a1, a3, a5, ...
    for i in range(2, n):                 # rows 3, 4, ...
        for j in range(cols):             # b1 = (a1 a2 - a0 a3)/a1
            R[i, j] = (R[i-1, 0]*R[i-2, j+1]
                       - R[i-2, 0]*R[i-1, j+1]) / R[i-1, 0]
    return R[:, :cols]
""", """
`a[0::2]` takes every second coefficient starting with the first (row 1);
`a[1::2]` starts with the second (row 2). The double loop is the b1, b2,
c1 formula from the notes: the two entries of the column, cross
multiplied, divided by the first entry of the row above. The extra zero
column stands for the blank cells at the right of the array.
""")

d.code("Code C2 -- Ex. 13.2: $s^4 + 3s^3 + 5s^2 + 4s + 2$", [
    "Compare with the hand array on p. 12 of the notes",
], """
R = routh([1, 3, 5, 4, 2])
print(np.round(R, 3))                       # the full array
col = R[:, 0]                               # first column
changes = np.sum(np.diff(np.sign(col)) != 0)  # count sign flips
print("first column:", np.round(col, 3))
print("sign changes:", changes)
""", """
Rows: [1, 5, 2], [3, 4, 0], [3.667, 2, 0], [2.364, 0, 0], [2, 0, 0], i.e.
11/3, 6/3 = 2, 26/11 = 2.364, 2. First column all positive: no sign
change, stable. Students should check two entries by hand.
""", predict=True)

d.sub("""
### Ex. 13.3: the Fig. 13-1 loop, with $K_c$ as a symbol

- $1 + \\dfrac{K_c}{(s+1)(s/2+1)(s/3+1)} = 0$
- Multiply out (notes p. 13): $s^3 + 6s^2 + 11s + 6(1 + K_c) = 0$
- Row 3, first entry: $10 - K_c$. Stable for $K_c < 10$
- Now sweep $K_c$ through the function and watch the column
""")

d.code("Code C3 -- sweep Kc through the Routh array", [
    "One row of output per gain: the first column and the verdict",
], """
for Kc in [2, 6, 9, 11, 12]:
    col = routh([1, 6, 11, 6*(1 + Kc)])[:, 0]     # first column
    flips = np.sum(np.diff(np.sign(col)) != 0)
    print(f"Kc = {Kc:2d}: column {np.round(col, 2)}  "
          f"sign changes {flips}")
""", """
Row 3 equals 10 - Kc exactly: 8, 4, 1, -1, -2. For Kc = 12 the column is
[1, 6, -2, 78]: two sign changes, so two roots in the right half-plane
(Theorem 13.2), the complex pair found in Part B. Kc = 10 is left out on
purpose: it puts a zero in the first column and the next row divides by
it. That threshold case is the next cell.
""", predict=True)

d.code("Code C4 -- at the threshold: Theorem 13.3", [
    "At $K_c = 10$ row 3 vanishes; row 2 gives $Cs^2 + D = 0$",
    "Compare with the poles from python-control",
], """
C_, D_ = 6, 6 * (1 + 10)                  # row 2 entries at Kc = 10
w = np.sqrt(D_ / C_)                      # 6 s^2 + 66 = 0
print("imaginary roots: +-", round(w, 4), "i  (sqrt(11) =",
      round(np.sqrt(11), 4), ")")
loop = ct.feedback(10 * G2, H)            # the same loop at Kc = 10
print("poles:", np.round(ct.poles(loop), 4))
print("period of oscillation:", round(2*np.pi / w, 3))
""", """
6s^2 + 66 = 0 gives s = +-i sqrt(11) = +-3.3166i, and python-control's
poles at Kc = 10 are -6 and +-3.3166i: the third root -6 found by
factoring on p. 16 of the notes. Period 2 pi/3.317 = 1.894. This Kc = 10
and period 1.894 are the ultimate gain and period used by Ziegler-Nichols
tuning.
""", predict=True)

d.your_turn(4, """
Change the thermocouple to $\\tau_3 = 1$ (slower sensor):

$(s+1)(0.5s+1)(s+1) + K_c = 0 \\;\\Rightarrow\\;
0.5s^3 + 2s^2 + 2.5s + 1 + K_c = 0$

1. Build the Routh array by hand and find the largest stable $K_c$.
2. Which list would you pass to `routh` to check it?
""", """
1. Row 1: 0.5, 2.5; row 2: 2, 1 + Kc; row 3: (2 x 2.5 - 0.5(1 + Kc))/2
   = (4.5 - 0.5Kc)/2. Positive if Kc < 9. Kc_max = 9 (down from 10, as
   the poll in Part A predicted).
2. routh([0.5, 2, 2.5, 1 + Kc]).
""")

d.check("think-pair-share", """
Routh says "stable for $K_c < 10$". Would you run the plant at
$K_c = 9.5$? Why or why not?
""", """
No. 9.5 is stable on paper but its oscillation barely decays (look at
Kc = 9 in A2), and any model error or extra lag pushes it over. Practice
keeps a margin: Ziegler-Nichols uses 0.5 Kcu = 5 for P control.
""")

# ===================================================================== D
d.part("D", "PI Control Can Destabilize",
       "Coughanowr & LeBlanc, Ch. 13, Ex. 13.4", "coughanowr-ch13")

d.sub("""
### Ex. 13.4 (Lec 10 notes p. 18-19)

- Same loop as Fig. 13-1, but PI: $K_c = 5$, $\\tau_I = 0.25$
- By hand: $s^4 + 6s^3 + 11s^2 + 36s + 120 = 0$
- Routh: two sign changes, **unstable**
- $K_c = 5$ alone was stable. The integral mode added lag
""")

d.code("Code D1 -- Ex. 13.4: Routh, poles and the response", [
    "Same three checks as before, on one system",
], """
print("Routh column:", routh([1, 6, 11, 36, 120])[:, 0])
PI = 5 * (1 + 1 / (0.25 * s))                # Kc = 5, tauI = 0.25
loop = ct.feedback(PI * G2, H)
print("poles:", np.round(ct.poles(loop), 3))
y = ct.step_response(loop, t).outputs
print("largest |C| in 10 time units:", round(float(abs(y).max()), 1))
""", """
Routh column: 1, 6, 5, -108, 120: two sign changes (5 to -108, -108 to
120), as on p. 19. Poles: -3.80 +- 0.87j and +0.80 +- 2.70j, the pair in
the right half-plane. The response grows to about 2000 within 10 time
units.
""", predict=True)

d.code("Code D2 -- sweep tauI with Kc = 5", [
    "Which integral times are safe with this gain?",
    "Count poles in the right half-plane for each",
], """
for tauI in [0.25, 0.5, 1, 2, 5]:
    PI = 5 * (1 + 1 / (tauI * s))
    p = ct.poles(ct.feedback(PI * G2, H))
    n_rhp = np.sum(p.real > 1e-9)                # right half-plane
    print(f"tauI = {tauI:4}: max real part {p.real.max():6.3f},"
          f"  RHP poles {n_rhp}")
""", """
tauI 0.25: +0.795, 2 RHP poles; 0.5: +0.357, 2; 1: 0.000, 0 (on the
axis, the threshold); 2: -0.209, 0; 5: -0.175, 0. Strong integral action
(small tauI) destabilizes; tauI = 1 is the boundary for Kc = 5.
""", predict=True)

d.code("Code D3 -- the responses behind the table", [
    "Three integral times: unstable, threshold, stable",
], """
t2 = np.linspace(0, 20, 2001)
fig, ax = plt.subplots(figsize=(7, 5.25))
for tauI in [0.5, 1, 2]:
    PI = 5 * (1 + 1 / (tauI * s))
    y = ct.step_response(ct.feedback(PI * G2, H), t2).outputs
    ax.plot(t2, y, label=f"tauI = {tauI}")
ax.axhline(1, ls="--", color="k"); ax.set_ylim(-2, 4)
ax.set_xlabel("t"); ax.set_ylabel("C(t)"); ax.legend()
ax.grid(True); plt.show()
""", """
tauI = 2 settles at 1 (no offset: integral action). tauI = 1 oscillates
forever at constant amplitude (poles on the axis). tauI = 0.5 grows out
of the window. Integral action buys zero offset but costs stability
margin.
""")

d.your_turn(3, """
With $\\tau_I = 1$, Code D2 put two poles exactly on the imaginary axis.

1. What will the D3 curve for $\\tau_I = 1$ do as $t \\to \\infty$?
2. Read the oscillation frequency from the poles ($\\pm 2.449i$): what is
   the period?
""", """
1. Oscillate forever around 1 with constant amplitude.
2. 2 pi/2.449 = 2.57 time units (2.449 = sqrt(6)).
""")

d.check("cold-call", """
Session 2: PI removed the offset. Today: PI with small $\\tau_I$ went
unstable where P alone was stable. Explain the trade in one sentence.
""", """
The integral mode keeps acting on accumulated (old) error, which adds lag
to the loop; more lag means instability at a lower gain, so small tauI
removes offset fast but erodes the stability margin.
""")

d.slide("""
## Wrap-up

- Stable: all roots of $1 + G = 0$ in the left half-plane
- `ct.poles` gives the roots for numbers; `routh` gives the **range**
  of stable $K_c$
- Fig. 13-1 loop: $K_{cu} = 10$, oscillation at $\\sqrt{11}$
- Integral action and measurement lag both shrink the stable range

**Next:** advanced control strategies -- cascade, feedforward, ratio
""")

d.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), NB))
