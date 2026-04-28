# Data Validation

## ❓ Vấn đề

Nếu dữ liệu bẩn đi xuyên qua pipeline và lên thẳng dashboard hay downstream models, hậu quả thường không chỉ là lỗi kỹ thuật mà là lỗi ra quyết định. Một cột `amount` âm, một `email` sai format, hay duplicate order IDs đều có thể làm metric và báo cáo sai lệch.

Vấn đề không phải chỉ là "phát hiện lỗi", mà là làm sao chặn, cô lập, và quản trị dữ liệu lỗi một cách có hệ thống.

## 💡 Giải pháp & Tư duy

Data validation áp dụng tư duy **không tin dữ liệu một cách mù quáng**. Mỗi bước quan trọng trong pipeline cần có kiểm tra rõ ràng:

- schema có đúng không
- key có null/duplicate không
- giá trị có nằm trong domain hợp lệ không
- freshness có đạt không
- dữ liệu nhạy cảm có được phân loại/masking đúng không

Mục tiêu là phát hiện lỗi càng sớm càng tốt và tránh publish dữ liệu bẩn ra khỏi vùng kiểm soát.

## 🔧 Công cụ / Khái niệm ra đời

### 1. Schema validation

Kiểm tra data type, required fields, nullability, shape của dữ liệu.

### 2. Business rule validation

Kiểm tra logic nghiệp vụ như:

- `amount > 0`
- `status` nằm trong tập giá trị cho phép
- `order_date <= current_date`

### 3. Write-Audit-Publish

Dữ liệu được ghi vào staging trước, chạy audit/test, chỉ publish khi pass.

### 4. Dead-letter queue

Record lỗi không làm hỏng toàn pipeline. Nó bị tách sang DLQ để debug và xử lý lại sau.

## 📌 Key Concepts

- **Validation không chỉ là testing**: nó là một phần của data contract và pipeline governance.
- **Fail fast ở đúng chỗ**: không phải lỗi nào cũng nên làm crash toàn pipeline; có lỗi nên đưa vào DLQ.
- **Freshness cũng là chất lượng dữ liệu**: data đúng nhưng đến quá muộn vẫn là data không usable.
- **PII handling** là một phần của validation/governance, không chỉ là security concern.
- **Automated checks** quan trọng hơn manual spot-check khi hệ thống scale lớn.

## 💻 Code Example

```yaml
version: 2

models:
  - name: fact_orders
    columns:
      - name: order_id
        tests:
          - unique
          - not_null
      - name: status
        tests:
          - accepted_values:
              values: ['pending', 'paid', 'shipped', 'cancelled']
```

```sql
-- Simple validation query
SELECT *
FROM fact_orders
WHERE amount <= 0;
```

```python
# Example DLQ routing idea
if record_is_invalid(record):
    send_to_dlq(record)
else:
    write_to_target(record)
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"write audit publish data pipeline"`
- `"dead letter queue data engineering"`
- `"data quality validation architecture"`
- Nguồn gợi ý: Great Expectations docs, dbt docs, Monte Carlo blog

## 🔗 Related Notes

- [[etl-pipelines]] — validation là một bước rất quan trọng trong ETL/ELT flow.
- [[dbt-overview]] — dbt test là một trong những công cụ validation phổ biến nhất trong analytics engineering.
- [[data-lineage]] — lineage giúp truy ngược nguồn lỗi khi validation fail.
- [[airflow-overview]] — orchestration layer thường trigger và giám sát validation checks.

## 🧠 Quiz

**Q1: Vì sao data validation cần chạy tự động thay vì chỉ kiểm tra thủ công?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì dữ liệu ở quy mô lớn thay đổi liên tục. Manual checking không đủ nhanh, không đủ nhất quán và không đủ bao phủ để bắt lỗi sớm trong production pipelines.
</details>

**Q2: DLQ giải quyết bài toán gì?**
<details>
<summary>👁️ Xem đáp án</summary>
DLQ cho phép cô lập record lỗi mà không làm fail toàn bộ pipeline. Nó giữ lại dữ liệu lỗi để debug, replay hoặc sửa sau.
</details>

**Q3: Write-Audit-Publish khác gì với ghi thẳng vào production table?**
<details>
<summary>👁️ Xem đáp án</summary>
Write-Audit-Publish thêm một lớp staging và kiểm tra trước khi publish. Điều này giảm rủi ro để dữ liệu bẩn đi thẳng tới dashboard hoặc downstream consumers.
</details>

---
**Tags:** #data-engineering #data-quality #validation #processing #concept #intermediate
