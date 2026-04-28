---
tags:
  - superset
  - datasets
  - metrics
  - bi
updated: 2026-04-19
prerequisite:
  - "[[Overview Superset]]"
  - "[[SQL Fundamentals]]"
  - "[[Advanced SQL Technique]]"
related:
  - "[[Overview dbt]]"
  - "[[Overview Trino]]"
---

## Prerequisite
- [[Overview Superset]] — Architecture, flow cơ bản
- [[SQL Fundamentals]] — Datasets dùng SQL

---

## 1. Physical Dataset vs Virtual Dataset

**Physical Dataset** — trỏ trực tiếp đến bảng trong database:

```
Data → Tables → [chọn schema] → [chọn table] → Create Dataset
```

Mọi metrics và calculations dựa trên columns của bảng đó.

**Virtual Dataset** — custom SQL query làm nguồn:

```sql
-- Virtual Dataset SQL:
SELECT
    o.order_id,
    o.ordered_at,
    o.order_amount,
    c.customer_name,
    c.city,
    c.tier,
    CASE
        WHEN o.order_amount < 500000  THEN 'small'
        WHEN o.order_amount < 2000000 THEN 'medium'
        ELSE 'large'
    END AS order_size
FROM analytics.fct_orders o
JOIN analytics.dim_customers c ON o.customer_id = c.customer_id
WHERE o.ordered_at >= CURRENT_DATE - INTERVAL '90 days'
```

**Khi dùng Virtual Dataset:**
- Cần JOIN nhiều bảng trước khi visualize
- Cần pre-filter (chỉ 90 ngày gần nhất)
- Bảng trong warehouse không có sẵn columns cần thiết
- Tạo aggregation phức tạp làm source

---

## 2. Metrics — Định nghĩa Business Logic tập trung

Metrics trong Superset là **aggregate expressions** được định nghĩa một lần, dùng lại ở nhiều charts:

```
Dataset → Edit → Metrics tab → Add Metric

Metric 1:
  Name: total_revenue
  Expression: SUM(order_amount)
  Description: Tổng doanh thu
  D3 Format: $,.0f           # format: $1,234,567

Metric 2:
  Name: avg_order_value
  Expression: AVG(order_amount)
  D3 Format: $,.0f

Metric 3:
  Name: order_count
  Expression: COUNT(DISTINCT order_id)
  D3 Format: ,.0f

Metric 4:
  Name: conversion_rate
  Expression: |
    CAST(COUNT(DISTINCT CASE WHEN status = 'completed' THEN order_id END) AS FLOAT)
    / NULLIF(COUNT(DISTINCT order_id), 0) * 100
  D3 Format: .1f%

Metric 5 — Certified:
  Name: gmv_30d
  Expression: SUM(CASE WHEN ordered_at >= CURRENT_DATE - 30 THEN order_amount ELSE 0 END)
  Certified: true           # badge hiển thị "certified metric"
  Certification Details: "Approved by Data team. Source: fct_orders"
```

**Lợi ích:** Analyst chọn `total_revenue` từ dropdown thay vì tự viết `SUM(order_amount)` — đảm bảo consistent business definition.

---

## 3. Calculated Columns

Columns được tính từ existing columns, available trong GROUP BY và filters:

```
Dataset → Edit → Calculated Columns tab

Column 1:
  Name: order_month
  Expression: DATE_TRUNC('month', ordered_at)
  Type: TEMPORAL

Column 2:
  Name: order_size_category
  Expression: |
    CASE
      WHEN order_amount < 500000  THEN 'Small (<500K)'
      WHEN order_amount < 2000000 THEN 'Medium (500K-2M)'
      ELSE 'Large (>2M)'
    END
  Type: VARCHAR

Column 3:
  Name: days_since_order
  Expression: DATEDIFF(CURRENT_DATE, DATE(ordered_at))
  Type: INTEGER
```

---

## 4. Row Level Security (RLS) — Chi tiết

RLS tự động thêm WHERE clause vào mọi query trên dataset:

```
Security → Row Level Security → Add Rule

Rule 1: Region Filter
  Name: region_filter
  Filter Clause: region = '{{ current_username() }}'
  # {{ current_username() }} → Superset username của người đang login
  # Nếu username = "hanoi-analyst" → WHERE region = 'hanoi-analyst'
  Roles: [Regional Analysts]     # áp dụng cho role này

Rule 2: Date Range Limit
  Filter Clause: ordered_at >= CURRENT_DATE - INTERVAL '365 days'
  Roles: [Free Tier Users]

Rule 3: Exclude Sensitive Data
  Filter Clause: data_classification != 'PII'
  Roles: [External Partners]
```

**Jinja template trong RLS:**
```sql
-- User attribute từ LDAP/OAuth
city = '{{ current_user_attribute("city") }}'

-- Role-based
{% if current_user_roles() | contains("admin") %}
1=1    -- admins thấy tất cả
{% else %}
department = '{{ current_user_attribute("department") }}'
{% endif %}
```

---

## 5. Chart Types và Config

### Bar Chart — Revenue by category
```
Chart Type: Bar Chart
Dataset: virtual_orders

X-axis: order_size_category
Metrics: total_revenue, order_count
Series: (none) hoặc city để stack

Filters: order_month = last 3 months

Sorting: By total_revenue DESC
```

### Time Series — Trend
```
Chart Type: Time-series Line Chart
Dataset: physical fct_orders

X-axis: ordered_at (MONTH granularity)
Metrics: total_revenue, order_count
Series: customer_tier (tạo multiple lines)

Rolling Window: 3 MONTH (moving average)
```

### Big Number with Trendline
```
Chart Type: Big Number with Trendline
Dataset: fct_orders

Metric: total_revenue
Subheader: vs previous period
Time Column: ordered_at
Time Range Filter: Last 30 days
Compare Lag: 30
Compare Suffix: vs last month
```

### Pivot Table
```
Chart Type: Pivot Table
Rows: city
Columns: order_size_category
Metrics: total_revenue, order_count
Aggregation Function: SUM

Conditional Formatting: 
  Color scale on total_revenue (red → green)
```

---

## 6. SQL Lab — Advanced Usage

```sql
-- Tạo exploratory analysis
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', ordered_at) AS month,
        customer_tier,
        SUM(order_amount) AS revenue,
        COUNT(DISTINCT customer_id) AS unique_buyers,
        SUM(order_amount) / COUNT(DISTINCT customer_id) AS ltv
    FROM analytics.fct_orders
    WHERE ordered_at >= '2026-01-01'
    GROUP BY 1, 2
),
ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY month ORDER BY revenue DESC) AS rank
    FROM monthly_revenue
)
SELECT * FROM ranked WHERE rank <= 3
```

**SQL Lab features:**
- **Estimate query cost** trước khi chạy (Trino/Presto)
- **Save query** → reuse sau
- **Create Chart** từ kết quả → tự động tạo virtual dataset
- **Download** CSV / Excel

---

## 7. Dashboard Design Patterns

**Business KPI Dashboard:**
```
Row 1: Key Metrics (Big Numbers)
  GMV Today | Orders Today | Conversion Rate | Active Users

Row 2: Trends (Time Series)
  Revenue Last 90 Days | Order Volume Last 90 Days

Row 3: Breakdowns (Bar Charts)
  Revenue by Category | Revenue by City

Row 4: Detail (Tables)
  Top 20 Products | Recent Large Orders
```

**Cross-filters (Superset 2.0+):**
Click vào "Electronics" trong bar chart → tất cả charts trong dashboard tự filter theo category = Electronics.

---

## Câu hỏi ôn tập

1. Khi nào dùng Virtual Dataset thay vì Physical Dataset? Nhược điểm của Virtual Dataset?
2. Tại sao nên định nghĩa Metrics trong Dataset thay vì viết expression trong từng chart?
3. RLS hoạt động như thế nào? Tại sao an toàn hơn tạo view riêng cho mỗi user?
4. Certified metric trong Superset là gì? Tại sao quan trọng cho data governance?
5. Cross-filter trong Superset dashboard là gì? Cần config gì để enable?

---

## Related Topics

Prerequisite:
- [[Overview Superset]] — Flow cơ bản
- [[SQL Fundamentals]] + [[Advanced SQL Technique]] — Virtual dataset và SQL Lab dùng SQL

Liên quan:
- [[Overview dbt]] — dbt tạo mart tables, Superset đọc từ đó; dbt Semantic Layer có thể push metrics vào Superset
- [[Overview Trino]] / [[Overview Presto]] — Superset connect qua JDBC để query Data Lake
