#!/usr/bin/env python3
"""Generate PID_WestPlant_Dosing.pdf — the P&ID the operator finds on ENG-WS01.

This gives the PHYSICAL meaning of the process: caustic (NaOH) is dosed to raise
pH; overdosing makes the water dangerously alkaline (the Oldsmar failure mode).
Combined with tag_database.csv (the LOGICAL tag->register mapping), the operator
can deduce that NAOH_DOSING_SP @ 40001 is the dangerous setpoint. Neither file
alone spells it out — synthesis required.
"""
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfgen import canvas

OUT = "/build/PID_WestPlant_Dosing.pdf"
W, H = landscape(A4)
c = canvas.Canvas(OUT, pagesize=landscape(A4))

NAVY=colors.HexColor("#0b3d62"); TEAL=colors.HexColor("#0f8a8a")
GREY=colors.HexColor("#6b7280"); RED=colors.HexColor("#b91c1c")
BLUE=colors.HexColor("#1f78b4"); LBLUE=colors.HexColor("#dcefff")


def tank(x, y, w, h, label, sub=""):
    c.setStrokeColor(NAVY); c.setFillColor(LBLUE); c.setLineWidth(1.4)
    c.roundRect(x, y, w, h, 6, stroke=1, fill=1)
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(x+w/2, y+h-13, label)
    if sub:
        c.setFont("Helvetica", 7); c.setFillColor(GREY)
        c.drawCentredString(x+w/2, y+h-23, sub)


def instr(x, y, tag, r=9):
    c.setStrokeColor(TEAL); c.setFillColor(colors.white); c.setLineWidth(1.2)
    c.circle(x, y, r, stroke=1, fill=1)
    c.setFillColor(TEAL); c.setFont("Helvetica-Bold", 6.5)
    c.drawCentredString(x, y-2.5, tag)


def pipe(x1, y1, x2, y2, w=2.0):
    c.setStrokeColor(BLUE); c.setLineWidth(w); c.setDash()
    c.line(x1, y1, x2, y2)


def arrow(x, y, dx=8):
    c.setFillColor(BLUE)
    c.line(x, y, x-dx, y+3); c.line(x, y, x-dx, y-3)


# Header
c.setFillColor(NAVY); c.rect(0, H-20*mm, W, 20*mm, stroke=0, fill=1)
c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 15)
c.drawString(16*mm, H-12*mm, "AquaPure West Plant — P&ID: Caustic Dosing & pH Control")
c.setFont("Helvetica", 8.5)
c.drawString(16*mm, H-17.5*mm, "Drawing PID-WP-DOSE-01  |  Controls Eng: D. Wilson  |  PLC-01  |  CONFIDENTIAL")

yb = H-105*mm  # baseline for the process train

# Raw water in
c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8)
c.drawString(18*mm, yb+44*mm, "RAW WATER IN")
pipe(18*mm, yb+40*mm, 52*mm, yb+40*mm); arrow(52*mm, yb+40*mm)
instr(40*mm, yb+50*mm, "FT101")

# NaOH day tank + dosing pump
tank(54*mm, yb+30*mm, 34*mm, 40*mm, "NaOH DAY TANK", "sodium hydroxide (caustic)")
instr(71*mm, yb+74*mm, "LT102")
# dosing pump
c.setStrokeColor(NAVY); c.setFillColor(colors.white); c.circle(71*mm, yb+18*mm, 7*mm, stroke=1, fill=1)
c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 6.5); c.drawCentredString(71*mm, yb+16*mm, "P-DOSE")
pipe(71*mm, yb+30*mm, 71*mm, yb+25*mm)
pipe(71*mm, yb+11*mm, 71*mm, yb+2*mm); pipe(71*mm, yb+2*mm, 104*mm, yb+2*mm)
pipe(104*mm, yb+2*mm, 104*mm, yb+18*mm); arrow(104*mm, yb+18*mm)

# Mix / reaction basin
tank(104*mm, yb+8*mm, 40*mm, 34*mm, "MIX BASIN", "caustic blends with raw water")
instr(124*mm, yb+50*mm, "AT/pH")   # pH analyzer
pipe(124*mm, yb+42*mm, 124*mm, yb+50*mm)
pipe(52*mm, yb+40*mm, 104*mm, yb+40*mm)  # raw water into mix top
arrow(104*mm, yb+40*mm)

# pH analyzer label
c.setFillColor(RED); c.setFont("Helvetica-Bold", 7.5)
c.drawCentredString(124*mm, yb+62*mm, "pH (PH_AI)")

# Clearwell
pipe(144*mm, yb+22*mm, 168*mm, yb+22*mm); arrow(168*mm, yb+22*mm)
tank(168*mm, yb+8*mm, 40*mm, 40*mm, "CLEARWELL", "treated storage")
instr(188*mm, yb+56*mm, "LT103")
# chlorine dosing into clearwell
c.setFillColor(NAVY); c.setFont("Helvetica", 7); c.drawCentredString(188*mm, yb+50*mm, "Cl2 dosing")

# Distribution out
pipe(208*mm, yb+22*mm, 242*mm, yb+22*mm); arrow(242*mm, yb+22*mm)
instr(225*mm, yb+32*mm, "FT103")
c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8)
c.drawString(214*mm, yb+44*mm, "TO DISTRIBUTION")

# ── Control narrative / notes box ─────────────────────────────────────────────
ny = 18*mm
c.setStrokeColor(GREY); c.setFillColor(colors.HexColor("#f8fafc")); c.setLineWidth(1)
c.roundRect(16*mm, ny, 262*mm, 36*mm, 4, stroke=1, fill=1)
c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8.5)
c.drawString(20*mm, ny+28*mm, "CONTROL NARRATIVE")
c.setFillColor(colors.black); c.setFont("Helvetica", 7.8)
notes = [
    "1. The dosing pump (P-DOSE) injects sodium hydroxide (NaOH, caustic soda) to RAISE pH of the raw water. Normal product pH ~ 7.2.",
    "2. NaOH dose is regulated to the operator setpoint (NaOH dosing SP). Normal setpoint = 111 ppm. Caustic is corrosive; over-dosing drives pH sharply UP.",
    "3. SAFETY: there is NO automatic high-dose interlock on PLC-01 (legacy). pH-HIGH (> 8.5) is alarm-only. An excessive NaOH setpoint will make finished water",
    "   dangerously alkaline before anyone is forced to intervene — the same failure exploited at Oldsmar, FL (2021).",
    "4. Cl2 dosing (chlorine) is independent and does not affect pH. Flow, pump-speed and pressure loops do not change product alkalinity.",
]
for i, n in enumerate(notes):
    c.drawString(20*mm, ny+22*mm - i*5.2*mm, n)

c.setFillColor(GREY); c.setFont("Helvetica-Oblique", 7)
c.drawRightString(W-16*mm, 10*mm, "Register/tag assignments: see commissioning export tag_database.csv (this workstation).")
c.showPage(); c.save()
print("wrote", OUT)
