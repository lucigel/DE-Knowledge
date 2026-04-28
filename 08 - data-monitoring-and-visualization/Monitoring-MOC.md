---
tags:
  - moc
  - monitoring
  - visualization
  - observability
updated: 2026-04-19
---

# Data Monitoring & Visualization

Tầng **quan sát và trình bày** — monitor pipeline health, visualize metrics, và tạo business dashboards.

---

## Các note trong module này

### Infrastructure & Pipeline Monitoring

- [[Overview Prometheus|Overview Prometheus]] — Pull-based metrics collection, metric types (Counter/Gauge/Histogram), PromQL, AlertManager
    - [[PromQL Deep Dive|PromQL Deep Dive]] — rate/irate/increase, aggregation operators, histogram_quantile, recording rules, DE pipeline queries
    - [[Prometheus Alert Rules|Prometheus Alert Rules]] — Alert lifecycle, AlertManager routing, inhibition, silencing, templates
- [[Grafana/Overview Grafana|Overview Grafana]] — Visualization layer cho Prometheus + nhiều sources, dashboards, alerting
    - [[Grafana/Grafana Dashboard Patterns|Grafana Dashboard Patterns]] — Panel types, variables, Kafka/Airflow dashboards, annotations, data links

### Log Analytics

- [[Overview Kibana|Overview Kibana]] — ELK Stack visualization, Discover, KQL, APM

### Business Intelligence

- [[Superset/Overview Superset|Overview Superset]] — BI tool cho analytics dashboards, kết nối Trino/Presto/PostgreSQL, SQL Lab
    - [[Superset/Superset Datasets & Metrics|Superset Datasets & Metrics]] — Virtual datasets, certified metrics, calculated columns, RLS, chart configs

---

## Learning Flow

```
Infrastructure Monitoring:
Overview Prometheus → Overview Grafana

Log Analytics:
Overview Elasticsearch → Overview Kibana

Business Intelligence:
SQL Fundamentals → Overview Superset
```

---

## Monitoring Layers trong Data Engineering

```
Business Layer:
    Apache Superset — Revenue dashboards, KPI reports, analyst self-service

Data Quality Layer:
    dbt tests + Grafana — Model freshness, row count anomalies

Pipeline Layer:
    Prometheus + Grafana — Kafka lag, Airflow task status, Spark job health

Log Layer:
    ELK Stack (Elasticsearch + Kibana) — Application logs, error tracking

Infrastructure Layer:
    Prometheus + Grafana — CPU, RAM, disk, network của cluster
```

---

## So sánh nhanh

| Tool | Tập trung | Data Source chính | Query language |
|---|---|---|---|
| Prometheus | Metrics collection | Scraping /metrics endpoints | PromQL |
| Grafana | Visualization | Prometheus, ES, PostgreSQL... | Phụ thuộc data source |
| Kibana | Log analytics | Elasticsearch | KQL |
| Superset | Business BI | Warehouses (SQL) | SQL |

---

## Related Topics

Prerequisite:
- [[Orchestration-MOC|Orchestration]] — Monitor Airflow DAG runs qua Prometheus/Grafana
- [[Query-MOC|Processing & Transformation]] — dbt models → Superset dashboards
- [[Analytics-MOC|Data Querying & Analytics]] — Kibana visualize Elasticsearch, Superset visualize Trino

---