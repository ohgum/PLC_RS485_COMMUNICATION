# Firmware implementation gate

`software/communication/modbus.py` runs on the PC and is **not** compiled STM32 firmware. A board-specific firmware build requires the original schematic/pinout, MCU package USART pin electrical verification, pin-safe 5 V transceiver interface, timer/USART direction handling and target toolchain. None was verified. No binary is provided or claimed.
