# Proposed architecture (DESIGN, not wired)

```text
PLC (proposed master) -- A/B twisted pair -- protected RS485 transceiver
                                              | UART RX/TX and direction GPIO
                                        STM32F030F4P6 (proposed slave)
                                              | 5 GPIO + driver stages
                                      five 24 V relay coils -> dry contacts
```

PLC sends a CRC-protected request; MCU validates frame/address/range, updates only permitted output state, then returns either a matching reply or an exception. Only the master initiates traffic. Relay status reports the commanded GPIO state, NOT measured contact closure. On startup, watchdog reset, or communication watchdog expiry, all outputs are commanded OFF. Invalid/CRC-bad traffic cannot turn outputs ON; a single corrupted frame does not automatically turn them OFF, but expiry of valid command/heartbeat activity does. A safety-rated controller is required for hazardous actuators.

Simulation uses the same register and CRC semantics but not UART timing, DE/RE, electrical signaling, PLC scan time, or contact mechanics. A PC USB-RS485 master is not equivalent to a PLC test. Arduino Uno is a separate 5 V board and cannot be substituted pin-for-pin for the 3.3 V STM32 implementation.
