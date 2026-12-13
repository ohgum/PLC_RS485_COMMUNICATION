"""Bounded Modbus RTU ADU simulator and read-only master primitives."""

import time


def crc16(payload):
    crc = 0xFFFF
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
    return crc


def frame(payload):
    return payload + crc16(payload).to_bytes(2, 'little')


def valid(data):
    return len(data) >= 4 and crc16(data) == 0


class Slave:
    def __init__(self, slave_id=1, watchdog_s=2.0, clock=time.monotonic):
        if not 1 <= slave_id <= 247:
            raise ValueError('slave ID out of range')
        self.slave_id = slave_id
        self.watchdog_s = watchdog_s
        self.clock = clock
        self.last_valid = clock()
        self.expired = False
        self.relays = [0] * 5

    def tick(self):
        if self.clock() - self.last_valid >= self.watchdog_s:
            self.relays[:] = [0] * 5
            self.expired = True

    def _register(self, address):
        if address == 0:
            return int(not self.expired)
        if 1 <= address <= 5:
            return self.relays[address - 1]
        if address == 6:
            return sum(value << i for i, value in enumerate(self.relays))
        return int(self.expired)

    def handle(self, request):
        self.tick()
        if len(request) < 4 or len(request) > 256 or request[0] != self.slave_id or not valid(request):
            return b''
        fc = request[1]

        def exception(code):
            return frame(bytes((self.slave_id, fc | 0x80, code)))

        if fc in (3, 6):
            if len(request) != 8:
                return b''
            address = int.from_bytes(request[2:4], 'big')
            value = int.from_bytes(request[4:6], 'big')
            if fc == 3:
                if not 1 <= value <= 8:
                    return exception(3)
                if address >= 8 or address + value > 8:
                    return exception(2)
                payload = bytes((self.slave_id, 3, value * 2)) + b''.join(
                    self._register(i).to_bytes(2, 'big') for i in range(address, address + value)
                )
            else:
                if not 1 <= address <= 5:
                    return exception(2)
                if value not in (0, 1):
                    return exception(3)
                self.relays[address - 1] = value
                payload = request[:6]
        elif fc == 16:
            if len(request) < 9:
                return b''
            address = int.from_bytes(request[2:4], 'big')
            count = int.from_bytes(request[4:6], 'big')
            nbytes = request[6]
            if len(request) != 9 + nbytes or nbytes != 2 * count:
                return b''
            if not 1 <= count <= 5:
                return exception(3)
            if not 1 <= address <= 5 or address + count > 6:
                return exception(2)
            values = [int.from_bytes(request[7 + 2*i:9 + 2*i], 'big') for i in range(count)]
            if any(value not in (0, 1) for value in values):
                return exception(3)
            self.relays[address - 1:address - 1 + count] = values
            payload = request[:6]
        else:
            return exception(1)
        self.last_valid = self.clock()
        self.expired = False
        return frame(payload)


def read_request(slave_id=1, start=0, count=8):
    if not 1 <= slave_id <= 247 or not 0 <= start <= 65535 or not 1 <= count <= 125:
        raise ValueError('invalid read parameters')
    return frame(bytes((slave_id, 3)) + start.to_bytes(2, 'big') + count.to_bytes(2, 'big'))


def parse_read(response, slave_id=1, count=8):
    if not valid(response) or response[0] != slave_id:
        raise ValueError('invalid response address or CRC')
    if len(response) == 5 and response[1] == 0x83:
        raise ValueError(f'Modbus exception {response[2]}')
    if len(response) != 5 + count * 2 or response[1:3] != bytes((3, count * 2)):
        raise ValueError('invalid response length or function')
    return [int.from_bytes(response[3+i*2:5+i*2], 'big') for i in range(count)]
