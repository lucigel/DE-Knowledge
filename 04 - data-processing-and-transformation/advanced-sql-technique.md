# Advanced SQL Technique

## ❓ Vấn đề

Sau khi nắm `SELECT`, `JOIN`, `GROUP BY`, nhiều bài toán thực tế vẫn chưa giải đẹp bằng SQL cơ bản. Ví dụ:

- xếp hạng nhân viên theo phòng ban mà vẫn giữ từng row chi tiết
- tính rolling average hoặc cumulative sum
- duyệt cây tổ chức hay hierarchy
- tách logic query phức tạp thành các bước dễ đọc hơn

Nếu chỉ dùng SQL cơ bản, query thường dài, lặp logic, khó maintain và có thể chậm.

## 💡 Giải pháp & Tư duy

Các kỹ thuật SQL nâng cao giúp bạn mô tả bài toán gần hơn với tư duy phân tích thực tế:

- **CTE** để tách query thành các bước rõ ràng
- **Recursive CTE** để xử lý hierarchy/graph đơn giản
- **Window Functions** để tính toán trên tập hàng liên quan mà không làm mất chi tiết row
- **Subquery** để biểu diễn logic lồng nhau khi cần

Tư duy quan trọng là: dùng advanced SQL để làm query **rõ nghĩa hơn**, không phải để phô diễn cú pháp.

## 🔧 Công cụ / Khái niệm ra đời

### 1. CTE

`WITH ... AS (...)` cho phép đặt tên cho một kết quả trung gian. Nó giúp query dễ đọc, dễ debug và ít lặp code hơn.

### 2. Recursive CTE

Dùng cho cây phân cấp như org chart, category tree, dependency chain.

### 3. Window Functions

Cho phép tính aggregate trên một tập hàng liên quan nhưng vẫn giữ nguyên từng row gốc. Đây là điểm khác rất lớn so với `GROUP BY`.

### 4. Subquery

Subquery có thể rất hữu ích, nhưng correlated subquery thường đắt nếu engine phải chạy lặp lại theo từng row outer query.

## 📌 Key Concepts

- **Window Function != GROUP BY**: window giữ nguyên số dòng, còn `GROUP BY` thường làm giảm số dòng.
- **CTE tốt cho readability**, nhưng không phải lúc nào cũng miễn phí về hiệu năng trên mọi engine.
- **Recursive CTE** nên có điều kiện dừng rõ ràng để tránh vòng lặp logic.
- **Correlated Subquery** cần cẩn thận vì có thể làm query thành dạng nested evaluation rất nặng.
- **Advanced SQL thường là cầu nối** giữa SQL cơ bản và các engine mạnh hơn như dbt, Spark SQL, Trino, Flink SQL.

## 💻 Code Example

```sql
-- Window function: rank within each department
SELECT
    employee_id,
    department_id,
    salary,
    RANK() OVER (
        PARTITION BY department_id
        ORDER BY salary DESC
    ) AS rank_in_dept
FROM employees;
```

```sql
-- Rolling 7-day revenue
SELECT
    order_date,
    revenue,
    SUM(revenue) OVER (
        ORDER BY order_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS rolling_7_day_revenue
FROM daily_sales;
```

```sql
-- Recursive CTE for organization chart
WITH RECURSIVE org_chart AS (
    SELECT id, name, manager_id, 1 AS level
    FROM employees
    WHERE manager_id IS NULL

    UNION ALL

    SELECT e.id, e.name, e.manager_id, o.level + 1
    FROM employees e
    JOIN org_chart o ON e.manager_id = o.id
)
SELECT * FROM org_chart;
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"sql window function partition by order by diagram"`
- `"recursive cte hierarchy traversal"`
- `"group by vs window function comparison"`
- Nguồn gợi ý: PostgreSQL docs, Mode SQL tutorials

## 🔗 Related Notes

- [[sql-fundamentals]] — nền tảng execution model trước khi học kỹ thuật nâng cao.
- [[indexes-and-indexing-strategy]] — correlated subquery và sort/window thường chịu ảnh hưởng mạnh từ index.
- [[dbt-overview]] — dbt model SQL thường tận dụng CTE và window functions rất nhiều.
- [[trino-overview]] — các distributed SQL engines vẫn dựa trên các pattern SQL này.

## 🧠 Quiz

**Q1: Vì sao window function khác `GROUP BY` về mặt kết quả trả về?**
<details>
<summary>👁️ Xem đáp án</summary>
Window function giữ nguyên từng row gốc và gắn thêm giá trị tính toán vào mỗi row. `GROUP BY` gom nhiều rows thành một nhóm và thường làm giảm số dòng trả về.
</details>

**Q2: Khi nào recursive CTE hữu ích?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi dữ liệu có cấu trúc phân cấp như cây phòng ban, category tree, dependency chain hoặc graph đơn giản có thể mô tả bằng truy hồi.
</details>

**Q3: Vì sao correlated subquery thường bị xem là nguy hiểm về hiệu năng?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì outer query có thể khiến subquery bị evaluate lặp lại nhiều lần, làm chi phí tăng rất mạnh nếu engine không rewrite hoặc optimize tốt.
</details>

---
**Tags:** #data-engineering #sql #advanced-sql #concept #intermediate
