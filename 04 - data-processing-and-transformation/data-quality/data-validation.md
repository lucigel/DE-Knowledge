## ❓ Vấn đề

"Garbage In, Garbage Out" (Rác vào, rác ra). Giả sử hệ thống Backend đổi logic và sinh ra các đơn hàng có `amount` = số âm, hoặc form đăng ký cho phép user nhập `email` không có ký tự `@`. Dữ liệu lỗi này âm thầm chạy qua ETL pipeline, vào Data Warehouse, và lên thẳng Dashboard báo cáo tài chính của Ban Giám đốc. 
Hậu quả: Data Team bị phàn nàn vì báo cáo sai. Làm thế nào để tự động "chặn" dữ liệu bẩn trước khi nó lên Dashboard, và phân loại để bảo vệ các dữ liệu nhạy cảm (PII - số thẻ tín dụng, SĐT)?

## 💡 Giải pháp & Tư duy

Thay vì tin tưởng tuyệt đối vào dữ liệu được gửi đến, chúng ta áp dụng tư duy "Zero Trust" cho dữ liệu:
- **Write-Audit-Publish (WAP) Pattern:** Dữ liệu mới Ingest vào không được ghi thẳng vào bảng chính (Production). Nó được ghi tạm ra một nhánh staging (Write). Sau đó, chạy bộ Test kiểm tra chất lượng (Audit). Nếu pass 100%, mới được ghép vào bảng chính (Publish).
- **Data Contracts (Hợp đồng dữ liệu):** Một thỏa thuận bằng văn bản/code giữa team Backend (người sinh data) và team Data. Trong đó quy định rõ: cột X phải là Integer, không được Null. Nếu Backend gửi sai, hệ thống Ingestion sẽ báo lỗi và từ chối nhận.
- **Classification & Masking:** Chủ động scan dữ liệu chạy vào Data Lake, nhận diện xem cột nào chứa PII (Personally Identifiable Information) và tiến hành băm (hashing) hoặc che (masking) trước khi Analyst được phép query.

## 🔧 Công cụ / Khái niệm ra đời

- **Great Expectations / dbt Tests:** Các thư viện giúp viết "Unit Test" cho dữ liệu.
- **Dead-letter Queue (DLQ):** Khi phát hiện ra các record bị bẩn, ta không vứt bỏ chúng, cũng không làm dừng (fail) toàn bộ pipeline. Ta ném các record bẩn đó vào một cái "thùng rác chờ xử lý" gọi là DLQ để kỹ sư kiểm tra lại nguyên nhân.
- **Data Catalog (Amundsen, DataHub):** Công cụ để gắn mốc phân loại (Classification tags) như `[PII]`, `[Finance]` vào các bảng.

## 📌 Key Concepts

- **WAP Pattern:** Giống như mô hình Git Branching. Ghi vào nhánh nháp, test xong mới merge vào nhánh chính (Iceberg rất mạnh về mặt này).
- **Data Contract:** Ràng buộc schema từ đầu nguồn. Dừng lỗi ngay từ lúc sinh ra, chứ không chờ đến lúc nằm trong Data Warehouse mới sửa.
- **PII (Personally Identifiable Information):** Dữ liệu có thể xác định danh tính một con người (Email, SĐT, Số CCCD). Bắt buộc phải mã hóa để tuân thủ pháp luật (GDPR).
- **Data Quality Dimensions:** Accuracy (Chính xác), Completeness (Đầy đủ/Không Null), Consistency (Nhất quán), Timeliness (Kịp thời).

## 💻 Code Example

Ví dụ dùng cấu hình `dbt test` để Audit (kiểm tra) dữ liệu sau khi Load vào Data Warehouse.

```yaml
# schema.yml (Cấu hình data validation trong dbt)
version: 2

models:
  - name: fact_orders
    description: Bảng sự kiện đặt hàng
    columns:
      - name: order_id
        tests:
          - unique
          - not_null
      - name: amount
        tests:
          # Đảm bảo tiền không được là số âm (Logic kinh doanh)
          - accepted_values:
              values: ['> 0']
      - name: email
        # Phân loại PII để áp dụng chính sách bảo mật sau này
        tags: ['PII']
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"write audit publish pattern data engineering"`
- `"dead letter queue architecture"`
- `"data contract architecture"`

## 🔗 Related Notes

- [[etl-pipelines]] — Validation thường là một bước (job) trong ETL Pipeline.
- [[apache-airflow]] — Nơi chứa DAG điều phối việc chạy Test: Báo lỗi Slack nếu Test fail.

## 🧠 Quiz

**Q1: Pattern Write-Audit-Publish (WAP) giải quyết vấn đề gì trong xử lý dữ liệu?**

<details>
<summary>👁️ Xem đáp án</summary>

WAP đảm bảo rằng người dùng cuối (như các BI Dashboard) không bao giờ nhìn thấy dữ liệu bẩn hoặc dữ liệu đang được ghi dang dở. Dữ liệu phải qua bước Audit (kiểm tra chất lượng), chỉ khi vượt qua mới được Publish ra cho mọi người đọc.

</details>

**Q2: Dead-letter Queue (DLQ) dùng để làm gì?**

<details>
<summary>👁️ Xem đáp án</summary>

DLQ là một hàng đợi (hoặc thư mục S3/bảng DB phụ) dùng để chứa những records (dòng dữ liệu) bị lỗi format hoặc không thoả mãn điều kiện validation. Việc đẩy data lỗi vào DLQ giúp pipeline không bị crash giữa chừng, và giúp DE có thể xem xét/cứu lại data lỗi đó sau.

</details>
