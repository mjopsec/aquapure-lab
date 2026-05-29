# Operation ClearWater — AquaPure Industries IT/OT Cyber Range

**Campaign 1** of the ICSSI Adversary Simulation series — an *Oldsmar-inspired*,
beginner-friendly campaign where an operator runs a full kill chain from the
public internet all the way to **manipulating a water-treatment dosing process**.
The lesson: think like an adversary who understands the **physical process**, not
just the network.

Players attack from **their own Kali**. Flags (`ICSSI{...}`), tasks and hints are
served by the ICSSI TryHackMe-style platform; this lab plants the flags and
validates the OT impact **dynamically** (no hardcoded win). There is no in-world
game console — the engagement is real.

```
  Kali ──(spray)──▶ portal.aquapure.com
       ──(cred reuse, SSH)──▶ HR-WS01 ──▶ FILE-SRV ──▶ ENG-WS01 ──▶ PLC-01
   recon → access → foothold → lateral → OT discovery → process → IMPACT
```

## Quick start (Ubuntu host)

```bash
git clone <this-repo> && cd aquapure-lab
chmod +x deploy.sh reset.sh
./deploy.sh                 # one shot: detects host IP, renders DNS, builds, starts, health-checks
```

Then on **Kali**:

```bash
sudo sh -c 'echo "nameserver <LAB_HOST_IP>" > /etc/resolv.conf'   # IP printed by deploy.sh
curl http://www.aquapure.com
```

Prerequisites: Docker Engine + the `docker compose` v2 plugin, and the user in the
`docker` group. Details + troubleshooting in **[docs/DEPLOY-UBUNTU.md](docs/DEPLOY-UBUNTU.md)**.

## Architecture

```
            ┌──────────────────── Ubuntu host (Docker) ────────────────────┐
 Kali ──────┤ edge (bridge, published on the host IP)                       │
            │   dns:53   edge-proxy:80 ──vhost──▶ www , portal              │
            │   hr-ws01 ssh :2222 (foothold)                                │
            │                                                               │
            │ it-lan 10.10.10.0/24  (internal)  FILE-SRV .30  ENG-WS01 .40  │
            │ ot-lan 10.20.30.0/24  (internal)  PLC-01 .10 (Modbus/TCP 502) │
            └───────────────────────────────────────────────────────────────┘
```

| Service    | Role                                                                | Network(s)        |
|------------|---------------------------------------------------------------------|-------------------|
| `dns`      | dnsmasq — serves `aquapure.com` / `aquapure.local` locally           | edge              |
| `edge-proxy`| nginx reverse proxy — vhosts `www` + `portal` on port 80            | edge              |
| `www`      | Professional corporate website (OSINT seeds, recon flag)            | edge              |
| `portal`   | Employee remote-access portal (password-spray target)              | edge              |
| `hr-ws01`  | Corporate workstation — SSH foothold (:2222), network diagram       | edge + it-lan     |
| `file-srv` | SMB file server — `passwords.xlsx` + KeePass vault (creds)          | it-lan            |
| `eng-ws01` | Engineering workstation — desktop HMI (VNC), PLC project, P&ID, tag DB | it-lan + ot-lan |
| `plc-01`   | West Plant dosing controller — Modbus/TCP 502, **dynamic impact flag** | ot-lan         |

`it-lan` and `ot-lan` are `internal` — unreachable from Kali, which forces the
pivot chain (HR-WS01 → it-lan, ENG-WS01 → ot-lan). That **is** the segmentation lesson.

## The dynamic impact flag (no hardcoded win)

`plc-01` runs a live process simulation: dosing NaOH (caustic) raises pH. The
impact flag is emitted into Modbus Input Registers (`30051+`) **only while the
pH-HIGH alarm is active as a consequence of the NaOH setpoint being driven over
the danger threshold**. Decoy registers (chlorine, flow, pump speed, pressure)
exist specifically so blind register-fuzzing fails — the operator must read the
**P&ID + tag database** and understand the process to win. This is the Oldsmar,
FL (2021) failure mode.

## Testing it

Full step-by-step playthrough from Kali (every command verified live):
**[WALKTHROUGH.md](WALKTHROUGH.md)**.

```bash
docker compose ps                 # status
docker compose logs -f plc-01     # watch the process & impact live
./reset.sh                        # reset OT process + impact flag between players
./reset.sh --full                 # recreate all containers
docker compose down               # stop
```

## Instructor / author material (don't ship to players)

- `content/CANON.md` — single source of truth (employees, creds, IPs, flags)
- `content/TASKS.md` — platform tasks, questions, graduated hints
- `content/FLAGS.md` — flag registry + re-keying
- `content/ATTACK-MAPPING.md` — MITRE ATT&CK / ATT&CK-for-ICS debrief
- `artifacts/` — player handouts (mission brief, LinkedIn OSINT dump)

## Networking modes

- **Default (recommended):** `docker-compose.yml` — bridge networking, edge
  services published on the host IP. Safe on VMs (Proxmox/VMware/Hyper-V).
- **Advanced (bare metal):** `docker-compose.macvlan.yml` — each edge service
  gets its own routable IP. **Can isolate a VM host** with NIC MAC-filtering;
  use only where promiscuous mode + multiple MACs are allowed.

## Credits / lineage

The OT core (process physics, IEC 61131-3 logic, SCADA HMI) is adapted from the
ICSSI Oldsmar WWTP digital twin, reskinned to AquaPure West Plant and folded into
a single Modbus PLC endpoint.

> **For isolated lab / educational use only.** Never run against real systems.
