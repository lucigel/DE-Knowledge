# Orchestration

> Phần `06` tập trung vào cách lập lịch, điều phối và giám sát data workflows, cùng với khả năng truy vết lineage để biết dữ liệu đã đi qua những bước nào trong hệ thống.

## Luồng học nên đi

```text
airflow/airflow-overview
→ airflow/airflow-dag-architecture
→ airflow/airflow-celery-executor
→ data-lineage
```

## Core Concepts

- [[data-lineage]] — hiểu cách truy ngược nguồn gốc dữ liệu và đo ảnh hưởng khi upstream thay đổi.

## Tool Notes

- [[airflow-overview]] — nền tảng orchestration phổ biến nhất trong data engineering.
- [[airflow-dag-architecture]] — cách mô hình hóa workflow dưới dạng DAG và code bằng Python.
- [[airflow-celery-executor]] — cách scale Airflow ra nhiều workers trong production.

## Học cùng phần khác

- [[foundations-moc|Foundations]] — nền tảng tư duy hệ thống và scheduling.
- [[query-moc|Processing & Transformation]] — orchestration chủ yếu điều phối các ingestion/transform/validation jobs.
- [[movement-moc|Data Movement]] — CDC, ingestion, transforms thường phải được điều phối chặt chẽ.
- [[storage-moc|Storage & Formats]] — lineage và orchestration đều gắn với cách dữ liệu được ghi ra các tầng storage.

---
**Tags:** #data-engineering #orchestration #moc #intermediate
