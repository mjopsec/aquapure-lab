#!/usr/bin/env bash
# Reset the range between players/runs.
#  (default) restart PLC-01 -> dosing process + impact-flag block return to normal
#  --full    recreate every container from the built images
set -euo pipefail
cd "$(dirname "$0")"
G(){ printf '\033[92m%s\033[0m\n' "$*"; }

if [ "${1:-}" = "--full" ]; then
  G "[*] Full reset: recreating all containers..."
  docker compose down
  docker compose up -d
  G "[+] Range recreated."
  exit 0
fi

G "[*] Resetting OT process (PLC-01: NaOH setpoint -> 111, pH -> ~7.2, flag block cleared)..."
docker compose restart plc-01
G "[+] Done. Give the loop ~30s to settle. (Use ./reset.sh --full to rebuild the whole range.)"
