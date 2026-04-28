---
tags:
  - grafana
  - visualization
  - monitoring
  - dashboard
updated: 2026-04-19
prerequisite:
  - "[[Overview Prometheus]]"
related:
  - "[[Overview Superset]]"
  - "[[Overview Elasticsearch]]"
---

## Prerequisite
- [[Overview Prometheus]] — Grafana thường visualize Prometheus metrics — hiểu Prometheus trước

---

## 1. Grafana là gì?

Grafana là **visualization và dashboarding tool** — nó không lưu data mà kết nối đến các data sources và visualize. Grafana đặc biệt mạnh cho **time-series data** (metrics, logs, traces).

**Trong data pipeline context:**
- Prometheus metrics → Grafana dashboard cho infrastructure + pipeline health
- Elasticsearch logs → Grafana Explore cho log analysis
- PostgreSQL/ClickHouse → Grafana dashboard cho business metrics

---

## 2. Data Sources — Kết nối tới mọi thứ

Grafana có plugin cho hầu hết databases và monitoring systems:

**Monitoring:**
- Prometheus (metrics)
- InfluxDB (time-series)
- Graphite

**Databases:**
- PostgreSQL, MySQL
- Elasticsearch
- ClickHouse
- BigQuery, Athena, Redshift

**Logs/Traces:**
- Loki (log aggregation, tương tự Prometheus cho logs)
- Tempo (distributed tracing)
- Jaeger

**Thêm data source:**
```
Configuration → Data Sources → Add → chọn type → nhập connection info
```

---

## 3. Dashboard và Panels

Một **Dashboard** chứa nhiều **Panels**. Mỗi Panel là một visualization với query riêng.

**Panel types phổ biến:**
- **Time series** — line chart cho metrics theo thời gian
- **Gauge** — hiển thị giá trị hiện tại (% CPU, consumer lag)
- **Stat** — big number (tổng requests, error count)
- **Table** — dữ liệu dạng bảng
- **Bar chart** — so sánh giá trị
- **Heatmap** — phân phối theo thời gian

**Ví dụ Panel — Kafka Consumer Lag:**

```promql
# Query trong Grafana panel (PromQL)
kafka_consumer_lag{topic=~"$topic"}   # $topic là variable

# Panel config:
# - Type: Time series
# - Title: "Consumer Lag by Topic"
# - Unit: "messages"
# - Alert: > 10000 → notify Slack
```

---

## 4. Variables — Dashboard tương tác

Variables cho phép tạo dropdown để filter toàn bộ dashboard:

```
Dashboard Settings → Variables → New:

Name: environment
Type: Custom
Values: production,staging,development

Name: topic
Type: Query
Data Source: Prometheus
Query: label_values(kafka_consumer_lag, topic)  # tự động lấy tất cả topics
```

Sau khi setup, tất cả panels trong dashboard dùng `$environment` và `$topic` → user có thể chuyển môi trường mà không cần edit query.

---

## 5. Alerting trong Grafana

Grafana có **Unified Alerting** (từ Grafana 8+) — tạo alerts trực tiếp từ panels:

```yaml
# Alert rule:
Condition: 
  WHEN avg() OF query(A, 5m, now) IS ABOVE 10000
  # avg kafka_consumer_lag trong 5 phút > 10000

Notifications:
  Contact point: slack-data-team
  Message: "Consumer lag cao: {{ $labels.topic }} = {{ $values.A.Value }}"
```

**Contact points:** Slack, PagerDuty, email, webhook, Telegram, OpsGenie...

**Grafana Alert vs Prometheus AlertManager:**
- Nếu đã dùng Prometheus AlertManager → dùng nó
- Nếu data source không phải Prometheus (PostgreSQL, Elasticsearch) → Grafana Alert tiện hơn

---

## 6. Grafana trong Data Engineering Pipeline

**Pipeline Monitoring Dashboard thường có:**

```
Row 1: Pipeline Health Overview
├── Airflow: DAG success rate, running tasks, failed tasks (30 ngày)
├── Kafka: Messages/sec in, consumer lag per topic
└── Spark: Jobs running, executor memory usage

Row 2: Data Freshness
├── Last successful run per DAG
├── Table last updated timestamp
└── SLA breach alerts

Row 3: Infrastructure
├── CPU/Memory/Disk per node
├── Database connections
└── Network throughput
```

---

## Câu hỏi ôn tập

1. Grafana lưu data không? Nó kết nối với data sources như thế nào?
2. Variables trong Grafana dùng để làm gì? Cho ví dụ use case cụ thể.
3. Khi nào dùng Grafana Alerting thay vì Prometheus AlertManager?
4. Sự khác nhau giữa Grafana và Superset? Khi nào dùng Grafana, khi nào dùng Superset?

---

## Related Topics

Prerequisite:
- [[Overview Prometheus]] — Data source chính cho Grafana trong infrastructure monitoring

Liên quan:
- [[Overview Superset]] — BI tool tương tự nhưng tập trung vào business analytics, không monitoring
- [[Overview Elasticsearch]] — Grafana có Elasticsearch data source plugin
