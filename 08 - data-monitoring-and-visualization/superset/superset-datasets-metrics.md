# Superset Datasets & Metrics

## ❓ Vấn đề Tool này giải quyết

Nếu mỗi chart trong Superset tự viết logic metric riêng, rất nhanh sẽ xuất hiện tình trạng:

- cùng một KPI nhưng mỗi dashboard tính khác nhau
- analyst lặp lại cùng logic SQL ở nhiều nơi
- khó kiểm soát định nghĩa metric chuẩn

Cần một lớp semantic nhẹ để tái sử dụng dataset và metric definitions.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Superset giải quyết việc này qua **datasets**, **metrics** và **calculated columns**.

### 1. Dataset

Dataset là abstraction để Superset biết chart nên query từ nguồn nào. Nó có thể là table vật lý hoặc virtual dataset từ một SQL query.

### 2. Metrics

Metrics là các phép tổng hợp được định nghĩa sẵn, ví dụ:

- `SUM(revenue)`
- `COUNT(DISTINCT user_id)`
- `AVG(order_value)`

### 3. Calculated columns

Cho phép định nghĩa biểu thức ở cấp column để tái sử dụng trong charts.

### 4. RLS và governance

Superset cũng có row-level security và dataset permissions để hạn chế dữ liệu người dùng được xem.

## 💻 Code Example

```sql
-- Virtual dataset query
SELECT
    order_date,
    region,
    revenue,
    customer_id
FROM analytics.fact_orders
WHERE status = 'completed'
```

```text
Metric: total_revenue = SUM(revenue)
Metric: unique_customers = COUNT(DISTINCT customer_id)
Calculated column: revenue_bucket = CASE WHEN revenue > 1000 THEN 'high' ELSE 'normal' END
```

## ⚠️ Gotchas & Common Mistakes

- **Metric definitions trùng lặp**: dashboard logic rất dễ drift.
- **Virtual datasets quá nặng**: query backend sẽ chậm nếu dataset SQL quá phức tạp.
- **Không governance metrics**: ai cũng tạo metric riêng làm semantic layer rối loạn.
- **Thiếu security controls**: BI layer có thể lộ dữ liệu ngoài phạm vi cần thiết.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"superset datasets metrics semantic layer"`
- `"superset virtual dataset architecture"`
- `"superset row level security"`
- Nguồn gợi ý: Superset docs

## 🔗 Related Notes

- [[superset-overview]] — bức tranh tổng thể về Superset trước khi đi vào dataset/metric modeling.
- [[dbt-overview]] — dbt models thường là nguồn dataset rất tốt cho Superset.
- [[data-validation]] — semantic layer chỉ đáng tin nếu upstream data quality tốt.
- [[trino-overview]] — Trino là backend phổ biến cho Superset datasets.

## 🧠 Quiz

**Q1: Vì sao datasets và metrics quan trọng trong Superset?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì chúng tạo một lớp semantic tái sử dụng, giúp nhiều dashboards dùng cùng định nghĩa metric thay vì mỗi nơi tự viết lại logic riêng.
</details>

**Q2: Virtual dataset mạnh ở điểm nào nhưng cũng nguy hiểm ở đâu?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó rất linh hoạt vì cho phép dựng dataset từ SQL tùy ý, nhưng nếu query quá nặng hoặc logic bị copy/paste bừa bãi, hiệu năng và governance sẽ xuống rất nhanh.
</details>

**Q3: Vì sao BI layer vẫn cần governance?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì dashboard và datasets có thể lộ dữ liệu sai người, dùng metric không chuẩn, hoặc tạo ra nhiều định nghĩa KPI mâu thuẫn nếu không có kiểm soát.
</details>

---
**Tags:** #data-engineering #superset #metrics #semantic-layer #tool #intermediate
