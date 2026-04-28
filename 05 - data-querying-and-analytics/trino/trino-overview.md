# Trino Overview

## ❓ Vấn đề Tool này giải quyết

Presto giải quyết rất tốt bài toán interactive SQL analytics trên data lake, nhưng theo thời gian hệ sinh thái dữ liệu thay đổi mạnh:

- object storage trở thành storage layer phổ biến
- modern table formats như Iceberg và Delta Lake xuất hiện
- Kubernetes và cloud-native deployment ngày càng quan trọng
- team analytics muốn một query engine SQL mạnh nhưng dễ tích hợp với dbt, BI tools và lakehouse stack hiện đại

Nói cách khác, bài toán không còn chỉ là "query data lake nhanh hơn Hive", mà là cần một distributed SQL engine phù hợp hơn với **modern data platform**.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Trino là query engine, không phải storage engine

Trino không lưu dữ liệu chính. Nó đọc dữ liệu từ các hệ thống khác thông qua **connectors**, ví dụ:

- Hive-compatible tables trên S3/HDFS
- Iceberg tables
- Delta Lake tables
- PostgreSQL / MySQL
- Kafka
- Elasticsearch

Điều này làm Trino rất mạnh ở vai trò **lớp compute/query nằm trên nhiều nguồn dữ liệu**.

### 2. Coordinator và workers

Kiến trúc cốt lõi của Trino vẫn đi theo họ Presto:

- **Coordinator** nhận câu SQL, parse, analyze, optimize rồi chia thành execution stages.
- **Workers** chạy các fragments của query, đọc data song song, join/aggregate và trao đổi intermediate data qua mạng.

Tư duy quan trọng là: Trino scale query bằng cách chia nhỏ công việc ra nhiều workers thay vì scale một máy đơn lẻ.

### 3. Connectors là phần cực kỳ quan trọng

Khác với database truyền thống nơi storage và compute gắn chặt, Trino sống nhờ connector layer. Connector quyết định:

- đọc data từ đâu
- pushdown được những gì
- có hỗ trợ metadata/table semantics nào
- hiệu năng thực tế ra sao

Ví dụ:

- Hive connector giúp query data lake kiểu truyền thống
- Iceberg connector tận dụng snapshot metadata tốt hơn
- Delta connector giúp query lakehouse tables

Muốn dùng Trino tốt, gần như luôn phải hiểu không chỉ Trino, mà còn cả behavior của connector phía dưới.

### 4. Execution model

Một query Trino thường đi qua flow sau:

1. nhận SQL từ client/BI tool
2. parse và semantic analysis
3. optimizer chọn execution plan
4. plan được tách thành stages / tasks
5. workers đọc data song song
6. nếu cần, dữ liệu được shuffle giữa workers để join/aggregate
7. coordinator gom kết quả cuối và trả về cho client

Điểm mạnh là SQL analytics rất linh hoạt. Điểm yếu là query lớn có thể rất nhạy với network shuffle, memory pressure và layout dữ liệu bên dưới.

### 5. Vì sao Trino hợp với modern lakehouse hơn?

Trino rất hợp với lakehouse stack hiện đại vì:

- query tốt trên object storage
- ecosystem connector mạnh cho Iceberg/Delta
- phù hợp với dbt và BI workloads
- deployment thuận hơn trong môi trường cloud-native
- là lựa chọn phổ biến khi không muốn khóa quá mạnh vào một warehouse proprietary

### 6. Trino khác Presto ở đâu về thực tế sử dụng?

Dù cùng họ kiến trúc, Trino thường được nhắc tới nhiều hơn trong bối cảnh:

- community momentum hiện đại hơn
- cloud-native deployment và ecosystem tốt hơn
- hỗ trợ tốt hơn cho các workflow open lakehouse
- production-readiness và feature evolution phù hợp hơn với nhiều đội platform hiện nay

Tư duy ngắn gọn:

- **Presto**: nền tảng lịch sử rất quan trọng
- **Trino**: nhánh phù hợp hơn với nhiều modern SQL analytics stacks hiện nay

## 💻 Cú pháp / Code Examples

```sql
-- Query Delta Lake table through Trino
SELECT *
FROM delta.default.orders
WHERE year = 2026;
```

```sql
-- Query Iceberg table
SELECT *
FROM iceberg.analytics.events
WHERE event_date BETWEEN DATE '2026-04-01' AND DATE '2026-04-30';
```

```sql
-- Federated analytics query
SELECT
    o.customer_id,
    SUM(o.amount) AS total_amount,
    c.customer_tier
FROM iceberg.analytics.orders o
JOIN postgresql.crm.customers c
  ON o.customer_id = c.customer_id
GROUP BY o.customer_id, c.customer_tier;
```

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='order_id',
    file_format='parquet'
) }}

SELECT order_id, status, updated_at
FROM {{ source('raw', 'orders') }}
```

## ⚠️ Gotchas & Common Mistakes

- **Xem Trino như database lưu trữ**: Trino vẫn là query engine, không phải storage layer.
- **Nhầm Trino với Spark**: Trino mạnh cho distributed SQL query workloads, nhưng không thay thế mọi loại batch/stream processing.
- **Không hiểu connector semantics**: cùng là query SQL nhưng Hive/Iceberg/Delta connectors có capability và hiệu năng rất khác nhau.
- **Join federation bừa bãi**: join giữa data lake và OLTP qua network có thể cực đắt.
- **Không để ý data layout bên dưới**: partitioning, file size, metadata quality, table format đều ảnh hưởng trực tiếp tới Trino.
- **Cloud-native không có nghĩa là tự động rẻ**: query xấu vẫn có thể rất tốn compute và tiền.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"trino architecture coordinator worker"`
- `"trino iceberg delta lake connectors"`
- `"trino query execution stages tasks"`
- `"trino vs presto comparison"`
- Nguồn gợi ý: Trino docs, Starburst blog

## 🔗 Related Notes

- [[presto-overview]] — nền tảng họ hàng kiến trúc giữa Presto và Trino.
- [[table-formats]] — Trino rất mạnh khi đi cùng Iceberg và Delta Lake.
- [[dbt-overview]] — dbt + Trino là stack phổ biến trong nhiều open lakehouse workflows.
- [[presto-query-optimization]] — nhiều tư duy tuning query vẫn rất gần nhau giữa Presto và Trino.
- [[clickhouse-starrocks]] — khác với Trino, nhóm OLAP engines này tối ưu mạnh hơn cho sub-second serving trên dữ liệu đã ingest.

## 🧠 Quiz

**Q1: Vì sao Trino được xem là hợp với modern lakehouse stack hơn Presto trong nhiều bối cảnh hiện nay?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Trino có ecosystem connector rất mạnh cho Iceberg/Delta, phù hợp hơn với cloud-native deployment, dbt workflows và nhiều open lakehouse use cases hiện đại.
</details>

**Q2: Connector trong Trino quan trọng ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Connector quyết định Trino đọc dữ liệu từ đâu, pushdown được những gì, và metadata/table semantics nào được hỗ trợ. Hiệu năng thực tế của Trino phụ thuộc rất mạnh vào connector layer.
</details>

**Q3: Vì sao join giữa nhiều nguồn dữ liệu qua Trino không phải lúc nào cũng "miễn phí"?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì query federation thường kéo dữ liệu qua network và có thể tạo shuffle lớn. Dù rất tiện về mặt SQL, nó vẫn có thể rất đắt về latency và tài nguyên nếu dùng không cẩn thận.
</details>

**Q4: Trino khác Spark ở điểm nào về vai trò chính?**
<details>
<summary>👁️ Xem đáp án</summary>
Trino chủ yếu là distributed SQL query engine cho interactive analytics. Spark rộng hơn nhiều, phù hợp hơn cho batch processing, ETL nặng, ML và nhiều kiểu distributed computation khác.
</details>

---
**Tags:** #data-engineering #trino #query-engine #sql #tool #intermediate
