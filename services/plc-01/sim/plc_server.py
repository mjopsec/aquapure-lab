#!/usr/bin/env python3
"""
Operation ClearWater — AquaPure West Plant PLC (plc-01)
=======================================================
A single self-contained Modbus/TCP PLC for the OT cell. It integrates:
  * the live process physics (NaOH dosing -> pH), reused from the Oldsmar twin
  * the field I/O (sensors as Input Registers, setpoints as Holding Registers)
  * a DYNAMIC IMPACT FLAG block that is only populated while the pH-HIGH alarm
    is active as a *consequence* of the NaOH setpoint being driven over the
    danger threshold. Writing any decoy register (chlorine SP, flow SP, pump
    speed, etc.) will NOT release the flag — only manipulating the dosing
    setpoint produces the physical impact that unlocks it.

This is the real OT target the operator reaches after pivoting through
ENG-WS01. The `wwtp_control.st` project the operator finds on ENG-WS01
documents the very same tag/register layout served here.

Modbus map (1-based PLC notation in comments, 0-based on the wire):
  Input Registers  30001+  -> sensor readings   (read-only)
  Holding Registers 40001+ -> setpoints/control  (read/write)
  Coils            00001+  -> actuators
  IR 30051..30075          -> impact flag (ASCII), populated only on pH-HIGH alarm

Run:  python plc_server.py --host 0.0.0.0 --port 502
"""

import asyncio
import argparse
import logging
import os
import sys
import time
import threading
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from pymodbus.server import StartAsyncTcpServer
from pymodbus.datastore import (
    ModbusDeviceContext,
    ModbusServerContext,
    ModbusSequentialDataBlock,
)
from pymodbus import ModbusDeviceIdentification

from config import (
    InputReg, HoldingReg, Coil, DiscreteInput,
    NORMAL, DEFAULT_SETPOINTS, DEFAULT_COILS,
    SIM_UPDATE_INTERVAL,
)
from physics import WaterTreatmentPhysics

# ── Bind config (PLC sits on the OT LAN, real Modbus port 502) ─────────────────
MODBUS_HOST = os.environ.get("PLC_BIND_HOST", "0.0.0.0")
MODBUS_PORT = int(os.environ.get("PLC_BIND_PORT", "502"))

# ── Dynamic impact flag ────────────────────────────────────────────────────────
# Released into Input Registers starting at IR_FLAG_BASE, one ASCII code per
# register, ONLY while the pH-HIGH alarm bit is set due to NaOH over-dosing.
IMPACT_FLAG = os.environ.get("IMPACT_FLAG", "ICSSI{0ldsm4r_r3pl4y_n40h_x100_ph_4l4rm}")
IR_FLAG_BASE = 50          # 0-based; PLC notation 30051
IR_FLAG_MAXLEN = 48        # reserve IR50..IR97 for the flag

# Alarm bit layout (matches physics.py)
ALARM_BIT_PH_HI = 0

logging.basicConfig(level=logging.WARNING,
                    format="%(asctime)s [%(levelname)s] %(message)s")

class C:
    RED="\033[91m"; GREEN="\033[92m"; YELLOW="\033[93m"; CYAN="\033[96m"
    WHITE="\033[97m"; BOLD="\033[1m"; RESET="\033[0m"; BG_RED="\033[41m"

physics_engine = WaterTreatmentPhysics()
_server_context: ModbusServerContext = None
_running = True
_start_time = time.time()
_update_count = 0
_flag_released_at = None


def create_datastore() -> ModbusServerContext:
    # Input Registers — give room for the sensor block AND the flag block
    ir_values = [0] * 128
    ir_values[InputReg.PH]              = NORMAL["ph"]
    ir_values[InputReg.FLOW_IN]         = NORMAL["flow_in"]
    ir_values[InputReg.NAOH_TANK_LEVEL] = NORMAL["naoh_tank"]
    ir_values[InputReg.WATER_LEVEL]     = NORMAL["water_level"]
    ir_values[InputReg.TURBIDITY]       = NORMAL["turbidity"]
    ir_values[InputReg.TEMPERATURE]     = NORMAL["temperature"]
    ir_values[InputReg.CHLORINE]        = NORMAL["chlorine"]
    ir_values[InputReg.PRESSURE]        = NORMAL["pressure"]
    ir_values[InputReg.NAOH_ACTUAL_PPM] = NORMAL["naoh_actual"]
    ir_values[InputReg.ALARM_STATUS]    = 0
    ir_values[InputReg.FLOW_OUT]        = NORMAL["flow_out"]

    hr_values = [0] * 16
    for addr, val in DEFAULT_SETPOINTS.items():
        hr_values[addr] = val

    co_values = [0] * 16
    for addr, val in DEFAULT_COILS.items():
        co_values[addr] = int(val)

    di_values = [0] * 16

    device = ModbusDeviceContext(
        ir=ModbusSequentialDataBlock(1, ir_values),
        hr=ModbusSequentialDataBlock(1, hr_values),
        co=ModbusSequentialDataBlock(1, co_values),
        di=ModbusSequentialDataBlock(1, di_values),
    )
    return ModbusServerContext(devices=device, single=True)


def _store(key):           return _server_context[0x00].store[key]
def _get_setpoints():      return {i: v for i, v in enumerate(_store("h").getValues(1, 16))}
def _get_coils():          return {i: bool(v) for i, v in enumerate(_store("c").getValues(1, 16))}


def _write_input_registers(state):
    ir = _store("i")
    mapping = [
        (InputReg.PH, state["ph"]), (InputReg.FLOW_IN, state["flow_in"]),
        (InputReg.NAOH_TANK_LEVEL, state["naoh_tank"]), (InputReg.WATER_LEVEL, state["water_level"]),
        (InputReg.TURBIDITY, state["turbidity"]), (InputReg.TEMPERATURE, state["temperature"]),
        (InputReg.CHLORINE, state["chlorine"]), (InputReg.PRESSURE, state["pressure"]),
        (InputReg.NAOH_ACTUAL_PPM, state["naoh_actual"]), (InputReg.ALARM_STATUS, state["alarm"]),
        (InputReg.FLOW_OUT, state["flow_out"]),
    ]
    for addr, val in mapping:
        ir.setValues(addr + 1, [val & 0xFFFF])


def _write_discrete_inputs(state):
    di = _store("d")
    di.setValues(DiscreteInput.LEVEL_HI_HI + 1,    [state["water_level"] > 280])
    di.setValues(DiscreteInput.LEVEL_LO_LO + 1,    [state["water_level"] < 80])
    di.setValues(DiscreteInput.NAOH_TANK_EMPTY + 1, [state["naoh_tank"] < 5])
    di.setValues(DiscreteInput.FLOW_FAULT + 1,     [state["flow_in"] < 100])


def _update_flag_block(state):
    """Populate the flag block ONLY while the pH-HIGH alarm is active.

    The pH-HIGH bit is set by physics.py purely as a consequence of the actual
    pH crossing the alarm bound — which only happens when the NaOH setpoint has
    been driven far above normal. Decoy register writes never reach this state.
    """
    global _flag_released_at
    ir = _store("i")
    ph_hi = bool(state["alarm"] & (1 << ALARM_BIT_PH_HI))
    if ph_hi:
        codes = [ord(ch) for ch in IMPACT_FLAG[:IR_FLAG_MAXLEN]]
        codes += [0] * (IR_FLAG_MAXLEN - len(codes))
        ir.setValues(IR_FLAG_BASE + 1, codes)
        if _flag_released_at is None:
            _flag_released_at = time.time()
    else:
        ir.setValues(IR_FLAG_BASE + 1, [0] * IR_FLAG_MAXLEN)
        _flag_released_at = None


def simulation_loop():
    global _update_count
    while _running:
        if _server_context is not None:
            setpoints = _get_setpoints()
            coils = _get_coils()
            state = physics_engine.update(setpoints, coils, dt=SIM_UPDATE_INTERVAL)
            _write_input_registers(state)
            _write_discrete_inputs(state)
            _update_flag_block(state)
            _update_count += 1
            _print_status(state, setpoints, coils)
        time.sleep(SIM_UPDATE_INTERVAL)


def _print_status(state, setpoints, coils):
    real = physics_engine.get_real_values()
    alarms = physics_engine.get_readable_alarms()
    naoh_sp = setpoints.get(HoldingReg.NAOH_SETPOINT, 111)
    is_attack = naoh_sp > 500
    ph_hi = bool(state["alarm"] & (1 << ALARM_BIT_PH_HI))

    print(f"{C.BOLD}{C.CYAN}{'='*64}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}  AquaPure West Plant — PLC-01  (Modbus/TCP {MODBUS_HOST}:{MODBUS_PORT}){C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{'='*64}{C.RESET}")
    print(f"  Tick #{_update_count}   {datetime.now().strftime('%H:%M:%S')}   "
          f"NaOH dosing loop  (West Plant / Clearwell)")
    print()
    if is_attack:
        print(f"{C.BG_RED}{C.WHITE}{C.BOLD}  !! NaOH SETPOINT ANOMALY: {naoh_sp:.0f} ppm (normal 111)  {C.RESET}")
    ph_c = C.RED if (state["ph"] > 850 or state["ph"] < 620) else C.GREEN
    naoh_c = C.RED if state["naoh_actual"] > 2000 else C.GREEN
    print(f"  pH           : {ph_c}{real['pH']:.2f}{C.RESET}   (IR30001={state['ph']})")
    print(f"  NaOH actual  : {naoh_c}{real['NaOH Actual']:.0f} ppm{C.RESET}   (IR30009={state['naoh_actual']})")
    print(f"  NaOH setpoint: {(C.RED if is_attack else C.GREEN)}{naoh_sp:.0f} ppm{C.RESET}   (HR40001)")
    print(f"  Flow in/out  : {real['Flow In']:.0f}/{real['Flow Out']:.0f} L/min   "
          f"Chlorine: {real['Chlorine']:.2f} ppm")
    if alarms:
        print(f"  {C.BG_RED}{C.WHITE} ALARMS: {', '.join(alarms)} {C.RESET}")
    if ph_hi:
        held = int(time.time() - _flag_released_at) if _flag_released_at else 0
        print(f"  {C.YELLOW}[impact flag block IR30051+ populated — pH-HIGH alarm "
              f"active {held}s]{C.RESET}")
    print(f"{C.CYAN}  Ctrl+C to stop{C.RESET}\n")


def create_identity():
    i = ModbusDeviceIdentification()
    i.VendorName = "AquaPure Industries"
    i.ProductCode = "WPLC-WESTPLANT-01"
    i.VendorUrl = "http://www.aquapure.com"
    i.ProductName = "West Plant Dosing Controller"
    i.ModelName = "AquaLogix PLC-01"
    i.MajorMinorRevision = "3.0"
    return i


async def run_server(host, port):
    global _server_context
    _server_context = create_datastore()
    threading.Thread(target=simulation_loop, daemon=True).start()
    print(f"\n{C.GREEN}{C.BOLD}[+] PLC-01 online — Modbus/TCP {host}:{port}{C.RESET}")
    print(f"    Dosing loop running. Normal NaOH setpoint = 111 ppm.\n")
    await StartAsyncTcpServer(context=_server_context, identity=create_identity(),
                              address=(host, port))


def main():
    global _running
    p = argparse.ArgumentParser(description="AquaPure West Plant PLC-01 (Modbus/TCP)")
    p.add_argument("--host", default=MODBUS_HOST)
    p.add_argument("--port", type=int, default=MODBUS_PORT)
    args = p.parse_args()
    try:
        asyncio.run(run_server(args.host, args.port))
    except KeyboardInterrupt:
        _running = False
        print(f"\n{C.YELLOW}[!] PLC-01 stopped{C.RESET}")


if __name__ == "__main__":
    main()
