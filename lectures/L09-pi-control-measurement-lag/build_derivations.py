#!/usr/bin/env python3
"""Build the companion notebook: full derivations and worked answers."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

OUT = os.path.join(HERE, "..", "derivations",
                   "PSE-823_Lec-09_Derivations.ipynb")
d = Deck()
d.title("Lec 9 Companion", "Full Derivations and Worked Answers",
        "Coughanowr & LeBlanc, Sec. 12.2-12.5", date=False)
d.setup(["SymPy for the symbolic checks"], """
import sympy as sp
s, tau, A, Kc, tauI, taum = sp.symbols("s tau A K_c tau_I tau_m",
                                       positive=True)
""")

d.part("A", "P Control, Load Change",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.2", "coughanowr-ch12")
d.sub("""
### Regulator transfer function

$\\dfrac{T'}{T_i'} = \\dfrac{1/(\\tau s+1)}{1 + K_cA/(\\tau s+1)}
= \\dfrac{1}{\\tau s + 1 + K_cA} = \\dfrac{A_2}{\\tau_1 s + 1}$,
$\\;A_2 = \\dfrac{1}{1 + K_cA}$.

Unit step in $T_i$: $T'(\\infty) = A_2$; offset $= 0 - A_2
= -\\dfrac{1}{1 + K_cA}$. $K_c = 20$, 5 C: $T'(\\infty) = 5/2.43 = 2.06$ C,
i.e. 41 percent of the disturbance remains.
""")

d.part("B", "PI Control, Load Change",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.3", "coughanowr-ch12")
d.sub("""
### Eq. 12.9 and the damping factor

$\\dfrac{T'}{T_i'} = \\dfrac{1/(\\tau s+1)}{1 + K_c(1 + \\frac{1}{\\tau_Is})
\\frac{A}{\\tau s+1}}$. Multiply through by $\\tau_Is(\\tau s+1)$:
$\\dfrac{\\tau_Is}{\\tau\\tau_Is^2 + \\tau_I(1 + K_cA)s + K_cA}$. Divide by
$K_cA$:

$\\tau_1^2 = \\dfrac{\\tau\\tau_I}{K_cA}$, $\\;2\\zeta\\tau_1 =
\\dfrac{\\tau_I(1 + K_cA)}{K_cA}$ $\\Rightarrow$
$\\zeta = \\dfrac12\\sqrt{\\dfrac{\\tau_I}{\\tau}}\\dfrac{1 + K_cA}{\\sqrt{K_cA}}$.
Final value of $s \\cdot \\frac1s \\cdot (\\ldots)$ is 0: no offset.
""")
d.code("Check -- SymPy reproduces the denominator", [
    "Simplify the closed loop and read off the polynomial",
], """
Gc = Kc * (1 + 1 / (tauI * s))
T_load = (1/(tau*s + 1)) / (1 + Gc*A/(tau*s + 1))
num, den = sp.fraction(sp.together(sp.simplify(T_load)))
print("numerator  :", sp.factor(num))
print("denominator:", sp.collect(sp.expand(den), s))
""", """
Numerator tau_I s; denominator A K_c + s tau_I (A K_c + 1) + s^2 tau tau_I,
as derived above.
""")
d.sub("""
### Your Turn: $\\tau_I$ for $\\zeta = 0.5$ at $K_c = 20$

$K_cA = 1.4286$: $\\zeta = 0.5\\sqrt{\\tau_I/5}\\,(2.4286/1.1952)
= 1.016\\sqrt{\\tau_I/5}$. Set $= 0.5$: $\\sqrt{\\tau_I/5} = 0.492$,
$\\tau_I = 1.21$ min. Poll: larger $\\tau_I$ raises $\\zeta$; $\\zeta$ as
a function of $K_cA$ has its minimum at $K_cA = 1$.
""")

d.part("C", "PI Control, Set-Point Change",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.4", "coughanowr-ch12")
d.sub("""
### Eq. 12.13

$\\dfrac{T'}{T_R'} = \\dfrac{K_c(1 + \\frac{1}{\\tau_Is})\\frac{A}{\\tau s+1}}
{1 + K_c(1 + \\frac{1}{\\tau_Is})\\frac{A}{\\tau s+1}}
= \\dfrac{\\tau_Is + 1}{\\tau_1^2s^2 + 2\\zeta\\tau_1s + 1}$, same $\\tau_1$,
$\\zeta$. Unit step: final value 1, offset 0. With P only the final value
is $K_cA/(1 + K_cA)$: 0.263, 0.417, 0.588, 0.877 for $K_c$ = 5, 10, 20, 100.
""")

d.part("D", "Measurement Lag",
       "Coughanowr & LeBlanc, Ch. 12, Sec. 12.5", "coughanowr-ch12")
d.sub("""
### Eq. 12.17 (P control)

$\\dfrac{T'}{T_R'} = \\dfrac{K_cA/(\\tau s+1)}{1 + \\frac{K_cA}{(\\tau s+1)(\\tau_ms+1)}}
= \\dfrac{K_cA(\\tau_ms+1)}{\\tau\\tau_ms^2 + (\\tau + \\tau_m)s + 1 + K_cA}$.
Divide by $1 + K_cA$: $\\tau_2^2 = \\dfrac{\\tau\\tau_m}{1 + K_cA}$,
$\\zeta_2 = \\dfrac{\\tau + \\tau_m}{2\\sqrt{\\tau\\tau_m(1 + K_cA)}}$.

$K_c = 20$, $\\tau_m = 1$: $\\zeta_2 = 6/(2\\sqrt{12.14}) = 0.86$. Final
value unchanged, $K_cA/(1 + K_cA)$, because $H(0) = 1$.
""")
d.write(OUT)
