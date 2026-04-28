# Indexes & Indexing Strategy

## ❓ Vấn đề

Bảng `orders` có 10 triệu records. Query `SELECT * FROM orders WHERE customer_id = 123` phải **full table scan** — đọc toàn bộ 10 triệu rows để tìm vài chục rows cần thiết. Mỗi query mất hàng giây, hàng trăm queries đồng thời → database sập.

Index giống **mục lục cuốn sách**: thay vì đọc từng trang, tra mục lục → nhảy thẳng đến trang cần tìm.

## 💡 Giải pháp & Tư duy

Xây dựng **cấu trúc dữ liệu phụ** (index) bên cạnh bảng dữ liệu chính. Index chứa `(key, pointer)` — key là giá trị cột được index, pointer trỏ đến vị trí row thực tế trên disk.

**Trade-off cốt lõi:** Index tăng tốc READ nhưng làm chậm WRITE (mỗi INSERT/UPDATE/DELETE phải cập nhật cả bảng lẫn index). Đây là bài toán cân bằng read/write workload.

## 🔧 Công cụ / Khái niệm ra đời

### Clustered vs Non-Clustered Index

| Tiêu chí | Clustered Index | Non-Clustered Index |
|---|---|---|
| Sắp xếp dữ liệu vật lý | Có — data sắp xếp theo index | Không — chỉ sắp xếp index structure |
| Số lượng / bảng | Chỉ **1** | Nhiều |
| Leaf node chứa | **Dữ liệu thực** | **Pointer** đến dữ liệu |
| Ví dụ | Primary Key (InnoDB) | Secondary Index |

### Các loại Index quan trọng

**Composite Index (Multi-column):** Index trên nhiều cột. Tuân theo **Leftmost Prefix Rule** — query phải bắt đầu từ cột trái nhất.

**Covering Index:** Index chứa tất cả cột mà query cần → không cần truy cập bảng gốc (index-only scan).

**Partial Index:** Chỉ index một phần data thỏa điều kiện → tiết kiệm disk.

**Unique Index:** Đảm bảo giá trị unique trong cột.

## 📌 Key Concepts

- **Index Selectivity** = distinct values / total rows. Selectivity cao (gần 1.0) → index hiệu quả. Selectivity thấp (0.5 như cột `gender`) → full scan có thể nhanh hơn.
- **Leftmost Prefix Rule:** Composite index `(A, B, C)` hỗ trợ query trên `A`, `(A,B)`, `(A,B,C)`. KHÔNG hỗ trợ query chỉ trên `B` hoặc `C`.
- **Covering Index** (index-only scan) là optimization mạnh nhất — database không cần "bookmark lookup" về bảng gốc, chỉ đọc index là đủ.
- **Nên tạo index khi:** cột hay xuất hiện trong WHERE/JOIN/ORDER BY, selectivity cao, bảng lớn, read-heavy workload.
- **Không nên tạo index khi:** bảng nhỏ (<vài nghìn rows), selectivity thấp, write-heavy workload, cột ít dùng trong WHERE.

## 💻 Code Example

```sql
-- Clustered Index (auto-created with PRIMARY KEY in InnoDB)
CREATE TABLE users (
    id INT PRIMARY KEY,         -- Clustered Index
    email VARCHAR(255),
    name VARCHAR(100),
    gender CHAR(1)
);

-- Composite index: leftmost prefix rule applies
CREATE INDEX idx_city_age_name ON users(city, age, name);

-- ✅ Uses index (follows leftmost prefix)
SELECT * FROM users WHERE city = 'HCM';
SELECT * FROM users WHERE city = 'HCM' AND age > 25;

-- ❌ Does NOT use index (skips first column)
SELECT * FROM users WHERE age > 25;
SELECT * FROM users WHERE name = 'An';
```

```sql
-- Covering Index: query reads ONLY the index, never touches table
CREATE INDEX idx_covering ON orders(customer_id, order_date, total);

SELECT order_date, total FROM orders WHERE customer_id = 123;
-- → Index-only scan: all needed columns are in the index

-- Partial Index: only index pending orders → saves disk space
CREATE INDEX idx_pending ON orders(status)
WHERE status = 'pending';
```

```sql
-- Check selectivity before creating index
SELECT
    COUNT(DISTINCT email) * 1.0 / COUNT(*) AS email_selectivity,   -- ≈1.0 → GOOD
    COUNT(DISTINCT gender) * 1.0 / COUNT(*) AS gender_selectivity   -- ≈0.5 → BAD
FROM users;
```

### Scenario: E-commerce Index Strategy

```sql
CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    customer_id INT,
    product_id INT,
    order_date TIMESTAMP,
    status VARCHAR(20),
    total DECIMAL(10,2)
);

-- 1. Composite for customer + time range queries
CREATE INDEX idx_customer_date ON orders(customer_id, order_date DESC);

-- 2. Partial for active orders monitoring
CREATE INDEX idx_processing ON orders(status, order_date)
WHERE status IN ('pending', 'processing');

-- 3. Covering for revenue reports
CREATE INDEX idx_revenue ON orders(order_date, total);
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"clustered vs non-clustered index structure diagram"`
- `"composite index leftmost prefix rule visualization"`
- `"covering index index-only scan flow"`
- Nguồn gợi ý: Use The Index, Luke (use-the-index-luke.com), Markus Winand

## 🔗 Related Notes

- [[B-Tree & Hash Table Data Structure1]] — cấu trúc dữ liệu nền tảng để xây dựng index
- [[pages-in-dbms]] — mỗi lần tra cứu index = đọc 1 page trên disk
- [[partitioning-strategy]] — partition + index kết hợp để tối ưu bảng lớn
- [[file-formats]] — ORC có built-in index ngay trong file format
- [[advanced-sql-technique]] — index ảnh hưởng đến hiệu năng CTE, Window Function

## 🧠 Quiz

**Q1: Giải thích Leftmost Prefix Rule. Cho ví dụ query sử dụng được và không sử dụng được composite index.**

<details>
<summary>👁️ Xem đáp án</summary>

Composite index `(city, age, name)` tổ chức B-Tree sorted theo city trước, rồi age, rồi name. Query phải bắt đầu từ cột trái nhất:
- ✅ `WHERE city = 'HCM'` → dùng được (leftmost column)
- ✅ `WHERE city = 'HCM' AND age > 25` → dùng được
- ❌ `WHERE age > 25` → KHÔNG dùng được (skip city)
- ❌ `WHERE name = 'An'` → KHÔNG dùng được

Lý do: B-Tree sort theo city trước. Nếu không biết city → không biết nhánh nào để traverse.

</details>

---

**Q2: Covering Index là gì? Tại sao nó nhanh hơn index thông thường?**

<details>
<summary>👁️ Xem đáp án</summary>

Covering Index chứa tất cả cột mà query cần (trong SELECT, WHERE, ORDER BY). Database chỉ đọc index structure mà không cần quay lại bảng gốc (gọi là "index-only scan" hoặc "skip bookmark lookup").

Nhanh hơn vì: (1) index nhỏ hơn bảng → ít page đọc hơn, (2) bỏ qua hoàn toàn bước random I/O đến bảng gốc — bước này thường tốn kém nhất.

</details>

---

**Q3: Tại sao cột `gender` (M/F) không nên tạo index?**

<details>
<summary>👁️ Xem đáp án</summary>

Selectivity = 2 / N ≈ 0 (rất thấp). Index trả về ~50% rows → database vẫn phải đọc gần nửa bảng thông qua random I/O (theo pointer từ index). Full table scan với sequential I/O có thể nhanh hơn vì sequential read nhanh hơn random read nhiều lần. Rule of thumb: index hiệu quả khi selectivity > 10-20%.

</details>

---
**Tags:** #data-engineering #storage #index #performance #concept #intermediate
