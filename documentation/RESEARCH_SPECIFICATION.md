# Research specification

Evidence categories: **VENDOR** official product information; **STANDARD** Modbus Organization specifications; **DESIGN** unverified engineering choice; **MEASURED** physical measurements (none yet).

## System requirements and unresolved specifications

DESIGN: target a bidirectional link between a Wecon LX3V-0806MR PLC and an STM32F030F4P6 through a half-duplex RS485 transceiver, with five JS1-24V-F relay channels. The proposed supply path is 24 V to 5 V and 3.3 V; 9600 baud and 8N1 are initial communication settings only. Neither 24 V input suitability nor the relay coil and contact ratings are confirmed for the assembled board. No editable schematic, pin map, PLC program, measured latency or reproducible physical trial is available. Do not use the block diagram as a wiring instruction.

Open choices: Arduino Uno uses a different pinout and logic supply from STM32F030F4P6 and cannot be substituted directly. The PLC's I/O configuration, output type, port wiring, serial mode and Modbus master capability require verification using the exact model and revision. Bidirectional exchange and a latency below 50 ms remain goals, not measured outcomes.

## Source register

| Ref | Type | Source | Confirmed scope |
|---|---|---|---|
| S1 | VENDOR | https://www.st.com/en/microcontrollers-microprocessors/stm32f030f4.html | F030F4: 16 KB flash; family supply 2.4-3.6 V; package-dependent pin tolerance. Exact pin table still needs checking. |
| S2 | VENDOR | https://www.st.com/resource/en/datasheet/stm32f030f4.pdf | Official datasheet URL; check precise package pin tolerances and limits before wiring. |
| S3 | VENDOR | https://www.analog.com/media/en/technical-documentation/data-sheets/MAX1487-MAX491.pdf | Official MAX485 family datasheet URL; voltage compatibility not independently extracted/verified. |
| S4 | STANDARD | https://www.modbus.org/modbus-specifications | Links to current serial-line implementation and application protocol specifications. |
| S5 | VENDOR | https://industry.panasonic.com/global/en/products/control/relay/power/spec-search-power | Relay part-number search; exact JS1-24V-F variant details not yet verified. |

Official Wecon manual for the *exact* LX3V-0806MR model and port was not retrievable in this environment. PLC electrical supply, I/O count/type, A/B pin numbering, software and Modbus master instructions are NOT VERIFIED. A search for a reliable official PLC document and relay variant drawing remains a release gate. Never substitute a nearby model's pinout.

RS485 is a physical layer; Modbus RTU is a DESIGN choice pending PLC support confirmation. No assumption about native PLC Modbus master capability is promoted to evidence. Do not interpret simulation logs as physical or PLC test results.
