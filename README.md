# Giao tiếp PLC và vi điều khiển qua RS485

**Mô phỏng Modbus RTU để điều khiển và theo dõi năm kênh relay**

Dự án xây dựng luồng trao đổi hai chiều giữa PLC và vi điều khiển: PLC gửi
lệnh, vi điều khiển xử lý rồi trả về trạng thái. Thiết kế hướng đến PLC
Wecon LX3V-0806MR, STM32F030F4P6 và đường truyền RS485. Modbus RTU là
giao thức dự kiến; trước khi lắp ráp cần xác nhận cổng và chế độ truyền
thông trên đúng thiết bị PLC.

Phiên bản trong repository tập trung vào **phần mềm chạy trên máy tính**:
mô phỏng slave, kiểm tra frame, theo dõi trạng thái lệnh relay và ghi log.
Chưa có chương trình nạp PLC, firmware STM32 hay PCB được kiểm chứng.

**Khám phá:** [Sơ đồ hệ thống](#sơ-đồ-hệ-thống) · [Chạy thử](#chạy-thử) · [Giao thức](#giao-thức) · [Tài liệu](#tài-liệu)

## Sơ đồ hệ thống

![Sơ đồ kiến trúc đề xuất PLC - RS485 - STM32 - 5 relay; nhánh mô phỏng PC tách biệt](documentation/system-overview.svg)

Sơ đồ thể hiện **kiến trúc dự kiến**, không phải bản vẽ đấu dây hoặc sơ đồ
nguyên lý đã được kiểm tra. Nhánh PC ở phía dưới là phần có thể chạy ngay:
nó mô phỏng trao đổi Modbus mà không cần PLC hay mạch relay.

## Đã triển khai

| Thành phần | Hiện có | Cần kiểm chứng thêm |
|:---|:---|:---|
| Truyền thông | Tạo và kiểm tra CRC16, FC03/FC06/FC16 trong Python | UART, DE/RE, RS485 và tương thích PLC |
| Điều khiển | Mô phỏng năm trạng thái lệnh, timeout an toàn | GPIO, cuộn relay và tiếp điểm thực |
| Giám sát | Giao diện mô phỏng, đọc trạng thái và xuất CSV | Kiểm tra giao diện trên các máy khác; số đo hiện trường |
| Phần cứng | Yêu cầu thiết kế và danh sách kiểm tra điện | Schematic, PCB, ERC/DRC, Gerber |

Trạng thái phần mềm chỉ thể hiện **lệnh điều khiển**, không đo tiếp điểm relay.
Log mô phỏng không chứng minh độ trễ hay độ ổn định của đường RS485 thật.

## Chạy thử

Yêu cầu Python 3.10 trở lên. Chạy trong thư mục gốc của repository trên Windows:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q software/tests
.venv\Scripts\python -m software.communication.demo
```

Trên macOS/Linux, thay `python` bằng `python3` và
`.venv\Scripts\python` bằng `.venv/bin/python`. Demo in hai cặp
request/response có nhãn `SIMULATION`; không truy cập cổng COM.

Chạy ứng dụng giám sát ở chế độ mô phỏng:

```powershell
.venv\Scripts\python -m software.monitoring.app --gui
```

Tạo log CSV mô phỏng:

```powershell
.venv\Scripts\python -m software.monitoring.app --simulation --count 100 --log experiments/raw_logs/simulation.csv
```

Sau khi xác minh adapter và thiết bị đích, có thể dùng CLI để **đọc**
thanh ghi qua cổng serial mà không ghi lệnh relay. `COM3` chỉ là ví dụ:

```powershell
.venv\Scripts\python -m software.monitoring.app --port COM3 --baud 9600 --count 10 --log experiments/raw_logs/hardware-local.csv
```

Chế độ serial này là **một master riêng**, không dùng đồng thời với PLC
master trên cùng bus. Log từ môi trường thật có thể chứa thông tin thiết bị;
kiểm tra và ẩn danh trước khi công bố.

## Giao thức

RS485 quy định cách truyền tín hiệu điện; Modbus RTU quy định cấu trúc
bản tin. Bản đồ thanh ghi sau là **thiết kế đề xuất**, chưa xác nhận trên PLC.

| Thông số | Thiết lập dự kiến |
|:---|:---|
| Vai trò | PLC master, STM32 slave; slave ID `1` |
| Đường truyền | RS485 half-duplex, `9600` baud, `8N1` |
| Lệnh sử dụng | FC03 đọc, FC06 ghi một thanh ghi, FC16 ghi nhiều thanh ghi |
| Thanh ghi | `40001` trạng thái; `40002`–`40006` RL1–RL5; `40007` bitmask; `40008` lỗi |
| Địa chỉ trong frame | PDU `0`–`7`; ví dụ `40002` ứng với địa chỉ `1` |

Xem [chi tiết frame và CRC](documentation/COMMUNICATION_PROTOCOL.md) cùng
[bảng thanh ghi](documentation/REGISTER_MAPPING.md).

## Tài liệu

| Mục | Đường dẫn |
|:---|:---|
| Kiến trúc và luồng dữ liệu | [SYSTEM_ARCHITECTURE.md](documentation/SYSTEM_ARCHITECTURE.md) |
| Danh mục thông số cần xác minh | [RESEARCH_SPECIFICATION.md](documentation/RESEARCH_SPECIFICATION.md) |
| Giới hạn điện và điều kiện thiết kế mạch | [HARDWARE_SPECIFICATION.md](documentation/HARDWARE_SPECIFICATION.md) |
| Kế hoạch và kết quả kiểm thử | [TEST_PLAN.md](documentation/TEST_PLAN.md) · [TEST_REPORT.md](TEST_REPORT.md) |
| Tình trạng các hạng mục | [FINAL_REPORT.md](FINAL_REPORT.md) |

| Thư mục | Nội dung |
|:---|:---|
| [`software/`](software/) | Mã truyền thông, ứng dụng giám sát và kiểm thử |
| [`experiments/`](experiments/) | Log mô phỏng mẫu và quy ước dữ liệu |
| [`documentation/`](documentation/) | Sơ đồ kiến trúc và đặc tả kỹ thuật |
| [`hardware/`](hardware/) | Điều kiện kiểm chứng trước khi chế tạo |
| [`firmware/`](firmware/) | Điều kiện cần hoàn thiện cho STM32 |
| [`plc/`](plc/) | Yêu cầu cấu hình và tích hợp PLC |

## Giới hạn và an toàn

> [!WARNING]
> Chưa có sơ đồ điện và PCB đã kiểm tra. Không cấp nguồn hoặc đấu tải theo
> sơ đồ kiến trúc ở trên; đó không phải hướng dẫn lắp ráp.

- PLC, UART và RS485 chưa được thử trên thiết bị thật; chưa có số đo chứng minh
  độ trễ dưới 50 ms hay độ ổn định theo chiều dài cáp.
- MAX485 sử dụng nguồn 5 V, trong khi STM32 làm việc với logic 3,3 V. Phải
  xác minh giới hạn chân nhận hoặc thiết kế tầng chuyển mức trước khi nối mạch.
- GPIO không cấp nguồn trực tiếp cho cuộn relay 24 V; cần driver, diode dập
  xung và kiểm tra tải trước khi triển khai.
- Các module Python là phần mềm mô phỏng trên PC, không phải firmware STM32.
  Hai nhánh xử lý Modbus hiện khác nhau ở cách biểu diễn trạng thái watchdog;
  cần thống nhất trước khi tích hợp hệ thống thật.
