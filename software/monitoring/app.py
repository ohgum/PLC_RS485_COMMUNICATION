"""Read-only serial polling or clearly labeled software simulation."""

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import time

from software.communication.rtu import Slave, parse_read, read_request


def poll(mode, port=None, baud=9600, slave_id=1, count=10, log=None):
    if mode == 'HARDWARE':
        import serial
        connection = serial.Serial(port, baudrate=baud, bytesize=8, parity='N', stopbits=1, timeout=0.25)
    else:
        connection = Slave(slave_id)
    records = []
    try:
        for _ in range(count):
            request = read_request(slave_id)
            start = time.perf_counter()
            if mode == 'SIMULATION':
                response = connection.handle(request)
            else:
                connection.reset_input_buffer()
                connection.write(request)
                connection.flush()
                response = connection.read(21)
            latency = (time.perf_counter() - start) * 1000
            try:
                registers = parse_read(response, slave_id)
                status = 'OK'
                relay_state = ''.join(str(v) for v in registers[1:6])
            except (ValueError, IndexError) as exc:
                status = f'ERROR:{exc}'
                relay_state = ''
            records.append(dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), source=mode,
                                port=port or '', baud=baud, request_hex=request.hex(),
                                response_hex=response.hex(), crc_valid=status == 'OK',
                                latency_ms=round(latency, 3), status=status, relays=relay_state))
    finally:
        if mode == 'HARDWARE':
            connection.close()
    if log:
        path = Path(log)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', newline='', encoding='utf-8') as output:
            writer = csv.DictWriter(output, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)
    return records


def gui():
    from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton
    app = QApplication([])
    window = QMainWindow()
    window.setWindowTitle('RS485 | SIMULATION ONLY')
    panel = QWidget()
    layout = QVBoxLayout(panel)
    header = QLabel('SIMULATION ONLY  |  No PLC / no RS485 hardware')
    summary = QLabel('MCU: SIMULATED   PLC: NOT CONNECTED   Bus: NOT CONNECTED\n'
                     '9600 8N1   Slave: 1   RL1..RL5: OFF\nTransactions: 0')
    button = QPushButton('Poll simulation')

    def update():
        rows = poll('SIMULATION', count=10)
        successes = sum(r['status'] == 'OK' for r in rows)
        latencies = [r['latency_ms'] for r in rows]
        summary.setText(f'MCU: SIMULATED   PLC: NOT CONNECTED   Bus: NOT CONNECTED\n'
                        f'9600 8N1   Slave: 1   RL1..RL5: {rows[-1]["relays"]}\n'
                        f'Transactions: {len(rows)}   Success: {successes/len(rows):.0%}   '
                        f'Error: {1-successes/len(rows):.0%}\n'
                        f'Average latency (software only): {sum(latencies)/len(rows):.3f} ms   '
                        f'Max: {max(latencies):.3f} ms')

    button.clicked.connect(update)
    layout.addWidget(header)
    layout.addWidget(summary)
    layout.addWidget(button)
    window.setCentralWidget(panel)
    window.resize(580, 220)
    window.show()
    return app.exec()


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--simulation', action='store_true')
    mode.add_argument('--port', help='verified USB-RS485 adapter port (read-only poll)')
    mode.add_argument('--gui', action='store_true', help='simulation-only GUI')
    parser.add_argument('--baud', type=int, choices=(9600, 19200, 38400), default=9600)
    parser.add_argument('--slave-id', type=int, default=1)
    parser.add_argument('--count', type=int, default=10)
    parser.add_argument('--log')
    args = parser.parse_args()
    if args.gui:
        return gui()
    if args.count < 1:
        parser.error('--count must be positive')
    records = poll('SIMULATION' if args.simulation else 'HARDWARE', args.port, args.baud,
                   args.slave_id, args.count, args.log)
    print(f'{records[0]["source"]}: {sum(r["status"] == "OK" for r in records)}/{len(records)} valid responses')
    if args.log:
        print(f'Log: {args.log}')


if __name__ == '__main__':
    main()
