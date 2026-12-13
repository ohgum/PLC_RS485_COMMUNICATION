"""Proposed Modbus RTU relay contract; host-side implementation only."""

import time


def crc16(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
    return crc


def frame(data: bytes) -> bytes:
    return data + crc16(data).to_bytes(2, "little")


class RelaySlave:
    """Simulated relay commands, not contact feedback or firmware."""

    def __init__(self, slave_id=1, watchdog_s=2.0, clock=time.monotonic):
        if not 1 <= slave_id <= 247 or watchdog_s <= 0:
            raise ValueError("invalid slave ID or watchdog")
        self.slave_id = slave_id
        self.watchdog_s = watchdog_s
        self.clock = clock
        self.last_valid = clock()
        self.relays = [0] * 5
        self.failsafe = False
        self.last_error = 0

    def tick(self):
        if self.clock() - self.last_valid >= self.watchdog_s:
            self.relays = [0] * 5
            self.failsafe = True

    def registers(self):
        self.tick()
        return [int(not self.failsafe) | (int(self.failsafe) << 1),
                *self.relays,
                sum(value << index for index, value in enumerate(self.relays)),
                self.last_error]

    def handle(self, request: bytes) -> bytes:
        self.tick()
        if (len(request) < 4 or len(request) > 256 or request[0] != self.slave_id
                or crc16(request) != 0):
            return b""
        function = request[1]
        payload = request[2:-2]

        def error(code):
            self.last_error = code
            return frame(bytes((self.slave_id, function | 0x80, code)))

        if function not in (3, 6, 16):
            return error(1)
        if function in (3, 6) and len(payload) != 4:
            return error(3)
        if function == 16 and len(payload) < 5:
            return error(3)
        start = int.from_bytes(payload[:2], "big")
        quantity = int.from_bytes(payload[2:4], "big")
        if function == 3:
            if not 1 <= quantity <= 8:
                return error(3)
            if start + quantity > 8:
                return error(2)
            values = self.registers()[start:start + quantity]
            response = bytes((self.slave_id, 3, 2 * quantity)) + b"".join(
                value.to_bytes(2, "big") for value in values)
        else:
            if function == 6:
                values = [quantity]
            else:
                if not 1 <= quantity <= 5 or payload[4] != 2 * quantity or len(payload) != 5 + 2 * quantity:
                    return error(3)
                values = [int.from_bytes(payload[5 + 2 * i:7 + 2 * i], "big")
                           for i in range(quantity)]
            if start < 1 or start + len(values) > 6:
                return error(2)
            if any(value not in (0, 1) for value in values):
                return error(3)
            self.relays[start - 1:start - 1 + len(values)] = values
            response = (request[:-2] if function == 6 else
                        bytes((self.slave_id, 16)) + payload[:4])
        self.last_valid = self.clock()
        if function != 3:
            self.failsafe = False
        self.last_error = 0
        return frame(response)


def request_read(slave_id=1):
    return frame(bytes((slave_id, 3, 0, 0, 0, 8)))


def request_write(index, value, slave_id=1):
    if index not in range(1, 6) or value not in (0, 1):
        raise ValueError("relay index or value invalid")
    return frame(bytes((slave_id, 6, 0, index, 0, value)))


def validate_response(request: bytes, response: bytes):
    if len(response) < 5 or crc16(response) != 0 or response[0] != request[0]:
        raise ValueError("missing, corrupt or wrong-slave response")
    if response[1] == (request[1] | 0x80):
        if len(response) != 5:
            raise ValueError("malformed exception")
        raise ValueError(f"Modbus exception {response[2]}")
    if response[1] != request[1]:
        raise ValueError("wrong function")
    if request[1] == 3:
        if len(response) != 5 + response[2] or response[2] != 2 * int.from_bytes(request[4:6], "big"):
            raise ValueError("invalid read length")
        return [int.from_bytes(response[i:i + 2], "big") for i in range(3, len(response) - 2, 2)]
    if request[1] in (6, 16) and response[2:-2] != request[2:6]:
        raise ValueError("write echo mismatch")
    return []
