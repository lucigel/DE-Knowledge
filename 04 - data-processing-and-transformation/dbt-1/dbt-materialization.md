---
tags:
  - dbt
  - materialization
  - incremental
  - performance
updated: 2026-04-19
prerequisite:
  - "[[Overview dbt]]"
related:
  - "[[Table Format]]"
  - "[[Partitioning Strategy]]"
  - "[[Data Change Management]]"
---

## Prerequisite
- [[Overview dbt]] — Cần hiểu model, ref(), sources trước khi học materialization

---

## 1. Materialization là gì?

Khi dbt chạy một model (file SQL với `SELECT`), nó cần quyết định: **tạo object gì trong database?** Đây là **materialization**.

Có 4 loại built-in:

| Materialization | Database Object | Query | Lưu data? |
|---|---|---|---|
| `view` | VIEW | Mỗi lần query chạy lại SQL | ❌ Không |
| `table` | TABLE | Tạo lại toàn bộ mỗi lần `dbt run` | ✅ Có |
| `incremental` | TABLE | Chỉ xử lý data mới/thay đổi | ✅ Có (append/merge) |
| `ephemeral` | CTE | Không tạo object, inject vào model khác | ❌ Không |

---

## 2. View — Đơn giản nhất

```sql
-- dbt_project.yml hoặc trong file model
{{ config(materialized='view') }}  -- default nếu không set

SELECT * FROM {{ ref('stg_orders') }}
WHERE status = 'delivered'
```

**Cơ chế:** `CREATE OR REPLACE VIEW delivered_orders AS SELECT ...`

**Khi query `delivered_orders`:** Database chạy lại SQL gốc mỗi lần — không lưu data.

**Dùng khi:**
- Model đơn giản, chạy nhanh
- Data thay đổi liên tục, cần luôn fresh
- Model chỉ là layer clean/rename (staging models)

**Không dùng khi:** Model tốn nhiều compute (aggregation phức tạp trên bảng lớn) — mỗi lần query sẽ tính lại.

---

## 3. Table — Rebuild mỗi lần

```sql
{{ config(materialized='table') }}

SELECT
    date_trunc('month', ordered_at) AS month,
    SUM(order_amount)               AS monthly_revenue
FROM {{ ref('fct_orders') }}
GROUP BY 1
```

**Cơ chế:**
```sql
CREATE TABLE monthly_revenue AS SELECT ...  -- chạy full query
DROP TABLE monthly_revenue_old
ALTER TABLE monthly_revenue RENAME TO monthly_revenue_old  -- swap (atomic)
```

Thực ra dbt dùng cơ chế atomic swap để tránh downtime: tạo bảng mới với suffix `__dbt_tmp`, sau khi xong thì rename.

**Dùng khi:**
- Aggregation tốn compute, cần cache kết quả
- Downstream cần query nhanh (BI dashboard)
- Bảng không quá lớn (rebuild toàn bộ còn reasonable)

**Không dùng khi:** Bảng hàng triệu rows, rebuild mỗi lần mất hàng giờ.

---

## 4. Incremental — Chỉ xử lý data mới

Đây là materialization quan trọng nhất cho Data Engineering thực tế.

### 4.1 Cơ chế cơ bản

```sql
{{ config(materialized='incremental') }}

SELECT
    order_id,
    customer_id,
    ordered_at,
    order_amount
FROM {{ ref('stg_orders') }}

{% if is_incremental() %}
    -- Chỉ lấy rows mới hơn max timestamp đã có trong bảng
    WHERE ordered_at > (SELECT MAX(ordered_at) FROM {{ this }})
{% endif %}
```

`{{ this }}` — là reference đến chính table này trong database.
`is_incremental()` — return `false` khi chạy lần đầu (full refresh), `true` khi bảng đã tồn tại.

**Lần đầu chạy (`dbt run`):**
- `is_incremental()` = false → query không có WHERE → lấy toàn bộ data
- Tạo bảng mới

**Lần sau (`dbt run`):**
- `is_incremental()` = true → chỉ lấy rows có `ordered_at` > max của bảng hiện tại
- Append rows mới vào bảng

### 4.2 Incremental Strategies

Không phải lúc nào cũng chỉ append — đôi khi data cũ cũng thay đổi (UPDATE). Dbt hỗ trợ nhiều strategies:

**`append` (default):** Chỉ chèn thêm rows mới, không update gì.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='append'
) }}
```

Dùng khi: data immutable (event logs, transactions không bao giờ thay đổi).

**`merge` (upsert):** Insert rows mới, update rows đã tồn tại theo `unique_key`.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='order_id'
) }}

SELECT order_id, status, updated_at
FROM {{ ref('stg_orders') }}

{% if is_incremental() %}
WHERE updated_at > (SELECT MAX(updated_at) FROM {{ this }})
{% endif %}
```

**Cơ chế:**
```sql
MERGE INTO orders AS target
USING (SELECT ...) AS source
ON target.order_id = source.order_id
WHEN MATCHED THEN UPDATE SET status = source.status, ...
WHEN NOT MATCHED THEN INSERT ...
```

Dùng khi: status của order thay đổi (pending → shipped → delivered) — cần update row cũ.

**`delete+insert` (BigQuery, Spark):** Xóa rows match unique_key, insert lại. Tương đương merge nhưng atomic hơn trên một số platforms.

**`insert_overwrite` (Spark/Hive):** Overwrite toàn bộ partitions bị ảnh hưởng thay vì merge từng row.

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='insert_overwrite',
    partition_by={'field': 'ordered_at', 'data_type': 'date'}
) }}
```

---

## 5. Ephemeral — CTE ẩn

```sql
-- models/staging/stg_filtered_orders.sql
{{ config(materialized='ephemeral') }}

SELECT * FROM {{ ref('stg_orders') }}
WHERE amount > 0
```

```sql
-- models/marts/fct_orders.sql
SELECT o.*, c.name
FROM {{ ref('stg_filtered_orders') }} o   -- không phải table/view
JOIN {{ ref('stg_customers') }} c ON o.customer_id = c.id
```

**Cơ chế:** dbt inject `stg_filtered_orders` như một CTE vào `fct_orders`:

```sql
-- SQL thực tế được generate
WITH stg_filtered_orders AS (
    SELECT * FROM stg_orders WHERE amount > 0
)
SELECT o.*, c.name
FROM stg_filtered_orders o
JOIN stg_customers c ON o.customer_id = c.id
```

**Dùng khi:**
- Model trung gian không cần lưu riêng
- Giảm số lượng objects trong database
- Logic đơn giản, reuse trong vài model

---

## 6. Full Refresh — Reset incremental

```bash
# Force rebuild toàn bộ bảng incremental từ đầu
dbt run --full-refresh --select fct_orders
```

Dùng khi:
- Logic model thay đổi (thêm column mới)
- Phát hiện data bị corruption
- Lần đầu setup trên environment mới

---

## 7. Chọn Materialization như thế nào?

```
Model có aggregation nặng?
  ├── Không → dùng VIEW (luôn fresh, ít tốn storage)
  └── Có → Data thay đổi nhanh và cần fresh?
            ├── Không (dashboard, report) → TABLE
            └── Có → Bảng lớn, rebuild chậm?
                      ├── Không → TABLE
                      └── Có → INCREMENTAL
                                  ├── Data immutable? → append
                                  ├── Data có UPDATE? → merge (unique_key)
                                  └── Partition-based? → insert_overwrite
```

---

## Câu hỏi ôn tập

1. Giải thích sự khác nhau giữa `view` và `table` materialization. Khi nào `view` tốt hơn `table`?
2. `is_incremental()` trả về giá trị gì trong lần `dbt run` đầu tiên? Lần thứ hai?
3. Sự khác nhau giữa `append` và `merge` incremental strategy? Cho ví dụ use case cụ thể.
4. `ephemeral` model khác `view` ở điểm gì? Nó được xử lý như thế nào khi model khác `ref()` nó?
5. Khi nào cần chạy `dbt run --full-refresh`? Tại sao không nên chạy full-refresh thường xuyên?

---

## Related Topics

Prerequisite:
- [[Overview dbt]] — Models, ref(), sources, tests

Liên quan:
- [[Table Format]] — Khi dbt ghi ra Delta Lake / Iceberg, `merge` strategy dùng MERGE INTO của table format
- [[Partitioning Strategy]] — `insert_overwrite` strategy cần hiểu partition để tránh overwrite nhầm partition
- [[Data Change Management]] — Incremental merge strategy là cách apply CDC events vào dbt models
