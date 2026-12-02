#!/usr/bin/env python3
"""Build the companion notebook: full derivations and worked answers."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from lecture_kit import Deck  # noqa: E402

OUT = os.path.join(HERE, "..", "derivations",
                   "PSE-823_Lec-12_Derivations.ipynb")
d = Deck()
d.title("Lecture 12 Companion", "Full Derivations and Worked Answers",
        "Cecil Smith, Ch. 8, Sec. 8.3", date=False)
d.setup(["NumPy for the matrix check"], """
import numpy as np
""")

d.part("A", "Step-Response Model and Superposition",
       "Cecil Smith, Ch. 8, Sec. 8.3", "cecil-8.3")
d.sub("""
### Superposition

For moves $\\Delta m(j)$ at instants $j$:
$c(i) = \\sum_j \\Delta m(j)\\,s(i - j)$, with $s(k) = 0$ for $k \\le 0$
and $s(k) = s(N)$ for $k > N$.

Pulse: $+40$ at 0, $-40$ at 2. $C(1) = 150 + 40(-0.05) = 148.0$;
$C(2) = 150 + 40(-0.095) = 146.2$; $C(3) = 150 + 40(-0.125) - 40(-0.05)
= 147.0$ F.
""")

d.part("B", "Least-Squares Moves",
       "Cecil Smith, Ch. 8, Sec. 8.3", "cecil-8.3")
d.sub("""
### Normal equations

$\\Phi = (\\hat{\\mathbf e} - \\mathbf A\\Delta\\mathbf m)^T
(\\hat{\\mathbf e} - \\mathbf A\\Delta\\mathbf m)$.
$\\partial\\Phi/\\partial\\Delta\\mathbf m = -2\\mathbf A^T(\\hat{\\mathbf e}
- \\mathbf A\\Delta\\mathbf m) = 0 \\Rightarrow
\\mathbf A^T\\mathbf A\\,\\Delta\\mathbf m = \\mathbf A^T\\hat{\\mathbf e}$.

With move suppression, $\\Phi + k^2\\Delta\\mathbf m^T\\Delta\\mathbf m$
gives $(\\mathbf A^T\\mathbf A + k^2\\mathbf I)\\Delta\\mathbf m =
\\mathbf A^T\\hat{\\mathbf e}$.
""")
d.code("Check -- Cecil's 2 x 4 matrix and the first move", [
    "A for R = 4, L = 2 from s(1)..s(4)",
], """
A = np.array([[-0.05, 0.0], [-0.095, -0.05],
              [-0.125, -0.095], [-0.15, -0.125]])
K = np.linalg.inv(A.T @ A) @ A.T
print(K.round(3))
print("first move for e = 5:", round(float(K[0] @ np.full(4, 5.0)), 1))
""", """
Prints [[-14.052, -8.39, -0.343, 3.616], [18.309, 9.09, -3.052, -9.316]]
and -95.8: 5 x (-14.05 - 8.39 - 0.343 + 3.617) = 5 x (-19.17).
""")

d.part("C", "Steady State of the Loop",
       "Cecil Smith, Ch. 8, Sec. 8.3", "cecil-8.3")
d.sub("""
### Why every run ends at the same flow

At steady state the prediction equals the set point, so the total move
$\\sum\\Delta m$ satisfies $K\\sum\\Delta m = 5$ F. With the fitted gain
$K = -0.231$ F/(lb/min): $\\sum\\Delta m = -21.6$ lb/min, a final flow of
$108.8 - 21.6 = 87.2$ lb/min (Cecil, with the raw $s(13) = -0.225$:
$-22.2$; the controller in Fig. 8.28 settles at 87.1). Tuning ($k$, $L$,
$R$) changes the path, not the end point.
""")

d.part("D", "Robustness",
       "Cecil Smith, Ch. 8, Sec. 8.3", "cecil-8.3")
d.sub("""
### Why $k = 0$ fails with model error

With $k = 0$ the first move is sized so the **model** reaches the set
point almost at once (-1234 lb/min). A plant with 1.5 times the gain and
4 min more dead time responds 50 percent too much and later than
predicted; the model-error correction then demands an equally large
reverse move. Each correction overshoots the last: the loop behaves like
a feedback loop with too much gain (Lec 10). Move suppression shrinks
every move, which is the same as lowering the loop gain.
""")
d.write(OUT)
