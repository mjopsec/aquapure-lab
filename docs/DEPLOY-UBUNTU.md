# Deploying Operation ClearWater on Ubuntu

The range runs as Docker containers on a single Ubuntu host. Attackers connect
from their own Kali machines on the same network segment.

## 1. Prerequisites

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2 git
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"   # then log out / back in
```
The host needs internet **at build time** (apt/pip). At run time the lab is
self-contained.

## 2. Deploy (one command)

```bash
git clone <this-repo> && cd aquapure-lab
chmod +x deploy.sh reset.sh
./deploy.sh
```
`deploy.sh` auto-detects the host IP, renders the local DNS zone, builds all
images, starts the stack, and runs a health check. First build takes a few
minutes. To force a specific host IP: `./deploy.sh 172.23.1.80`.

## 3. Networking model

```
            ┌──────────── Ubuntu host ────────────┐
 Kali ──────┤ edge (bridge) published on host IP:  │
 (same LAN) │   :80  -> edge-proxy -> www, portal  │
            │   :2222-> HR-WS01 ssh (foothold)     │
            │   :53  -> dns                        │
            │                                      │
            │ it-lan 10.10.10.0/24  (internal)     │
            │ ot-lan 10.20.30.0/24  (internal)     │
            └──────────────────────────────────────┘
```
- Edge services are **published on the host IP**, so any machine that can reach
  the host (your Kali) can reach them. The local DNS answers the `aquapure.com`
  names with that host IP; the reverse proxy splits `www` vs `portal` by hostname.
- `it-lan` / `ot-lan` are `internal` Docker bridges — **no route from Kali**.
  Reaching them requires pivoting through the compromised foothold (HR-WS01) and
  the dual-homed engineering workstation (ENG-WS01). That is the segmentation lesson.

## 4. Point Kali at the lab

```bash
sudo sh -c 'echo "nameserver <LAB_IP>" > /etc/resolv.conf'   # IP from deploy.sh
nslookup portal.aquapure.com           # -> <LAB_IP>
curl http://www.aquapure.com
```
Hand players the mission brief (`artifacts/mission-brief/`) and the LinkedIn OSINT
dump (`artifacts/linkedin-dump/`); load tasks/hints/flags from `content/` into the
ICSSI platform. Full solution: `WALKTHROUGH.md`.

## 5. Operate / reset

```bash
docker compose ps
docker compose logs -f plc-01          # live process + impact
./reset.sh                             # reset OT state + impact flag between players
./reset.sh --full                      # recreate everything
docker compose down                    # stop
```

## 6. Smoke test from Kali

```bash
curl -s http://www.aquapure.com/.well-known/security.txt   # recon flag present
ssh john.smith@remote.aquapure.com -p 2222                 # Summer2025!  (foothold)
# from HR-WS01: smbclient //10.10.10.30/IT -U john.smith
# pivot to ENG-WS01, then: nmap -Pn -p502 --open 10.20.30.0/24
```

## 7. Troubleshooting

- **`Cannot talk to the Docker daemon`** — add your user to the `docker` group
  (and re-login), or run with sudo.
- **Website not reachable from Kali** — confirm Kali can reach `<LAB_IP>` and that
  its resolver is set to `<LAB_IP>` (`nslookup www.aquapure.com`). The proxy/DNS
  are published on the host IP; no macvlan.
- **A container is restarting** — `docker compose logs <svc>`. If an image looks
  corrupted after an unclean host reboot, rebuild it clean:
  `docker compose build --no-cache <svc> && docker compose up -d <svc>`
  (and re-pull its base image if needed: `docker pull debian:12-slim`).
- **VNC HMI shows disconnected briefly** — it auto-retries; `plc-01` may still be
  starting or was just reset.

## 8. Advanced: macvlan (bare metal only)

`docker-compose.macvlan.yml` gives each edge service its own routable IP (more
realistic). **Do not use it on a Proxmox/VMware/Hyper-V VM with MAC filtering** —
attaching a macvlan to the VM's only NIC can isolate the host (lost SSH). It needs
the `EDGE_*` / `IP_*` vars from `.env.example`. Bridge mode (the default) is
recommended for almost everyone.
