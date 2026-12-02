#!/usr/bin/env python3
"""Build the companion notebook: full derivations and worked answers."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

OUT = os.path.join(HERE, "..", "derivations",
                   "PSE-823_Lec-11_Derivations.ipynb")
d = Deck()
d.title("Lecture 11 Companion", "Full Derivations and Worked Answers",
        "Coughanowr & LeBlanc, Ch. 17", date=False)

d.part("A", "Cascade Control",
       "Coughanowr & LeBlanc, Ch. 17, Sec. 17.1", "coughanowr-ch17")
d.sub("""
### Load transfer function of the cascade (Ex. 17.1)

Lags $g = 1/(s+1)$; load after lag 1; inner P loop $K_{c2}$ measures the
output of lag 2 (jacket); master $G_{c1}$ measures $C$ after lag 3.

Inner loop with load: $x_2 = g\\,[\\,gK_{c2}(m_1 - x_2) + U]$
$\\Rightarrow x_2 = \\dfrac{K_{c2}g^2}{1 + K_{c2}g^2}m_1
+ \\dfrac{g}{1 + K_{c2}g^2}U$.

Outer: $C = g\\,x_2$, $m_1 = -G_{c1}C$ ($R = 0$):
$$\\frac{C}{U} = \\frac{g\\cdot\\frac{g}{1 + K_{c2}g^2}}{1 + G_{c1}\\frac{K_{c2}g^2}{1 + K_{c2}g^2}g}$$
""")
d.sub("""
### Ex. 17.2: the inner loop as one block

$\\dfrac{10/(s+1)^2}{1 + 10/(s+1)^2} = \\dfrac{10}{s^2 + 2s + 11}
= \\dfrac{10/11}{\\frac{1}{11}s^2 + \\frac{2}{11}s + 1}$.

$\\tau = 1/\\sqrt{11} = 0.30$, $\\;2\\zeta\\tau = 2/11 \\Rightarrow
\\zeta = 1/\\sqrt{11} = 0.30$, gain $10/11$. Two critically damped lags of
1 time unit are replaced by a fast, underdamped element.
""")

d.part("B", "Feedforward Control",
       "Coughanowr & LeBlanc, Ch. 17, Sec. 17.2", "coughanowr-ch17")
d.sub("""
### Eqs. 17.3-17.5

$C = G_1G_pC_i + G_fG_pC_i + G_cG_pE$, $E = R - C$. With $R = 0$:
$C(1 + G_cG_p) = (G_1 + G_f)G_pC_i$, so
$$\\frac{C}{C_i} = \\frac{(G_1 + G_f)G_p}{1 + G_cG_p}$$
Zero for all $s$ if $G_f = -G_1 = -\\dfrac{1}{5s+1}$.

Feedforward only, $G_f = -fG_1$: $C/C_i = (1 - f)G_1G_p$, steady state
$(1 - f)$ per unit; $f = 0.8$ or $1.2$ leave $\\pm 2$ units of a 10-unit
step.
""")

d.part("C", "Ratio Control",
       "Coughanowr & LeBlanc, Ch. 17, Sec. 17.3", "coughanowr-ch17")
d.sub("""
### Steady-state ratio

$Q_B = \\dfrac{G_{m1}K_rG_cG_v}{1 + G_cG_vG_{m2}}Q_A + \\ldots$ With all
meters and the valve at gain 1:

- P only, $G_c = K_c$: $Q_B/Q_A = K_rK_c/(1 + K_c)$; $K_c = 0.5$ gives
  $2(0.333) = 0.67$. Within 5 percent of $K_r$ needs $K_c \\ge 19$.
- PI: $G_c(s) \\to \\infty$ as $s \\to 0$, so $Q_B/Q_A \\to K_r$ exactly.
""")
d.write(OUT)
