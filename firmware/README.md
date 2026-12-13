# Firmware implementation gate

`software/communication/modbus.py` runs on the PC and is **not** compiled STM32 firmware. A board-specific firmware build requires a verified schematic and pinout, MCU package USART pin electrical verification, a pin-safe 5 V transceiver interface, timer/USART direction handling and a target toolchain. None has been verified. No binary is provided or claimed.
