# Operation ClearWater — Lab Canon (Single Source of Truth)

> Every component (website, portal, hosts, artifacts, flags) MUST stay consistent with this file.
> This is the instructor/builder reference. Do **not** ship this file to players.

Scenario: **AquaPure Industries** — bottled-water & municipal water-treatment supplier.
Operation: **ClearWater** — authorized red-team assessment proving an Oldsmar-style
IT→OT compromise is possible. Difficulty: **Easy (tutorial campaign)**.

---

## Domains (served by local dnsmasq — no paid domain)

> Deployment note: the default `docker-compose.yml` (bridge) publishes the edge
> services on the **host IP** and the local DNS answers every corporate name with
> that host IP (the reverse proxy splits `www` vs `portal` by hostname; SSH is on
> :2222). The fixed IPs below are the *advanced macvlan* layout
> (`docker-compose.macvlan.yml`). it-lan / ot-lan IPs are identical in both modes.

| Name                    | Resolves to        | Purpose                              |
|-------------------------|--------------------|--------------------------------------|
| `www.aquapure.com`      | host IP (:80)      | Public corporate website (OSINT)     |
| `aquapure.com`          | host IP (:80)      | apex → www                           |
| `portal.aquapure.com`   | host IP (:80)      | Employee remote-access portal (spray)|
| `mail.aquapure.com`     | host IP            | MX (cosmetic, points at portal)      |
| `remote.aquapure.com`   | host IP (:2222)    | SSH/RDS gateway → HR-WS01 (foothold) |
| `aquapure.local`        | internal AD-style  | Internal domain (referenced in docs) |

Email format (the recon prize): **`firstname.lastname@aquapure.com`**

---

## Networks

| Network    | Subnet          | Reachable from Kali? | Hosts                                  |
|------------|-----------------|----------------------|----------------------------------------|
| edge       | bridge (default)| YES via host IP      | dns:53, edge-proxy:80 (www/portal), hr-ws01:2222 |
| it-lan     | 10.10.10.0/24   | NO (pivot required)  | hr-ws01 .20, file-srv .30, eng-ws01 .40|
| ot-lan     | 10.20.30.0/24   | NO (pivot via ENG)   | plc-01 .10  (eng-ws01 .40 dual-homed)  |

Only `eng-ws01` is attached to both it-lan and ot-lan → enforces IT/OT segmentation.

---

## Employees (OSINT seeds — appear on website / LinkedIn dump)

| Name           | Role                          | Email                          | Notes                          |
|----------------|-------------------------------|--------------------------------|--------------------------------|
| Robert Taylor  | Chief Executive Officer       | robert.taylor@aquapure.com     | bio on site                    |
| Michael Chen   | Plant Manager, West Plant     | michael.chen@aquapure.com      | quoted in news                 |
| Sarah Johnson  | HR Manager                    | sarah.johnson@aquapure.com     | owns HR-WS01 region            |
| **John Smith** | IT Support / Helpdesk         | john.smith@aquapure.com        | **SPRAY HIT** + foothold user  |
| **David Wilson** | Control Systems Engineer    | david.wilson@aquapure.com      | **owns ENG-WS01** (OT)         |
| Emily Davis    | Marketing Lead                | emily.davis@aquapure.com       | careers/blog author            |
| Lisa Anderson  | Finance Controller            | lisa.anderson@aquapure.com     | —                              |
| James Martin   | SCADA Technician              | james.martin@aquapure.com      | OT, appears in tag DB comments |

Tech stack to leak via OSINT (recon objective): Rockwell/Allen-Bradley PLCs,
ScadaBR/Wonderware-style HMI, Modbus TCP, "remote access portal for field engineers".

---

## Credential chain (the kill chain)

| Stage            | Credential                                  | Where obtained                         |
|------------------|---------------------------------------------|----------------------------------------|
| Initial Access   | `john.smith : Summer2025!`                  | password spray on portal (weak pwd)    |
| Foothold (reuse) | `john.smith : Summer2025!` (SSH hr-ws01)    | credential reuse portal→SSH            |
| Lateral Move     | `david.wilson : Wils0n.Eng!2024`            | passwords.xlsx / KeePass on file-srv   |
| OT access        | (network) via eng-ws01 → plc-01:502         | dual-homed pivot                       |

SSH note: hr-ws01 accepts `john.smith`; eng-ws01 accepts `david.wilson`.
KeePass master password hint left in a note: `aquapure` (file: `IT-Vault.kdbx`).

---

## Flags (format `ICSSI{...}`)

| # | Task                   | Flag                                          | Placement                                              |
|---|------------------------|-----------------------------------------------|--------------------------------------------------------|
| 1 | Recon                  | `ICSSI{r3c0n_4qu4pur3_3mpl0y33_h4rv3st}`      | HTML comment + `/.well-known/security.txt` leak on www |
| 2 | Initial Access         | `ICSSI{spr4y3d_4nd_pr4y3d_v4l1d_4cc0unts}`    | shown in portal dashboard after valid login            |
| 3 | Foothold / Discovery   | `ICSSI{f00th0ld_0n_th3_1t_w0rkst4t10n}`       | `/home/john.smith/user_flag.txt` on hr-ws01            |
| 4 | Lateral Movement       | `ICSSI{cr3d_r3us3_g0t_m3_t0_3ng_ws}`          | inside `IT-Vault.kdbx` notes on file-srv               |
| 5 | OT Discovery           | `ICSSI{w3lc0m3_t0_th3_0t_n3tw0rk}`            | `/home/david.wilson/Desktop/eng_flag.txt` on eng-ws01  |
| 6 | Process Understanding  | answer: register **40001 / HR0** = NaOH SP    | derived from P&ID + tag_database.csv (platform Q&A)     |
| 7 | Impact (DYNAMIC)       | `ICSSI{0ldsm4r_r3pl4y_n40h_x100_ph_4l4rm}`    | released by plc-01 in Modbus IR 50+ ONLY when pH-HIGH alarm active due to NaOH SP raise |

Decoy registers (writing them does NOT release flag): tank level, pump speed,
flow SP, chlorine SP, pressure. Only raising **NaOH setpoint (HR0/40001)** above
the danger threshold drives pH past the alarm bound → flag block populates.

---

## OT register map (plc-01 @ 10.20.30.10:502)

Holding Registers (read/write setpoints):
- HR0 (40001) = **NaOH Setpoint** (ppm, normal 111, attack 11100)  ← THE TARGET
- HR1 (40002) = Chlorine SP (x100)   [decoy]
- HR2 (40003) = Flow SP (L/min)      [decoy]
- HR3 (40004) = Pump Speed (%)       [decoy]

Input Registers (read sensors): IR0 pH×100, IR8 NaOH actual×10, IR9 alarm bitmask, ...
Flag block: IR50..IR74 = ASCII of impact flag, populated only while pH-HIGH alarm bit set.

Normal pH ≈ 7.2 ; alarm pH-HIGH when pH > 8.5. Raising NaOH SP → pH climbs over ~30s.
