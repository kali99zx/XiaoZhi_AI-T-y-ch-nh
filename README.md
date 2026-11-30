[README_XiaoZhi_AI_v2.5.4 (1).md](https://github.com/user-attachments/files/35621010/README_XiaoZhi_AI_v2.5.4.1.md)
<p align="center">
  <img <img width="1800" height="400" alt="XiaoZhi_AI_GitHub_Banner" src="https://github.com/user-attachments/assets/195b6083-85c9-4632-befd-af62aadb7531" />
>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Firmware-v2.5.4-orange?style=flat-square" alt="Firmware v2.5.4">
  <img src="https://img.shields.io/badge/Platform-ESP32--S3-blue?style=flat-square" alt="ESP32-S3">
  <img src="https://img.shields.io/badge/Display-Freenove%202.8%E2%80%B3-1266cc?style=flat-square" alt="Freenove Touch 2.8 inch">
  <img src="https://img.shields.io/badge/Language-vi--VN-brightgreen?style=flat-square" alt="Vietnamese">
  <img src="https://img.shields.io/badge/Wake%20word-Hi%20ESP-00a6d6?style=flat-square" alt="Hi ESP">
  <img src="https://img.shields.io/badge/Control-MCP%20%2B%20AI-7c4dff?style=flat-square" alt="MCP and AI">
  <img src="https://img.shields.io/badge/Motor%202-GPIO44-orange?style=flat-square" alt="Motor 2 GPIO44">
</p>

<p align="center">
  <a href="BAT-DAU.md">📘 Hướng dẫn bắt đầu</a> &nbsp;•&nbsp;
  <a href="#5-nạp-firmware">⚡ Nạp firmware</a> &nbsp;•&nbsp;
  <a href="#4-sơ-đồ-chân-phần-cứng">🔌 Sơ đồ GPIO</a> &nbsp;•&nbsp;
  <a href="#7-tự-build-từ-source">🧰 Tự build</a> &nbsp;•&nbsp;
  <a href="#8-kiểm-tra-sha-256">🔐 SHA-256</a>
</p>

<p align="center">
  <strong>Nghe hiểu · Trả lời · Điều khiển · Tự động hóa</strong><br>
  <em>Trợ lý giọng nói tiếng Việt dành cho hệ thống nhúng ESP32-S3</em>
</p>

---

## 📘 Khám phá tài liệu XiaoZhi AI

Tài liệu này tập hợp thông tin phát hành, sơ đồ chân, cách nạp firmware và hướng dẫn tự build cho **XiaoZhi AI v2.5.4**. Bản cấu hình hiện tại dành cho **Freenove ESP32-S3 Touch 2.8″**, sử dụng từ đánh thức **“Hi ESP”** và bổ sung điều khiển **Motor 2 qua MCP**.

<p align="center">
  <a href="BAT-DAU.md"><img src="https://img.shields.io/badge/QUICK%20START-Xem%20h%C6%B0%E1%BB%9Bng%20d%E1%BA%ABn-0877d1?style=for-the-badge" alt="Quick Start"></a>
  <a href="#5-nạp-firmware"><img src="https://img.shields.io/badge/FIRMWARE-N%E1%BA%A1p%20t%E1%BA%A1i%200x0-ef8c22?style=for-the-badge" alt="Flash at 0x0"></a>
</p>

> ⚡ **Bắt đầu nhanh:** mở [`BAT-DAU.md`](BAT-DAU.md) để xem cách nạp qua USB-C tại `0x0`, đấu relay Motor 2 và sử dụng các câu lệnh giọng nói. Gói tài liệu này **không kèm file firmware `.bin`**; hãy đặt đúng firmware đã được bàn giao vào thư mục `firmware/` trước khi phát hành.

---

## 1. Giới thiệu

> **Về hình ảnh:** ảnh hero là minh họa ý tưởng do AI tạo; hai sơ đồ luồng và pin map được dựng lại từ chân kết nối ghi trong tài liệu bàn giao. Ảnh minh họa không thay thế ảnh chụp bo mạch hoặc hướng dẫn đấu dây.

**XiaoZhi AI** là firmware trợ lý giọng nói chạy trên bo mạch Freenove ESP32-S3 Touch 2.8″. Bản bàn giao này sử dụng ngôn ngữ **vi-VN**, từ đánh thức **“Hi ESP”**, và bổ sung khả năng điều khiển relay Motor 2 thông qua trợ lý hỗ trợ **MCP**.

Khi thiết bị ở trạng thái chờ, màn hình hiển thị tên **Phạm Chí Đạt**. Đây là nội dung nhận diện được ghi trong cấu hình bàn giao.

### Thông tin phiên bản

| Thuộc tính | Giá trị |
|---|---|
| Firmware | XiaoZhi v2.5.4 |
| Bo mạch | Freenove ESP32-S3 Touch 2.8″ |
| Vi điều khiển | ESP32-S3 |
| Flash | 16 MB |
| Ngôn ngữ | Tiếng Việt (`vi-VN`) |
| Từ đánh thức | `Hi ESP` (`hiesp`) |
| Chức năng bổ sung | Điều khiển relay Motor 2 qua MCP |
| Địa chỉ nạp firmware | `0x0` |

## 2. Tính năng chính

- **Trợ lý giọng nói tiếng Việt:** cấu hình ngôn ngữ `vi-VN` và từ đánh thức “Hi ESP”.
- **Điều khiển Motor 2 bằng giọng nói:** gửi yêu cầu bật/tắt và hỏi trạng thái thông qua trợ lý có hỗ trợ MCP.
- **Relay Motor 2 độc lập:** ngõ điều khiển IN được nối tới RXD / GPIO44; firmware đặt relay về trạng thái OFF khi khởi động.
- **Giữ nguyên các kết nối đang có:** relay bơm cũ GPIO21, cảm biến LM393 tại GPIO2/GPIO3 và DHT11 tại GPIO14.
- **Có thể tự build:** sử dụng ESP-IDF 6.1 và script build dành cho board Freenove.
- **Có checksum SHA-256:** hỗ trợ đối chiếu file firmware trước khi nạp.

> Các tính năng được liệt kê dựa trên tài liệu bàn giao `BAT-DAU.md`. Hiệu quả thực tế còn phụ thuộc cấu hình Wi-Fi, dịch vụ trợ lý/MCP, module relay và phần cứng được kết nối.

## 3. Sơ đồ hoạt động

```mermaid
flowchart TD
    A[Người dùng nói “Hi ESP”] --> B[XiaoZhi AI - tiếng Việt]
    B --> C[Yêu cầu điều khiển Motor 2]
    C --> D[Trợ lý / MCP]
    D --> E[Ngõ điều khiển GPIO44]
    E --> F[Module relay Motor 2]
    F --> G[Thiết bị tải được đấu qua tiếp điểm relay]
```

MCP là đường tích hợp để trợ lý gọi chức năng điều khiển. Thiết bị cần được cấu hình Wi-Fi và kích hoạt với trợ lý hỗ trợ MCP trước khi dùng các câu lệnh điều khiển Motor 2.

<p align="center">
  <img src="assets/xiaozhi-control-flow.png" alt="Sơ đồ luồng lệnh giọng nói đến relay Motor 2 qua Wi-Fi và MCP" width="100%">
</p>


## 4. Sơ đồ chân phần cứng

| Chức năng | Chân ESP32-S3 | Ghi chú |
|---|---:|---|
| Relay Motor 2 – IN | **RXD / GPIO44** | Logic 3,3 V; kích LOW; firmware đặt OFF khi khởi động |
| Relay bơm cũ | **GPIO21** | Giữ nguyên theo cấu hình bàn giao |
| LM393 – AO | **GPIO2** | Ngõ ra analog |
| LM393 – DO | **GPIO3** | Ngõ ra digital |
| Cảm biến DHT11 | **GPIO14** | Kết nối theo cấu hình bàn giao |
| GND ngoại vi | GND | Dùng chung GND tín hiệu với bo mạch |

<p align="center">
  <img <img width="1600" height="760" alt="xiaozhi-pin-map" src="https://github.com/user-attachments/assets/8665978a-5e34-461a-8b2b-9f17040e8399" />
">
</p>


### Đấu nối relay Motor 2

| Chân module relay | Kết nối |
|---|---|
| `IN` | `RXD / GPIO44` |
| `GND` | `GND` chung với bo mạch |
| `VCC` | Cấp theo nhãn và yêu cầu của module relay |

**Đặc tính điều khiển theo bản bàn giao:** relay kích mức LOW và firmware đặt relay ở trạng thái OFF khi khởi động.

**Lưu ý an toàn:** GPIO chỉ là chân tín hiệu điều khiển, không cấp nguồn trực tiếp cho motor hoặc máy bơm. Hãy thử đóng/ngắt relay khi chưa nối tải; kiểm tra đúng loại module, điện áp logic, cách ly và định mức tiếp điểm trước khi đấu tải. Phần mạch công suất phải được thực hiện bởi người có chuyên môn, đặc biệt khi có điện áp nguy hiểm.

## 5. Nạp firmware

### File firmware

Đặt file firmware bàn giao đúng đường dẫn:

```text
firmware/v2.5.4_freenove-esp32s3-display-2.8-lcd-soil-relay-dht11-motor2.bin
```

### Các bước nạp

1. Kết nối bo mạch Freenove ESP32-S3 Touch 2.8″ với máy tính bằng cáp USB-C có hỗ trợ truyền dữ liệu.
2. Mở công cụ nạp firmware tương thích với ESP32-S3.
3. Chọn đúng file `.bin` ở đường dẫn phía trên.
4. Đặt địa chỉ nạp (**offset**) là `0x0`.
5. Thực hiện nạp và chờ quá trình hoàn tất.
6. Khởi động lại bo mạch và tiến hành cấu hình Wi-Fi theo quy trình của XiaoZhi.

> File `.bin` cần được đặt ở đúng vị trí trong repository. Gói tài liệu này chỉ chứa README, hướng dẫn và checksum; không đính kèm firmware nhị phân.

## 6. Cấu hình và sử dụng

### Kết nối trợ lý

- Cấu hình Wi-Fi cho thiết bị.
- Kích hoạt thiết bị với trợ lý có hỗ trợ MCP theo hướng dẫn của board.
- Kiểm tra thiết bị đã trực tuyến và chức năng MCP đã được kích hoạt.

Tài liệu bàn giao không chứa thông tin Wi-Fi, tài khoản hoặc khóa truy cập. Không đưa mật khẩu, token hay thông tin riêng tư vào repository công khai.

### Câu lệnh giọng nói Motor 2

Sau khi hoàn tất cấu hình Wi-Fi và MCP, có thể sử dụng các câu lệnh đã khai báo:

| Câu lệnh | Mục đích |
|---|---|
| **“Bật motor 2”** | Yêu cầu bật relay Motor 2 |
| **“Tắt motor 2”** | Yêu cầu tắt relay Motor 2 |
| **“Motor 2 đang bật hay tắt?”** | Hỏi trạng thái Motor 2 |

Nếu trợ lý không thực hiện lệnh, hãy kiểm tra lần lượt kết nối Wi-Fi, trạng thái hoạt động của trợ lý, tích hợp MCP và dây tín hiệu GPIO44.

## 7. Tự build từ source

### Môi trường

- ESP-IDF **6.1** dành cho ESP32-S3.
- Revision ESP-IDF được dùng cho bản bàn giao: `f0114250e205e33a945e2f3e7ec40085c5a029a2`.
- Nhánh ESP-IDF: `release/v6.1`.
- Có kết nối mạng trong lần build đầu để tải thư viện từ ESP Component Registry.

### Lệnh build

Kích hoạt môi trường ESP-IDF, mở terminal tại thư mục `source`, sau đó chạy:

```sh
python scripts/build.py freenove-esp32s3-display-2.8-lcd \
  --name freenove-esp32s3-display-2.8-lcd-soil-relay-dht11-motor2 \
  --language vi-VN --wake-word hiesp --zip
```

### Kết quả build

- Firmware ghép: `build/merged-binary.bin`
- Gói ZIP phát hành: được tạo trong thư mục `releases/`
- Tệp khóa phiên bản phụ thuộc: `dependencies.lock`

Sơ đồ kết nối và hướng dẫn lệnh MCP chi tiết nằm trong tài liệu của board:

```text
source/main/boards/freenove-esp32s3-display-2.8-lcd/ReadMe.md
```

## 8. Kiểm tra SHA-256

Checksum của firmware trong `SHA256SUMS.txt`:

```text
d62d7cb1e2609933c1cc32013ee67cfbc61e59dd1ada0c473b777efd4cd4609d  firmware/v2.5.4_freenove-esp32s3-display-2.8-lcd-soil-relay-dht11-motor2.bin
```

Trên Linux/macOS, chạy từ thư mục gốc repository:

```sh
sha256sum -c SHA256SUMS.txt
```

Trên Windows PowerShell:

```powershell
(Get-FileHash .\firmware\v2.5.4_freenove-esp32s3-display-2.8-lcd-soil-relay-dht11-motor2.bin -Algorithm SHA256).Hash.ToLower()
```

Đối chiếu kết quả với chuỗi SHA-256 ở trên. Nếu khác nhau, không nạp file đó; hãy kiểm tra lại file tải về.

## 9. Cấu trúc repository đề xuất

```text
.
├── README.md
├── BAT-DAU.md
├── SHA256SUMS.txt
├── firmware/
│   └── v2.5.4_freenove-esp32s3-display-2.8-lcd-soil-relay-dht11-motor2.bin
└── source/
    └── main/boards/freenove-esp32s3-display-2.8-lcd/ReadMe.md
```

`firmware/` chứa file `.bin` phát hành; `source/` chứa mã nguồn nếu em công khai hoặc đính kèm mã nguồn build. Nếu repository chưa có source, hãy bỏ thư mục này khỏi sơ đồ hoặc ghi rõ nơi lưu source thực tế.

## 10. Xử lý sự cố cơ bản

| Hiện tượng | Kiểm tra đề xuất |
|---|---|
| Không nạp được firmware | Kiểm tra cáp USB-C có truyền dữ liệu, cổng COM, đúng board và offset `0x0` |
| Thiết bị không kết nối trợ lý | Kiểm tra cấu hình Wi-Fi và trạng thái dịch vụ trợ lý |
| Câu lệnh Motor 2 không hoạt động | Kiểm tra MCP đã được kích hoạt, đúng câu lệnh và kết nối GPIO44 |
| Relay hoạt động ngược mong muốn | Bản bàn giao dùng mức kích LOW; kiểm tra đúng loại module và logic đầu vào |
| Relay bật lúc khởi động | Kiểm tra module relay, dây IN/GND và xác nhận firmware đang dùng đúng bản Motor 2 |
| Build thiếu thư viện | Kiểm tra mạng và `dependencies.lock`, sau đó chạy lại build trong môi trường ESP-IDF 6.1 |

## 11. Phân biệt với firmware NAVORA

**XiaoZhi và NAVORA là hai firmware riêng biệt.** XiaoZhi dùng cho trợ lý giọng nói và điều khiển ngoại vi qua MCP; NAVORA là firmware định vị/bản đồ. Chỉ nạp firmware tương ứng với chức năng muốn sử dụng, không ghi đè nhầm firmware giữa hai dự án.

## 12. Ghi chú phát hành

### v2.5.4 – Freenove Touch 2.8″ – Motor 2

- Bản tiếng Việt, từ đánh thức `Hi ESP`.
- Màn hình chờ hiển thị `Phạm Chí Đạt`.
- Bổ sung relay Motor 2 tại RXD / GPIO44.
- Relay Motor 2 kích LOW và được đặt OFF khi khởi động.
- Giữ các kết nối ngoại vi đã có: relay bơm GPIO21, LM393 AO/DO GPIO2/GPIO3 và DHT11 GPIO14.
- Hỗ trợ câu lệnh giọng nói điều khiển và hỏi trạng thái Motor 2 thông qua MCP.

## 13. Tài liệu đi kèm

- [`BAT-DAU.md`](BAT-DAU.md): hướng dẫn nạp, đấu nối và tự build.
- [`SHA256SUMS.txt`](SHA256SUMS.txt): checksum để xác minh firmware.
web tùy chỉnh thêm https://xiaozhi.me/
---

<p align="center"><strong>XiaoZhi AI · Freenove ESP32-S3 Touch 2.8″ · v2.5.4</strong><br/>
<sub>Tài liệu được biên soạn từ thông tin bàn giao của dự án.</sub></p>
