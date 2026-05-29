# AquaPure West Plant PLC-01 — Modbus/TCP OT endpoint
FROM python:3.12-slim

LABEL org.aquapure.role="ot-plc" \
      org.aquapure.desc="West Plant dosing controller (Modbus/TCP 502)"

# Pin: pymodbus 3.13 removed the ServerContext subscript / datablock getValues
# API this controller uses. 3.11.0 keeps it (4.0 will require a SimData rewrite).
RUN pip install --no-cache-dir "pymodbus==3.11.0"

WORKDIR /opt/plc
COPY sim/ /opt/plc/

# Real Modbus port. Container runs as root so it can bind 502.
EXPOSE 502

# IMPACT_FLAG can be overridden via compose/env; default lives in plc_server.py
ENV PLC_BIND_HOST=0.0.0.0 \
    PLC_BIND_PORT=502 \
    PYTHONUNBUFFERED=1

CMD ["python", "plc_server.py"]
