# Serving Layer Design for Analytics

## ❓ Vấn đề

Nhiều data platform làm tốt ingestion/transform nhưng serving layer kém, dẫn đến:

- dashboard chậm
- KPI không nhất quán giữa teams
- query costs tăng cao

## 💡 Giải pháp & Tư duy

Serving layer là nơi tối ưu cho consumption, không phải nơi "để nguyên raw rồi query mọi thứ".

Thiết kế serving layer cần cân bằng:

- latency
- freshness
- cost
- semantic consistency

## 🔧 Công cụ / Khái niệm ra đời

- **Mart models** theo domain/business use case
- **Pre-aggregation/materialization** cho queries phổ biến
- **Semantic consistency layer** (metrics definitions rõ ràng)
- **Serving tables theo access pattern**

## 📌 Key Concepts

- **Raw/Silver/Gold separation**: serving nên bám vào curated layers
- **KPI contracts**: một metric cần một định nghĩa dùng chung
- **Workload isolation**: BI workloads không nên làm nghẽn ingestion/processing workloads
- **Cost-aware serving**: tối ưu scan bytes và query concurrency

## 💻 Code Example

```sql
CREATE TABLE mart.daily_kpi AS
SELECT
  order_date,
  SUM(revenue) AS total_revenue,
  COUNT(DISTINCT customer_id) AS active_customers
FROM gold.fact_orders
GROUP BY order_date;
```

```sql
-- BI query hits serving table, not raw events
SELECT *
FROM mart.daily_kpi
WHERE order_date >= CURRENT_DATE - INTERVAL '30 days';
```

## 🔗 Related Notes

- [[superset-overview]] — BI consumption layer.
- [[presto-query-optimization]] — query serving performance mindset.
- [[dbt-materialization]] — materialization strategy cho serving models.

## 🧠 Quiz

**Q1: Vì sao không nên cho BI query trực tiếp raw event tables?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì raw tables thường rất lớn và chưa được semantic hóa. Query trực tiếp dễ chậm, tốn chi phí và tạo KPI không nhất quán.
</details>

---
**Tags:** #data-engineering #system-design #serving-layer #analytics #concept #intermediate
