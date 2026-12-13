from .modbus import request_read, request_write
from .transport import SimulationTransport


def main():
    transport = SimulationTransport()
    for request in (request_write(1, 1), request_read()):
        print(f"SIMULATION request={request.hex()} response={transport.exchange(request).hex()}")


if __name__ == "__main__":
    main()
