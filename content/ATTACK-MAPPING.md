# Operation ClearWater — After-Action Report & MITRE Mapping (Debrief)

The point of this campaign was not "exploit a box." It was to think like an
adversary who must understand the **business and the physical process** before
producing impact — the 2-stage IT→OT compromise model (CISA), exactly the shape
of the Oldsmar, FL water-treatment intrusion (Feb 2021).

## Kill chain → MITRE ATT&CK

| Phase                  | Technique (ID)                                   | What the operator did                                   |
|------------------------|--------------------------------------------------|---------------------------------------------------------|
| Reconnaissance         | T1591 Gather Victim Org Info; T1589 Gather Identity Info; T1593 Search Open Websites | Profiled site, harvested employees, email format, OT tech |
| Initial Access         | T1078 Valid Accounts; T1110.003 Password Spraying | Sprayed the portal, recovered `john.smith`             |
| Initial Access (pivot) | T1078 Valid Accounts; T1133 External Remote Services | Reused the portal password over SSH to HR-WS01        |
| Discovery              | T1083 File & Directory Discovery; T1016 System Network Config Discovery | Read network_diagram.pdf; learned IT/OT topology      |
| Lateral Movement       | T1021.002 SMB/Admin Shares; T1080 Taint Shared Content | Reached FILE-SRV, looted the share                     |
| Credential Access      | T1555 Credentials from Password Stores (KeePass); T1552.001 Creds in Files (xlsx) | Opened IT-Vault.kdbx, recovered david.wilson          |
| Lateral Movement       | T1021.001/.004 Remote Services (VNC/SSH)         | Logged into ENG-WS01 (the IT/OT bridge)                |
| Discovery (OT)         | T1046 Network Service Scanning                   | Found PLC-01 on 10.20.30.10:502                        |

## OT stage → MITRE ATT&CK for ICS

| Phase                  | Technique (ID)                                   | What the operator did                                   |
|------------------------|--------------------------------------------------|---------------------------------------------------------|
| OT Discovery           | T0846 Remote System Discovery; T0888 Remote System Info Discovery | Enumerated the Modbus controller & its identity       |
| Process Understanding  | T0840 Network Connection Enumeration; T0852 Screen Capture (HMI); *engineering-artifact analysis* | Synthesized P&ID + tag DB to find the dangerous setpoint |
| Collection / Eval      | T0801 Monitor Process State; T0861 Point & Tag Identification | Read live registers, identified NAOH_DOSING_SP@40001  |
| Impact                 | **T0831 Manipulation of Control**; T0836 Modify Parameter | Drove NaOH setpoint 111 → 11100 ppm; pH-HIGH alarm     |
| Impact (consequence)   | T0826 Loss of Availability / unsafe state (sim)  | Finished-water pH out of safe bounds (proof token)     |

## Why each step worked — and the control that stops it

| Step                  | Root cause (the real Oldsmar lesson)                          | Defensive control                                            |
|-----------------------|---------------------------------------------------------------|--------------------------------------------------------------|
| Recon                 | Over-sharing on web/careers; leaked token in security.txt     | Minimize public detail; review what `/.well-known` exposes   |
| Initial Access        | Weak/seasonal password, no MFA, no lockout on the portal      | **MFA on all remote access**; lockout/throttling; FIDO2      |
| Foothold              | Password reuse across portal and workstation                  | Unique creds; deny password auth; conditional access         |
| Lateral movement      | Plaintext creds in a share; weak KeePass master on a sticky note | Real secrets manager; least-privilege shares; remove sheets |
| OT reachability       | Flat path: one workstation bridges IT and OT                  | **IT/OT segmentation** + jump host + MFA into the OT enclave |
| Process manipulation  | No high-dose interlock; pH-HIGH alarm-only (as at Oldsmar)    | **Setpoint bounds / hard interlocks**; engineering-station hardening; anomaly detection on setpoint writes |

## One-paragraph wrap (for players)

This was Oldsmar. A remote-access foothold, weak authentication, a flat path from
IT to the engineering workstation, and a control system with no safety interlock
on a life-safety setpoint. The fix isn't a single product — it's segmentation,
MFA on remote access, secret hygiene, and **bounds/interlocks on setpoints that
can hurt people**. An adversary who understands the *process* is far more
dangerous than one who only understands the *network*; so is a defender who does.
