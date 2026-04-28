# dbt — Overview

## ❓ Vấn đề Tool này giải quyết

Trong nhiều hệ thống analytics cũ, transformation logic bị rải rác trong stored procedures, SQL scripts thủ công, notebook, hoặc Python jobs khó kiểm soát. Kết quả là:

- khó biết model nào phụ thuộc model nào
- khó review và version control logic transform
- khó test dữ liệu tự động
- khó maintain khi số lượng model tăng lớn

Cần một cách làm transformation mang tư duy software engineering hơn, nhưng vẫn phù hợp với SQL-centric analytics workflow.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. SQL-first transformation framework

dbt cho phép bạn viết transformation chủ yếu bằng SQL. Mỗi model thường là một câu `SELECT`, còn dbt sẽ compile nó thành `view`, `table` hoặc `incremental model` trong warehouse.

### 2. DAG bằng `ref()`

Khi một model tham chiếu model khác bằng `{{ ref('model_name') }}`, dbt tự xây dependency graph. Điều này giúp:

- chạy model theo đúng thứ tự phụ thuộc
- build lineage rõ ràng
- chỉ chạy lại phần bị ảnh hưởng khi cần

### 3. Sources, tests, docs, macros

dbt không chỉ build model. Nó còn cung cấp:

- **sources** để quản lý bảng đầu vào
- **tests** để kiểm tra dữ liệu
- **docs** để document hóa model/column
- **macros** để tái sử dụng logic bằng Jinja

### 4. dbt trong ELT

dbt nằm chủ yếu ở chữ **T** trong ELT. Nó không phải ingestion tool. Nó giả định data đã vào warehouse/lakehouse, rồi dùng SQL để biến raw/staging data thành marts và semantic-ready tables.

## 💻 Cú pháp / Code Examples

```sql
-- models/staging/stg_orders.sql
SELECT
    id AS order_id,
    customer_id,
    status,
    amount AS order_amount
FROM {{ source('raw', 'orders') }}
WHERE status != 'cancelled';
```

```sql
-- models/marts/fct_orders.sql
SELECT
    o.order_id,
    o.order_amount,
    c.customer_name
FROM {{ ref('stg_orders') }} o
JOIN {{ ref('stg_customers') }} c
  ON o.customer_id = c.customer_id;
```

```yaml
version: 2
models:
  - name: stg_orders
    columns:
      - name: order_id
        tests:
          - unique
          - not_null
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng dbt như orchestration engine hoàn chỉnh**: dbt mạnh ở transformation, không thay thế toàn bộ orchestration layer.
- **Model quá to**: một model ôm quá nhiều logic sẽ khó debug và review.
- **Thiếu layer rõ ràng**: không phân biệt staging, intermediate, marts dễ làm project rối rất nhanh.
- **Lạm dụng Jinja**: macro quá phức tạp có thể làm SQL khó đọc hơn thay vì dễ maintain hơn.
- **Không viết tests**: dbt mà không có tests thì mất đi một lợi thế lớn nhất của framework.

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"dbt dag ref source model lineage"`
- `"dbt project structure staging marts intermediate"`
- `"dbt in modern data stack architecture"`
- Nguồn gợi ý: dbt docs, dbt Labs blog

## 🔗 Related Notes

- [[dbt-materialization]] — cách dbt biến model thành object thực tế trong warehouse.
- [[etl-pipelines]] — dbt là một công cụ tiêu biểu cho phần transform trong ELT.
- [[data-validation]] — dbt tests là lớp validation quan trọng trong analytics workflow.
- [[airflow-overview]] — Airflow thường orchestration dbt jobs trong production.

## 🧠 Quiz

**Q1: `ref()` giải quyết bài toán gì trong dbt?**
<details>
<summary>👁️ Xem đáp án</summary>
`ref()` giúp dbt hiểu dependency giữa các models để build DAG, chạy đúng thứ tự và maintain lineage rõ ràng.
</details>

**Q2: Vì sao dbt phù hợp với ELT hơn ETL truyền thống?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì dbt giả định dữ liệu đã ở trong warehouse/lakehouse và đẩy phần transform xuống chính engine đó bằng SQL.
</details>

**Q3: dbt có phải ingestion tool không?**
<details>
<summary>👁️ Xem đáp án</summary>
Không. dbt chủ yếu xử lý transformation, testing, documentation và model lineage sau khi dữ liệu đã được load vào hệ thống đích.
</details>

---
**Tags:** #data-engineering #dbt #elt #transformation #tool #intermediate
