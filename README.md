# Nghiên cứu giao tiếp PLC và vi điều khiển qua RS485

Dự án nghiên cứu cách kết nối PLC với vi điều khiển để truyền lệnh, đọc trạng
thái và điều khiển năm kênh relay qua RS485. Cấu hình đang khảo sát gồm PLC
Wecon LX3V-0806MR, bộ chuyển đổi RS485 và STM32F030F4P6. Modbus RTU là
giao thức **đề xuất**, chưa được xác nhận trên PLC cụ thể.

Repository hiện cung cấp **nguyên mẫu phần mềm chạy trên PC**: xử lý frame
Modbus RTU, mô phỏng lệnh cho năm relay, chương trình giám sát và kiểm thử
tự động. Chưa có firmware STM32, ladder PLC hoặc mạch in đã kiểm chứng.

[Kiến trúc](#kiến-trúc) | [Chạy thử](#chạy-thử) | [Tài liệu](#tài-liệu) | [Giới hạn](#giới-hạn-và-an-toàn)

> [!IMPORTANT]
> Kết quả mô phỏng không phải phép đo RS485 hoặc bằng chứng hệ thống hoạt động với PLC. **Không cấp nguồn, đấu tải hoặc sản xuất PCB** từ các hình tham khảo và tài liệu chưa được xác minh trong repository này.

## Phạm vi hiện tại

RS485 là lớp truyền dẫn; Modbus RTU là giao thức trao đổi dữ liệu. Hai khái
niệm này không thay thế cho nhau.

Nguồn nghiên cứu được cung cấp ở dạng **DOCX, không phải PDF**. Phần mô tả của nguồn dùng Arduino Uno, trong khi các hình thiết kế mạch đề cập STM32F030F4P6. Dự án giữ STM32 làm hướng thiết kế, không coi hai bo mạch có thể thay thế trực tiếp. Bản gốc không được đưa vào repository để bảo đảm ẩn danh.

| Đã có bằng chứng | Chưa có bằng chứng |
|:---|:---|
| Mô phỏng request/response, CRC16 và các lệnh FC03/FC06/FC16 | PLC thực giao tiếp với STM32 qua RS485 |
| Kiểm thử trạng thái lệnh của 5 kênh relay và watchdog trong Python | Cuộn hút, tiếp điểm relay và trạng thái tải thực |
| Giao diện mô phỏng và chương trình ghi CSV | Độ trễ đầu-cuối dưới 50 ms hoặc độ tin cậy theo khoảng cách |
| Đặc tả, bản đồ thanh ghi và danh sách kiểm tra an toàn | Firmware STM32, ladder PLC, schematic/PCB/Gerber đã duyệt |

## Kiến trúc

```text
                 THIẾT KẾ DỰ KIẾN (chưa lắp ráp)

  PLC / Master  ─── RS485 A/B ─── Transceiver ─── UART ─── STM32
                                                         │
                                              5 ngõ điều khiển GPIO
                                                         │
                                             Driver ─── 5 relay

                 MÔ PHỎNG HIỆN CÓ

  PC / Master  ─── Modbus RTU ADU ─── Python slave ─── 5 trạng thái lệnh
                         │
                    CSV / GUI
```

Chế độ serial trên PC là **một master độc lập**, không chạy đồng thời với PLC master trên cùng bus. Trạng thái relay trong phần mềm là *lệnh xuất ra*, **không phải phản hồi tiếp điểm vật lý**.

## Chạy thử

Yêu cầu: Python 3.10+; chạy các lệnh bên dưới **trong thư mục `PLC_RS485_COMMUNICATION`**.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q software/tests
.venv\Scripts\python -m software.communication.demo
```

Trên macOS/Linux, dùng `python3 -m venv .venv` và `.venv/bin/python` thay cho `.venv\Scripts\python`. Bản demo in các frame hex có tiền tố `SIMULATION`; nó **không** truy cập cổng COM.

Giao diện giám sát do mã nguồn hiện tại cung cấp:

```powershell
.venv\Scripts\python -m software.monitoring.app --gui
```

Lệnh tạo log mô phỏng có nhãn nguồn dữ liệu:

```powershell
.venv\Scripts\python -m software.monitoring.app --simulation --count 100 --log experiments/raw_logs/simulation.csv
```

Sau khi tự xác minh adapter, thiết bị đích, đấu dây và quyền điều khiển bus, có thể **đọc trạng thái** qua cổng COM (không ghi relay):

```powershell
.venv\Scripts\python -m software.monitoring.app --port COM3 --baud 9600 --count 10 --log experiments/raw_logs/hardware-local.csv
```

`COM3` chỉ là ví dụ, không phải cổng đã phát hiện. Chế độ hardware ở lệnh này chỉ đọc FC03; không đồng nghĩa đã kiểm thử PLC. **Không đưa log phần cứng chứa tên cổng, đường dẫn hoặc thông tin hiện trường lên GitHub trước khi kiểm tra ẩn danh.**

## Giao thức đề xuất

| Mục | Giá trị dự kiến |
|:---|:---|
| Vai trò | PLC/master; vi điều khiển/slave (chưa xác minh tương thích PLC) |
| Slave ID | `1` |
| Kết nối | RS485 half-duplex; `9600`, `8N1` tham chiếu |
| Function code | `FC03` đọc, `FC06` ghi một kênh, `FC16` ghi nhiều kênh |
| Thanh ghi | `40001` trạng thái; `40002`–`40006` lệnh RL1–RL5; `40007` bitmask; `40008` lỗi |
| Địa chỉ PDU | `0`–`7` (nhãn `40001` tương ứng địa chỉ `0`) |

Chi tiết về CRC, ngoại lệ, watchdog và giới hạn xử lý: [COMMUNICATION_PROTOCOL.md](documentation/COMMUNICATION_PROTOCOL.md) · [REGISTER_MAPPING.md](documentation/REGISTER_MAPPING.md). Đây là **địa chỉ do dự án đề xuất**, không phải cấu hình trích từ PLC hay báo cáo gốc.

## Tài liệu

| Tệp | Nội dung |
|:---|:---|
| [RESEARCH_SPECIFICATION.md](documentation/RESEARCH_SPECIFICATION.md) | Trích xuất, đối chiếu nguồn gốc và liên kết tài liệu chính thức |
| [SYSTEM_ARCHITECTURE.md](documentation/SYSTEM_ARCHITECTURE.md) | Sơ đồ khối và luồng dữ liệu dự kiến |
| [HARDWARE_SPECIFICATION.md](documentation/HARDWARE_SPECIFICATION.md) | Các cổng xác minh điện áp, nguồn, relay, bảo vệ và PCB |
| [COMMUNICATION_PROTOCOL.md](documentation/COMMUNICATION_PROTOCOL.md) | Định dạng frame và chức năng Modbus RTU |
| [REGISTER_MAPPING.md](documentation/REGISTER_MAPPING.md) | Thanh ghi phần mềm và địa chỉ PDU |
| [TEST_PLAN.md](documentation/TEST_PLAN.md) | Kịch bản mô phỏng và thử nghiệm thực cần thực hiện |
| [TEST_REPORT.md](TEST_REPORT.md) | Bằng chứng kiểm thử phần mềm; không có phép đo hiện trường |
| [FINAL_REPORT.md](FINAL_REPORT.md) | Tình trạng triển khai và các hạng mục chưa có bằng chứng |

## Cấu trúc repository

| Thư mục | Nội dung hiện có |
|:---|:---|
| [`documentation/`](documentation/) | Đặc tả nghiên cứu, kiến trúc, giao thức và kế hoạch thử nghiệm |
| [`software/communication/`](software/communication/) | Xử lý Modbus, mô phỏng slave, transport và demo |
| [`software/monitoring/`](software/monitoring/) | Chương trình theo dõi, xuất CSV và giao diện mô phỏng |
| [`software/tests/`](software/tests/) | Kiểm thử phần mềm bằng pytest |
| [`experiments/`](experiments/) | Quy ước dữ liệu; `raw_logs/simulation.csv` là log mô phỏng mẫu |
| [`hardware/`](hardware/) | Quy trình kiểm chứng mạch; chưa có schematic hoặc PCB phát hành |
| [`firmware/`](firmware/) | Các điều kiện cần xác minh trước khi viết firmware STM32 |
| [`plc/`](plc/) | Yêu cầu tích hợp PLC; chưa có ladder đã kiểm chứng |

Các thư mục được hiển thị trên GitHub đều có mã nguồn, log mô phỏng hoặc
tài liệu chỉ rõ mục đích và điều kiện cần hoàn thành; không dùng thư mục
rỗng để ngụ ý đã có thiết kế chế tạo.

## Giới hạn và an toàn

- Chưa xác minh manual đúng model PLC, chân cổng RS485, lệnh Modbus master và phần mềm nạp chương trình.
- MAX485 dùng nguồn 5 V; không nối trực tiếp `RO` vào GPIO 3,3 V nếu chưa kiểm chứng chân nhận, mức điện áp, trình tự cấp nguồn hoặc dùng tầng chuyển mức phù hợp.
- Cuộn relay 24 V cần driver và diode dập xung; GPIO không được cấp trực tiếp cho cuộn hút. Không thử tải điện lưới theo các hình tham khảo.
- Không có firmware STM32 đã biên dịch, bản vẽ mạch điện đã duyệt, kiểm tra ERC/DRC hay Gerber. Không có dữ liệu đo để xác nhận tuyên bố `<50 ms` của tài liệu tham khảo.
- Hai bản triển khai Modbus trong `software/communication/` là nguyên mẫu PC và có khác biệt về trạng thái watchdog/thanh ghi lỗi; cần thống nhất đặc tả trước khi tích hợp PLC. **Không** được xem là firmware hoặc thay thế bước kiểm chứng điện và thời gian thực.

## Công bố và ẩn danh

Chỉ xuất bản **nội dung của thư mục này**, không đưa tệp DOCX gốc ở thư mục cha vào repository. `.gitignore` loại trừ môi trường ảo, cache và log hiện trường; log mô phỏng mẫu có nhãn `SIMULATION` được phép lưu. Trước khi công khai, rà soát cả tên tệp, hình ảnh và metadata của mọi tài liệu được bổ sung sau này.
