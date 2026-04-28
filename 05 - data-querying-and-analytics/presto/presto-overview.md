# Presto Overview

## ❓ Vấn đề Tool này giải quyết

Vào năm 2012, Facebook đối mặt với một vấn đề lớn: họ lưu trữ hàng Petabyte dữ liệu trên Hadoop (HDFS) và dùng Apache Hive để truy vấn. Tuy nhiên, kiến trúc MapReduce của Hive quá chậm chạp cho các nhu cầu phân tích tương tác (interactive analytics). Một Data Analyst chạy một câu query đơn giản có thể phải đợi vài giờ mới có kết quả vì MapReduce liên tục phải đọc/ghi dữ liệu tạm ra đĩa cứng giữa mỗi vòng tính toán.

## ⚙️ Cách hoạt động

**Presto** (được Facebook tạo ra) giải quyết vấn đề bằng kiến trúc **In-memory MPP (Massively Parallel Processing)**:
- **In-memory Processing:** Dữ liệu chạy xuyên suốt qua các tác vụ trong RAM (Pipeline execution), không ghi xuống đĩa giữa chừng trừ khi RAM đầy.
- **Không lưu trữ:** Presto chỉ là một "bộ máy tính toán" (Query Engine), nó KHÔNG LƯU DATA. Nó lấy data từ S3, HDFS, PostgreSQL, Cassandra... thông qua các **Connectors**.
- **Query Federation:** Khả năng siêu việt nhất của Presto là kết hợp (JOIN) dữ liệu từ nhiều nguồn khác biệt trong cùng một câu lệnh SQL duy nhất.

**Kiến trúc Coordinator + Workers:**
1. **Coordinator:** Node chủ, nhận câu SQL, phân tích (parse), tối ưu hóa (Cost-Based Optimizer), chia thành các Fragment/Stage và lên lịch cho Worker.
2. **Workers:** Hàng chục/trăm node thực thi trực tiếp, đọc dữ liệu, tính toán song song, và trao đổi dữ liệu cho nhau qua mạng (Shuffle).

## 💻 Cú pháp / Code Examples

### Query Federation (JOIN đa nguồn)

Ví dụ: Bạn muốn JOIN bảng tổng số đơn hàng lưu trên S3 (qua Hive Connector) với thông tin email của User nằm trong PostgreSQL.

```sql
SELECT
    h.user_id,
    h.total_orders,    -- Data lấy từ Data Lake (S3)
    p.email,           -- Data lấy từ OLTP (PostgreSQL)
    p.signup_date
-- Cú pháp: catalog_name.schema_name.table_name
FROM hive.analytics.user_orders h      
JOIN postgresql.public.users p
    ON h.user_id = p.id
WHERE h.total_orders > 100;
```

### Predicate Pushdown

Presto đủ thông minh để "đẩy" điều kiện lọc (WHERE) xuống tận Data Source, giúp giảm thiểu lượng dữ liệu phải kéo qua mạng:

```sql
SELECT * FROM hive.analytics.orders WHERE year = 2026 AND month = 4;
-- Mặc dù Presto thực thi query, nhưng Hive Connector sẽ hiểu điều kiện WHERE 
-- và CHỈ quét đúng thư mục partition year=2026/month=4 trên S3.
```

## ⚠️ Gotchas & Common Mistakes

- **Memory Limit Exceeded:** Do xử lý hoàn toàn trên RAM, nếu bạn chạy các thao tác tốn cực nhiều RAM như `JOIN` hai bảng khổng lồ (Hash Join) hoặc `GROUP BY` quá nhiều distinct values, Presto có thể bị sập (Out Of Memory) hoặc chủ động kill query của bạn. (Spark an toàn hơn trong trường hợp này vì biết nhả dữ liệu ra đĩa).
- **Cartesian Product (CROSS JOIN):** Quên mệnh đề `ON` khi JOIN sẽ tạo ra tích Đề-các (VD: 1 triệu row X 1 triệu row = 1 ngàn tỷ row), ngay lập tức đánh sập cụm Presto.
- **Không phải để ETL:** Đừng dùng Presto cho các Job chạy hàng giờ đồng hồ để Transform dữ liệu lớn. Hãy nhường việc đó cho Apache Spark / dbt. Presto dành cho Data Analyst / BI Tool truy vấn nhanh (< vài phút).

## 🔗 Related Notes

- [[trino-overview]] — Trino là một phiên bản fork mạnh mẽ hơn của Presto, hiện được dùng làm engine lõi cho AWS Athena.
- [[hiveql]] — Presto sử dụng chung Hive Metastore để đọc cấu trúc bảng trên Data Lake.
- [[presto-query-optimization]] — Các kỹ năng tuning câu SQL để tránh sập cluster Presto.

## 🧠 Quiz

**Q1: Sự khác biệt cơ bản nhất trong cách xử lý dữ liệu giữa Hive (MapReduce) và Presto là gì khiến Presto nhanh hơn rất nhiều?**

<details>
<summary>👁️ Xem đáp án</summary>

Hive MapReduce phải ghi các kết quả tạm (intermediate results) xuống đĩa cứng (Disk I/O) sau mỗi chặng tính toán. Presto thực hiện Pipeline Execution, giữ dữ liệu và tính toán hoàn toàn trong RAM (In-memory), chỉ truyền dữ liệu trực tiếp từ Operator này sang Operator khác mà không chạm vào đĩa cứng.

</details>

---

**Q2: Nếu bạn chạy một câu query cực kỳ nặng (ETL mất 5 tiếng) trên Presto và có 1 node bị lỗi giữa chừng, điều gì sẽ xảy ra? So sánh với Apache Spark?**

<details>
<summary>👁️ Xem đáp án</summary>

Trên Presto (truyền thống), toàn bộ câu query sẽ bị FAIL và bạn phải chạy lại từ đầu. Presto không được thiết kế cho tính chịu lỗi (Fault tolerance) cấp độ stage như Spark. Với Apache Spark, nếu 1 node chết, Spark chỉ tính toán lại đúng phân vùng dữ liệu của node đó (nhờ cơ chế RDD Lineage/Checkpointing).

</details>

---
**Tags:** #data-engineering #querying #presto #sql #analytics #concept #intermediate
