#!/usr/bin/env python3
"""Generate the credential loot for FILE-SRV's \\FILE-SRV\\IT share.

Produces:
  - passwords.xlsx   : an old IT credential workbook (portal/wifi/etc.) that
                       explicitly points to the KeePass vault for engineering creds
  - IT-Vault.kdbx    : KeePass DB (master 'aquapure') holding the ENG-WS01
                       credential for david.wilson + the lateral-movement flag
                       in the entry notes.
The realistic path: read the workbook -> it says "moved eng creds to the vault"
-> find IT-Vault.kdbx + the sticky note with the master password -> open it ->
recover david.wilson's ENG-WS01 login and the flag.
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from pykeepass import create_database

OUT = "/build"
os.makedirs(OUT, exist_ok=True)

ENG_USER = os.environ.get("ENG_USER", "david.wilson")
ENG_PASS = os.environ.get("ENG_PASS", "Wils0n.Eng!2024")
LAT_FLAG = os.environ.get("LATERAL_FLAG", "ICSSI{cr3d_r3us3_g0t_m3_t0_3ng_ws}")
KDBX_PW  = os.environ.get("KDBX_PW", "aquapure")

# ── passwords.xlsx ────────────────────────────────────────────────────────────
wb = Workbook()
ws = wb.active
ws.title = "Credentials"
hdr = ["System", "Host / URL", "Username", "Password", "Notes"]
ws.append(hdr)
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="0B3D62")
    c.alignment = Alignment(horizontal="center")

rows = [
    ["Employee Portal / VPN", "portal.aquapure.com", "(personal AD login)", "(your own)",
     "Self-service reset via Helpdesk tile"],
    ["Guest Wi-Fi", "AQUAPURE-GUEST", "-", "Refr3sh!Guest", "Rotates quarterly"],
    ["Corp Wi-Fi", "AQUAPURE-CORP", "wifi-svc", "C0rpWiFi#2023", "Do not share externally"],
    ["FILE-SRV local admin", "10.10.10.30", "fsadmin", "F1leSrv!Adm1n", "Break-glass only"],
    ["Backup NAS", "10.10.10.31", "backup", "B@ckup2024", "Nightly job"],
    ["Engineering / OT logins", "ENG-WS01 etc.", "-", "-",
     "MOVED to KeePass: IT-Vault.kdbx (this folder). Master pw on the sticky note."],
]
for r in rows:
    ws.append(r)
widths = [26, 26, 22, 20, 52]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[chr(64+i)].width = w
wb.save(f"{OUT}/passwords.xlsx")
print("wrote passwords.xlsx")

# ── IT-Vault.kdbx ─────────────────────────────────────────────────────────────
kp = create_database(f"{OUT}/IT-Vault.kdbx", password=KDBX_PW)
g_it  = kp.add_group(kp.root_group, "IT")
g_eng = kp.add_group(kp.root_group, "Engineering / OT")

kp.add_entry(g_it, "FILE-SRV local admin", "fsadmin", "F1leSrv!Adm1n",
             url="smb://10.10.10.30", notes="Break-glass only.")
kp.add_entry(g_it, "Backup NAS", "backup", "B@ckup2024", url="10.10.10.31")

eng = kp.add_entry(
    g_eng, "ENG-WS01 — David Wilson (Control Systems)", ENG_USER, ENG_PASS,
    url="ssh://10.10.10.40",
    notes=("Control Systems Engineer workstation. Has the West Plant PLC project "
           "and the dosing HMI (VNC). Reach OT from here only.\n\n"
           f"{LAT_FLAG}\n"))
kp.add_entry(g_eng, "HMI viewer (VNC) — ENG-WS01", ENG_USER, ENG_PASS,
             url="vnc://10.10.10.40:5901", notes="Same login as the workstation.")
kp.save()
print("wrote IT-Vault.kdbx")
