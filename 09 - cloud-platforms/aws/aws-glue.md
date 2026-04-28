# AWS Glue

## ❓ Vấn đề Tool này giải quyết

Nhiều team cần ETL/ELT trên AWS nhưng không muốn tự vận hành cluster Spark. Vấn đề thường gặp:

- overhead vận hành cao
- pipeline nhỏ nhưng setup hạ tầng nặng
- metadata/catalog phân tán, thiếu chuẩn chung

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Serverless data integration

Glue cung cấp execution môi trường managed/serverless cho ETL jobs. Team tập trung vào logic data thay vì cluster ops.

### 2. Glue Data Catalog

Catalog đóng vai trò metadata layer trung tâm:

- tables/schemas/partitions
- location mapping trên S3
- tích hợp tốt với Athena/Trino/EMR ecosystem

### 3. Crawlers

Crawlers quét data sources để suy luận schema và cập nhật catalog. Hữu ích, nhưng cần governance để tránh catalog drift.

### 4. Glue jobs

Glue jobs thường chạy Spark-based transforms (PySpark/Scala). Có thể dùng DynamicFrame hoặc DataFrame tuỳ mức kiểm soát cần thiết.

## 💻 Cú pháp / Code Examples

```python
from awsglue.context import GlueContext
from pyspark.context import SparkContext

sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
```

```python
datasource = glueContext.create_dynamic_frame.from_catalog(
    database="ecommerce_db",
    table_name="raw_orders"
)
```

```python
glueContext.write_dynamic_frame.from_options(
    frame=datasource,
    connection_type="s3",
    connection_options={"path": "s3://my-bucket/clean_orders/"},
    format="parquet"
)
```

## ⚠️ Gotchas & Common Mistakes

- xem crawler như "schema governance tự động" hoàn toàn (thực tế vẫn cần control)
- phụ thuộc quá sâu vào DynamicFrame dù workload hợp DataFrame hơn
- không thiết kế partition strategy trong output datasets
- bỏ qua startup latency/cold start cho workloads cần low-latency
- không quản lý IAM permissions chặt cho catalog/data access

## 🔗 Related Notes

- [[aws-emr]] — khi cần nhiều control hơn serverless abstraction.
- [[schema-evolution]] — crawler/schema drift liên quan trực tiếp governance.
- [[file-formats]] — output formats (Parquet, partitioning) ảnh hưởng query cost lớn.
- [[trino-overview]] — nhiều query engines đọc metadata từ catalog layer.

## 🧠 Quiz

**Q1: Glue Data Catalog quan trọng ở điểm nào ngoài Glue jobs?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó là metadata hub cho nhiều services khác (Athena, EMR, Trino...), giúp chuẩn hóa schema/table discovery trong data lake ecosystem.
</details>

**Q2: Vì sao crawler tiện nhưng vẫn rủi ro?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nếu source layout/schema không chuẩn, crawler có thể tạo metadata drift và làm downstream queries/rules trở nên khó kiểm soát.
</details>

---
**Tags:** #data-engineering #aws #glue #etl #catalog #tool #intermediate
