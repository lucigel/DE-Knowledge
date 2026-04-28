# PromQL Deep Dive

## ❓ Vấn đề Tool này giải quyết

Có metrics rồi chưa đủ. Nếu không biết truy vấn metrics đúng cách, bạn rất dễ:

- nhìn sai xu hướng hệ thống
- alert nhầm vì dùng sai function
- kết luận sai từ dữ liệu time series

PromQL là nơi quyết định bạn có biến metrics thành insight thật hay không.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

PromQL là query language của Prometheus, được thiết kế riêng cho time-series data.

### 1. Vector mindset

PromQL làm việc với instant vectors, range vectors và scalars, thay vì kiểu bảng hàng/cột như SQL.

### 2. Rate family

Các hàm rất hay dùng:

- `rate()`
- `irate()`
- `increase()`

Chúng đặc biệt quan trọng cho counters.

### 3. Aggregation

PromQL cho phép aggregate theo labels, ví dụ:

- `sum by (...)`
- `avg by (...)`
- `max by (...)`

### 4. Histograms và quantiles

Metrics latency thường cần histogram buckets và `histogram_quantile()` để tính gần đúng percentile.

## 💻 Code Example

```promql
rate(http_requests_total[5m])
```

```promql
sum(rate(http_requests_total[5m])) by (service)
```

```promql
increase(kafka_messages_total[1h])
```

```promql
histogram_quantile(
  0.95,
  sum(rate(http_request_duration_seconds_bucket[5m])) by (le)
)
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng `rate()` cho gauge**: sai semantics.
- **Dùng `irate()` cho alert dài hạn**: quá nhạy với spike ngắn.
- **Aggregation sai labels**: dễ cộng/trung bình sai context.
- **Không hiểu histogram buckets**: percentile query có thể sai ngay từ metric design.
- **PromQL không phải SQL**: tư duy truy vấn khác hẳn bảng quan hệ.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"promql rate irate increase difference"`
- `"prometheus histogram quantile buckets"`
- `"promql aggregation by labels"`
- Nguồn gợi ý: Prometheus docs, Robust Perception blog

## 🔗 Related Notes

- [[prometheus-overview]] — nền tảng về metrics model trước khi học query.
- [[prometheus-alert-rules]] — alert rules gần như luôn dùng PromQL làm expression.
- [[grafana-overview]] — phần lớn panel queries trong Grafana trên Prometheus là PromQL.
- [[grafana-dashboard-patterns]] — dashboard tốt phụ thuộc mạnh vào việc viết đúng PromQL.

## 🧠 Quiz

**Q1: Vì sao `rate()` thường dùng cho counters thay vì gauges?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì `rate()` được thiết kế để tính tốc độ thay đổi trên các metric chỉ tăng dần theo thời gian. Gauge có thể tăng giảm tùy ý, nên dùng `rate()` lên gauge thường không đúng nghĩa.
</details>

**Q2: Khi nào `increase()` hữu ích hơn `rate()`?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi bạn muốn biết tổng lượng tăng trong cả khoảng thời gian, ví dụ tổng số request trong 1 giờ, thay vì tốc độ trung bình mỗi giây.
</details>

**Q3: Vì sao `histogram_quantile()` cần buckets đúng cách?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì percentile được suy ra từ phân bố bucket. Nếu bucket design không hợp lý, quantile kết quả cũng sẽ kém tin cậy.
</details>

---
**Tags:** #data-engineering #prometheus #promql #monitoring #tool #intermediate
