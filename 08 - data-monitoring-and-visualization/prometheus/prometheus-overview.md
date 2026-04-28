# Prometheus Overview

## ❓ Vấn đề Tool này giải quyết

Trong data platform có rất nhiều thành phần cần theo dõi liên tục:

- Airflow scheduler còn sống không
- Kafka consumer lag có tăng không
- Spark cluster có hết RAM không
- API ingest có trả 500 nhiều bất thường không

Nếu không có một hệ thống metrics tập trung, team chỉ phát hiện vấn đề khi dashboard sai hoặc pipeline đã fail khá lâu.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Prometheus là hệ thống **metrics collection + time-series storage + querying**.

### 1. Pull-based model

Prometheus chủ động đi scrape metrics từ các targets theo chu kỳ. Điều này khác với nhiều hệ thống push-based.

### 2. Time-series database

Mỗi metric được lưu kèm timestamp và labels, ví dụ:

- metric name: `http_requests_total`
- labels: `service="airflow-webserver"`, `status="500"`

### 3. Exporters

Nhiều hệ thống không tự nói Prometheus hiểu được, nên cần exporters như:

- `node_exporter`
- `postgres_exporter`
- `kafka_exporter`

### 4. PromQL + Alerting

Prometheus không chỉ lưu metrics. Nó còn cho phép query bằng PromQL và gửi signals sang alerting layer như Alertmanager.

## 💻 Code Example

```yaml
scrape_configs:
  - job_name: 'airflow'
    static_configs:
      - targets: ['airflow-webserver:8080']
```

```promql
up{job="airflow"}
```

```promql
sum(rate(http_requests_total[5m])) by (service)
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng Prometheus cho mọi loại dữ liệu**: nó rất mạnh cho metrics, không phải log store tổng quát.
- **Cardinality quá cao**: labels xấu có thể làm nổ số lượng time series.
- **Nhầm counter với gauge**: query sai loại metric sẽ cho kết quả rất lệch.
- **Batch jobs ngắn ngủi**: pull model có thể bỏ lỡ nếu job kết thúc trước lần scrape kế tiếp.
- **Không có retention strategy rõ ràng**: metrics storage có thể phình lên nhanh.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"prometheus architecture exporters alertmanager grafana"`
- `"prometheus pull based scraping model"`
- `"prometheus metric labels time series"`
- Nguồn gợi ý: Prometheus docs

## 🔗 Related Notes

- [[promql-deep-dive]] — ngôn ngữ truy vấn metrics trong Prometheus.
- [[prometheus-alert-rules]] — cách biến metric conditions thành alerts hữu ích.
- [[grafana-overview]] — Grafana thường là visualization layer ngồi trên Prometheus.
- [[airflow-overview]] — Airflow là ví dụ rất phổ biến để monitor bằng Prometheus metrics.

## 🧠 Quiz

**Q1: Khác biệt cốt lõi của Prometheus với nhiều monitoring systems khác là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Một khác biệt lớn là mô hình pull-based: Prometheus chủ động scrape metrics từ targets theo chu kỳ, thay vì mọi hệ thống phải tự push metrics về trung tâm.
</details>

**Q2: Vì sao labels vừa mạnh vừa nguy hiểm?**
<details>
<summary>👁️ Xem đáp án</summary>
Labels giúp metrics rất linh hoạt khi query và breakdown. Nhưng nếu labels có cardinality quá cao, số time series sẽ bùng nổ và làm hệ thống monitoring tốn tài nguyên lớn.
</details>

**Q3: Vì sao batch job ngắn có thể không hợp với pull model thuần?**
<details>
<summary>👁️ Xem đáp án</summary>
Nếu job chạy và kết thúc giữa hai lần scrape, Prometheus có thể không bao giờ nhìn thấy metric đó. Đây là lý do một số batch workloads cần Pushgateway hoặc chiến lược khác.
</details>

---
**Tags:** #data-engineering #prometheus #monitoring #metrics #tool #beginner
