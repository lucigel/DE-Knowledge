# Indexes & Indexing Strategy

## ❓ Vấn đề

Bảng `orders` có 10 triệu records. Query `SELECT * FROM orders WHERE customer_id = 123` phải full table scan toàn bộ bảng chỉ để tìm vài chục rows cần thiết. Khi số lượng query tăng lên, bottleneck không nằm ở CPU nữa mà nằm ở số page phải đọc từ disk.

Vấn đề thực tế là: làm sao đi thẳng tới vùng dữ liệu cần đọc thay vì scan cả bảng mỗi lần query?

## 💡 Giải pháp & Tư duy

Index là một **cấu trúc dữ liệu phụ** đứng cạnh bảng gốc. Nó lưu `key` và thông tin để tìm tới row thật nhanh hơn. Thay vì đọc toàn bộ table file, database đọc index trước, rồi dùng index để định vị đúng page hoặc đúng row.

Trade-off cốt lõi:

- query đọc nhanh hơn rất nhiều
- nhưng mỗi lần `INSERT`, `UPDATE`, `DELETE` phải cập nhật thêm index
- càng nhiều index, write càng đắt và storage càng tốn

Vì vậy tư duy đúng không phải là "cột nào cũng index", mà là **index theo access pattern**.

## 🔧 Công cụ / Khái niệm ra đời

### 1. Clustered vs Non-Clustered Index

| Tiêu chí | Clustered Index | Non-Clustered Index |
|---|---|---|
| Dữ liệu vật lý | Sắp xếp theo index | Bảng gốc giữ nguyên layout |
| Leaf node chứa | Dữ liệu thực | Pointer đến dữ liệu |
| Số lượng / bảng | Thường chỉ 1 | Có thể nhiều |
| Phù hợp | Range scan, primary access path | Secondary lookup |

### 2. Các loại index quan trọng

- **B-Tree Index**: phổ biến nhất, hỗ trợ `=`, range query, `ORDER BY`, prefix search.
- **Hash Index**: rất nhanh cho so sánh bằng `=`, nhưng yếu cho range query.
- **Composite Index**: index trên nhiều cột như `(city, age, name)`.
- **Covering Index**: index chứa đủ mọi cột query cần, nên không phải quay về bảng gốc.
- **Partial Index**: chỉ index tập con dữ liệu theo điều kiện.
- **Unique Index**: vừa enforce uniqueness vừa tăng tốc lookup.

### 3. Leftmost Prefix Rule

Với composite index `(A, B, C)`, database chỉ tận dụng tốt khi query bắt đầu từ cột bên trái nhất:

- dùng tốt: `A`, `(A, B)`, `(A, B, C)`
- không dùng tốt: chỉ `B`, chỉ `C`, hoặc `(B, C)`

Lý do là B-Tree được sắp theo `A` trước, nên nếu không biết `A`, engine không biết cần đi vào nhánh nào.

## 📌 Key Concepts

- **Index Selectivity** = `distinct values / total rows`: selectivity càng cao, index càng đáng giá.
- **Bookmark Lookup**: với non-clustered index, sau khi tìm thấy key trong index, engine thường phải quay lại bảng gốc để lấy cột còn thiếu.
- **Covering Index** là một optimization rất mạnh vì bỏ được bookmark lookup.
- **Range scan** thường tận dụng B-Tree rất tốt, đặc biệt khi dữ liệu đã sort theo leaf order.
- **Không nên index bừa**: cột có ít giá trị khác nhau như `gender`, `status` đôi khi không đáng index nếu query vẫn phải đọc quá nhiều rows.

## 💻 Code Example

```sql
-- Composite index
CREATE INDEX idx_city_age_name ON users(city, age, name);

-- ✅ Uses index well
SELECT * FROM users WHERE city = 'HCM';
SELECT * FROM users WHERE city = 'HCM' AND age > 25;
SELECT * FROM users WHERE city = 'HCM' AND age = 25 AND name = 'An';

-- ❌ Usually not a good match
SELECT * FROM users WHERE age > 25;
SELECT * FROM users WHERE name = 'An';
```

```sql
-- Covering index
CREATE INDEX idx_orders_covering ON orders(customer_id, order_date, total);

SELECT order_date, total
FROM orders
WHERE customer_id = 123;
-- Query can be served from the index only
```

```sql
-- Partial index
CREATE INDEX idx_pending_orders ON orders(status)
WHERE status = 'pending';
```

```sql
-- Check selectivity before indexing
SELECT
    COUNT(DISTINCT email) * 1.0 / COUNT(*) AS email_selectivity,
    COUNT(DISTINCT gender) * 1.0 / COUNT(*) AS gender_selectivity
FROM users;
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"clustered vs non-clustered index structure diagram"`
- `"composite index leftmost prefix rule visualization"`
- `"covering index index-only scan flow"`
- Nguồn gợi ý: Use The Index, Luke; Markus Winand

## 🔗 Related Notes

- [[b-tree-hash-table-data-structure]] — nền tảng cấu trúc dữ liệu đằng sau B-Tree và hash index.
- [[pages-in-dbms]] — index nhanh là vì giảm số page reads phải thực hiện.
- [[partitioning-strategy]] — partition và index thường đi cùng nhau trên bảng lớn.
- [[file-formats]] — ORC và một số engine cũng có data skipping/index-like metadata ở tầng storage.

## 🧠 Quiz

**Q1: Vì sao composite index `(A, B, C)` thường không giúp nhiều cho query chỉ lọc theo `B`?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì B-Tree được tổ chức theo thứ tự của `A` trước. Nếu không biết giá trị `A`, database không xác định được nhánh cần đi trong cây nên không tận dụng được layout đã sort.
</details>

**Q2: Covering index nhanh hơn index thường ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì sau khi tìm thấy dữ liệu trong index, engine không phải quay về bảng gốc để lấy thêm cột. Nó tránh được bookmark lookup và giảm random I/O.
</details>

**Q3: Tại sao cột có selectivity thấp thường không đáng index?**
<details>
<summary>👁️ Xem đáp án</summary>
Nếu index trả về quá nhiều rows, database vẫn phải đọc rất nhiều page từ bảng gốc. Khi đó full scan bằng sequential I/O có thể rẻ hơn dùng index.
</details>

---
**Tags:** #data-engineering #storage #index #performance #concept #intermediate
