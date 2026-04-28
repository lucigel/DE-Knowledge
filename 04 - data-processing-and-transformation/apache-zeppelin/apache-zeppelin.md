# Apache Zeppelin

## ❓ Vấn đề Tool này giải quyết

Các hệ thống Big Data (Spark, Flink, Hive) thường rất nặng và yêu cầu quy trình submit job dài dòng (viết code Scala/Java -> Build file JAR -> Submit vào cluster). Data Analyst hoặc Data Engineer khi cần khám phá data (Data Exploration), vẽ chart nhanh, hoặc query thử nghiệm sẽ gặp khó khăn. Cần một công cụ dạng Notebook cho phép viết code trực tiếp trên Web và thấy ngay kết quả.

## ⚙️ Cách hoạt động

**Apache Zeppelin** là Web-based Notebook tương tự như Jupyter, nhưng được thiết kế chuyên trị Big Data. Trái tim của Zeppelin là các **Interpreter** (Trình thông dịch). Mỗi Cell (Paragraph) trong notebook có thể gọi đến một Interpreter khác nhau:
- `%spark.sql` kết nối trực tiếp đến cluster Spark.
- `%hive` gửi lệnh thông qua kết nối JDBC đến Hive.
- `%flink` chạy luồng dữ liệu.

Kết quả trả về sẽ được Zeppelin tự động render ra bảng hoặc các biểu đồ cơ bản mà không cần thư viện thứ 3 (như Matplotlib).

## 💻 Cú pháp / Code Examples

### 1. Dùng nhiều ngôn ngữ trong 1 Notebook

Một Notebook Zeppelin có thể chạy SparkSQL, PySpark, Python thuần, Bash script chung với nhau, chỉ cần đổi tiền tố `%`:

```sql
-- Cell 1: SparkSQL chạy query lớn trên Data Lake
%spark.sql
SELECT category, COUNT(*) as cnt
FROM orders
GROUP BY category
ORDER BY cnt DESC;
```

```python
# Cell 2: Python/PySpark xử lý kết quả
%pyspark
df = spark.read.parquet("s3://datalake/orders/")
df.groupBy("status").count().show()
```

### 2. Dynamic Forms (Interactive Dashboard)

Bạn có thể biến Notebook thành một Dashboard tương tác với các dropdown menu/input fields bằng cách dùng cú pháp `${}`:

```sql
%spark.sql
-- Khi chạy cell này, Zeppelin sẽ tự hiển thị dropdown cho user chọn status và nhập năm.
SELECT *
FROM orders
WHERE status = '${status=pending,pending|shipped|delivered}'
  AND year = ${year=2026}
LIMIT 100;
```

## ⚠️ Gotchas & Common Mistakes

- **Memory Leak trên Cluster:** Zeppelin thường mở kết nối Spark Session và ngậm giữ nó xuyên suốt thời gian sống của Notebook. Nếu có quá nhiều user bật Notebook cùng lúc, Cluster có thể cạn kiệt tài nguyên.
- **Zeppelin vs Jupyter:** 
  - Jupyter mạnh về Hệ sinh thái Khoa học Dữ liệu (Machine Learning, Python thuần).
  - Zeppelin mạnh về kết nối đa nhân tố Big Data (Spark, Flink, Hive) on-premise mà không cần cấu hình lằng nhằng. Đừng lấy Zeppelin đi train Model Deep Learning.

## 🔗 Related Notes

- [[hiveql]] — Zeppelin là công cụ hoàn hảo để chạy và visualize các Hive query.
- [[flink-overview]] — Flink SQL cũng có thể được chạy trực tiếp từ Zeppelin.

## 🧠 Quiz

**Q1: Khái niệm "Interpreter" trong Apache Zeppelin là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Interpreter là một plugin kết nối Zeppelin backend với một engine tính toán thực tế (Spark, Flink, Postgres...). Bằng cách khai báo tiền tố (VD `%spark.sql`), Zeppelin biết phải gửi đoạn code trong ô đó tới đâu để thực thi. Nhờ đó 1 notebook có thể chạy được rất nhiều ngôn ngữ khác nhau.

</details>

---

**Q2: Làm sao để Zeppelin render ra một Input Box cho user nhập liệu trực tiếp trên giao diện?**

<details>
<summary>👁️ Xem đáp án</summary>

Sử dụng Dynamic Forms bằng cú pháp `${tên_biến=giá_trị_mặc_định}`. VD: `SELECT * FROM tb WHERE id = ${user_id=1}`.

</details>

---
**Tags:** #data-engineering #processing #zeppelin #notebook #spark #tool #beginner
