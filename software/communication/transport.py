"""Explicit simulation or single-master serial transport."""

from .modbus import RelaySlave, validate_response


class SimulationTransport:
    def __init__(self):
        self.slave = RelaySlave()

    def exchange(self, request):
        response = self.slave.handle(request)
        validate_response(request, response)
        return response

    def close(self):
        pass


class SerialTransport:
    def __init__(self, port, baudrate=9600, timeout=0.5, parity="N", stopbits=1):
        import serial
        if not port or timeout <= 0:
            raise ValueError("port and positive timeout required")
        self.serial = serial.Serial(port=port, baudrate=baudrate, timeout=timeout,
                                    parity=parity, stopbits=stopbits, bytesize=8)

    def exchange(self, request):
        self.serial.reset_input_buffer()
        self.serial.write(request)
        self.serial.flush()
        header = self.serial.read(2)
        if len(header) != 2:
            raise TimeoutError("no complete Modbus header")
        if header[1] & 0x80:
            remaining = 3
        elif header[1] == 3:
            count = self.serial.read(1)
            if len(count) != 1 or count[0] > 250:
                raise ValueError("invalid byte count")
            header += count
            remaining = count[0] + 2
        elif header[1] in (6, 16):
            remaining = 6
        else:
            raise ValueError("invalid response function")
        response = header + self.serial.read(remaining)
        if len(response) != len(header) + remaining:
            raise TimeoutError("incomplete Modbus response")
        validate_response(request, response)
        return response

    def close(self):
        self.serial.close()
