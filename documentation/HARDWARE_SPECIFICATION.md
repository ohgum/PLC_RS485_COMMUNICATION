# Hardware release gates

No manufacturing-ready electrical schematic or PCB is supplied. Original embedded pictures are not verified CAD/netlists. Never power or fabricate from this text.

| Block | Proposed design and required validation | Status |
|---|---|---|
| PLC | Obtain exact Wecon LX3V-0806MR manual; confirm supply, port option, A/B/reference labels, Modbus master instructions, termination and software. Appendix I/O figures conflict with model identifier. | BLOCKED |
| MCU | STM32F030F4P6 at 3.3 V; obtain exact TSSOP-20 package pin table, AF UART, 5 spare outputs, SWD and reset/BOOT wiring before selecting pins. | BLOCKED |
| MAX485 | Powered by 5 V; RO may rise to 5 V. DO NOT directly connect RO to MCU RX until *specific* RX 5 V tolerance, injection/current, power sequencing verified. Prefer a documented 3.3 V RS485 transceiver for a revised design, or a rated level shifter; confirm DI HIGH threshold for 3.3 V GPIO. | BLOCKED |
| Direction | DE active HIGH, /RE active LOW; tie if compatible and bias to receiver enabled at reset. Deassert DE only after UART transmission complete, not merely buffer empty. | DESIGN |
| Relay | Five 24 V coils require verified driver transistor/MOSFET current, pulldown, diode (flyback polarity), coil current/surge and regulator budget. Verify variant coil/contact pins and ratings from official drawing. Contacts must not be assumed suitable for mains, motors or isolation certification. | BLOCKED |
| 24 V | Confirm polarity, fusing, reverse-polarity and surge protection, rated DC/DC 24->5 and 5->3.3, worst-case 5-coil current and thermal headroom with measurement. No optocoupler isolation can be claimed if grounds are common. | BLOCKED |
| Bus | Only terminate each physical cable end if needed; bias once per bus after calculating loading, TVS rated for RS485 common-mode, controlled reference/shield strategy. A/B naming can differ by vendor: verify idle polarity at both ports. | BLOCKED |
| PCB | Check connector pitch, footprint pin order, creepage/clearance vs actual load class, copper ampacity, protection placement; run ERC, DRC, Gerber review and prototype bring-up before fabrication. | NOT TESTED |

No isolation, ESD withstand, mains safety, trace width, ripple or distance is certified here. Test initially with 24 V current-limited bench supply, all external loads disconnected, after schematic/netlist verification and a qualified safety review.
