#!/usr/bin/env python3
"""Generate network_diagram.pdf — the discovery artifact left on HR-WS01.

Looks like an internal IT topology doc a helpdesk tech would keep handy.
It is the moment the operator learns an OT network even EXISTS, and points
toward the file server and the engineering workstation — without naming any
register or credential. Reveals architecture only.
"""
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfgen import canvas

OUT = "/build/network_diagram.pdf"

W, H = landscape(A4)
c = canvas.Canvas(OUT, pagesize=landscape(A4))

NAVY = colors.HexColor("#0b3d62")
BLUE = colors.HexColor("#1f78b4")
TEAL = colors.HexColor("#0f8a8a")
GREY = colors.HexColor("#6b7280")
RED  = colors.HexColor("#b91c1c")
LGREY= colors.HexColor("#e5e7eb")


def box(x, y, w, h, label, sub="", fill=colors.white, edge=NAVY, tcol=NAVY):
    c.setStrokeColor(edge); c.setFillColor(fill); c.setLineWidth(1.4)
    c.roundRect(x, y, w, h, 4, stroke=1, fill=1)
    c.setFillColor(tcol)
    c.setFont("Helvetica-Bold", 9.5)
    c.drawCentredString(x + w/2, y + h - 14, label)
    if sub:
        c.setFont("Helvetica", 7.5); c.setFillColor(GREY)
        for i, line in enumerate(sub.split("\n")):
            c.drawCentredString(x + w/2, y + h - 26 - i*9, line)


def line(x1, y1, x2, y2, col=GREY, w=1.2, dash=None):
    c.setStrokeColor(col); c.setLineWidth(w)
    if dash:
        c.setDash(dash, 0)
    else:
        c.setDash()
    c.line(x1, y1, x2, y2)
    c.setDash()


# ── Header ──────────────────────────────────────────────────────────────────
c.setFillColor(NAVY); c.rect(0, H-22*mm, W, 22*mm, stroke=0, fill=1)
c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 16)
c.drawString(18*mm, H-13*mm, "AquaPure Industries — IT/OT Network Overview")
c.setFont("Helvetica", 9)
c.drawString(18*mm, H-19*mm, "West Plant  |  Document: NET-ARCH-002  |  CONFIDENTIAL — Internal IT Use Only")
c.setFont("Helvetica-Oblique", 8); c.setFillColor(LGREY)
c.drawRightString(W-18*mm, H-19*mm, "Maintained by: IT Support (john.smith)")

cx = W/2

# ── Internet / Edge ───────────────────────────────────────────────────────────
box(cx-45*mm, H-46*mm, 90*mm, 14*mm, "INTERNET / DMZ",
    "portal.aquapure.com  ·  www.aquapure.com", fill=colors.HexColor("#eef6fb"), edge=BLUE, tcol=BLUE)

# Firewall 1 (perimeter)
box(cx-22*mm, H-66*mm, 44*mm, 11*mm, "PERIMETER FIREWALL", fill=colors.HexColor("#fff3f3"), edge=RED, tcol=RED)
line(cx, H-46*mm, cx, H-55*mm, BLUE, 1.4)

# ── IT LAN ──────────────────────────────────────────────────────────────────
ity = H-120*mm
c.setFillColor(LGREY); c.roundRect(cx-130*mm, ity-6*mm, 150*mm, 44*mm, 6, stroke=0, fill=1)
c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 9)
c.drawString(cx-128*mm, ity+34*mm, "CORPORATE IT LAN   10.10.10.0/24")
line(cx, H-66*mm, cx, ity+40*mm, RED, 1.4)

box(cx-122*mm, ity+6*mm, 40*mm, 22*mm, "HR-WS01",
    "10.10.10.20\nHR / Helpdesk workstation\n(you are here)", edge=TEAL, tcol=TEAL)
box(cx-58*mm,  ity+6*mm, 40*mm, 22*mm, "FILE-SRV",
    "10.10.10.30\nDept file shares (SMB)\n\\\\FILE-SRV\\IT", edge=NAVY)
box(cx+6*mm,   ity+6*mm, 44*mm, 22*mm, "ENG-WS01",
    "10.10.10.40\nControl Systems Eng. WS\nVNC + PLC engineering", edge=NAVY)

# bus line through IT LAN
busy = ity+4*mm
line(cx-102*mm, busy, cx+28*mm, busy, GREY, 1.2)
for bx in (cx-102*mm, cx-38*mm, cx+28*mm):
    line(bx, busy, bx, ity+6*mm, GREY, 1.2)

# ── IT/OT Firewall ────────────────────────────────────────────────────────────
oty = ity-46*mm
box(cx-30*mm, oty+30*mm, 60*mm, 12*mm, "IT / OT FIREWALL",
    "only ENG-WS01 permitted into OT", fill=colors.HexColor("#fff3f3"), edge=RED, tcol=RED)
line(cx+28*mm, ity+6*mm, cx+28*mm, oty+42*mm, RED, 1.4)   # ENG-WS01 down to FW
line(cx, oty+30*mm, cx, oty+18*mm, RED, 1.4)

# ── OT LAN ──────────────────────────────────────────────────────────────────
c.setFillColor(colors.HexColor("#eafaf1")); c.roundRect(cx-90*mm, oty-30*mm, 130*mm, 44*mm, 6, stroke=0, fill=1)
c.setFillColor(TEAL); c.setFont("Helvetica-Bold", 9)
c.drawString(cx-88*mm, oty+10*mm, "OT / PROCESS NETWORK   10.20.30.0/24   (West Plant — restricted)")

box(cx-82*mm, oty-24*mm, 46*mm, 22*mm, "PLC-01",
    "10.20.30.10  ·  Modbus/TCP 502\nDosing controller\n(NaOH / pH loop)", edge=TEAL, tcol=TEAL)
box(cx-18*mm, oty-24*mm, 46*mm, 22*mm, "HMI / SCADA",
    "runs on ENG-WS01\nWest Plant dosing screen", edge=TEAL, tcol=TEAL)
line(cx, oty+18*mm, cx, oty-2*mm, TEAL, 1.2)
line(cx-59*mm, oty-2*mm, cx+5*mm, oty-2*mm, GREY, 1.2)
line(cx-59*mm, oty-2*mm, cx-59*mm, oty-2*mm, GREY, 1.2)

# ── Footer note ───────────────────────────────────────────────────────────────
c.setFillColor(GREY); c.setFont("Helvetica-Oblique", 7.5)
c.drawString(18*mm, 10*mm,
    "Note (IT): engineers reach PLC-01 from ENG-WS01 only. Process/setpoint docs live with Controls Eng. "
    "Do not expose OT to corporate Wi-Fi. — rev 2024")
c.showPage(); c.save()
print("wrote", OUT)
