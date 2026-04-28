---
tags:
  - prometheus
  - promql
  - monitoring
  - query
updated: 2026-04-19
prerequisite:
  - "[[Overview Prometheus]]"
related:
  - "[[Overview Grafana]]"
---

## Prerequisite
- [[Overview Prometheus]] — Metric types (Counter/Gauge/Histogram) trước khi học query

---

## 1. Selectors — Chọn time series

```promql
# Instant vector — giá trị tại thời điểm hiện tại
kafka_consumer_lag

# Với label selector
kafka_consumer_lag{topic="orders"}
kafka_consumer_lag{topic=~"order.*"}     # regex match
kafka_consumer_lag{topic!="payments"}    # not equal
kafka_consumer_lag{topic!~"test.*"}      # regex not match

# Range vector — giá trị trong khoảng thời gian (dùng với functions)
kafka_consumer_lag[5m]      # 5 phút gần nhất
http_requests_total[1h]     # 1 giờ gần nhất
```

**Label matchers:**
- `=` exact match
- `!=` not equal
- `=~` regex match (anchored: `order.*` = `^order.*$`)
- `!~` regex not match

---

## 2. Functions — Phần quan trọng nhất của PromQL

### 2.1 rate() vs irate()

**`rate(counter[interval])`** — average per-second rate trong khoảng thời gian:
```promql
# Requests per second trung bình trong 5 phút
rate(http_requests_total[5m])

# Cách tính: (value_now - value_5min_ago) / 300 seconds
# Smooth, ít spike, phù hợp cho dashboards
```

**`irate(counter[interval])`** — instantaneous rate (chỉ dùng 2 điểm cuối):
```promql
# Requests per second tức thời (2 samples cuối)
irate(http_requests_total[5m])

# Volatile hơn rate(), phù hợp khi cần detect spikes ngay lập tức
```

**`increase(counter[interval])`** — tổng tăng trong khoảng thời gian:
```promql
# Tổng requests trong 1 giờ
increase(http_requests_total[1h])
# = rate(http_requests_total[1h]) * 3600
```

### 2.2 Gauge functions

```promql
# Min/Max/Average trong khoảng thời gian
min_over_time(kafka_consumer_lag[1h])
max_over_time(kafka_consumer_lag[1h])
avg_over_time(kafka_consumer_lag[1h])

# Quantile
quantile_over_time(0.95, http_request_duration_seconds[5m])

# Delta (thay đổi của gauge)
delta(memory_usage_bytes[5m])   # tăng/giảm so với 5 phút trước
```

### 2.3 Aggregation Operators

```promql
# Sum tất cả time series
sum(kafka_consumer_lag)

# Sum và group by label
sum(kafka_consumer_lag) by (topic)
sum(http_requests_total) by (status, method)

# Bỏ một số labels khi aggregate
sum(http_requests_total) without (instance, job)

# Count số time series
count(kafka_consumer_lag) by (topic)

# Max/Min
max(kafka_consumer_lag) by (topic)

# Average
avg(kafka_consumer_lag) by (consumer_group)

# TopK — top N time series theo giá trị
topk(5, kafka_consumer_lag)           # top 5 topics có lag cao nhất
bottomk(3, kafka_consumer_lag)        # 3 topics có lag thấp nhất
```

### 2.4 histogram_quantile — Tính percentile từ Histogram

Histogram metrics tự động tạo 3 series:
- `http_request_duration_seconds_bucket{le="0.1"}` — số requests < 100ms
- `http_request_duration_seconds_sum`
- `http_request_duration_seconds_count`

```promql
# P95 latency trong 5 phút
histogram_quantile(
  0.95,
  rate(http_request_duration_seconds_bucket[5m])
)

# P99 per service
histogram_quantile(
  0.99,
  sum(rate(http_request_duration_seconds_bucket[5m])) by (le, service)
)
```

---

## 3. Binary Operators — Tính toán giữa metrics

```promql
# Arithmetic
node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes
# → used memory in bytes

# Percentage
(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes)
/ node_memory_MemTotal_bytes * 100

# Error rate %
rate(http_requests_total{status=~"5.."}[5m])
/ rate(http_requests_total[5m]) * 100

# So sánh (trả về left side nếu true, không có gì nếu false)
kafka_consumer_lag > 1000    # chỉ trả về series có lag > 1000
memory_usage_bytes / total_memory_bytes > 0.8

# Boolean modifier (trả về 0 hoặc 1)
kafka_consumer_lag > bool 1000
```

**Matching labels khi binary op:**
```promql
# Nếu labels không khớp hoàng toàn, cần on() hoặc ignoring()
rate(http_errors[5m]) / on(job, instance) rate(http_total[5m])

# Group_left/right — many-to-one matching
rate(http_requests_total[5m])
* on(instance) group_left(datacenter) node_info
```

---

## 4. Subquery — Query trong khoảng thời gian

```promql
# Max của rate trong 1 giờ, tính mỗi phút
max_over_time(rate(http_requests_total[5m])[1h:1m])
#                                          [range:resolution]
```

---

## 5. Recording Rules — Pre-compute expensive queries

Các queries phức tạp chạy liên tục trên nhiều dashboards → tốn CPU. **Recording rules** pre-compute và lưu kết quả:

```yaml
# prometheus/rules/recording_rules.yml
groups:
  - name: data_pipeline
    interval: 1m          # tính lại mỗi phút
    rules:
      # Thay vì mỗi dashboard panel tính rate, Prometheus tính sẵn
      - record: job:kafka_consumer_lag:max_by_topic
        expr: max(kafka_consumer_lag) by (topic)

      - record: job:http_error_rate:5m
        expr: |
          rate(http_requests_total{status=~"5.."}[5m])
          / rate(http_requests_total[5m])

      - record: job:request_duration_p95:5m
        expr: |
          histogram_quantile(0.95,
            sum(rate(http_request_duration_seconds_bucket[5m])) by (le, service)
          )
```

**Dùng recording rules trong query:**
```promql
# Thay vì tính lại từ đầu:
max(kafka_consumer_lag) by (topic)

# Dùng pre-computed:
job:kafka_consumer_lag:max_by_topic
```

---

## 6. Practical Queries cho Data Pipeline

```promql
# ====== Kafka ======
# Consumer lag per topic-partition
kafka_consumer_lag{topic="orders"}

# Total lag across all partitions
sum(kafka_consumer_lag) by (topic, consumer_group)

# Lag trend (delta trong 30 phút)
delta(sum(kafka_consumer_lag) by (topic)[30m])

# Messages produced per second
rate(kafka_topic_partition_current_offset{topic="orders"}[5m])

# ====== Airflow ======
# Failed tasks trong 1 giờ
increase(airflow_ti_failures_total[1h])

# DAG run duration
airflow_dag_run_duration{dag_id="daily_etl"}

# ====== Spark ======
# Executor memory usage
spark_executor_memoryUsed_bytes / spark_executor_maxMemory_bytes * 100

# ====== Database ======
# Active connections
pg_stat_activity_count{state="active"}

# Query duration P95
histogram_quantile(0.95, rate(pg_stat_statements_total_exec_time_seconds_bucket[5m]))

# ====== Node ======
# CPU usage %
100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

# Disk usage %
1 - (node_filesystem_free_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"})
```

---

## Câu hỏi ôn tập

1. `rate()` và `irate()` khác nhau thế nào? Khi nào dùng cái nào?
2. Tại sao không thể dùng `sum(http_requests_total)` mà cần `rate(http_requests_total[5m])`?
3. `histogram_quantile(0.95, ...)` tính gì? Cần input là range vector của series nào?
4. Recording rules giải quyết vấn đề gì? Đặt tên recording rule theo convention như thế nào?
5. Viết PromQL query để tính: "Tỷ lệ % error requests (5xx) trong 5 phút gần nhất, nhóm theo service"

---

## Related Topics

Prerequisite:
- [[Overview Prometheus]] — Metric types, scraping, exporters

Liên quan:
- [[Overview Grafana]] — Grafana panel dùng PromQL queries — hiểu PromQL giúp tạo panel hiệu quả
