# Concept explainers

Animated decks (Manim + manim-slides, 4:3, light and dark) that sit beside a lecture notebook and the
handwritten board notes.

| Lecture | Source | Page |
|---|---|---|
| Lec 9 Transient response of simple control systems | `l09_explainer.py` | `L09_Transient_Response_explainer.html` |
| Lec 10 Stability (Routh) and controller tuning | `l10_explainer.py` | `L10_Stability_Tuning_explainer.html` |
| Lec 11 Advanced control strategies (Ch. 17) and model predictive control (Cecil Sec. 8.3), one merged lecture and one deck | `l11_explainer.py` | `L11_Advanced_Control_explainer.html` |

`l12_explainer.py` and its page are the earlier stand-alone MPC deck; they are superseded by the merged Lec 11 deck and are no longer built by `build.py`.

`common.py` holds the shared scene base class (header strip, diagram builder, code chunks, board and worksheet cues).

## How a concept is taught

Every concept runs in the same order: picture, block diagram (the loop strip in the top right corner
lights the active path), sketch of the expected response, **GO TO BOARD** cue (with the page numbers of
the handwritten notes and the derivation steps), boxed transfer-function result, then python-control code
and the real response, then a **GO TO WORKSHEET Qn** cue. Code never appears before the board work.
Every code chunk runs while the deck is rendered, so the response drawn is what python-control computed.

Three "predict, then click" prompts only.

## Presenting

`→` / `Space` next, `←` back, `S` speaker view with notes, `F` full screen. reveal.js loads from a CDN.
The page picks light (07:00 to 18:59) or dark by the clock; the ☀/☾ button switches; `?theme=light` forces one.

## Re-rendering

```bash
pip install manim manim-slides control   # LaTeX (texlive-latex-extra, dvisvgm) is needed for the equations
python explainers/build.py --lec 10        # both themes, about 25 minutes each (--lec 9..12, --theme dark|light)
EXPLAINER_FAST=1 EXPLAINER_ONLY=A,B manim-slides render explainers/l10_explainer.py L10Explainer   # quick preview of some acts
```

The worksheets that go with these decks live in `worksheets/ws09/` to `ws11/` (ws12 is superseded by the merged WS11 v3) (LaTeX, plots from python-control).
