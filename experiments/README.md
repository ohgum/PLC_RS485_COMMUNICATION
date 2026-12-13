# Dữ liệu thử nghiệm

`raw_logs/simulation.csv` chứa các request/response được tạo bởi chương trình
mô phỏng trên PC. Cột `source=SIMULATION` phân biệt chúng với dữ liệu thiết
bị thật; `latency_ms` chỉ đo thời gian xử lý trên máy tính.

Chạy lại từ thư mục gốc dự án:

```powershell
python -m software.monitoring.app --simulation --count 100 --log experiments/raw_logs/simulation.csv
```

Không ghi đè log mẫu khi cần giữ lại bản đối chiếu. File
`raw_logs/hardware-local.csv` nếu được tạo khi thử nghiệm thực sẽ bị
`.gitignore` loại trừ; không công bố log hiện trường trước khi kiểm tra
thông tin nhận dạng và cấu hình thiết bị. Thực nghiệm PLC, độ dài cáp và
độ trễ đầu-cuối chưa có dữ liệu.
