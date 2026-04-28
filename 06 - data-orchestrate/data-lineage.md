# Data Lineage

## ❓ Vấn đề

Khi một dashboard sai số, một metric bị lệch, hoặc một bảng downstream đột nhiên thiếu dữ liệu, câu hỏi khó nhất thường không phải là "query nào đang sai", mà là:

- dữ liệu này đến từ đâu
- đã đi qua bao nhiêu bước transform
- job nào đã chạm vào nó
- nếu upstream đổi schema, những dashboard hoặc models nào sẽ bị ảnh hưởng

Khi hệ thống có hàng trăm pipeline và hàng nghìn bảng, việc lần ngược thủ công gần như không khả thi.

## 💡 Giải pháp & Tư duy

Data lineage là bản đồ mô tả **dòng chảy dữ liệu** qua hệ thống. Nó giúp trả lời hai kiểu câu hỏi rất quan trọng:

- **Root cause analysis**: metric sai vì lỗi bắt đầu ở đâu?
- **Impact analysis**: nếu upstream thay đổi, phần nào downstream sẽ bị ảnh hưởng?

Tư duy cốt lõi là: dữ liệu không chỉ cần đúng ở từng điểm, mà còn cần **minh bạch về hành trình** từ source đến consumption layer.

## 🔧 Công cụ / Khái niệm ra đời

### 1. Table-level lineage

Mô tả bảng nào sinh ra bảng nào. Dễ dựng hơn, nhưng mức chi tiết còn hạn chế.

### 2. Column-level lineage

Mô tả một cột ở downstream được tạo từ cột nào ở upstream. Đây là mức khó hơn rất nhiều, nhưng hữu ích hơn nhiều cho impact analysis thật sự.

### 3. OpenLineage và Data Catalog

Nhiều hệ thống hiện đại thu lineage events theo chuẩn như **OpenLineage**, rồi gửi về các catalog / governance platforms như DataHub, Marquez, Amundsen.

### 4. Lineage như một phần của governance

Lineage không chỉ để debug. Nó còn là nền tảng cho:

- auditability
- trust trong dữ liệu
- change management
- data governance

## 📌 Key Concepts

- **Root cause analysis** đi ngược từ downstream về source.
- **Impact analysis** đi xuôi từ source change xuống các downstream consumers.
- **Column-level lineage** khó hơn table-level vì phải hiểu logic SQL/transform thực tế.
- **Lineage tốt giúp thay đổi an toàn hơn**: team upstream biết họ sắp làm vỡ cái gì trước khi deploy.
- **Lineage mạnh nhất khi gắn với orchestration + transformation metadata** như Airflow, dbt, Spark, warehouse query history.

## 💻 Code Example

```python
from pyspark.sql import SparkSession

spark = (SparkSession.builder
    .appName("MyApp")
    .config("spark.extraListeners", "io.openlineage.spark.agent.OpenLineageSparkListener")
    .config("spark.openlineage.host", "http://my-openlineage-server:5000")
    .config("spark.openlineage.namespace", "production_jobs")
    .getOrCreate())
```

```python
# Pseudo flow: emit lineage metadata after a job
job_start()
read_from_source("raw.orders")
write_to_target("analytics.fact_orders")
emit_lineage_event()
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"data lineage table level vs column level"`
- `"openlineage airflow spark architecture"`
- `"impact analysis data warehouse lineage"`
- Nguồn gợi ý: OpenLineage docs, DataHub docs, Marquez docs

## 🔗 Related Notes

- [[airflow-overview]] — Airflow thường là điểm trung tâm để gắn execution lineage vào workflow execution.
- [[dbt-overview]] — dbt tự sinh lineage DAG rất mạnh ở layer transformation.
- [[data-validation]] — lineage giúp truy ngược nguồn gốc khi validation fail.
- [[table-formats]] — lineage và metadata governance thường đi cùng nhau trong lakehouse architecture.

## 🧠 Quiz

**Q1: Khác nhau giữa root cause analysis và impact analysis là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Root cause analysis đi ngược từ nơi lỗi xuất hiện để tìm nguồn gốc gây lỗi. Impact analysis đi xuôi từ một thay đổi upstream để xem những phần downstream nào sẽ bị ảnh hưởng.
</details>

**Q2: Vì sao column-level lineage khó hơn table-level lineage?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì hệ thống phải hiểu logic transform cụ thể bên trong query/job, bao gồm join, expressions, case when, rename, aggregation và nhiều bước xử lý phức tạp khác.
</details>

**Q3: Vì sao lineage quan trọng cho data governance chứ không chỉ debugging?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì governance cần biết dữ liệu đến từ đâu, ai đã biến đổi nó, những hệ thống nào đang phụ thuộc vào nó, và thay đổi nào có thể gây rủi ro cho compliance hoặc business reporting.
</details>

---
**Tags:** #data-engineering #lineage #governance #orchestration #concept #intermediate
