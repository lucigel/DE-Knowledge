---
tags:
  - kibana
  - elk
  - visualization
  - logging
updated: 2026-04-19
prerequisite:
  - "[[Overview Elasticsearch]]"
related:
  - "[[Overview Grafana]]"
  - "[[Overview Prometheus]]"
---

## Prerequisite
- [[Overview Elasticsearch]] — Kibana là visualization layer cho Elasticsearch — cần hiểu ES trước

---

## 1. Kibana trong ELK Stack

Kibana là **visualization và exploration tool** cho Elasticsearch — cùng nhau tạo thành **ELK Stack**:

```
E — Elasticsearch  (search + storage)
L — Logstash       (data pipeline, ingestion)
K — Kibana         (visualization, exploration)

+ Beats (Filebeat, Metricbeat...) — lightweight data shippers
```

**Trong DE context, ELK dùng cho:**
- **Log analytics:** Application logs, pipeline logs, error tracking
- **APM (Application Performance Monitoring):** Request traces, errors
- **Search analytics:** Tìm kiếm pattern trong logs lớn

---

## 2. Discover — Khám phá logs

**Discover** là feature chính để explore data trong Elasticsearch index:

```
Index Pattern: logstash-*        (match nhiều indices)
Time filter: Last 24 hours

Search bar (KQL - Kibana Query Language):
  log.level: "ERROR" AND service.name: "order-service"
  
  # Lucene syntax cũng được:
  message: "connection refused" AND NOT host: "test-*"
```

**Kết quả:** Stream logs real-time, expand từng document để xem full JSON.

**Aggregation trong Discover:**
- Histogram theo thời gian (số lượng logs per minute)
- Top values của một field (top error messages, top services)

---

## 3. KQL — Kibana Query Language

```
# Exact match
service.name: "kafka-consumer"

# Wildcard
message: *connection*

# Range
response_time_ms > 1000

# Boolean
log.level: "ERROR" AND service.name: "order-service"
log.level: ("ERROR" OR "WARN")
NOT log.level: "DEBUG"

# Nested fields
http.request.method: "POST" AND http.response.status: 500
```

---

## 4. Dashboards — Log Monitoring

Kibana dashboards kết hợp nhiều visualizations:

**Data Pipeline Error Dashboard có thể có:**
```
Row 1: Error Overview (Last 24h)
├── Total Errors (Metric)
├── Error Rate % (Gauge)
└── Errors over time (Line chart)

Row 2: Error Breakdown
├── Errors by Service (Bar chart)
├── Errors by Error Code (Pie)
└── Top Error Messages (Data Table)

Row 3: Recent Errors
└── Latest 100 error logs (Discovery table)
```

---

## 5. APM — Application Performance Monitoring

Kibana APM (cần Elastic APM Agent trong application) cung cấp:

- **Service Map:** Visualize dependencies giữa microservices
- **Traces:** End-to-end request trace, thấy request đi qua service nào
- **Transaction Performance:** P50, P95, P99 latency per endpoint
- **Error tracking:** Stack traces được group theo type

```python
# Thêm Elastic APM vào Python service
from elasticapm import Client
client = Client(service_name="order-service", server_url="http://apm-server:8200")
client.begin_transaction("request")
# ... xử lý request ...
client.end_transaction("order.create", result="success")
```

---

## 6. Kibana vs Grafana — Khi nào dùng cái nào?

| | Kibana | Grafana |
|---|---|---|
| **Tốt nhất cho** | Log analytics, text search | Metrics, time-series, infrastructure |
| **Data source** | Elasticsearch (chủ yếu) | Prometheus, InfluxDB, PostgreSQL, nhiều hơn |
| **Search** | Full-text search (KQL) | PromQL, SQL, không text search |
| **Khi dùng** | ELK Stack, log analytics, APM | Infrastructure monitoring, pipeline metrics |

**Trong thực tế:** Dùng cả hai — Grafana cho Prometheus metrics, Kibana cho logs từ Elasticsearch.

---

## Câu hỏi ôn tập

1. ELK Stack gồm những thành phần nào? Mỗi thành phần có vai trò gì?
2. KQL là gì? Cho ví dụ query tìm tất cả ERROR logs từ service "order-service" trong 1 giờ qua.
3. Kibana Discover khác Kibana Dashboard ở điểm gì?
4. Khi nào dùng Kibana thay vì Grafana cho monitoring?

---

## Related Topics

Prerequisite:
- [[Overview Elasticsearch]] — Kibana visualize data từ Elasticsearch indices

Liên quan:
- [[Overview Grafana]] — Monitoring tool, so sánh Grafana vs Kibana
- [[Overview Prometheus]] — Metrics monitoring (complement Kibana log monitoring)
