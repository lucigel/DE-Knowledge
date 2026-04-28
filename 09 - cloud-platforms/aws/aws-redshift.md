# AWS Redshift

## ❓ Vấn đề Tool này giải quyết

OLTP databases rất tốt cho transactional workloads nhưng thường không tối ưu cho analytics nặng:

- scan dữ liệu lớn
- join nhiều bảng
- aggregate nhiều chiều
- concurrency cao từ BI users

Cần một warehouse tối ưu cho OLAP, tách biệt khỏi transactional DB.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Columnar + MPP

Redshift tối ưu analytics bằng:

- columnar storage
- massively parallel processing (MPP)

Giúp scan ít dữ liệu hơn và phân tán query execution qua nhiều nodes.

### 2. Cluster architecture

- **Leader node**: parse/plan/coordinator
- **Compute nodes**: thực thi scan/join/aggregation

### 3. Data distribution and sort design

`DISTKEY`, `DISTSTYLE`, `SORTKEY` ảnh hưởng trực tiếp đến:

- data movement giữa nodes
- scan efficiency
- query latency

### 4. Redshift + S3 integration

Thông qua COPY/UNLOAD/Spectrum, Redshift có thể kết hợp warehouse serving với lake data trên S3.

## 💻 Cú pháp / Code Examples

```sql
CREATE TABLE analytics.sales_fact (
    sale_id BIGINT,
    seller_id BIGINT,
    product_id BIGINT,
    quantity INT,
    price DECIMAL(10,2),
    sale_date DATE
)
DISTSTYLE KEY
DISTKEY (seller_id)
SORTKEY (sale_date);
```

```sql
COPY analytics.sales_fact
FROM 's3://my-bucket/sales_data/'
IAM_ROLE 'arn:aws:iam::123456789:role/RedshiftS3Access'
FORMAT AS PARQUET;
```

```sql
EXPLAIN
SELECT seller_id, SUM(price * quantity)
FROM analytics.sales_fact
WHERE sale_date >= DATE '2026-01-01'
GROUP BY seller_id;
```

## ⚠️ Gotchas & Common Mistakes

- dùng Redshift như OLTP DB với update/delete nhỏ lẻ liên tục
- chọn dist/sort keys theo cảm tính, không dựa query profile
- không có vacuum/analyze strategy cho workload nặng
- ingest layout kém -> bloat storage và query plan xấu
- thiếu workload management -> BI concurrency gây contention

## 🔗 Related Notes

- [[presto-overview]] — so sánh query federation vs warehouse-centric serving.
- [[trino-overview]] — query trực tiếp lake data với trade-offs khác Redshift.
- [[superset-overview]] — BI layer thường nằm phía trên warehouse.
- [[aws-emr]] — compute ETL layer có thể đổ vào Redshift marts.

## 🧠 Quiz

**Q1: Vì sao dist/sort design quan trọng trong Redshift?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó quyết định mức data movement và hiệu quả scan. Thiết kế tốt giảm network shuffle và tăng tốc truy vấn đáng kể.
</details>

**Q2: Khi nào Redshift không phải lựa chọn tốt nhất?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi workload chủ yếu là transactional writes nhỏ lẻ hoặc khi query federation trực tiếp trên data lake phù hợp hơn warehouse serving model.
</details>

---
**Tags:** #data-engineering #aws #redshift #warehouse #cloud #tool #intermediate
