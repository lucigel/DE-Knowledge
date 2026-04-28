---
tags:
  - zeppelin
  - notebook
  - spark
  - tool
updated: 2026-04-19
prerequisite: []
related:
  - "[[Overview Flink]]"
  - "[[HiveQL]]"
  - "[[SQL Fundamentals]]"
---

## 1. Apache Zeppelin là gì?

Apache Zeppelin là **web-based notebook** cho phép chạy code interactive — tương tự Jupyter Notebook nhưng tập trung vào Big Data ecosystem (Spark, Flink, Hive, JDBC).

**Use case chính:**
- Khám phá data (data exploration) bằng SQL hoặc Python/Scala trên Spark
- Visualize kết quả query ngay trong notebook
- Chia sẻ notebook như report với team
- Chạy HiveQL, SparkSQL, Flink SQL mà không cần viết code Java/Scala đầy đủ

---

## 2. Interpreter — Cốt lõi của Zeppelin

Mỗi paragraph (cell) trong Zeppelin chạy qua một **interpreter**. Interpreter là plugin kết nối Zeppelin với backend computation:

```
%spark        → Apache Spark (Scala)
%pyspark      → Apache Spark (Python)
%spark.sql    → Spark SQL
%flink        → Apache Flink (Scala)
%flink.pysql  → Flink SQL
%hive         → HiveQL qua JDBC
%jdbc         → Bất kỳ database nào có JDBC driver
%python       → Python thuần
%sh           → Shell script
%md           → Markdown
```

**Cách dùng:**

```sql
-- Paragraph 1: SparkSQL
%spark.sql
SELECT category, COUNT(*) as cnt
FROM orders
GROUP BY category
ORDER BY cnt DESC;
```

```python
# Paragraph 2: PySpark
%pyspark
df = spark.read.parquet("s3://datalake/orders/")
df.groupBy("status").count().show()
```

---

## 3. Kết nối Data Sources

**Kết nối Hive Metastore:**
```
Interpreter Settings → spark → 
spark.hadoop.hive.metastore.uris = thrift://hive-metastore:9083
```

Sau khi config, `%spark.sql` có thể query trực tiếp các Hive tables.

**Kết nối PostgreSQL/MySQL qua JDBC:**
```
Interpreter: jdbc
default.driver = org.postgresql.Driver
default.url = jdbc:postgresql://host:5432/dbname
default.user = username
default.password = password
```

---

## 4. Visualization built-in

Sau khi chạy query trong `%spark.sql` hoặc `%jdbc`, Zeppelin tự động hiển thị kết quả dạng bảng. Click biểu tượng chart để chuyển sang:
- Bar chart
- Line chart
- Pie chart
- Scatter plot

Không cần matplotlib hay seaborn — visualization đơn giản built-in.

---

## 5. Dynamic Forms — Interactive Dashboard

Zeppelin cho phép tạo form để user nhập tham số:

```sql
%spark.sql
SELECT *
FROM orders
WHERE status = '${status=pending,pending|shipped|delivered}'
  AND year = ${year=2026}
LIMIT 100;
```

Chạy paragraph này → Zeppelin tự tạo dropdown và input box. Thay đổi giá trị → re-run query. Hữu ích cho self-serve analytics dashboard.

---

## 6. Zeppelin vs Jupyter — Khi nào dùng cái nào?

| | Apache Zeppelin | Jupyter Notebook |
|---|---|---|
| **Tích hợp Spark/Hive** | Native, không cần setup | Cần PySpark + SparkMagic |
| **Nhiều ngôn ngữ trong 1 notebook** | Tự nhiên (mỗi paragraph 1 interpreter) | Cần kernel riêng |
| **Visualization** | Built-in đơn giản | Cần matplotlib, plotly |
| **Python ecosystem** | Giới hạn | Phong phú hơn |
| **Dùng khi** | On-premise Hadoop/Spark cluster | Data Science, ML, Python-heavy |

---

## Câu hỏi ôn tập

1. Interpreter trong Zeppelin là gì? Tại sao cần nhiều interpreter khác nhau?
2. Làm thế nào để chạy HiveQL trong Zeppelin? Cần config gì?
3. Zeppelin Dynamic Forms dùng để làm gì? Cho ví dụ use case.

---

## Related Topics

Liên quan:
- [[Overview Flink]] — Zeppelin có Flink interpreter (`%flink`, `%flink.pysql`)
- [[HiveQL]] — Zeppelin thường dùng để chạy HiveQL interactive
- [[SQL Fundamentals]] — Query skills áp dụng trong Zeppelin notebooks
