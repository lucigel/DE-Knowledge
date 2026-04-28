# Prometheus Overview

## ❓ Vấn đề Tool này giải quyết

Trong một hệ thống Data Engineering, bạn có hàng tá cụm máy chủ: Kafka, Spark, Airflow, PostgreSQL. Làm sao để biết:
- Airflow đang chạy mượt hay vừa chết ngắc?
- Lượng dữ liệu đổ vào Kafka có bị nghẽn (Consumer Lag) không?
- Máy chủ Spark có sắp hết sạch RAM không?
Nếu không có một hệ thống giám sát tập trung, Data Engineer sẽ giống như lái máy bay mà không có bảng đồng hồ: Chỉ biết máy bay rơi khi nó đã chạm đất.

## 💡 Giải pháp & Tư duy

**Prometheus** giải quyết vấn đề này bằng cách đóng vai trò là một **Time-Series Database** (Cơ sở dữ liệu chuỗi thời gian) kết hợp với hệ thống **Metrics Collection** (Thu thập số liệu). Nó liên tục gom nhặt các con số (Metrics) từ mọi ngóc ngách của hệ thống và lưu trữ chúng cùng với mốc thời gian (Timestamp).

Sự khác biệt cốt lõi của Prometheus nằm ở mô hình **Pull-based (Kéo dữ liệu)**:
- Thay vì các phần mềm tự động "đẩy" (Push) báo cáo về trung tâm (Làm phức tạp hóa phần mềm và dễ gây thắt cổ chai nếu trung tâm sập).
- Prometheus chủ động đi gõ cửa (gọi HTTP GET `/metrics`) từng máy chủ cứ mỗi 15 giây để "Hỏi thăm sức khỏe". Nếu máy chủ nào sập, Prometheus sẽ biết ngay lập tức vì không gõ cửa được.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Kiến trúc tổng quan
1. **Prometheus Server:** Trái tim của hệ thống, làm nhiệm vụ đi Scrape (kéo) dữ liệu và lưu trữ vào ổ đĩa.
2. **Exporters (Người phiên dịch):** Rất nhiều phần mềm (như Linux OS, PostgreSQL, Kafka) không biết cách tự khai báo sức khỏe cho Prometheus. Exporter là một phần mềm nhỏ gắn cạnh chúng, làm nhiệm vụ dịch các chỉ số của OS/DB sang ngôn ngữ mà Prometheus hiểu được. (Ví dụ: `node_exporter`, `kafka_exporter`).
3. **AlertManager:** Trạm kiểm soát báo động. Nếu Prometheus thấy số liệu vượt ngưỡng, nó báo cho AlertManager. AlertManager sẽ quyết định nhắn tin vào Slack hay gửi Email cho kỹ sư.

### 2. Các loại Metric Types
Khi Prometheus gõ cửa, máy chủ sẽ trả về 3 loại dữ liệu chính:
- **Counter:** Bộ đếm. Chỉ có thể tăng lên hoặc reset về 0 (Giống đồng hồ công tơ mét xe máy). *VD: Tổng số lỗi HTTP 500.*
- **Gauge:** Máy đo. Có thể tăng lên hoặc giảm xuống (Giống đồng hồ đo xăng). *VD: Lượng RAM đang sử dụng, CPU Usage, Kafka Consumer Lag.*
- **Histogram:** Phân phối thống kê. Dùng để tính toán bách phân vị (Percentile) hoặc đo thời gian. *VD: Đo xem 95% số truy vấn DB mất dưới bao nhiêu mili-giây (P95 Latency).*

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"prometheus architecture diagram exporters alertmanager grafana"`
- `"prometheus pull based model scrape targets"`
- Nguồn gợi ý: Trang chủ Prometheus.io.

## 🔗 Related Notes

- [[promql-deep-dive]] — Ngôn ngữ PromQL dùng để truy vấn các chuỗi thời gian được lưu trong Prometheus.
- [[prometheus-alert-rules]] — Cách kết hợp Prometheus và AlertManager để cấu hình cảnh báo.
- [[grafana-overview]] — Bản thân Prometheus có UI rất xấu. Người ta thường dùng Grafana gắn lên trên Prometheus để vẽ biểu đồ cho đẹp.

## 🧠 Quiz

**Q1: Nếu một công việc Batch Job (như một script dbt) chỉ chạy trong vỏn vẹn 5 giây rồi tắt. Nó có phù hợp với mô hình Pull-based của Prometheus không? Giải pháp là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

KHÔNG phù hợp. Prometheus đi lấy dữ liệu theo chu kỳ (ví dụ mỗi 15 giây). Nếu Job chạy và tắt quá nhanh (trong 5s), Prometheus sẽ lỡ nhịp và không bao giờ biết Job đó từng tồn tại.
Giải pháp: Prometheus cung cấp một thành phần trung gian gọi là **Pushgateway**. Batch Job sẽ ĐẨY (Push) số liệu của nó vào Pushgateway trước khi tắt. Sau đó Prometheus cứ thong thả quét (Pull) dữ liệu từ Pushgateway.

</details>

---

**Q2: Tại sao khi muốn đo lường tổng số Request API trả về lỗi, người ta luôn dùng biến `Counter` thay vì đếm chay rồi lưu vào `Gauge`?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì tính an toàn dữ liệu. `Counter` là bộ đếm lũy kế luôn tăng. Nếu hệ thống mạng bị chập chờn khiến Prometheus bị lỡ mất vài chu kỳ quét (Scrape), nó vẫn không sao vì lần quét tiếp theo nó sẽ nhận được con số lũy kế tổng mới nhất. Các hàm như `rate()` trong PromQL sinh ra để xử lý các con số lũy kế này cực kỳ chuẩn xác, kể cả khi Server bị restart (con số reset về 0). `Gauge` thì chỉ thể hiện giá trị hiện tại, nếu lỡ nhịp là mất data.

</details>

---
**Tags:** #data-engineering #monitoring #prometheus #metrics #concept #beginner
