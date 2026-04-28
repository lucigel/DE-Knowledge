# Data Engineering Project Stacks (PBL)

> [!NOTE]
> Học theo stack giúp hiểu các thành phần phối hợp với nhau như thế nào, thay vì học tool rời rạc.

## Stack 1: Modern Lakehouse (Reporting & Analytics)
- **Ingestion:** Airbyte hoặc Python connectors
- **Orchestration:** Airflow / Dagster
- **Transformation:** dbt
- **Storage:** Iceberg / Delta trên S3-compatible storage
- **Query Engine:** Trino / Presto
- **BI:** Superset

## Stack 2: Real-time Analytics (Monitoring & Alerts)
- **Source:** CDC từ Postgres/MySQL (Debezium)
- **Message Broker:** Kafka
- **Stream Processing:** Flink
- **Sink:** ClickHouse hoặc Iceberg
- **Monitoring:** Prometheus + Grafana

## Stack 3: Local DE Lab (học nhanh, gọn, rẻ)
- **Engine:** DuckDB
- **Transformation:** dbt-duckdb
- **Storage:** local Parquet
- **UI:** Streamlit

## Cách chọn stack cho project cá nhân

1. Bắt đầu nhỏ, chạy được end-to-end trước
2. Ưu tiên data quality checks ngay từ đầu
3. Ghi rõ "why" cho từng lựa chọn công nghệ trong README

---
**Tags:** #data-engineering #project #stack #career #intermediate
