#!/bin/bash
# ENG-WS01 startup: SSH + a lightweight VNC desktop that auto-launches the
# West Plant dosing HMI (the operator reaches this over VNC after lateral move).
set -e

export DISPLAY=:1
PLC_HOST="${PLC_HOST:-10.20.30.10}"
PLC_PORT="${PLC_PORT:-502}"

echo "[eng-ws01] starting sshd..."
/usr/sbin/sshd

echo "[eng-ws01] starting virtual display + window manager..."
rm -f /tmp/.X1-lock /tmp/.X11-unix/X1 2>/dev/null || true
Xvfb :1 -screen 0 1280x800x24 -ac -nolisten tcp &
sleep 2
fluxbox >/dev/null 2>&1 &
sleep 1

echo "[eng-ws01] starting VNC server on :5901..."
x11vnc -display :1 -rfbauth /etc/x11vnc.pass -rfbport 5901 -forever -shared -bg -o /var/log/x11vnc.log

echo "[eng-ws01] launching West Plant HMI -> ${PLC_HOST}:${PLC_PORT}"
cd /home/david.wilson/Projects/WestPlant/HMI
# keep the HMI up; if the PLC isn't ready yet it retries internally
while true; do
  su david.wilson -c "DISPLAY=:1 python3 main.py --host ${PLC_HOST} --port ${PLC_PORT}" \
    >/var/log/hmi.log 2>&1 || true
  echo "[eng-ws01] HMI exited, restarting in 5s..." >> /var/log/hmi.log
  sleep 5
done
