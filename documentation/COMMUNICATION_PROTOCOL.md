# Modbus RTU proposal

DESIGN: address 1, 9600 baud, 8N1, half-duplex. Modbus serial-line guidance prefers even parity; 8N1 is retained for comparison to the source and requires explicit configuration at both ends. 8N1 character time at 9600 = 10/9600 s; 3.5 characters = 3.646 ms; 1.5 characters = 1.563 ms. At higher baud consult serial-line guide for fixed timing recommendations. Slave responses must not contend with master DE; host reads are bounded by a configured timeout.

Frame: `[slave][function][PDU...][CRC low][CRC high]`. CRC-16/Modbus initial FFFF, reversed polynomial A001. Implemented FC03 read holding (1..8), FC06 write one relay register (0/1), FC16 write contiguous relay registers (1..5). Unsupported functions return exception 01; illegal address 02, illegal value/quantity 03. Bad CRC, malformed length or wrong slave ID silently discarded. Broadcast (ID 0) unsupported, silently discarded. All writes validate before changing *any* relay; FC16 is atomic. Actual PLC acceptance remains unverified. Exceptions have function OR 0x80.

The Python simulation accepts a **complete pre-framed RTU ADU**, not an unframed byte stream. A real STM32 receiver must detect an inter-frame silence >= t3.5, discard frames broken by >t1.5 mid-frame, bound its RX buffer, and wait for UART TC before returning to receive; that physical UART layer is NOT implemented here. Python serial master uses a bounded read timeout and CRC/echo validation; timestamp measurements include host scheduling and are not electrical latency measurements.

Sources: https://www.modbus.org/modbus-specifications (application protocol and serial-line specification links).
