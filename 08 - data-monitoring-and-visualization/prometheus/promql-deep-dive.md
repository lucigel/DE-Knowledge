# PromQL Deep Dive

## ❓ Vấn đề Tool này giải quyết

Dữ liệu chuỗi thời gian (Time-series data) lưu trong Prometheus là một mớ khổng lồ các con số lũy kế vô nghĩa đối với mắt người. Ví dụ, `http_requests_total` sẽ trả về `1,000,000`. Điều chúng ta cần không phải là con số lũy kế đó, mà là "Tốc độ requests trong 5 phút vừa qua là bao nhiêu RPS?". SQL truyền thống không được thiết kế để giải quyết các truy vấn toán học trên trục thời gian nhanh chóng như vậy. Đó là lý do **PromQL (Prometheus Query Language)** ra đời.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

PromQL không trả về dạng bảng (Table) như SQL, nó trả về **Vectors**:
1. **Instant Vector:** Giá trị hiện tại, ngay khoảnh khắc này (Ví dụ: RAM đang dùng lúc này là bao nhiêu).
2. **Range Vector:** Một tập hợp các giá trị lùi về quá khứ (Ví dụ: RAM đang dùng trong `[5m]` 5 phút vừa qua). Bạn KHÔNG THỂ vẽ biểu đồ trực tiếp từ Range Vector, mà phải cho nó qua các Hàm (Functions) để "nén" nó lại thành một Instant Vector.

## 💻 Cú pháp / Code Examples

### 1. Phép tính tốc độ (Rate & Irate) - Dành cho Counter

Khi bạn có một bộ đếm tổng (Counter), bạn bắt buộc phải dùng hàm `rate()` hoặc `irate()` để tính ra tốc độ tăng trưởng trên giây.

```promql
# Tốc độ request HTTP trên giây, tính trung bình mượt mà trong 5 phút qua
rate(http_requests_total[5m])

# Tốc độ request nhưng CHỈ LẤY 2 ĐIỂM DỮ LIỆU CUỐI CÙNG trong 5 phút
# Phản ứng cực nhanh với các cú sốc (Spike), nhưng đồ thị sẽ rất răng cưa
irate(http_requests_total[5m])

# Nếu muốn biết TỔNG SỐ LƯỢNG tăng thêm trong 1 giờ qua (thay vì tốc độ trên giây)
increase(http_requests_total[1h])
```

### 2. Phép tính gom nhóm (Aggregation)

Tương tự `GROUP BY` trong SQL, nhưng dành cho dữ liệu tức thời.

```promql
# Tổng độ trễ (Lag) của toàn bộ Kafka, gộp nhóm theo Từng Topic
sum(kafka_consumer_lag) by (topic)

# Tìm ra 3 máy chủ đang ăn nhiều CPU nhất
topk(3, node_cpu_seconds_total)
```

### 3. Phép Toán (Math & Threshold)

Bạn có thể làm toán trực tiếp trên các Vector. Giúp thiết lập các mốc Cảnh báo (Alerts).

```promql
# Tính Tỉ lệ % RAM đã sử dụng
(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100

# Lọc ra các Topic có Consumer Lag vượt quá 10,000 (Dùng để gửi báo động)
sum(kafka_consumer_lag) by (topic) > 10000
```

### 4. Tính Bách phân vị (Percentile) từ Histogram

Trong hệ thống, đo thời gian phản hồi (Latency) bằng mức Trung Bình (Average) là cách nhanh nhất để giấu đi các lỗi nghiêm trọng. Chúng ta phải đo bằng P95 hoặc P99 (99% số người dùng nhận được phản hồi dưới mức thời gian này).

```promql
# Tính P95 Latency của hệ thống trong 5 phút qua
histogram_quantile(
  0.95,
  sum(rate(http_request_duration_seconds_bucket[5m])) by (le, service)
)
```

## ⚠️ Gotchas & Common Mistakes

- **Lỗi nhầm lẫn giữa Counter và Gauge:** KHÔNG BAO GIỜ được dùng `rate()` hoặc `increase()` lên biến dạng Gauge (Ví dụ: RAM, CPU, Lag). Hàm `rate` chỉ được thiết kế để xử lý đồ thị luôn đi lên của Counter, nếu bạn dùng nó cho Gauge (đồ thị có lên có xuống), kết quả trả về sẽ hoàn toàn sai lệch toán học.
- **Tải nặng CPU vì Query:** Nếu bạn viết một hàm `histogram_quantile` phức tạp và đặt nó lên màn hình Grafana đang hiển thị cho toàn công ty xem, mỗi lần màn hình refresh nó sẽ ép Prometheus cày bừa CPU để tính lại toàn bộ. Hãy dùng tính năng **Recording Rules** để yêu cầu Prometheus âm thầm tính toán các hàm nặng này ở hậu trường và lưu kết quả vào một biến Instant Vector mới nhẹ nhàng hơn.

## 🔗 Related Notes

- [[prometheus-overview]] — Hiểu rõ 3 loại Metric Types (Counter, Gauge, Histogram) là điều kiện kiên quyết để dùng PromQL.
- [[prometheus-alert-rules]] — PromQL chính là ngôn ngữ dùng để định nghĩa các ngưỡng (Threshold) phát sinh báo động.

## 🧠 Quiz

**Q1: Hàm `rate()` và `irate()` khác nhau ở đâu về bản chất toán học? Trường hợp nào nên dùng cái nào?**

<details>
<summary>👁️ Xem đáp án</summary>

- `rate(metric[5m])`: Lấy dữ liệu của toàn bộ các điểm trong 5 phút, tạo một đường xu hướng (Trend line) mượt mà bằng toán học. Rất tốt để vẽ biểu đồ xu hướng (Trend Dashboards) vì nó làm mượt các nhiễu sóng.
- `irate(metric[5m])`: Nhìn vào khung 5 phút, nhưng BỎ QUA TẤT CẢ, chỉ lấy đúng 2 điểm dữ liệu cuối cùng gần nhất để tính toán đạo hàm. Rất tốt để phát hiện ngay lập tức các đỉnh nhọn (Spike) bất thường, phù hợp để tạo các Alert Rule cần phản ứng siêu nhanh.

</details>

---

**Q2: Tại sao khi vẽ biểu đồ hiển thị thời gian phản hồi (Latency) của Database, dùng hàm Average (Trung bình) lại là một "thảm họa" che giấu lỗi? Tại sao P99 lại tốt hơn?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì hàm Trung Bình cực kỳ nhạy cảm với dữ liệu đa số. Giả sử có 99 request phản hồi trong 10ms, và 1 request của khách VIP bị kẹt mất 1000ms. Trung bình sẽ là: `(99*10 + 1000) / 100 = 19.9ms`. Nhìn biểu đồ 19.9ms, kỹ sư sẽ thấy "Mọi thứ vẫn ổn", nhưng thực chất khách VIP đang trải nghiệm cực tồi tệ.
Nếu dùng `histogram_quantile` P99, biểu đồ sẽ chỉ ngay mốc 1000ms (Nghĩa là có 1% người dùng đang chịu mức 1000ms), giúp kỹ sư phát hiện ngay lập tức vấn đề kẹt nghẽn cổ chai.

</details>

---
**Tags:** #data-engineering #monitoring #prometheus #promql #tool #advanced
