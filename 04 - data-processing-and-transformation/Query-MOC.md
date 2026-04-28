# Data Processing & Transformation

> Phần `04` tập trung vào cách biến dữ liệu thô thành dữ liệu có thể phân tích được: từ SQL mechanics, mô hình ELT, data quality cho tới các tool như dbt, Flink, Hive và Zeppelin.

## Luồng học nên đi

```text
sql-fundamentals
→ advanced-sql-technique
→ etl-pipelines
→ data-validation
→ dbt/dbt-overview
→ dbt/dbt-materialization
→ flink/flink-overview
→ flink/flink-concepts
→ hive/hiveql
→ zeppelin/apache-zeppelin
```

## Core Concepts

- [[sql-fundamentals]] — nắm execution model, join, aggregation, và cách query thật sự chạy.
- [[advanced-sql-technique]] — dùng window functions, CTE và subquery cho các bài toán phức tạp hơn.
- [[etl-pipelines]] — hiểu sự chuyển dịch từ ETL sang ELT và push-down execution.
- [[data-validation]] — hiểu cách bảo vệ pipeline khỏi dữ liệu bẩn trước khi publish.

## Tool Notes

- [[dbt-overview]] — transformation framework cho ELT trong data warehouse.
- [[dbt-materialization]] — cách dbt materialize model thành `view`, `table`, `incremental`, `ephemeral`.
- [[flink-overview]] — stream processing engine theo tư duy stream-first.
- [[flink-concepts]] — event time, watermarks, windows, state, checkpointing.
- [[hiveql]] — SQL layer trên Hadoop/Data Lake kiểu legacy.
- [[apache-zeppelin]] — notebook tương tác cho Spark, Hive, Flink.

## Học cùng phần khác

- [[storage-moc|Storage & Formats]] — query performance chịu ảnh hưởng mạnh từ index, partition và file format.
- [[foundations-moc|Foundations]] — nền tảng thuật toán và data structures cho query mechanics.
- [[movement-moc|Data Movement]] — transformation thường nhận dữ liệu từ ingestion và CDC layer.
- [[airflow-overview]] — orchestration là bước tiếp theo để chạy transformation jobs theo DAG.

---
**Tags:** #data-engineering #processing #transformation #moc #intermediate
