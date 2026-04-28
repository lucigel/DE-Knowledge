---
tags:
  - dbt
  - transformation
  - elt
  - data-modeling
updated: 2026-04-19
prerequisite:
  - "[[SQL Fundamentals]]"
  - "[[Advanced SQL Technique]]"
related:
  - "[[DBT Materialization]]"
  - "[[Table Format]]"
  - "[[Partitioning Strategy]]"
---

## Prerequisite
- [[SQL Fundamentals]] + [[Advanced SQL Technique]] — dbt models là SQL, cần viết SQL tốt trước

---

## 1. dbt là gì và tại sao cần nó?

dbt (**d**ata **b**uild **t**ool) là công cụ cho tầng **Transformation** trong pipeline ELT:

```
Extract  →  Load  →  Transform
   ↑           ↑          ↑
(Kafka,    (Data Lake,   (dbt!)
Debezium)   Snowflake)
```

Trước dbt, transformation thường được viết bằng stored procedures, Python scripts, hay SQL scripts chạy trực tiếp. Vấn đề:
- Không có dependency management (chạy sai thứ tự → lỗi)
- Không có testing — không biết data có đúng không
- Không có documentation
- Không có version control tốt (SQL không có import/reference)

**dbt giải quyết bằng cách:** biến mỗi transformation thành một **model** (file SQL), tự động track dependencies giữa các models, chạy đúng thứ tự, và cho phép test + document data.

---

## 2. Model — Đơn vị cơ bản của dbt

Một **model** trong dbt là một file `.sql` chứa một câu `SELECT`. dbt sẽ tự động tạo table hoặc view từ câu SELECT đó.

```
models/
├── staging/
│   ├── stg_orders.sql
│   └── stg_customers.sql
├── marts/
│   ├── fct_orders.sql
│   └── dim_customers.sql
```

**Ví dụ `stg_orders.sql`:**

```sql
-- models/staging/stg_orders.sql
SELECT
    id          AS order_id,
    customer_id,
    status,
    amount      AS order_amount,
    created_at  AS ordered_at
FROM {{ source('raw', 'orders') }}    -- ref đến raw table
WHERE status != 'cancelled'
```

**Ví dụ `fct_orders.sql` — dùng `ref()` để depend vào models khác:**

```sql
-- models/marts/fct_orders.sql
SELECT
    o.order_id,
    o.ordered_at,
    o.order_amount,
    c.customer_name,
    c.country
FROM {{ ref('stg_orders') }} o           -- reference model stg_orders
JOIN {{ ref('stg_customers') }} c        -- reference model stg_customers
    ON o.customer_id = c.customer_id
```

`{{ ref('stg_orders') }}` làm hai việc:
1. Resolve thành tên table/view đúng trong database
2. **Khai báo dependency** — dbt biết phải chạy `stg_orders` trước `fct_orders`

---

## 3. Dependency Graph — DAG tự động

dbt parse tất cả `ref()` trong models và xây dựng **DAG** (Directed Acyclic Graph):

```
raw.orders ──────────────────┐
                              ↓
raw.customers → stg_customers → fct_orders → rpt_monthly_revenue
                              ↑
raw.orders → stg_orders ─────┘
```

Khi chạy `dbt run`:
1. dbt build DAG từ tất cả `ref()`
2. Chạy topological sort — models không có dependency chạy trước
3. Chạy song song những models không phụ thuộc nhau
4. Đảm bảo model nào depend vào model nào đó → chạy sau

**Chỉ chạy một phần:**
```bash
dbt run --select fct_orders+     # fct_orders và tất cả downstream
dbt run --select +fct_orders     # fct_orders và tất cả upstream
dbt run --select stg_*           # tất cả models bắt đầu bằng stg_
```

---

## 4. Sources — Khai báo raw data

`source()` khai báo các bảng raw (không do dbt tạo ra — là output của pipeline Load):

```yaml
# models/sources.yml
version: 2
sources:
  - name: raw
    schema: raw_data
    tables:
      - name: orders
        loaded_at_field: _loaded_at      # dbt dùng để check freshness
        freshness:
          warn_after: {count: 1, period: hour}
          error_after: {count: 6, period: hour}
      - name: customers
```

```bash
dbt source freshness   # check các source có data mới không
```

Nếu raw data cũ hơn ngưỡng → warning hoặc error. Hữu ích để detect pipeline upstream bị lỗi.

---

## 5. Tests — Tự động validate data quality

dbt có built-in tests chạy trên columns:

```yaml
# models/schema.yml
version: 2
models:
  - name: stg_orders
    columns:
      - name: order_id
        tests:
          - unique           # không duplicate
          - not_null         # không null
      - name: status
        tests:
          - accepted_values:
              values: ['pending', 'shipped', 'delivered']
      - name: customer_id
        tests:
          - relationships:
              to: ref('stg_customers')
              field: customer_id    # referential integrity
```

```bash
dbt test                 # chạy tất cả tests
dbt test --select stg_orders  # chỉ test một model
```

Nếu test fail → dbt báo lỗi, không deploy model bị lỗi vào production.

**Custom tests:** Bạn có thể viết test bằng SQL:

```sql
-- tests/assert_orders_positive_amount.sql
SELECT order_id
FROM {{ ref('stg_orders') }}
WHERE order_amount <= 0   -- nếu query này trả về rows → test fail
```

---

## 6. Cấu trúc dbt Project trong thực tế

```
my_dbt_project/
├── dbt_project.yml          # config: project name, profiles, materializations mặc định
├── profiles.yml             # connection credentials (không commit lên git)
├── models/
│   ├── staging/             # Lớp 1: clean raw data, rename columns, cast types
│   │   ├── stg_orders.sql
│   │   └── stg_customers.sql
│   ├── intermediate/        # Lớp 2: business logic phức tạp (optional)
│   │   └── int_order_enriched.sql
│   └── marts/               # Lớp 3: final tables cho analytics / BI tools
│       ├── fct_orders.sql
│       └── dim_customers.sql
├── tests/                   # Custom SQL tests
├── macros/                  # Jinja macros (reusable SQL snippets)
├── snapshots/               # SCD Type 2 (xem bên dưới)
└── seeds/                   # CSV files nhỏ để load vào DB (lookup tables)
```

**Convention đặt tên:**
- `stg_` prefix → staging model (1-1 với raw table, chỉ clean)
- `int_` prefix → intermediate (business logic)
- `fct_` prefix → fact table
- `dim_` prefix → dimension table

---

## 7. Snapshots — SCD Type 2 tự động

dbt `snapshot` tự động implement SCD Type 2 — track lịch sử thay đổi:

```sql
-- snapshots/customers_snapshot.sql
{% snapshot customers_snapshot %}
    {{
        config(
            target_schema='snapshots',
            unique_key='customer_id',
            strategy='timestamp',
            updated_at='updated_at'
        )
    }}
    SELECT * FROM {{ source('raw', 'customers') }}
{% endsnapshot %}
```

Khi chạy `dbt snapshot`, dbt tự động thêm `dbt_valid_from`, `dbt_valid_to`, `dbt_scd_id` columns và quản lý lịch sử thay đổi.

---

## Câu hỏi ôn tập

1. dbt giải quyết vấn đề gì mà SQL scripts thông thường không làm được?
2. `ref()` trong dbt làm gì? Tại sao cần dùng `ref()` thay vì hard-code tên table?
3. Sự khác nhau giữa `source()` và `ref()`?
4. Nếu `fct_orders` depend vào `stg_orders` và `stg_customers`, dbt chạy theo thứ tự nào?
5. Bốn loại materialization trong dbt là gì? Khi nào chọn `incremental` thay vì `table`? (Gợi ý: [[DBT Materialization]])

---

## Related Topics

Prerequisite:
- [[SQL Fundamentals]] — Models là SQL SELECT, cần SQL tốt
- [[Advanced SQL Technique]] — CTE, Window Functions thường dùng trong dbt models

Liên quan:
- [[DBT Materialization]] — Cách dbt tạo table/view/incremental từ model SQL, chiến lược incremental
- [[Table Format]] — dbt có thể ghi ra Delta Lake / Iceberg tables thông qua adapters
- [[Partitioning Strategy]] — Models lớn thường cần partition, dbt incremental + partition key
