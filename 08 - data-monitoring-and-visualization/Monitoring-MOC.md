# Data Monitoring & Visualization

> Phần `08` tập trung vào cách quan sát health của hệ thống dữ liệu, cảnh báo sớm khi pipeline có vấn đề, và trình bày metrics hoặc business data thành dashboards dễ dùng.

## Luồng học nên đi

```text
prometheus/prometheus-overview
→ prometheus/promql-deep-dive
→ prometheus/prometheus-alert-rules
→ grafana/grafana-overview
→ grafana/grafana-dashboard-patterns
→ kibana/kibana-overview
→ superset/superset-overview
→ superset/superset-datasets-metrics
→ audit-logging
```

## Core Concepts

- [[audit-logging]] — hiểu vì sao hệ thống dữ liệu cần log trail phục vụ audit, debugging và governance.

## Tool Notes

- [[prometheus-overview]] — metrics collection và time-series monitoring.
- [[promql-deep-dive]] — ngôn ngữ truy vấn metrics trong Prometheus.
- [[prometheus-alert-rules]] — cách biến metrics thành alerts có hành động.
- [[grafana-overview]] — visualization layer cho monitoring data.
- [[grafana-dashboard-patterns]] — cách thiết kế dashboard hữu ích thay vì chỉ "đẹp".
- [[kibana-overview]] — UI phổ biến để search và phân tích logs trên Elasticsearch.
- [[superset-overview]] — BI tool cho analytics dashboards và self-service SQL exploration.
- [[superset-datasets-metrics]] — cách mô hình hóa semantic layer nhẹ trong Superset.

## Học cùng phần khác

- [[orchestration-moc|Orchestration]] — monitor Airflow DAGs, retries, failures và queue health.
- [[analytics-moc|Data Querying & Analytics]] — Kibana đi với Elasticsearch, Superset thường đi với Trino/Presto/ClickHouse.
- [[query-moc|Processing & Transformation]] — metrics, tests và dashboards rất hay bám vào transformation layer.
- [[storage-moc|Storage & Formats]] — observability tốt cần nhìn thấy cả storage cost, freshness và file/table behavior.

---
**Tags:** #data-engineering #monitoring #visualization #moc #intermediate
