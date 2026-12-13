# Test report (software-only)

Environment: Windows, Python 3.13.7, pytest 9.1.1, PySide6 6.11.1, pyserial 3.5. Run: `python -m pytest -q` in project root. Observed after final revision: **18 passed in 0.14s**. Simulation log from `python -m software.communication.demo`:

```text
SIMULATION request=01060001000119ca response=01060001000119ca
SIMULATION request=010300000008440c response=010310000100010000000000000000000100007618
```

GUI offscreen smoke test: `QT_QPA_PLATFORM=offscreen` then instantiate `Monitor`, call `open_transport` and close; observed `MCU: SIMULATION | RS485: SIMULATED` and one successful simulated transaction. This is not a latency experiment; host processing time excludes UART and physical relay action.

| ID | Preconditions / input | Expected | Actual | State |
|---|---|---|---|---|
| T01 | CRC vector | Little-endian CRC bytes `84 0a` | Matched | PASS |
| T02 | FC03 read all | Eight registers, CRC | Matched | PASS |
| T03 | Write each RL1..RL5 | Each bit set/read | Matched (5 cases) | PASS |
| T04 | FC16 with illegal value | Exception and atomic rollback | Matched | PASS |
| T05 | Invalid CRC/slave/broadcast | No response/mutation | Matched | PASS |
| T06 | Invalid FC/address/length | Exception | Matched | PASS |
| T07 | Watchdog expiry (fake clock) | All OFF | Matched | PASS |
| T08 | Explicit command after expiry | Command accepted | Matched | PASS |
| T09 | Real UART/RS485 | Logic trace and receive test | No devices | BLOCKED |
| T10 | PLC, relay contact, load | Hardware evidence | No devices | BLOCKED |

No physical experiment logs, packet-loss statistics, cable distances, relay timing or PLC traces are available. GUI timing is computer-side simulation only. Source report's <50 ms assertion is unverified.
