---
tags:
  - prometheus
  - monitoring
  - metrics
  - alerting
updated: 2026-04-19
prerequisite: []
related:
  - "[[Overview Grafana]]"
  - "[[Overview Kafka]]"
---

## 1. Prometheus là gì và tại sao cần nó?

Prometheus là **time-series database + metrics collection system** — được thiết kế để monitor hệ thống phân tán. Nó thu thập metrics (số liệu) từ các services, lưu theo thời gian, và cho phép query + alert khi có vấn đề.

**Vấn đề cần giải quyết:** Trong một data pipeline với Kafka, Spark, Airflow, dbt — làm sao biết:
- Kafka consumer lag có đang tăng không? (pipeline chậm lại?)
- Spark job có đang OOM không?
- Airflow task có đang fail không?
- Database query latency có bất thường không?

Prometheus collect tất cả những số liệu này và cho phép set alert khi vượt ngưỡng.

---

## 2. Pull-based Model — Cơ chế thu thập metrics

**Push-based (như nhiều hệ thống cũ):** Service tự gửi metrics đến collector.

**Pull-based (Prometheus):** Prometheus chủ động **scrape** (kéo) metrics từ các services theo định kỳ:

```
Prometheus Server
    ↓ HTTP GET /metrics (mỗi 15 giây)
Target: kafka-broker:9092/metrics
Target: airflow-webserver:8080/metrics
Target: node-exporter:9100/metrics    (CPU, RAM, disk của OS)
Target: postgres-exporter:9187/metrics
```

**Target expose metrics** tại endpoint `/metrics` dưới dạng text:

```
# HELP kafka_consumer_lag Current consumer lag
# TYPE kafka_consumer_lag gauge
kafka_consumer_lag{topic="orders",partition="0",group="spark-consumer"} 1250
kafka_consumer_lag{topic="orders",partition="1",group="spark-consumer"} 893

# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total{method="GET",status="200"} 18293
http_requests_total{method="GET",status="500"} 42
```

**Labels** `{key="value"}` là tags gắn vào metrics — cho phép filter và aggregate.

---

## 3. Metric Types

**Counter:** Chỉ tăng, không giảm. Reset về 0 khi restart.
```
http_requests_total        # tổng số requests từ khi start
kafka_messages_consumed    # tổng messages đã consume
```

**Gauge:** Có thể tăng hoặc giảm — giá trị tại một thời điểm.
```
kafka_consumer_lag         # lag hiện tại
memory_usage_bytes         # RAM đang dùng
airflow_running_tasks      # số tasks đang chạy
```

**Histogram:** Phân phối giá trị theo buckets — dùng cho latency/size.
```
http_request_duration_seconds_bucket{le="0.1"}   # requests < 100ms
http_request_duration_seconds_bucket{le="0.5"}   # requests < 500ms
http_request_duration_seconds_bucket{le="1.0"}   # requests < 1s
http_request_duration_seconds_sum                # tổng duration
http_request_duration_seconds_count              # tổng số requests
```

---

## 4. PromQL — Query Language

```promql
# Kafka consumer lag hiện tại theo topic
kafka_consumer_lag{topic="orders"}

# Rate of requests trong 5 phút gần nhất
rate(http_requests_total[5m])

# Error rate (%)
rate(http_requests_total{status="500"}[5m])
/ rate(http_requests_total[5m]) * 100

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Memory usage > 80%
(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes)
/ node_memory_MemTotal_bytes * 100 > 80
```

---

## 5. Alerting — AlertManager

Prometheus có **AlertManager** để gửi alerts khi metrics vượt ngưỡng:

```yaml
# prometheus/rules/data_pipeline.yml
groups:
  - name: data_pipeline
    rules:
      - alert: KafkaConsumerLagHigh
        expr: kafka_consumer_lag > 10000
        for: 5m       # phải vi phạm liên tục 5 phút mới alert
        labels:
          severity: warning
        annotations:
          summary: "Consumer lag cao: {{ $labels.topic }}"
          description: "Lag = {{ $value }} messages"

      - alert: AirflowTaskFailing
        expr: increase(airflow_ti_failures_total[30m]) > 5
        for: 0m
        labels:
          severity: critical
```

AlertManager route alerts đến Slack, PagerDuty, email, webhook...

---

## 6. Exporters — Thu thập metrics từ third-party

Prometheus native chỉ collect từ services có `/metrics` endpoint. Với third-party systems, cần **Exporter**:

| Exporter | Thu thập từ |
|---|---|
| `node_exporter` | CPU, RAM, disk, network của Linux |
| `kafka_exporter` | Kafka broker, consumer lag, topics |
| `postgres_exporter` | PostgreSQL queries, connections, locks |
| `blackbox_exporter` | HTTP/TCP endpoint health checks |
| `jmx_exporter` | JVM metrics (cho Spark, Kafka) |

---

## Câu hỏi ôn tập

1. Pull-based và push-based monitoring khác nhau thế nào? Tại sao Prometheus chọn pull-based?
2. Sự khác nhau giữa Counter và Gauge? Cho ví dụ use case mỗi loại trong data pipeline.
3. Tại sao cần dùng `rate()` thay vì trực tiếp query Counter?
4. Exporter trong Prometheus là gì? Tại sao cần `kafka_exporter` riêng?
5. `for: 5m` trong alert rule có ý nghĩa gì? Tại sao không alert ngay lập tức?

---

## Related Topics

Liên quan:
- [[Overview Grafana]] — Grafana là visualization layer cho Prometheus metrics
- [[Overview Kafka]] — `kafka_exporter` thu thập metrics từ Kafka — consumer lag, throughput
