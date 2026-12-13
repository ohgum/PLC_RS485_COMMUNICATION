import pytest

from software.communication.modbus import (RelaySlave, crc16, frame, request_read,
                                           request_write, validate_response)
from software.communication.transport import SimulationTransport


def test_t01_crc():
    assert frame(bytes.fromhex("010300000001")).hex() == "010300000001840a"
    assert crc16(frame(bytes.fromhex("010300000001"))) == 0


def test_t02_map():
    slave = RelaySlave()
    assert validate_response(request_read(), slave.handle(request_read())) == [1, 0, 0, 0, 0, 0, 0, 0]


@pytest.mark.parametrize("index", range(1, 6))
def test_t03_each_relay(index):
    slave = RelaySlave()
    request = request_write(index, 1)
    assert validate_response(request, slave.handle(request)) == []
    assert slave.registers()[index] == 1
    assert slave.registers()[6] == 1 << (index - 1)


def test_t04_atomic_multiwrite():
    slave = RelaySlave()
    request = frame(bytes.fromhex("01100001000306000100020001"))
    with pytest.raises(ValueError, match="exception 3"):
        validate_response(request, slave.handle(request))
    assert slave.relays == [0] * 5
    valid = frame(bytes.fromhex("01100001000306000100000001"))
    assert validate_response(valid, slave.handle(valid)) == []
    assert slave.relays == [1, 0, 1, 0, 0]


def test_t05_crc_and_address():
    slave = RelaySlave()
    assert slave.handle(request_write(1, 1)[:-1] + b"\x00") == b""
    assert slave.handle(request_write(1, 1, slave_id=2)) == b""
    assert slave.handle(request_write(1, 1, slave_id=0)) == b""
    assert slave.relays == [0] * 5


def test_t06_exceptions_and_length():
    slave = RelaySlave()
    for request, code in [(frame(bytes.fromhex("010400000001")), 1),
                          (frame(bytes.fromhex("010300070002")), 2),
                          (frame(bytes.fromhex("010600000001")), 2),
                          (frame(bytes.fromhex("010300000000")), 3),
                          (frame(bytes.fromhex("01060001000100")), 3)]:
        response = slave.handle(request)
        assert response[2] == code
        with pytest.raises(ValueError):
            validate_response(request, response)


def test_t07_t08_watchdog_and_recovery():
    now = [0.0]
    slave = RelaySlave(clock=lambda: now[0], watchdog_s=2)
    slave.handle(request_write(1, 1))
    now[0] = 2.1
    assert slave.registers()[1] == 0
    assert slave.registers()[0] == 2
    slave.handle(request_read())
    assert slave.registers()[0] == 2
    slave.handle(request_write(1, 1))
    assert slave.registers()[0:2] == [1, 1]


def test_transport_simulation():
    transport = SimulationTransport()
    assert transport.exchange(request_write(5, 1))
    assert validate_response(request_read(), transport.exchange(request_read()))[5] == 1


def test_reject_corrupted_response():
    request = request_read()
    response = RelaySlave().handle(request)
    with pytest.raises(ValueError):
        validate_response(request, response[:-1] + b"\x00")
