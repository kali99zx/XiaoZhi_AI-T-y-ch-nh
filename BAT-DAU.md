# XiaoZhi v2.5.4 · Freenove Touch 2.8″ · Motor 2

Bản tiếng Việt, đánh thức “Hi ESP”. Màn hình ở trạng thái chờ hiển thị
**Phạm Chí Đạt**. Dành cho Freenove ESP32-S3 Touch 2.8″, flash 16 MB.

## Nạp và đấu dây

- Nạp `firmware/v2.5.4_freenove-esp32s3-display-2.8-lcd-soil-relay-dht11-motor2.bin` qua USB-C tại **0x0**.
- **IN relay Motor 2 → RXD / GPIO44**, GND chung. Logic 3,3 V; VCC theo nhãn
  module. Mặc định kích LOW và firmware đặt OFF lúc khởi động.
- Relay bơm cũ vẫn **GPIO21**; LM393 AO/DO **GPIO2/GPIO3**; DHT11 **GPIO14**.
- Sau khi cấu hình Wi-Fi và kích hoạt với trợ lý hỗ trợ MCP, nói
  **“Bật motor 2”**, **“Tắt motor 2”** hoặc **“Motor 2 đang bật hay tắt?”**.
  Thử đóng/ngắt relay không tải trước khi nối motor.

## Tự build

Cài ESP-IDF 6.1 cho ESP32-S3. Bản bàn giao dùng revision
`f0114250e205e33a945e2f3e7ec40085c5a029a2` trong nhánh `release/v6.1`.
Kích hoạt môi trường ESP-IDF rồi chạy trong thư mục `source`:

```sh
python scripts/build.py freenove-esp32s3-display-2.8-lcd \
  --name freenove-esp32s3-display-2.8-lcd-soil-relay-dht11-motor2 \
  --language vi-VN --wake-word hiesp --zip
```

Kết quả ghép: `build/merged-binary.bin`; gói ZIP do build tạo trong
`releases/`. `dependencies.lock` đi kèm; lần đầu build cần mạng để tải thư viện
từ ESP Component Registry. Bản bàn giao không kèm cấu hình Wi-Fi/tài khoản.
Sơ đồ và lệnh MCP: mở ReadMe.md của board ở `source/main/boards/freenove-esp32s3-display-2.8-lcd/`.

Navora và XiaoZhi là hai firmware riêng; chỉ nạp firmware của chức năng muốn dùng.
