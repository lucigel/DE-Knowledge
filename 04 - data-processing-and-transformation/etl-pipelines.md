# ETL Pipelines

## ❓ Vấn đề

Khi dữ liệu còn nhỏ, việc extract ra một server trung gian để transform rồi load vào warehouse có thể vẫn ổn. Nhưng khi dữ liệu tăng lên tới hàng trăm GB hoặc TB, mô hình ETL truyền thống bắt đầu lộ vấn đề:

- server ETL thành bottleneck
- transform tốn nhiều CPU/RAM ở tầng trung gian
- khó scale khi warehouse/cloud engine đã mạnh hơn rất nhiều
- logic ingestion và logic business transform bị dính chặt vào nhau

## 💡 Giải pháp & Tư duy

ETL vẫn là mô hình quan trọng, nhưng trong modern analytics stack, nhiều hệ thống chuyển sang **ELT**:

- **Extract** dữ liệu từ nguồn
- **Load** raw data vào warehouse/lakehouse càng sớm càng tốt
- **Transform** ngay bên trong engine đích bằng SQL hoặc processing engine phù hợp

Tư duy quan trọng là **push computation đến nơi có compute mạnh nhất**. Nếu Snowflake, BigQuery, Spark hay Databricks đã có compute tốt, không cần kéo toàn bộ data về một server trung gian chỉ để join/filter thủ công.

## 🔧 Công cụ / Khái niệm ra đời

### ETL

Transform diễn ra trước khi data được load vào hệ thống đích. Hợp khi:

- cần chuẩn hóa mạnh trước khi ghi
- hệ thống đích yếu hoặc đắt đỏ về compute
- có business rule nặng phải chạy ngoài warehouse

### ELT

Transform diễn ra sau khi data đã được load. Hợp khi:

- warehouse/lakehouse có compute mạnh
- muốn giữ raw data để reprocess
- muốn tách ingest ra khỏi business transform
- muốn version control transformation logic bằng SQL/dbt

## 📌 Key Concepts

- **Push-down execution**: để database/warehouse thực thi join, filter, aggregate thay vì Python server trung gian.
- **Raw-first strategy**: giữ raw data giúp re-run logic mới mà không cần extract lại từ đầu.
- **Decoupling ingestion và transformation**: load nhanh trước, transform sau giúp pipeline linh hoạt hơn.
- **ETL không chết**: nó vẫn rất hữu ích ở các bài toán integration, masking, heavy enrichment hoặc non-SQL transforms.
- **ELT làm xuất hiện vai trò Analytics Engineer**: viết transformation logic bằng SQL/dbt trực tiếp trong warehouse.

## 💻 Code Example

```python
# Traditional ETL style with a middle compute layer
raw_orders = pd.read_sql("SELECT * FROM raw.orders", engine)
raw_customers = pd.read_sql("SELECT * FROM raw.customers", engine)

joined_df = raw_orders.merge(raw_customers, on="customer_id")
cleaned_df = joined_df[joined_df["amount"] > 0]

cleaned_df.to_sql("analytics.fact_orders", engine)
```

```sql
-- ELT style inside the warehouse / dbt model
WITH raw_orders AS (
    SELECT * FROM {{ source('raw_data', 'orders') }}
),
raw_customers AS (
    SELECT * FROM {{ source('raw_data', 'customers') }}
)
SELECT
    o.order_id,
    c.customer_name,
    o.amount
FROM raw_orders o
JOIN raw_customers c ON o.customer_id = c.customer_id
WHERE o.amount > 0;
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"etl vs elt architecture comparison"`
- `"pushdown execution data warehouse"`
- `"modern data stack elt workflow"`
- Nguồn gợi ý: dbt docs, Snowflake docs, BigQuery architecture blogs

## 🔗 Related Notes

- [[dbt-overview]] — dbt là công cụ tiêu biểu cho phần transform trong ELT.
- [[data-validation]] — data quality checks thường nằm sau bước load hoặc trước bước publish.
- [[airflow-overview]] — orchestration thường dùng để điều phối ETL/ELT jobs.
- [[storage-moc|Storage & Formats]] — load vào đâu và format gì ảnh hưởng trực tiếp tới transform cost.

## 🧠 Quiz

**Q1: Vì sao ELT trở nên phổ biến hơn trong cloud data warehouse?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì warehouse hiện đại có compute rất mạnh và scale tốt. Thay vì transform ở server trung gian, ELT đẩy việc tính toán vào chính engine đích để tận dụng distributed compute.
</details>

**Q2: Lợi ích lớn của việc giữ raw data trước khi transform là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Bạn có thể thay đổi business logic và chạy lại transformation mà không cần extract lại dữ liệu từ hệ thống nguồn.
</details>

**Q3: ETL có còn chỗ đứng không?**
<details>
<summary>👁️ Xem đáp án</summary>
Có. ETL vẫn hữu ích khi cần xử lý nặng ngoài warehouse, masking trước khi ghi, hoặc tích hợp với các hệ thống không phù hợp cho ELT thuần SQL.
</details>

---
**Tags:** #data-engineering #etl #elt #processing #concept #intermediate
