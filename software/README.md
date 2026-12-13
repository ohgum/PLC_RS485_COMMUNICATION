# Phần mềm trên PC

- `communication/modbus.py`: mô phỏng slave và tạo/kiểm tra frame Modbus RTU.
- `communication/rtu.py`: mô phỏng ADU và công cụ đọc thanh ghi. Hai module
  hiện có cách biểu diễn watchdog và lỗi khác nhau; chưa được thống nhất để
  thay thế firmware thực tế.
- `communication/transport.py`: transport mô phỏng và transport serial khi
  được chỉ định cổng COM; không tự động phát hiện PLC.
- `communication/demo.py`: ví dụ gửi FC06 và đọc FC03 trên simulator.
- `monitoring/app.py`: GUI mô phỏng; CLI đọc FC03 hoặc ghi CSV có nhãn nguồn.
- `tests/`: các bài kiểm thử pytest về CRC, thanh ghi, frame và watchdog.

Từ thư mục gốc, chạy `python -m pytest -q software/tests` và
`python -m software.communication.demo`. Không dùng module PC như firmware
STM32 hoặc thay thế phép đo trên RS485 thực.
