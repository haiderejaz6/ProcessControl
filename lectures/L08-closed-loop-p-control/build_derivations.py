#!/usr/bin/env python3
"""Build the companion notebook: full derivations and worked answers."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

OUT = os.path.join(HERE, "..", "derivations",
                   "PSE-823_Lec-08-09_Derivations.ipynb")
d = Deck()
d.title("Lec 8-9 Companion", "Full Derivations and Worked Answers",
        "Coughanowr & LeBlanc, Ch. 11 and Sec. 12.1", date=False)

d.part("A", "Closed-Loop Transfer Functions",
       "Coughanowr & LeBlanc, Ch. 11", "coughanowr-ch11")
d.sub("""
### Single loop by elimination (Fig. 11-6)

$E = R - HC$, $\\;M = G_cG_1E$, $\\;C = G_2(M + U)$.

Substitute: $C = G_2G_1G_c(R - HC) + G_2U$. Collect $C$:
$C(1 + G_cG_1G_2H) = G_cG_1G_2R + G_2U$. With $G = G_cG_1G_2H$:

$$C = \\frac{G_cG_1G_2}{1 + G}R + \\frac{G_2}{1 + G}U$$
""")
d.sub("""
### Ex. 11.1 and Ex. 11.2

Ex. 11.1: loop $G = G_cG_1G_2G_3H_1H_2$. Forward paths: $R \\to C$:
$G_cG_1G_2G_3$; $U_1 \\to C$: $G_2G_3$; $U_2 \\to B$: $G_3H_1H_2$. Each over
$1 + G$.

Ex. 11.2: inner loop $G_a = \\dfrac{G_{c2}G_1}{1 + G_{c2}G_1H_2}$; then
$\\dfrac{C}{R} = \\dfrac{G_{c1}G_aG_2G_3}{1 + G_{c1}G_aG_2G_3H_1}$.
""")
d.sub("""
### Your Turn (Part A), worked

$G_c = K_c$, $G_1 = 1$, $G_2 = 1/(2s+1)$, $H = 1$:
$\\dfrac{C}{R} = \\dfrac{K_c/(2s+1)}{1 + K_c/(2s+1)} = \\dfrac{K_c}{2s + 1 + K_c}$,
$\\;\\dfrac{C}{U} = \\dfrac{1}{2s + 1 + K_c}$. Shared denominator
$2s + 1 + K_c$.
""")

d.part("B", "P Control of the Stirred-Tank Heater",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.1", "coughanowr-ch12")
d.sub("""
### Servo transfer function and offset

$\\dfrac{T'}{T_R'} = \\dfrac{K_cA/(\\tau s+1)}{1 + K_cA/(\\tau s+1)}
= \\dfrac{K_cA}{\\tau s + 1 + K_cA} = \\dfrac{A_1}{\\tau_1 s + 1}$,
$\\;A_1 = \\dfrac{K_cA}{1 + K_cA}$, $\\;\\tau_1 = \\dfrac{\\tau}{1 + K_cA}$.

Unit step, final value theorem: $T'(\\infty) = A_1$; offset
$= 1 - A_1 = \\dfrac{1}{1 + K_cA}$. For a 5 C step multiply by 5.
""")
d.sub("""
### Ex. 12.1 numbers ($\\tau = 5$ min, $A = 1/14$)

| $K_c$ | $K_cA$ | $\\tau_1$ (min) | offset (C) |
|---|---|---|---|
| 5 | 0.357 | 3.68 | 3.68 |
| 10 | 0.714 | 2.92 | 2.92 |
| 20 | 1.429 | 2.06 | 2.06 |
| 100 | 7.143 | 0.61 | 0.61 |

(For this system $\\tau_1$ in minutes and the offset in C happen to be
equal, because $\\tau = 5$ and the step is 5 C.)
""")
d.code("Check -- the table from the formulas", [
    "Plain arithmetic, no simulation",
], """
A, tau = 1 / 14, 5.0
for Kc in [5, 10, 20, 100]:
    KA = Kc * A
    print(Kc, round(KA, 3), round(tau / (1 + KA), 2),
          round(5 / (1 + KA), 2))
""", """
Prints the four rows of the table above.
""")

d.part("C", "Answers to the Part C Questions",
       "Coughanowr & LeBlanc, Ch. 12, Ex. 12.1", "coughanowr-ch12")
d.sub("""
### Doubling $A$, and the two students

Offset and $\\tau_1$ depend on $K_c$ and $A$ only through $K_cA$.
Doubling $A$ at $K_c = 20$ gives $K_cA = 2.86$: offset $5/3.86 = 1.30$ C.
$K_c = 20$ with $A$, and $K_c = 10$ with $2A$, both have $K_cA = 1.43$:
identical responses ($\\tau_1 = 2.06$ min, offset 2.06 C).
""")
d.write(OUT)
