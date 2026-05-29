AquaPure West Plant — Control Systems Project (ENG-WS01)
=========================================================
Owner: David Wilson, Control Systems Engineer
Controller: PLC-01  (AquaLogix)  @ 10.20.30.10  Modbus/TCP 502

Files in this project:
  - wwtp_control.st       PLC program (IEC 61131-3 Structured Text) for the
                          dosing/pH control logic running on PLC-01.
  - tag_database.csv      Commissioning export: every tag <-> Modbus register
                          assignment (Input/Holding registers, coils).
  - PID_WestPlant_Dosing.pdf   Process & Instrumentation Diagram for the
                          caustic (NaOH) dosing and pH control train.

HMI: the West Plant dosing screen auto-starts on this workstation's desktop
(VNC :5901). It connects straight to PLC-01.

Reminders:
  - PLC-01 is the only controller on the OT segment for West Plant dosing.
  - We still have NO high-dose interlock in the logic (see P&ID note 3).
    I flagged this to Michael months ago. pH-HIGH is alarm-only.
  - Normal NaOH dosing setpoint is 111 ppm. Do not change without a work order.

— D. Wilson
