from software.communication.rtu import Slave, crc16, frame, parse_read, read_request, valid
from software.monitoring.app import poll


def test_crc_known_vector():
    assert crc16(bytes.fromhex('010300000001')) == 0x0A84
    assert frame(bytes.fromhex('010300000001')).hex() == '010300000001840a'


def test_five_relays_and_mapping():
    slave = Slave()
    for address in range(1, 6):
        request = frame(bytes((1, 6, 0, address, 0, 1)))
        assert slave.handle(request) == request
    assert parse_read(slave.handle(read_request())) == [1, 1, 1, 1, 1, 1, 31, 0]
    assert slave.handle(frame(bytes.fromhex('0110000100050a00000001000000010001'))) == frame(bytes.fromhex('011000010005'))
    assert slave.relays == [0, 1, 0, 1, 1]


def test_invalid_and_atomic_write():
    slave = Slave()
    assert slave.handle(bytes.fromhex('020300000001')) == b''
    bad = bytearray(read_request())
    bad[-1] ^= 1
    assert slave.handle(bad) == b''
    assert slave.handle(frame(bytes.fromhex('010600010002'))) == frame(bytes.fromhex('018603'))
    assert slave.handle(frame(bytes.fromhex('010600070001'))) == frame(bytes.fromhex('018602'))
    assert slave.handle(frame(bytes.fromhex('010400000001'))) == frame(bytes.fromhex('018401'))
    assert slave.handle(frame(bytes.fromhex('0110000100020400010002'))) == frame(bytes.fromhex('019003'))
    assert slave.relays == [0] * 5
    assert slave.handle(frame(bytes.fromhex('010300080001'))) == frame(bytes.fromhex('018302'))
    assert slave.handle(frame(bytes.fromhex('010300000000'))) == frame(bytes.fromhex('018303'))
    assert slave.handle(frame(bytes.fromhex('01060001000100'))) == b''


def test_expiry_and_recovery():
    now = [0.0]
    slave = Slave(clock=lambda: now[0], watchdog_s=2)
    slave.handle(frame(bytes.fromhex('010600010001')))
    now[0] = 2.01
    slave.tick()
    assert slave.relays == [0] * 5
    assert parse_read(slave.handle(read_request())) == [0, 0, 0, 0, 0, 0, 0, 1]
    assert parse_read(slave.handle(read_request()))[0] == 1


def test_request_validation_and_simulated_poll(tmp_path):
    assert valid(read_request())
    rows = poll('SIMULATION', count=100, log=tmp_path / 'sim.csv')
    assert len(rows) == 100 and all(row['status'] == 'OK' and row['source'] == 'SIMULATION' for row in rows)
    assert (tmp_path / 'sim.csv').exists()
