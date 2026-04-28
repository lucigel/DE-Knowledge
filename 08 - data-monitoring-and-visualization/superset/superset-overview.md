# Superset Overview

## ❓ Vấn đề Tool này giải quyết

Data team có thể build warehouse rất tốt, nhưng nếu business users hoặc analysts không có một lớp BI đủ linh hoạt để explore và visualize data, giá trị của toàn bộ pipeline sẽ bị giới hạn. Không phải ai cũng muốn viết SQL trực tiếp trong Trino hay Redshift mỗi lần cần chart mới.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Superset là BI và data exploration tool, thường ngồi trên warehouse/query engines.

### 1. SQL-centric BI

Superset kết nối đến các SQL backends như:

- Trino
- Presto
- PostgreSQL
- Redshift
- ClickHouse

### 2. SQL Lab + dashboards

- **SQL Lab** cho exploratory querying
- **Datasets** để định nghĩa lớp semantic nhẹ
- **Charts/Dashboards** để trình bày kết quả cho người dùng cuối

### 3. Self-service analytics

Superset giúp analysts và business users tự khám phá dữ liệu nhiều hơn mà không phụ thuộc hoàn toàn vào engineering cho mỗi dashboard nhỏ.

## 💻 Code Example

```sql
SELECT order_date, SUM(revenue) AS total_revenue
FROM analytics.fact_orders
GROUP BY order_date
ORDER BY order_date;
```

```text
Dataset: analytics.fact_orders
Metric: sum(revenue)
Dimension: order_date
Visualization: time-series line chart
```

## ⚠️ Gotchas & Common Mistakes

- **Xem Superset như warehouse**: nó chỉ là BI layer.
- **Semantic layer yếu**: nếu datasets/metrics không được định nghĩa rõ, dashboard sẽ rất dễ lệch logic giữa các team.
- **Phân quyền sơ sài**: BI layer rất dễ lộ dữ liệu nhạy cảm nếu không kiểm soát tốt.
- **Query trực tiếp quá nặng**: dashboard có thể rất chậm nếu query backend chưa được tối ưu.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"apache superset architecture sql lab dashboard"`
- `"superset semantic layer datasets metrics"`
- `"superset with trino redshift clickhouse"`
- Nguồn gợi ý: Superset docs

## 🔗 Related Notes

- [[superset-datasets-metrics]] — phần semantic modeling nhẹ trong Superset.
- [[trino-overview]] — Trino là một backend phổ biến cho Superset.
- [[clickhouse-starrocks]] — dashboards latency thấp thường được dựng trên các OLAP engines này.
- [[grafana-overview]] — khác biệt giữa monitoring dashboards và BI dashboards.

## 🧠 Quiz

**Q1: Superset khác Grafana ở use case chính nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Superset thiên về BI và analytics dashboards trên dữ liệu warehouse/query engine. Grafana thiên về monitoring/time-series/observability dashboards.
</details>

**Q2: Vì sao Superset phù hợp cho self-service analytics?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó cho phép users query, tạo charts và dashboards từ data backends mà không cần engineering build một giao diện riêng cho từng nhu cầu phân tích nhỏ.
</details>

**Q3: Nếu backend query quá chậm thì Superset có tự cứu được không?**
<details>
<summary>👁️ Xem đáp án</summary>
Không nhiều. Superset là lớp BI phía trên. Nếu query engine hoặc data model phía dưới chưa tối ưu, dashboard trên Superset vẫn sẽ chậm.
</details>

---
**Tags:** #data-engineering #superset #bi #dashboard #tool #intermediate
