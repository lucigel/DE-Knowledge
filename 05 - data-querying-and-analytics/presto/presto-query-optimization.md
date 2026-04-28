# Presto Query Optimization

## ❓ Vấn đề Tool này giải quyết

Dù Presto rất nhanh nhờ In-memory processing, tài nguyên RAM của Cluster là hữu hạn. Viết một câu SQL kém tối ưu (VD: quét toàn bộ file Parquet chỉ để lấy 1 cột, JOIN sai cách) sẽ khiến query tốn rất nhiều RAM (gây lỗi *Query exceeded memory limit*), chạy chậm, và làm chậm luôn truy vấn của những người dùng khác trong cùng Cluster. Cần các kỹ thuật tối ưu hóa truy vấn để giảm lượng đọc từ đĩa cứng và giảm thiểu Shuffle dữ liệu qua mạng.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

- **EXPLAIN Plan:** Trình tự thực thi mà Cost-Based Optimizer (CBO) của Presto vạch ra. CBO dựa vào các bảng thống kê (Statistics) để chọn thuật toán JOIN và thứ tự JOIN tối ưu.
- **Predicate Pushdown:** Càng lọc dữ liệu (WHERE) sớm càng tốt. Thậm chí đẩy việc lọc này xuống thẳng storage layer (S3/HDFS) để loại bỏ các file/partition không liên quan ngay từ khâu đọc.
- **Join Strategies:** 
  - **Broadcast Join:** Bảng nhỏ được copy (broadcast) ra toàn bộ các Worker. Tránh được việc phải xáo trộn (shuffle) bảng lớn.
  - **Hash Join:** Xáo trộn cả 2 bảng theo JOIN key. Cần rất nhiều RAM để dựng Hash Table.

## 💻 Cú pháp / Code Examples

### 1. Đọc EXPLAIN ANALYZE

Dùng `EXPLAIN ANALYZE` để xem truy vấn thực tế tốn bao nhiêu thời gian/bộ nhớ ở mỗi chặng (Stage/Fragment).

```sql
EXPLAIN ANALYZE SELECT category, SUM(amount)
FROM hive.analytics.orders
WHERE year = 2026 AND month = 4
GROUP BY category;
```
*Tip: Nhìn từ dưới lên trên. `ScanFilter` là khâu đọc dữ liệu, `Aggregate` là khâu gom nhóm. Nếu `ScanFilter` đọc 5 triệu dòng nhưng Filter giữ lại cả 5 triệu dòng thì cần xem lại điều kiện lọc.*

### 2. Tận dụng Predicate Pushdown (Sống còn)

Cần hiểu rõ cấu trúc Partition của bảng để viết điều kiện WHERE đúng.

```sql
-- ❌ BAD: Dùng hàm trên cột Partition, làm vô hiệu hóa Partition Pruning. 
-- Presto sẽ quét sạch sành sanh toàn bộ Data Lake.
SELECT * FROM hive.analytics.orders WHERE MONTH(created_at) = 4;

-- ✅ GOOD: Lọc chính xác vào cột Partition.
SELECT * FROM hive.analytics.orders WHERE year = 2026 AND month = 4;
```

Tương tự với Parquet Column Pruning: Đừng bao giờ `SELECT *` trên bảng Parquet/ORC lớn. Cột nào cần thì `SELECT` đích danh.

### 3. Force Broadcast Join

Mặc dù Presto CBO khá thông minh, đôi khi do thiếu Statistics, nó không biết bảng nào nhỏ. Bạn có thể ép (hint) Presto broadcast bảng nhỏ để cứu hiệu năng:

```sql
-- Ép Presto copy toàn bộ bảng dim_categories (nhỏ) tới các node đang quét fact_orders
SELECT /*+ broadcast(d) */ f.order_id, d.category_name
FROM fact_orders f
JOIN dim_categories d ON f.category_id = d.id;
```

## ⚠️ Gotchas & Common Mistakes

- **ORDER BY vô tội vạ:** `ORDER BY` trên hàng tỷ dòng dữ liệu mà không đi kèm `LIMIT` là thảm họa. Presto bắt buộc phải kéo toàn bộ dữ liệu về một node để Sort, gây phình bộ nhớ ngay lập tức. Luôn dùng `LIMIT` cùng `ORDER BY` trong phân tích ad-hoc.
- **Dùng OR thay vì IN:** `WHERE status = 'A' OR status = 'B' OR status = 'C'` chậm hơn nhiều so với `WHERE status IN ('A', 'B', 'C')` do cách Optimizer xử lý rẽ nhánh.
- **Lỗi tràn RAM do Skew Data:** Khi `GROUP BY` hoặc `JOIN` vào một key bị "skew" (Ví dụ `customer_id = NULL` chiếm 80% dữ liệu), toàn bộ 80% dữ liệu đó sẽ bị nhồi vào đúng 1 node Worker, khiến node đó bị OOM (Out Of Memory) trong khi các node khác đang rảnh rỗi.

## 🔗 Related Notes

- [[presto-overview]] — Hiểu kiến trúc Coordinator/Worker để đọc được bản EXPLAIN.
- [[partitioning-strategy]] — Cơ chế hoạt động của thư mục Partition trên S3/HDFS.
- [[file-formats]] — File Parquet/ORC giúp quá trình Column Pruning (chỉ đọc cột cần thiết) diễn ra siêu nhanh.

## 🧠 Quiz

**Q1: Tại sao việc viết câu lệnh `SELECT *` lại cực kỳ lãng phí tài nguyên khi làm việc với Presto đọc file Parquet?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì Parquet lưu trữ theo dạng Columnar (dạng cột). Nghĩa là mỗi cột được lưu riêng biệt trên ổ đĩa cứng. Khi bạn ghi đích danh `SELECT id, name`, ổ đĩa chỉ cần quét và lấy đúng các block chứa dữ liệu của 2 cột đó. Nếu dùng `SELECT *`, bạn ép ổ cứng phải quét và đọc dữ liệu của mọi cột vào RAM, làm tăng I/O và Memory lên hàng chục lần một cách không cần thiết.

</details>

---

**Q2: Hiện tượng Data Skew là gì và tại sao nó lại đánh sập 1 node Worker của Presto trong phép tính Hash Join?**

<details>
<summary>👁️ Xem đáp án</summary>

Trong phép toán Hash Join (hoặc Group By), tất cả các bản ghi có cùng chung một giá trị Khóa (Key) sẽ được thuật toán Hash chuyển hướng về chung 1 node Worker duy nhất để xử lý. Nếu dữ liệu bị Skew (Lệch) - tức là một giá trị Key chiếm phần lớn dữ liệu (VD: 80% đơn hàng là khách hàng vô danh `customer_id = 0`), thì 80% dữ liệu đó sẽ dồn cục vào đúng 1 node Worker, gây quá tải RAM và CPU cho node đó, trong khi các node khác lại ngồi không.

</details>

---
**Tags:** #data-engineering #querying #presto #optimization #performance #advanced
