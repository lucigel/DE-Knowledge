---
tags:
  - grafana
  - dashboard
  - monitoring
  - de-patterns
updated: 2026-04-19
prerequisite:
  - "[[Overview Grafana]]"
  - "[[PromQL Deep Dive]]"
related:
  - "[[Prometheus Alert Rules]]"
  - "[[Overview Superset]]"
---

## Prerequisite
- [[Overview Grafana]] — Data sources, panels, variables
- [[PromQL Deep Dive]] — PromQL để viết queries cho panels

---

## 1. Anatomy của một DE Monitoring Dashboard

Một Grafana dashboard cho data pipeline nên có **3 layers rõ ràng:**

```
Layer 1: Status Overview (top)
  → Traffic light: GREEN / YELLOW / RED
  → Big numbers: lag, error rate, throughput
  → Heatmap: pipeline health across time

Layer 2: Component Detail (middle)
  → Kafka: lag per topic/partition
  → Airflow: DAG success rate, task durations
  → Spark: job status, executor memory

Layer 3: Infrastructure (bottom)
  → CPU, Memory, Disk per node
  → Network I/O
```

---

## 2. Panel Types và Khi Nào Dùng

**Stat Panel** — Big single number, tốt cho KPIs:
```json
// Query: tổng consumer lag hiện tại
sum(kafka_consumer_lag)

// Thresholds:
// 0-1000: green
// 1000-10000: yellow
// >10000: red
```

**Time Series** — Line chart, tốt cho trends:
```promql
// Lag trend theo thời gian, per topic
sum(kafka_consumer_lag) by (topic)
```

**Gauge** — % đã dùng, tốt cho capacity:
```promql
// Memory usage %
(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes)
/ node_memory_MemTotal_bytes * 100
```

**Table** — So sánh nhiều metrics cùng lúc:
```
Columns: [Topic] [Current Lag] [Max Lag 1h] [Consumers Active]
Query 1: sum(kafka_consumer_lag) by (topic)
Query 2: max_over_time(sum(kafka_consumer_lag) by (topic)[1h])
```

**Bar Gauge** — Top N items:
```promql
topk(10, sum(kafka_consumer_lag) by (topic))
```

**State Timeline** — Trạng thái theo thời gian (on/off, OK/ERROR):
```promql
// Airflow DAG status: 1 = running, 0 = failed
airflow_dag_run_state{state="running"}
```

---

## 3. Variables — Tạo Interactive Dashboard

```
Dashboard Settings → Variables

Variable 1: environment
  Type: Custom
  Values: production,staging

Variable 2: topic
  Type: Query
  Data Source: Prometheus
  Query: label_values(kafka_consumer_lag{environment="$environment"}, topic)
  # Tự động lấy tất cả topics trong environment được chọn
  Refresh: On Time Range Change

Variable 3: time_range
  Type: Interval
  Values: 5m,15m,30m,1h,6h,24h
  Auto option: true
```

**Dùng trong query:**
```promql
sum(kafka_consumer_lag{
  environment="$environment",
  topic=~"$topic"
}) by (topic)
```

---

## 4. Dashboard cho Kafka Pipeline

```yaml
# Row 1: Kafka Overview
Panels:
  - [Stat]   Total Consumer Lag:     sum(kafka_consumer_lag)
  - [Stat]   Messages/sec (in):      sum(rate(kafka_messages_in_total[5m]))
  - [Stat]   Active Consumers:       count(kafka_consumer_lag > 0)
  - [Gauge]  Max Lag (% of SLA):     max(kafka_consumer_lag) / 50000 * 100

# Row 2: Per-Topic Lag
Panels:
  - [Time Series] Lag by Topic (last 6h):
    query: sum(kafka_consumer_lag{topic=~"$topic"}) by (topic)

  - [Bar Gauge] Current Top 10 Lagging Topics:
    query: topk(10, sum(kafka_consumer_lag) by (topic))

# Row 3: Consumer Group Health
Panels:
  - [Table] Consumer Group Status:
    columns: [consumer_group, topic, lag, offset_rate]

  - [Time Series] Offset Commit Rate:
    query: rate(kafka_consumer_offset_commits_total[5m])
```

---

## 5. Dashboard cho Airflow Pipeline

```yaml
# Row 1: DAG Overview
Panels:
  - [Stat] Running DAGs:      count(airflow_dag_run_state{state="running"})
  - [Stat] Failed (24h):      increase(airflow_dag_run_failed_total[24h])
  - [Stat] Success Rate:      (increase(airflow_dag_run_success_total[24h])
                               / increase(airflow_dag_run_total[24h])) * 100

# Row 2: DAG Performance
Panels:
  - [Time Series] DAG Run Duration by DAG:
    query: airflow_dag_run_duration{dag_id=~"$dag_id"}

  - [Table] Slowest DAGs (avg duration):
    query: topk(10, avg(airflow_dag_run_duration) by (dag_id))

# Row 3: Task Level
Panels:
  - [Time Series] Task Failures per DAG:
    query: increase(airflow_ti_failures_total{dag_id=~"$dag_id"}[1h])

  - [State Timeline] DAG Status History:
    query: airflow_dag_run_state
```

---

## 6. Annotations — Đánh dấu Events trên Graph

Annotations đánh dấu các events quan trọng (deploy, maintenance) lên time series charts để correlate:

```json
// Dashboard Settings → Annotations → New:
Name: "Deployments"
Data Source: Prometheus (hoặc Loki, PostgreSQL...)
Query: changes(deployment_timestamp[1m]) > 0

// Hiển thị: đường thẳng đứng màu vàng trên tất cả panels tại thời điểm deploy
```

---

## 7. Alerting từ Grafana Panel

```json
// Trong panel → Alert tab:
Alert Rule:
  Name: "Kafka Lag Critical"
  Evaluate every: 1m, for: 5m

  Conditions:
    WHEN avg() OF query(A, 5m, now) IS ABOVE 50000

  Contact Point: slack-data-team
  Message: |
    Kafka consumer lag critical!
    Topic: {{ $labels.topic }}
    Lag: {{ $values.A.Value | humanize }} messages
```

**Unified Alerting (Grafana 8+):** Tất cả alerts từ Grafana quản lý tập trung tại `Alerting → Alert Rules`.

---

## 8. Data Links — Drill-down Navigation

Cho phép click vào data point → navigate đến dashboard chi tiết:

```json
// Trong panel (Kafka Lag by Topic):
Data Links:
  Title: "View Topic Details"
  URL: "/d/kafka-topic-detail/kafka-topic-detail?var-topic=${__series.labels.topic}&${__url_time_range}"
```

Click vào topic trên chart → tự động mở topic detail dashboard với đúng topic và time range.

---

## Câu hỏi ôn tập

1. Dashboard nên được tổ chức thành bao nhiêu layers? Mỗi layer hiển thị thông tin gì?
2. Tại sao cần Variable với `Refresh: On Time Range Change` cho topic variable?
3. Annotation trong Grafana dùng để làm gì? Cho ví dụ trong DE context.
4. Data Links cho phép làm gì? Tại sao quan trọng cho observability?
5. Khi nào dùng Grafana Alerting thay vì Prometheus AlertManager? Ưu/nhược điểm?

---

## Related Topics

Prerequisite:
- [[Overview Grafana]] — Cơ bản về panels, data sources
- [[PromQL Deep Dive]] — Queries cho Grafana panels

Liên quan:
- [[Prometheus Alert Rules]] — AlertManager là alternative cho Grafana Alerting
- [[Overview Superset]] — BI dashboards khác Grafana monitoring dashboards như thế nào
