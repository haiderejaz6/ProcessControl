#!/usr/bin/env python3
"""Build the companion notebook: full derivations and worked answers."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

OUT = os.path.join(HERE, "..", "derivations",
                   "PSE-823_Lec-10_Derivations.ipynb")
d = Deck()
d.title("Lec 10 Companion", "Full Derivations and Worked Answers",
        "Coughanowr & LeBlanc, Ch. 13", date=False)
d.setup(["SymPy for the polynomial algebra"], """
import sympy as sp
s, Kc = sp.symbols("s K_c")
""")

d.part("A", "The Fig. 13-1 Loop",
       "Coughanowr & LeBlanc, Ch. 13, Sec. 13.1", "coughanowr-ch13")
d.sub("""
### Closed loop

$\\dfrac{C}{R} = \\dfrac{K_c/((s+1)(0.5s+1))}{1 + \\frac{K_c}{(s+1)(0.5s+1)(s/3+1)}}
= \\dfrac{K_c(s/3 + 1)}{(s+1)(0.5s+1)(s/3+1) + K_c}$.

Final value for a unit step: $K_c/(1 + K_c)$ (0.667 at $K_c = 2$, 0.9 at
$K_c = 9$). Period at $K_c = 9$: poles $-0.07 \\pm 3.20i$, period
$2\\pi/3.20 = 1.97$.
""")

d.part("B", "Characteristic Equation",
       "Coughanowr & LeBlanc, Ch. 13, Sec. 13.2-13.3", "coughanowr-ch13")
d.sub("""
### Ex. 13.1 and the general-$K_c$ question

$1 + 10\\dfrac{0.5s+1}{s(2s+1)} = 0 \\Rightarrow 2s^2 + 6s + 10 = 0
\\Rightarrow s^2 + 3s + 5 = 0$, $s = -1.5 \\pm 1.658i$.

General $K_c$: $2s^2 + (1 + 0.5K_c)s + K_c = 0$. All coefficients
positive for $K_c > 0$; a quadratic with positive coefficients has both
roots in the left half-plane, so stable for every $K_c > 0$.
""")

d.part("C", "Routh",
       "Coughanowr & LeBlanc, Ch. 13, Sec. 13.4", "coughanowr-ch13")
d.sub("""
### Ex. 13.3 multiplied out

$(s+1)(\\tfrac s2+1)(\\tfrac s3+1) + K_c = \\tfrac16 s^3 + s^2 +
\\tfrac{11}{6}s + 1 + K_c$. Times 6: $s^3 + 6s^2 + 11s + 6(1+K_c)$.

Routh: row 1: $1, 11$; row 2: $6, 6(1+K_c)$; row 3:
$\\dfrac{6\\cdot 11 - 6(1+K_c)}{6} = 10 - K_c$; row 4: $6(1+K_c)$.
Stable for $-1 < K_c < 10$. At $K_c = 10$: $6s^2 + 66 = 0$, $s = \\pm i\\sqrt{11}$;
third root from $(s^2+11)(s - s_3) = s^3 + 6s^2 + 11s + 66$: $s_3 = -6$.
""")
d.code("Check -- SymPy expands the characteristic equation", [
    "Multiply out and factor at Kc = 10",
], """
ce = sp.expand(6 * ((s + 1)*(s/2 + 1)*(s/3 + 1) + Kc))
print(ce)
print(sp.factor(ce.subs(Kc, 10)))
""", """
Prints Kc*6 + s**3 + 6*s**2 + 11*s + 6, then (s + 6)*(s**2 + 11).
""")
d.sub("""
### Your Turn: slower sensor, $\\tau_3 = 1$

$(s+1)^2(0.5s+1) + K_c = 0.5s^3 + 2s^2 + 2.5s + 1 + K_c$.
Row 3: $\\dfrac{2(2.5) - 0.5(1 + K_c)}{2} = \\dfrac{4.5 - 0.5K_c}{2}$,
positive for $K_c < 9$. The ultimate gain drops from 10 to 9.
""")

d.part("D", "Ex. 13.4, PI Control",
       "Coughanowr & LeBlanc, Ch. 13, Ex. 13.4", "coughanowr-ch13")
d.sub("""
### Characteristic equation

$G_c = 5(1 + \\frac{1}{0.25s}) = \\dfrac{5(s + 4)}{s}$;
$G = \\dfrac{5(s+4)}{s(s+1)(0.5s+1)(s/3+1)} = \\dfrac{30(s+4)}{s(s+1)(s+2)(s+3)}$.
$1 + G = 0$: $s^4 + 6s^3 + 11s^2 + 36s + 120 = 0$.

Routh column: $1, 6, \\tfrac{6\\cdot11 - 36}{6} = 5,
\\tfrac{5\\cdot36 - 6\\cdot120}{5} = -108, 120$: two sign changes, two
right-half-plane roots.
""")
d.sub("""
### General $\\tau_I$ with $K_c = 5$

$G_c = 5\\dfrac{\\tau_Is + 1}{\\tau_Is}$; characteristic equation
$\\tau_Is(s+1)(s+2)(s+3) + 30(\\tau_Is + 1) = 0$, i.e.
$\\tau_I s^4 + 6\\tau_I s^3 + 11\\tau_I s^2 + 36\\tau_I s + 30 = 0$.
Divide by $\\tau_I$ and apply Routh: row 3 $= 5$, row 4 $= 36 - 36/\\tau_I$.
Stable for $\\tau_I > 1$; $\\tau_I = 1$ gives $5s^2 + 30 = 0$,
$s = \\pm i\\sqrt6 = \\pm 2.449i$ (period 2.57).
""")
d.write(OUT)
