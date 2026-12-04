#!/usr/bin/env python3
"""Build the weekly class worksheets (student copy and answer key).

    python3 lectures/worksheets/build_worksheets.py

One worksheet per lecture, in the same Part order as the slides, so
students fill it in while the lecture runs. Items are short: fill in the
blank, hand calculation, "what will the plot show", and a closing check.
They double as a pseudo quiz (points per item, total at the end). The
answer key is a separate file with the same layout and the answers in
colour. Edit the WORKSHEETS data below, not the generated files.
"""
import os

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
KEY_COLOR = RGBColor(0x1E, 0x7B, 0x34)

# item = (kind, points, prompt, answer, answer_lines)
WORKSHEETS = [
    {
        "file": "PSE-823_Lec-11_Worksheet_Advanced-Control-Strategies",
        "title": "Lecture 11 Worksheet: Advanced Control Strategies",
        "source": "Coughanowr & LeBlanc, Ch. 17 (cascade, feedforward, ratio)",
        "intro": "Follow the lecture and fill this in as we go. Each item "
                 "says where in the lecture it comes from. Hand calculations "
                 "only; no laptop needed.",
        "parts": [
            ("Part A -- Cascade control", [
                ("Fill in", 1,
                 "In a single loop the controller reacts only ______ the "
                 "controlled variable has moved. In cascade, the inner "
                 "(slave) loop controls the ______ variable (the jacket "
                 "temperature).",
                 "after; intermediate (jacket temperature)", 2),
                ("Predict", 2,
                 "Three cases with a load step U = 4: no control, single-loop "
                 "PI, cascade. Rank their peak deviations from smallest to "
                 "largest, then give the no-control final value.",
                 "Cascade (0.42) < single loop PI (1.77) < no control (4). "
                 "Without control C settles at 4, the full load step "
                 "(steady-state gain of the two lags is 1).", 3),
                ("Calculate", 4,
                 "Ex. 17.2: inner P loop, Kc2 = 10, around 1/(s+1)^2. "
                 "(a) Show the closed loop is (10/11)/((1/11)s^2 + (2/11)s + 1). "
                 "(b) Find tau and zeta, and compare with the open lags "
                 "(tau = 1, zeta = 1).",
                 "(a) 10/((s+1)^2 + 10) = 10/(s^2 + 2s + 11); divide numerator "
                 "and denominator by 11. (b) tau^2 = 1/11 so tau = 0.30; "
                 "2 zeta tau = 2/11 so zeta = 0.30. The inner loop replaces "
                 "two sluggish lags by a fast, underdamped element, so the "
                 "outer loop sees much less lag.", 6),
                ("Predict", 1,
                 "Raising the slave gain Kc2 from 1 to 30: does the peak "
                 "deviation of the kettle get larger or smaller? Why?",
                 "Smaller (peaks about 1.57, 0.91, 0.42, 0.18 for Kc2 = 1, 3, "
                 "10, 30). The inner loop cancels more of the disturbance "
                 "before it leaves the jacket.", 3),
                ("Check", 2,
                 "The disturbance now enters directly in the kettle, after "
                 "the jacket. Does cascade control still help? One sentence.",
                 "Hardly. The inner loop only corrects disturbances it "
                 "encloses; a load outside it is seen first by the master, "
                 "as in a single loop.", 3),
            ]),
            ("Part B -- Feedforward control", [
                ("Fill in", 1,
                 "The ideal feedforward controller makes G1 + Gf = ______, "
                 "so Gf = ______.",
                 "0; -G1 = -1/(5s+1)", 2),
                ("Calculate", 2,
                 "The disturbance path becomes G1 = 2/(5s+1) (twice the "
                 "gain). What is the ideal Gf?",
                 "Gf = -G1 = -2/(5s+1).", 2),
                ("Predict", 2,
                 "Gf = -1/(5s+1), Gf = -1 and Gf = -0.5 on a 10-unit step "
                 "in Ci. Which gives zero response? Which two dip below zero?",
                 "Gf = -G1 gives zero. Gf = -1 (dips to about -2.7) and "
                 "Gf = -0.5 (dips to about -1.1) act too early: the "
                 "steady-state gain is right, the dynamics are not.", 3),
                ("Calculate", 3,
                 "Feedforward alone, no feedback, with Gf = -0.8 G1 (a 20 "
                 "percent model error), Ci step of 10. What deviation "
                 "remains at steady state, and with what sign for "
                 "Gf = -1.2 G1?",
                 "Steady-state gain of (G1 + Gf)Gp is 1 - 0.8 = 0.2, so "
                 "+2 units. For -1.2 G1 it is 1 - 1.2 = -0.2, so -2 units. "
                 "Feedforward is only as good as its model, so it is paired "
                 "with feedback.", 3),
                ("Check", 1,
                 "Feedforward needs a measurement of (a) the controlled "
                 "variable, (b) the disturbance, (c) both?",
                 "(b) for the feedforward part. The industrial standard "
                 "uses both: (b) for the fast correction, (a) for feedback "
                 "trim of model error.", 2),
            ]),
            ("Part C -- Ratio control", [
                ("Fill in", 1,
                 "In ratio control stream A is ______ (only measured) and "
                 "stream B is controlled to ______ times the measured A.",
                 "wild; Kr (the desired ratio)", 2),
                ("Calculate", 3,
                 "Flow loop on B with a P controller, Gv = Gm1 = Gm2 = 1. "
                 "(a) Find the steady-state ratio QB/QA. (b) How large must "
                 "Kc be for the ratio to be within 5 percent of Kr?",
                 "(a) Kr Kc/(1 + Kc). (b) Kc/(1 + Kc) >= 0.95 gives "
                 "Kc >= 19. With PI any Kc gives the exact ratio.", 4),
                ("Predict", 1,
                 "Kr = 2, P-only flow controller with Kc = 0.5. What ratio "
                 "does QB/QA settle at?",
                 "2 x 0.5/1.5 = 0.67, far from 2. PI action fixes this.", 2),
                ("Discuss", 2,
                 "A furnace burns fuel with air in ratio control. If the "
                 "air supply might fail, which stream is the wild stream A "
                 "and which is the controlled stream B? Why?",
                 "Air is measured (wild) and fuel is controlled: if air "
                 "drops, the fuel set point drops with it, so the furnace "
                 "never runs fuel-rich.", 3),
            ]),
            ("Summary table", [
                ("Complete", 3,
                 "Fill in the table.\n"
                 "Cascade: measures ______; fixes ______.\n"
                 "Feedforward: measures ______; fixes ______.\n"
                 "Ratio: measures ______; keeps ______.",
                 "Cascade: an intermediate variable; disturbances inside "
                 "the inner loop. Feedforward: the disturbance; slow "
                 "feedback response (if the model is good). Ratio: a wild "
                 "flow; the blend at Kr.", 6),
            ]),
        ],
    },
    {
        "file": "PSE-823_Lec-12_Worksheet_Model-Predictive-Control",
        "title": "Lecture 12 Worksheet: Model Predictive Control",
        "source": "Cecil Smith, Ch. 8, Sec. 8.3 (reactor with a once-through "
                  "jacket, Table 8.3)",
        "intro": "Follow the lecture and fill this in as we go. Use "
                 "s(1) = -0.05, s(2) = -0.095, s(3) = -0.125 where needed. "
                 "Hand calculations only; no laptop needed.",
        "parts": [
            ("Part A -- The model", [
                ("Fill in", 1,
                 "A step test cuts the cooling water by 20 lb/min. The "
                 "model is s(k) = c(k) / ______, the response per ______ "
                 "lb/min.",
                 "-20; +1", 2),
                ("Short answer", 2,
                 "Why divide by -20 instead of using c(k) itself as the "
                 "model?",
                 "The model must be per unit change of the input. "
                 "Dividing by the signed change makes s(k) usable for any "
                 "move size and direction through superposition.", 3),
                ("Calculate", 3,
                 "A pulse of +40 lb/min for 30 min is two steps: +40 at "
                 "k = 0 and -40 at k = 2. Compute C(3) = "
                 "150 + 40 s(3) - 40 s(1) by hand.",
                 "150 + 40(-0.125) - 40(-0.05) = 150 - 5.0 + 2.0 = 147.0 F.", 3),
                ("Predict", 1,
                 "The pulse is changed to 45 min instead of 30 min. What "
                 "changes in the second step?",
                 "It moves from k = 2 to k = 3 (45 min = 3 sampling "
                 "instants): s(k - 3) replaces s(k - 2).", 2),
            ]),
            ("Part B -- Predict, then choose the moves", [
                ("Fill in", 1,
                 "Column j of the dynamic matrix A is the step response "
                 "shifted down by ______ rows. A has R rows and L columns "
                 "with R ______ L, so the moves come from ______.",
                 "j; larger than (>); least squares", 3),
                ("Calculate", 3,
                 "First row of the controller matrix: "
                 "dm = -14.05 e1 - 8.39 e2 - 0.343 e3 + 3.617 e4. "
                 "(a) All four predicted errors = 5 F: find the first move. "
                 "(b) All four errors = 1 F: find it with no new arithmetic.",
                 "(a) 5(-14.05 - 8.39 - 0.343 + 3.617) = 5(-19.17) = -95.8 "
                 "lb/min. (b) -19.17 lb/min: the controller is linear, so "
                 "it scales with the error.", 4),
                ("Check", 1,
                 "The first move is -95.8 lb/min from a steady flow of "
                 "108.8 lb/min. Is that sensible for a real valve? "
                 "(a) yes (b) no. Why?",
                 "(b). It cuts the water to about 13 lb/min to gain 5 F; "
                 "the model says the response is slow, so the controller "
                 "is aggressive. Move suppression and constraints fix this.",
                 3),
            ]),
            ("Part C -- The MPC loop", [
                ("Order", 3,
                 "Number the steps of one pass of the loop in the correct "
                 "order (1-6): ___ apply the move and go to the next minute; "
                 "___ measure the plant; ___ predict the next R minutes "
                 "with no new move; ___ compute the model error; ___ keep "
                 "the flow above its limit; ___ compute the best first move.",
                 "1 measure the plant; 2 compute the model error; 3 predict "
                 "the next R minutes; 4 compute the best first move; 5 keep "
                 "the flow above its limit; 6 apply the move, next minute.",
                 4),
                ("Short answer", 2,
                 "The controller plans L moves but applies only the first. "
                 "Why?",
                 "A new measurement arrives next minute. Re-planning with "
                 "fresh information corrects for model error and "
                 "disturbances: the receding horizon is what makes MPC a "
                 "feedback controller.", 3),
                ("Predict", 2,
                 "Move suppression k is increased from 0.05 to 0.5. What "
                 "happens to (a) the size of the first move and (b) the "
                 "time to reach the new set point? (c) What is the final "
                 "change in flow for a +5 F set point, given the gain "
                 "-0.231 F per lb/min?",
                 "(a) smaller, (b) longer. (c) 5 / -0.231 = -21.6 lb/min: "
                 "the steady state is fixed by the model gain; k only "
                 "changes the path.", 4),
                ("Calculate", 1,
                 "Which numbered step above changes if the set point is "
                 "+3 F instead of +5 F, and what changes in it?",
                 "Step 4, the best first move: the 5.0 in the error "
                 "(5.0 minus prediction) becomes 3.0.", 2),
                ("Discuss", 2,
                 "Operators complain the cooling-water valve moves too "
                 "much. Name two settings you could change and what each "
                 "costs.",
                 "Raise k (move suppression) or reduce L (number of "
                 "moves). Both give smaller, smoother moves at the cost of "
                 "a slower approach to the set point.", 3),
            ]),
            ("Part D -- Constraints and a wrong model", [
                ("Predict", 1,
                 "With a floor of 80 lb/min on the flow, does the "
                 "temperature reach the set point faster or slower than "
                 "with a floor of 0? What now limits the speed: the tuning "
                 "or the constraint?",
                 "Slower (about 76 min against about 14 min). The "
                 "constraint, not k, sets the speed.", 3),
                ("Short answer", 2,
                 "The plant gain is really 50 percent higher and the dead "
                 "time 4 min longer than the model. Why is the k = 0 "
                 "controller the worst here, although it was best with a "
                 "perfect model?",
                 "It trusts the model completely and makes huge moves. "
                 "With extra gain and dead time each move overshoots and "
                 "the next overcorrects, so it goes unstable. Move "
                 "suppression buys robustness.", 3),
                ("Check", 2,
                 "MPC and PID both use feedback. What does MPC use that "
                 "PID does not?",
                 "An explicit process model, used to predict future errors "
                 "and plan moves over a horizon, and it can respect "
                 "constraints while doing so.", 3),
            ]),
        ],
    },
]


def lines(doc, n):
    for _ in range(n):
        p = doc.add_paragraph("_" * 78)
        p.paragraph_format.space_after = Pt(6)
        p.runs[0].font.color.rgb = RGBColor(0xAA, 0xAA, 0xAA)


def build(ws, key):
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Inches(0.9)
    sec.top_margin = sec.bottom_margin = Inches(0.8)
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    h = doc.add_heading("PSE-823: Advanced Process Dynamics and Control", 1)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    doc.add_heading(ws["title"] + ("  (ANSWER KEY)" if key else ""), 2)
    doc.add_paragraph(f"Source: {ws['source']}")
    if not key:
        doc.add_paragraph("Name: ______________________    "
                          "Date: ______________    Score: ______ / ______")
    doc.add_paragraph(ws["intro"])

    total = 0
    n = 0
    for part, items in ws["parts"]:
        doc.add_heading(part, 3)
        for kind, pts, prompt, ans, nlines in items:
            n += 1
            total += pts
            p = doc.add_paragraph()
            r = p.add_run(f"{n}. [{kind}, {pts} pt{'s' if pts > 1 else ''}] ")
            r.bold = True
            p.add_run(prompt)
            if key:
                a = doc.add_paragraph()
                ra = a.add_run("Answer: " + ans)
                ra.font.color.rgb = KEY_COLOR
                ra.bold = True
            else:
                lines(doc, nlines)
    doc.add_paragraph().add_run(f"Total: {total} points").bold = True
    path = os.path.join(HERE, ws["file"] + ("_KEY" if key else "") + ".docx")
    doc.save(path)
    print("wrote", path, f"({n} items, {total} pts)")


if __name__ == "__main__":
    for w in WORKSHEETS:
        build(w, False)
        build(w, True)
