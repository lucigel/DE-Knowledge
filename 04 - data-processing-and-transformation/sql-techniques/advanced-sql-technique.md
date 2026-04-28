# Advanced SQL Technique

## ❓ Vấn đề Tool này giải quyết

Các truy vấn SQL cơ bản (SELECT, JOIN, GROUP BY) đủ cho hầu hết tác vụ hàng ngày. Tuy nhiên, khi đối mặt với các bài toán phân tích phức tạp như:
- Tính "trung bình động" (moving average), xếp hạng (ranking) mà không làm mất đi các dòng dữ liệu chi tiết.
- Duyệt qua dữ liệu có tính chất cây/đồ thị (phả hệ nhân viên, chuỗi sự kiện).
- Tái sử dụng một đoạn truy vấn dài, lặp đi lặp lại ở nhiều nơi.
Khi đó, ta cần các kỹ thuật nâng cao: Window Functions, Recursive CTE, và Sub-queries.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

- **CTE (Common Table Expression):** Hoạt động như một bảng tạm ảo. Engine sẽ đánh giá câu `WITH` trước, lưu kết quả trên RAM hoặc disk, sau đó nhúng vào luồng chính.
- **Recursive CTE:** Gồm phần *Anchor* (điểm neo) và phần *Recursive* (đệ quy). Cốt lõi của nó giống thuật toán duyệt cây DFS/BFS, lặp lại cho đến khi không còn record nào match.
- **Window Function:** Tính toán Aggregate trên một "khung cửa sổ" (Frame) dữ liệu. Khác `GROUP BY` ở chỗ nó **không gộp các dòng lại thành một dòng**, mà vẫn giữ nguyên số lượng dòng và đính kèm kết quả aggregate vào từng dòng.
- **Correlated Sub-query:** Một subquery phụ thuộc vào các giá trị của truy vấn cha. Engine phải lặp qua TỪNG DÒNG của truy vấn cha và chạy lại subquery (Complexity $O(N \times M)$) → Thường rất chậm và cần tránh/tối ưu.

## 💻 Cú pháp / Code Examples

### 1. Window Function

Chia nhóm và xếp hạng, giữ nguyên số lượng dòng:

```sql
SELECT 
    employee_id,
    department_id,
    salary,
    -- Tính hạng (Rank) trong nội bộ TỪNG phòng ban
    RANK() OVER (
        PARTITION BY department_id   -- Chia nhóm
        ORDER BY salary DESC         -- Sắp xếp nội bộ nhóm
    ) AS rank_in_dept
FROM employees;
```

Sử dụng `ROWS BETWEEN` để tính Rolling Sum / Moving Average (Tổng tích lũy):

```sql
SELECT
    date,
    revenue,
    SUM(revenue) OVER (
        ORDER BY date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS rolling_7_day_revenue
FROM daily_sales;
```

### 2. Recursive CTE

Hiển thị sơ đồ tổ chức (ai báo cáo cho ai):

```sql
WITH RECURSIVE org_chart(id, name, manager_id, level) AS (
    -- Anchor member: Tìm người cao nhất (CEO)
    SELECT id, name, manager_id, 1 as level 
    FROM employees WHERE manager_id IS NULL

    UNION ALL

    -- Recursive member: Join với kết quả của org_chart để tìm cấp dưới
    SELECT e.id, e.name, e.manager_id, o.level + 1
    FROM employees e
    JOIN org_chart o ON e.manager_id = o.id
)
SELECT * FROM org_chart ORDER BY level;
```

### 3. Sub-query (Correlated)

Sub-query bị phụ thuộc vào query ngoài. Rất hay hỏi khi phỏng vấn: *Tìm nhân viên có lương lớn hơn lương trung bình của phòng ban của họ*.

```sql
-- Dòng code này rất tốn tài nguyên vì Subquery bị gọi lại ứng với MỖI employee
SELECT e1.name, e1.salary
FROM employees e1
WHERE salary > (
    SELECT AVG(salary)
    FROM employees e2
    WHERE e2.department_id = e1.department_id -- Phụ thuộc query ngoài
);
```
*(Cách tối ưu: Dùng Window Function thay thế Subquery này).*

## ⚠️ Gotchas & Common Mistakes

- **Correlated Sub-query chậm kinh khủng:** Như ví dụ ở trên, nếu bảng có 1 triệu dòng, Sub-query sẽ bị chạy 1 triệu lần. Hãy cân nhắc dùng `JOIN` hoặc `Window Function` để thay thế.
- **`RANK()` vs `DENSE_RANK()` vs `ROW_NUMBER()`:** 
    - `RANK`: Có đồng hạng, bỏ qua số thứ tự (1, 2, 2, 4)
    - `DENSE_RANK`: Đồng hạng, không bỏ qua số thứ tự (1, 2, 2, 3)
    - `ROW_NUMBER`: Đánh số tăng dần, không có đồng hạng (1, 2, 3, 4)
- **Không có Index = Thảm họa Window Function:** Mệnh đề `PARTITION BY` và `ORDER BY` trong Window Function đòi hỏi phải Sort dữ liệu cực nặng. Hãy đảm bảo cột đó có Index.

## 🔗 Related Notes

- [[sql-fundamentals]] — Khác biệt giữa WHERE, HAVING và GROUP BY là nền tảng để hiểu Window Function.
- [[indexes-and-indexing-strategy]] — Index giải cứu các truy vấn Sort/Partition nặng.

## 🧠 Quiz

**Q1: Sự khác biệt cơ bản nhất giữa `GROUP BY` và `Window Function` là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

`GROUP BY` gom các dòng thỏa mãn điều kiện lại thành MỘT dòng duy nhất (giảm số lượng dòng trả về). `Window Function` tính toán aggregate nhưng GẮN kết quả vào TỪNG dòng, KHÔNG làm thay đổi tổng số dòng dữ liệu.

</details>

---

**Q2: Tại sao Correlated Sub-query lại được xem là Anti-pattern và làm sao để tránh?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì nó chạy theo logic lặp `For Each Row`. Với 1 triệu dòng từ query ngoài, sub-query sẽ bị thực thi 1 triệu lần. Cách tránh là sử dụng Window Function (như `AVG() OVER()`) để tính sẵn kết quả, hoặc dùng `JOIN` với một Bảng tạm (CTE) đã được tính `GROUP BY` sẵn.

</details>

---
**Tags:** #data-engineering #processing #sql #query #advanced #concept
