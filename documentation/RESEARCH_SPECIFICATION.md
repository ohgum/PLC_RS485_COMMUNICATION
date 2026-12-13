# Research specification

Evidence categories: **PRIMARY** supplied DOCX prose/tables/figure captions; **VENDOR** official product page; **STANDARD** Modbus Organization specifications; **DESIGN** this project's unverified choice; **MEASURED** real instrumentation only (none yet).

## Primary-document extraction

PRIMARY: objective is a PLC-to-controller RS485 link with five relays. Text sections "SO DO KHOI", "THIET BI PHAN CUNG", "THIET KE MACH", "KET NOI PHAN CUNG", "NGUYEN LY HOAT DONG", "PHAN TICH DANH GIA" and four appendix tables were examined; 16 embedded figures exist. Block description: PLC -> TTL/RS485 converter -> Arduino -> outputs. Figures 7-10 are captioned relay, STM32F030F4P6, power/isolation, TTL/RS485; figures 11-12 show PCB views; figure 14 is an assembly wiring illustration. The document reports 24 V input, 5 V/3.3 V rails, MAX485ESA+T, five JS1-24V-F relays, PLC Wecon LX3V-0806MR, RS485 A-to-A/B-to-B and a shared reference. It claims 9600 8N1, stable communication and latency below 50 ms without raw traces, measurement protocol, sample size or component-level design files. Figure captions and prose do NOT constitute a verified editable netlist, pinout, PCB layout or reproducible measurement. The original DOCX contains identifying information and must not be copied into this anonymous project.

Contradictions: the PLC model ends in `MR`, while its appendix claims 16 inputs, 16 transistor outputs and two analog outputs (unverified); Arduino is described as implemented while hardware figures and operating description specify STM32. The conclusion calls bidirectional communication a *future improvement*, contradicting earlier bidirectional claims. Appendix claims for MAX485 and relay are not accepted as vendor specifications. Modbus is mentioned as a capability but no original on-wire frames, slave ID or PLC ladder listing are provided.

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
