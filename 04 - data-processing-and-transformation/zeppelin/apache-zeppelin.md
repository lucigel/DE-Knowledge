# Apache Zeppelin

## ❓ Vấn đề Tool này giải quyết

Khi làm việc với hệ Big Data như Spark, Hive hay Flink, vòng lặp thử nghiệm thường khá nặng: viết code, build, submit job, chờ kết quả. Điều này không phù hợp cho exploratory analysis, notebook-driven debugging, hoặc demo nhanh với dữ liệu lớn.

Cần một giao diện tương tác để query, viết code và xem kết quả ngay trên cluster-oriented engines.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Zeppelin là notebook web-based được thiết kế mạnh cho hệ sinh thái Big Data. Điểm cốt lõi của Zeppelin là **Interpreter**.

### 1. Interpreter model

Mỗi paragraph/cell có thể chạy qua một interpreter khác nhau, ví dụ:

- `%spark.sql`
- `%pyspark`
- `%hive`
- `%flink`
- `%sh`

Nhờ vậy cùng một notebook có thể phối hợp SQL, Spark, shell và các engine khác trong cùng workflow.

### 2. Notebook for cluster-centric analytics

Khác với Jupyter vốn rất mạnh ở Python/data science nói chung, Zeppelin đặc biệt hữu ích khi muốn làm việc gần hơn với Spark/Hive/Flink clusters, đặc biệt trong các môi trường on-prem hoặc Hadoop ecosystem.

### 3. Visualization và forms

Zeppelin có thể render bảng, chart cơ bản và dynamic forms ngay trong notebook, giúp người dùng tạo dashboard nhẹ hoặc tham số hóa query nhanh.

## 💻 Cú pháp / Code Examples

```sql
%spark.sql
SELECT category, COUNT(*) AS cnt
FROM orders
GROUP BY category
ORDER BY cnt DESC;
```

```python
%pyspark

df = spark.read.parquet("s3://datalake/orders/")
df.groupBy("status").count().show()
```

```sql
%spark.sql
SELECT *
FROM orders
WHERE status = '${status=pending,pending|shipped|delivered}'
  AND year = ${year=2026}
LIMIT 100;
```

## ⚠️ Gotchas & Common Mistakes

- **Notebook sống quá lâu**: Spark sessions giữ tài nguyên cluster nếu không quản lý cẩn thận.
- **Dùng Zeppelin như production orchestrator**: notebook phù hợp cho exploration và interactive work hơn là pipeline production core.
- **Lẫn lộn với Jupyter**: Jupyter mạnh cho general Python/data science; Zeppelin mạnh hơn trong nhiều Big Data interpreter workflows.
- **Quá nhiều user đồng thời**: có thể tạo pressure lớn lên shared cluster resources.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"apache zeppelin interpreter architecture"`
- `"zeppelin spark hive flink notebook workflow"`
- `"zeppelin dynamic forms notebook"`
- Nguồn gợi ý: Apache Zeppelin docs

## 🔗 Related Notes

- [[hiveql]] — Zeppelin thường là nơi người dùng chạy và khám phá Hive queries.
- [[flink-overview]] — Flink SQL và interactive experiments cũng có thể đi qua Zeppelin.
- [[dbt-overview]] — dbt là transformation framework production-oriented hơn, còn Zeppelin thiên về exploration.
- [[sql-fundamentals]] — SQL vẫn là nền khi dùng notebook với Spark SQL/HiveQL.

## 🧠 Quiz

**Q1: Interpreter trong Zeppelin là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Interpreter là thành phần kết nối Zeppelin với engine thực thi cụ thể như Spark, Hive, Flink hoặc shell. Nhờ interpreter, mỗi paragraph biết phải gửi code tới đâu để chạy.
</details>

**Q2: Khi nào Zeppelin phù hợp hơn Jupyter?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi bạn làm việc chủ yếu với Spark/Hive/Flink clusters và cần notebook tương tác gần với hệ Big Data interpreter ecosystem.
</details>

**Q3: Vì sao không nên dùng Zeppelin như production pipeline engine chính?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì notebook phù hợp cho khám phá, thử nghiệm và interactive analysis hơn là vận hành pipeline production có tính lặp lại, kiểm soát và orchestration chặt chẽ.
</details>

---
**Tags:** #data-engineering #zeppelin #notebook #big-data #tool #intermediate
