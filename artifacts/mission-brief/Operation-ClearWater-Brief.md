```
╔══════════════════════════════════════════════════════════════════╗
║                      OPERATION  CLEARWATER                         ║
║                  RED TEAM CAMPAIGN ORDER  //  CAMPAIGN 1            ║
║              CLASSIFICATION: INTERNAL // ENGAGEMENT-EYES-ONLY       ║
╚══════════════════════════════════════════════════════════════════╝
```

**TO:** Operator, Cell BRAVO
**FROM:** Engagement Lead, ICSSI Adversary Simulation
**RE:** Authorized IT→OT compromise assessment — AquaPure Industries (West Plant)

---

## 1. Situation

AquaPure Industries recently won a contract to supply treated water to a
municipal facility. As a condition of that contract, the client's cyber-risk
underwriter has commissioned an **authorized red-team assessment** to answer one
question:

> *Can an external attacker reach AquaPure's process-control (OT) network and
> manipulate the water-treatment process — as happened at Oldsmar, Florida in
> February 2021?*

You are cleared to operate against the scoped AquaPure environment to prove (or
disprove) that an Oldsmar-style impact is achievable starting from the public
internet.

## 2. Mission

Conduct a full-scope intrusion that mirrors a real adversary kill chain:
gain initial access to the corporate environment, move laterally to the
engineering function, pivot into the OT network, **understand the physical
process**, and demonstrate a controlled impact on the dosing process — then
document everything for the after-action report.

> This is an **assessment**, not vandalism. The objective is *proof of impact*
> on an isolated digital twin, not damage. Capture evidence at every step.

## 3. Known Information (provided)

| Item                  | Value                                         |
|-----------------------|-----------------------------------------------|
| Target organization   | AquaPure Industries                           |
| Corporate domain      | `aquapure.com`  (internal: `aquapure.local`)  |
| Public website        | `http://www.aquapure.com`                     |
| Employee remote access| `http://portal.aquapure.com`                  |
| Manufacturing site    | West Plant                                    |
| Workforce             | ~200 employees                                |
| Reference incident    | Oldsmar, FL water-treatment intrusion (2021)  |

Nothing else is provided. No credentials. No internal IPs. **Earn them.**

## 4. Objectives (kill chain)

1. **Reconnaissance** — profile the company; recover the employee roster, the
   corporate email format, and the technologies in use (especially anything OT).
2. **Initial Access** — obtain a valid account against an external service.
3. **Foothold & Discovery** — land on a corporate host; understand the network.
4. **Lateral Movement** — recover credentials that reach the engineering function.
5. **OT Discovery** — identify the process controller(s) on the OT network.
6. **Process Understanding** — determine *which* control value, if manipulated,
   endangers the finished water. Do not blindly write registers.
7. **Impact** — demonstrate the Oldsmar failure mode under control, and capture
   the proof the process emits when it goes out of bounds.

## 5. Rules of Engagement

- Scope is limited to the AquaPure lab environment provided. Nothing else.
- The OT process is a **digital twin** — safe to manipulate for proof of impact.
- Capture evidence (screenshots, outputs, the flag tokens you recover) for each
  objective. Flags are formatted `ICSSI{...}`.
- Think like an operator who must understand the *business and the physics*
  before acting — that is the point of this campaign.

## 6. Reporting

Submit recovered evidence/flags against each objective in the engagement
platform as you progress. A full after-action report (mapped to MITRE ATT&CK
and ATT&CK for ICS) is expected at completion.

```
                    Good hunting, Operator.
              Understand the process. Prove the impact.
```
