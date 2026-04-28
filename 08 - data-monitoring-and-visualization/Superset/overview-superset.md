---
tags:
  - superset
  - bi
  - visualization
  - analytics
updated: 2026-04-19
prerequisite:
  - "[[SQL Fundamentals]]"
related:
  - "[[Overview Grafana]]"
  - "[[Overview dbt]]"
  - "[[Overview Trino]]"
  - "[[Overview Presto]]"
---

## Prerequisite
- [[SQL Fundamentals]] — Superset dataset dùng SQL, cần SQL tốt để tạo metrics

---

## 1. Apache Superset là gì?

Apache Superset là **open-source BI (Business Intelligence) tool** — cho phép business analysts và data engineers tạo charts, dashboards từ data trong databases/warehouses mà không cần code.

**Vị trí trong data stack:**
```
Raw Data (S3/HDFS)
    ↓ Transform (dbt)
Analytics Tables (Warehouse/Data Lake)
    ↓ Query (Trino/Presto/Spark)
Apache Superset (Dashboards)
    ↓
Business Users (Analysts, Managers)
```

**Khác Grafana:**
- **Grafana** → tập trung vào time-series metrics, monitoring, infrastructure
- **Superset** → tập trung vào business analytics, SQL-based reports, BI use cases

---

## 2. Kiến trúc — Databases và Datasets

**Database Connection → Dataset → Chart → Dashboard**

```
Step 1: Kết nối Database
Database → + Database → chọn type:
  - Trino / Presto
  - PostgreSQL
  - Snowflake, BigQuery, Redshift
  - Hive
  - MySQL
  - SQLite (demo)

Step 2: Tạo Dataset (logical table/view)
Dataset = một bảng hoặc một SQL query làm nguồn cho charts.
  - Physical table: trỏ đến bảng trong database
  - Virtual dataset: custom SQL SELECT

Step 3: Tạo Charts từ Dataset

Step 4: Compose Dashboard từ Charts
```

---

## 3. Charts — Các loại visualization

Superset có 40+ chart types:

**Time-series:** Line Chart, Area Chart, Bar Chart (over time)
- Dùng cho: revenue theo ngày/tháng, user growth, pipeline throughput

**Comparison:** Bar Chart, Pie Chart, Treemap
- Dùng cho: revenue theo category, thị phần, phân bổ resource

**Metrics:** Big Number, Gauge
- Dùng cho: KPIs (total revenue, active users, error rate)

**Geospatial:** Map (nếu có lat/lng data)

**Distribution:** Histogram, Box Plot

**Table:** DataTable với sorting, filtering, conditional formatting

---

## 4. SQL Lab — Ad-hoc Query

Superset có **SQL Lab** — IDE nhỏ để viết và chạy SQL trực tiếp:

```sql
-- SQL Lab: exploratory query
SELECT
    DATE_TRUNC('month', ordered_at) AS month,
    category,
    SUM(amount) AS revenue,
    COUNT(DISTINCT customer_id) AS unique_buyers
FROM analytics.fct_orders
WHERE ordered_at >= CURRENT_DATE - INTERVAL '6 months'
GROUP BY 1, 2
ORDER BY 1 DESC, 3 DESC;
```

Kết quả có thể:
- Export CSV
- **Explore** → tự động tạo chart từ kết quả
- **Save** → thành dataset để dùng sau

---

## 5. Metrics và Columns — Tái sử dụng business logic

Trong Dataset config, có thể định nghĩa **metrics** để tái sử dụng:

```
Dataset: fct_orders
Metrics:
  - Total Revenue:   SUM(amount)
  - Average Order:   AVG(amount)
  - Order Count:     COUNT(DISTINCT order_id)
  - Buyer Count:     COUNT(DISTINCT customer_id)

Calculated Columns:
  - Order Size:      CASE WHEN amount < 500000 THEN 'small'
                          WHEN amount < 2000000 THEN 'medium'
                          ELSE 'large' END
```

Khi tạo chart, analysts chọn metrics từ dropdown — không cần viết SQL lại.

---

## 6. Row Level Security — Phân quyền data

Superset có **Row Level Security (RLS)** — filter data theo user/role:

```python
# Analyst A chỉ thấy data của region họ quản lý
Rule: region = '{{current_username()}}'

# Hoặc theo role:
Rule for role "North Vietnam": region = 'north'
Rule for role "South Vietnam": region = 'south'
```

Tất cả charts dùng dataset này tự động áp filter — analyst không thể bypass.

---

## 7. Superset + dbt — Kết hợp tốt

Superset đọc từ cùng data warehouse mà dbt ghi ra. Workflow phổ biến:

```
1. Data Engineer: dbt models → analytics.fct_orders, analytics.dim_customers
2. Data Engineer: Tạo Superset Dataset trỏ đến các mart tables
3. Data Analyst: Tạo charts và dashboards trong Superset
4. Business Users: Xem dashboards, filter, export
```

Superset có **dbt integration** (dbt Semantic Layer) — metrics định nghĩa trong dbt có thể expose vào Superset tự động.

---

## Câu hỏi ôn tập

1. Superset khác Grafana ở điểm gì? Khi nào nên dùng Superset, khi nào dùng Grafana?
2. Sự khác nhau giữa Physical Dataset và Virtual Dataset? Khi nào dùng Virtual Dataset?
3. Metrics trong Superset Dataset khác gì so với viết aggregate function trực tiếp trong chart?
4. Row Level Security trong Superset hoạt động như thế nào? Tại sao cần RLS thay vì tạo view riêng cho mỗi user?
5. SQL Lab trong Superset dùng để làm gì? Khác gì với tạo chart thông thường?

---

## Related Topics

Prerequisite:
- [[SQL Fundamentals]] — Dataset và SQL Lab dùng SQL

Liên quan:
- [[Overview Grafana]] — Monitoring/infrastructure BI, so sánh với Superset
- [[Overview dbt]] — dbt tạo mart tables, Superset visualize chúng
- [[Overview Trino]] / [[Overview Presto]] — Query engines mà Superset kết nối để query Data Lake
