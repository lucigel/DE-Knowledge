# Grafana Dashboard Patterns

## ❓ Vấn đề Tool này giải quyết

Nếu cứ quăng mọi biểu đồ (Panel) lên một màn hình một cách ngẫu nhiên, bạn sẽ tạo ra một mớ hỗn độn. Khi có sự cố đứt gãy Data Pipeline lúc 2h sáng, kỹ sư trực ca (On-call) mở Dashboard lên và không biết phải nhìn vào đâu đầu tiên để tìm ra lỗi. Cần có những mẫu thiết kế (Patterns) và tiêu chuẩn sắp xếp biểu đồ để biến Grafana thành công cụ "Chẩn đoán bệnh" (Troubleshooting) nhanh chóng nhất.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Một Dashboard giám sát Data Engineering chuẩn mực nên tuân theo mô hình **3 Layers (3 Tầng)** từ tổng quan đến chi tiết (Top-Down Approach):

1. **Layer 1: Status Overview (Tầng cao nhất):** Nằm ngay trên cùng màn hình. Dùng các con số siêu to khổng lồ (Stat Panel) hoặc đèn giao thông (Traffic light - Xanh/Vàng/Đỏ) để báo cáo tình trạng sống còn. *(VD: Pipeline đang sống hay chết? Tổng số Job lỗi là bao nhiêu?)*
2. **Layer 2: Component Detail (Tầng giữa):** Các biểu đồ dạng đường (Time Series) chia theo từng thành phần hệ thống. Giúp kỹ sư khoanh vùng lỗi nằm ở Kafka, Airflow hay Spark. *(VD: Biểu đồ Kafka Lag theo từng Topic)*
3. **Layer 3: Infrastructure (Tầng đáy):** Các biểu đồ phần cứng vật lý. Dành cho việc điều tra nguyên nhân sâu xa (Root cause). *(VD: Máy chủ chạy Kafka có đang đầy RAM hay nghẽn Ổ Cứng không?)*

## 💻 Cú pháp / Code Examples

### 1. Panel Stat (Big Number) - Dành cho Layer 1

Dùng để hiển thị một con số quan trọng nhất. Nếu vượt ngưỡng sẽ đổi màu Đỏ.

```promql
# Query đếm tổng số lượng Kafka Lag trên toàn hệ thống
sum(kafka_consumer_lag)

# Setting ngưỡng đổi màu trên UI (Thresholds):
# Dưới 1000: Màu Xanh (Green)
# Từ 1000 đến 10000: Màu Vàng (Yellow - Cảnh báo)
# Trên 10000: Màu Đỏ (Red - Nguy hiểm)
```

### 2. Panel Time Series (Biểu đồ đường) - Dành cho Layer 2

Dùng để theo dõi xu hướng (Trend) và sự đột biến.

```promql
# Vẽ N đường thẳng đồ thị, mỗi đường là 1 Topic
sum(kafka_consumer_lag{environment="$environment", topic=~"$topic"}) by (topic)
```

### 3. Data Links (Drill-down Navigation)

Đây là tính năng cực mạnh giúp liên kết các Dashboard với nhau. Khi sếp nhìn thấy Topic `orders` bị nghẽn trên biểu đồ tổng, sếp chỉ việc click chuột vào đường đồ thị `orders` đó, Grafana sẽ lập tức điều hướng sang một Dashboard thứ 2 phân tích chuyên sâu lỗi của riêng topic `orders` đó.

```yaml
# Cấu hình Data Link trong phần cài đặt của Panel
Title: "Xem chi tiết Topic này"
# Truyền động tên Topic mà người dùng vừa click chuột (${__series.labels.topic}) vào thanh URL
URL: "/d/kafka-detail-board/kafka-detail?var-topic=${__series.labels.topic}"
```

### 4. Annotations (Gắn mốc sự kiện)

Cực kì hữu ích khi triển khai code mới (Deployment). Nó sẽ kẻ một đường thẳng đứng màu Vàng cắt ngang tất cả các biểu đồ tại thời điểm Deploy. Nếu sau đường kẻ Vàng đó, biểu đồ Error Rate bắn lên trời, bạn biết ngay là bản Deploy có lỗi và cần Rollback.

```json
// Cấu hình trong Dashboard Settings -> Annotations
Query (PromQL): changes(deployment_timestamp[1m]) > 0
```

## ⚠️ Gotchas & Common Mistakes

- **Quá tải Dashboard:** Nhồi nhét 100 biểu đồ vào 1 Dashboard không làm bạn ngầu hơn, nó làm trình duyệt của bạn đứng hình vì bị tràn RAM (Grafana render đồ thị bằng trình duyệt client). Hãy chia nhỏ thành nhiều Dashboard bằng kỹ thuật Drill-down (Data Links).
- **Trục Y không xuất phát từ 0:** Grafana đôi khi tự động cắt trục Y để biểu đồ trông dao động "kịch tính" hơn. Ví dụ CPU từ 80% nhảy lên 81% nhưng nhìn trên biểu đồ như một ngọn núi dựng đứng. Luôn ép thiết lập `Y-Min = 0` (trừ những dữ liệu có số âm) để giữ tính trung thực của dữ liệu.

## 🔗 Related Notes

- [[grafana-overview]] — Nếu chưa biết cách nhúng Variables, Dashboard của bạn sẽ không bao giờ có tính tương tác.
- [[promql-deep-dive]] — 100% các câu Query trong các Layer ở trên đều lấy từ PromQL.

## 🧠 Quiz

**Q1: Kỹ sư hệ thống nên cấu hình màu sắc (Xanh/Vàng/Đỏ) trên Stat Panel dựa theo cái gì? Lựa chọn ngẫu nhiên có hại như thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Nên cấu hình dựa trên **SLA (Service Level Agreement) - Mức cam kết dịch vụ**. 
Nếu bạn hứa với khách hàng độ trễ tối đa là 5 phút, thì mốc 5 phút phải là màu Đỏ. Việc chọn màu ngẫu nhiên (hoặc chọn mức Đỏ quá khắt khe) sẽ khiến cái Dashboard lúc nào cũng Đỏ rực. Theo tâm lý học, nếu lúc nào cũng thấy màu Đỏ, bộ não kỹ sư sẽ miễn nhiễm (bình thường hóa sự lỗi) và dần bỏ qua các cảnh báo thực sự quan trọng.

</details>

---

**Q2: Tại sao Layer 3 (Infrastructure - Phần cứng) lại đặt ở dưới cùng của Dashboard thay vì đặt ở trên cùng? Bọn mình nên ưu tiên xem phần cứng trước chứ?**

<details>
<summary>👁️ Xem đáp án</summary>

Đó là cách tư duy lấy **Kinh doanh/Dịch vụ làm trung tâm (Business-centric)**. 
Người ta tạo ra Data Pipeline để xử lý dữ liệu phục vụ kinh doanh. Nếu Pipeline vẫn đang chạy rất tốt, dữ liệu trả về mượt mà (Layer 1 màu Xanh), thì việc 1 máy chủ RAM bị đẩy lên 90% (Layer 3) không phải là sự cố khẩn cấp cần đánh thức mọi người lúc nửa đêm. Chỉ khi nào dịch vụ thực sự bị hỏng (Layer 1 Đỏ), ta mới cần kéo xuống Layer 3 để tìm nguyên nhân gốc rễ (Root Cause) xem có phải do thiếu phần cứng gây ra không.

</details>

---
**Tags:** #data-engineering #monitoring #grafana #dashboard #design-pattern #advanced
