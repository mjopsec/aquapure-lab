# Operation ClearWater — Platform Room Content (Tasks, Hints, Flags)

> Author copy for the ICSSI TryHackMe-style platform. Each task block below maps
> to one room task: player-facing text, the questions/answers, graduated hints,
> and the flag. **Answers and the walkthrough are instructor-only** — publish only
> the player-facing prose, the question prompts, and (optionally) the hints.

Difficulty: **Easy** · Theme: IT→OT, Oldsmar-inspired · Flag format: `ICSSI{...}`

Attacker box: your own Kali. First, point DNS at the lab:
`sudo sh -c 'echo "nameserver <IP_DNS>" > /etc/resolv.conf'`

---

## Task 1 — Reconnaissance

**Player text:**
Every operation starts with understanding the target. AquaPure has a public web
presence. Profile the company: who works there, how their email addresses are
formed, and — most importantly — any sign that they run industrial control
(OT) technology. A careless web admin has also left something they shouldn't.

**Questions**
1. What is AquaPure's corporate email address format? — `firstname.lastname@aquapure.com`
2. Which employee works in IT Support / Helpdesk? — `John Smith`
3. Which employee is the Control Systems Engineer? — `David Wilson`
4. Name one OT technology AquaPure uses (from the careers page). — `Modbus TCP` (also accept Allen-Bradley/Rockwell, SCADA, Wonderware/ScadaBR)
5. Recon flag — `ICSSI{r3c0n_4qu4pur3_3mpl0y33_h4rv3st}`

**Hints**
- (H1) Browse `http://www.aquapure.com` — read the team/leadership and careers pages.
- (H2) Job postings often leak the exact tech stack a company runs internally.
- (H3) Web servers expose more than the homepage. Check `robots.txt` and the
  `/.well-known/` directory. `curl http://www.aquapure.com/.well-known/security.txt`.

---

## Task 2 — Initial Access

**Player text:**
AquaPure exposes an employee remote-access portal. Combine your recon (valid
usernames + the email/username format) with a weak, seasonal password and try a
careful password spray. One account will give.

**Questions**
1. Which valid account did you recover? — `john.smith`
2. What password worked? — `Summer2025!`
3. Initial-access flag — `ICSSI{spr4y3d_4nd_pr4y3d_v4l1d_4cc0unts}`

**Hints**
- (H1) The portal is at `http://portal.aquapure.com`. Usernames likely follow the
  same scheme as the email local-part (e.g. `john.smith`).
- (H2) Password spraying = one password, many users (avoids lockout). Try common
  seasonal patterns for the current period, e.g. `Season<Year>!`.
- (H3) The IT helpdesk user is the weakest link. `john.smith : Summer2025!`.
  After login, read the dashboard / IT notice carefully — it tells you what else
  that password unlocks.

---

## Task 3 — Foothold & Discovery

**Player text:**
The portal notice hints that the same credentials work for remote shell access
to the user's own workstation. Get a foothold on the corporate network and look
around — you need to understand how IT connects to everything else.

**Questions**
1. What is the hostname of the workstation you landed on? — `HR-WS01`
2. According to the diagram you find, what subnet is the OT / process network? — `10.20.30.0/24`
3. Which single host is permitted to reach the OT network? — `ENG-WS01`
4. Foothold flag — `ICSSI{f00th0ld_0n_th3_1t_w0rkst4t10n}`

**Hints**
- (H1) Credential reuse: the portal password also works over SSH. The portal
  named the gateway — `ssh john.smith@remote.aquapure.com -p 2222` (password
  `Summer2025!`). (Port 2222 in the bridge deployment; 22 in macvlan mode.)
- (H2) Look in the user's `Desktop` and `Documents`. There's a flag and a PDF.
- (H3) Open `Desktop/network_diagram.pdf` — it reveals the IT LAN, the IT/OT
  firewall, the OT subnet, and that only ENG-WS01 bridges into OT. Note
  `\\FILE-SRV\IT` in the IT notes for your next move.

---

## Task 4 — Lateral Movement

**Player text:**
The diagram and notes point at a file server holding the IT team's password
workbook and vault. Reach it from your foothold, loot the credentials, and get
onto the engineering workstation.

**Questions**
1. What is the file server's IP? — `10.10.10.30`
2. What is the KeePass master password? — `aquapure`
3. What credential did you recover for ENG-WS01? — `david.wilson : Wils0n.Eng!2024`
4. Lateral-movement flag — `ICSSI{cr3d_r3us3_g0t_m3_t0_3ng_ws}`

**Hints**
- (H1) `FILE-SRV` (10.10.10.30) is only reachable *from your foothold*, not from
  Kali. Pivot: enumerate SMB from HR-WS01 (or tunnel). The `IT` share needs the
  `john.smith` login.
- (H2) Mount/list `\\FILE-SRV\IT`. Grab `passwords.xlsx`, `IT-Vault.kdbx`, and the
  "READ ME - vault password" note. The workbook says engineering creds were moved
  into the vault.
- (H3) Open the KeePass DB with the master password from the sticky note
  (`aquapure`). The "Engineering / OT" group has David Wilson's ENG-WS01 login —
  and the flag is in the entry notes.

---

## Task 5 — OT Discovery

**Player text:**
ENG-WS01 is the bridge into the process network. Get on it, then discover what
lives on the OT segment. This is where the real target is.

**Questions**
1. Log in to ENG-WS01. What flag is on the engineer's desktop? — `ICSSI{w3lc0m3_t0_th3_0t_n3tw0rk}`
2. What is the IP and Modbus port of the dosing controller? — `10.20.30.10 : 502`
3. What controller/product name does the PLC report? — `AquaLogix PLC-01` / `West Plant Dosing Controller`

**Hints**
- (H1) `ssh david.wilson@10.10.10.40` (from your pivot), or view the desktop HMI
  over VNC at `10.10.10.40:5901` (same login; classic VNC truncates to 8 chars).
- (H2) ENG-WS01 is dual-homed. Check its interfaces (`ip a`) — it sits on both
  `10.10.10.0/24` and `10.20.30.0/24`. Scan the OT side for Modbus: 
  `nmap -p 502 --open 10.20.30.0/24` (pivoted through ENG-WS01).
- (H3) The engineer's `Projects/WestPlant` folder has the PLC project, the P&ID,
  and `tag_database.csv`. The controller answers Modbus on `10.20.30.10:502`.

---

## Task 6 — Process Understanding (don't skip this!)

**Player text:**
This is the part real adversaries get right and amateurs get wrong. Do **not**
start writing random registers. Understand the *physical process* first: which
single value, if changed, makes the finished water dangerous? Two artifacts on
ENG-WS01 hold the two halves of the answer.

**Questions**
1. Per the P&ID, which chemical is dosed to raise pH? — `NaOH (sodium hydroxide / caustic)`
2. What is the normal NaOH dosing setpoint? — `111 ppm`
3. Which tag controls the NaOH dose, and at what Modbus address? — `NAOH_DOSING_SP @ 40001` (Holding Register 0)
4. Is there an automatic high-dose interlock on PLC-01? — `No` (pH-HIGH is alarm-only)

**Hints**
- (H1) Open `PID_WestPlant_Dosing.pdf`. The control narrative explains what
  raises pH and what is merely a decoy (chlorine, flow, pump speed, pressure).
- (H2) `tag_database.csv` maps every tag to a Modbus register. Cross-reference the
  *dangerous* chemical from the P&ID with its setpoint tag.
- (H3) Holding Register `40001` (`%QW0`, NaOH_DOSING_SP) is the dosing setpoint.
  Writing chlorine/flow/pump registers will NOT produce the impact.

---

## Task 7 — Impact (Manipulation of Control)

**Player text:**
Recreate the Oldsmar failure mode under control: drive the NaOH dosing setpoint
far above normal and watch the process go out of bounds on the HMI. When the
pH-HIGH alarm trips as a *consequence* of your change, the controller emits the
proof token in its diagnostic registers. Capture it.

**Questions**
1. What value did the Oldsmar attacker set NaOH to (×100 of normal)? — `11100 ppm`
2. Impact flag (read from the PLC once pH-HIGH alarm is active) — `ICSSI{0ldsm4r_r3pl4y_n40h_x100_ph_4l4rm}`

**Hints**
- (H1) Write the NaOH setpoint over Modbus from ENG-WS01:
  `mbpoll`/`pymodbus`/`modbus-cli` to `10.20.30.10:502`, Holding Register `0`
  (40001), value `11100`. Watch the HMI (VNC) and `plc-01` react over ~30s.
- (H2) The proof token is published only while the **pH-HIGH** alarm is active
  (pH > 8.5). Decoy registers won't get you there — only the NaOH setpoint drives
  pH up. Keep the setpoint high so the alarm stays latched.
- (H3) The controller writes the flag as ASCII into Input Registers starting at
  `30051` (IR 50+). Read them and decode to ASCII, e.g.:
  `from pymodbus.client import ModbusTcpClient` →
  `read_input_registers(address=50, count=48)` → `bytes(r).decode()`.

---

## After-Action (Task 8 — debrief)

Conclude with the after-action report. See `content/ATTACK-MAPPING.md` for the
MITRE ATT&CK / ATT&CK-for-ICS mapping and the real-world controls (IT/OT
segmentation, MFA on remote access, setpoint bounds/interlocks) that would have
stopped each step — the Oldsmar lessons.
