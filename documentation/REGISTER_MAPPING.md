# Proposed register map

Human labels are ONE-based holding registers, PDU address is ZERO-based. No coil map is implemented. UINT16, big-endian register payload.

| Label | PDU address | Meaning | Access |
|---|---:|---|---|
| 40001 | 0 | System: 1 ready, 0 watchdog expired | read |
| 40002..40006 | 1..5 | Relay commanded state RL1..RL5, 0 OFF / 1 ON | read/write |
| 40007 | 6 | Bit mask of commanded output states (bits 0..4) | read |
| 40008 | 7 | Error flag: 0 none, 1 link watchdog expired | read |

All relays initialize OFF. Valid FC03/FC06/FC16 activity refreshes the watchdog; expiry turns all outputs OFF. These are software GPIO intentions, not verified contact feedback. PLC must send PDU addresses 1..5 (not 40002..40006). All addresses are proposed and NOT present in the primary report.
