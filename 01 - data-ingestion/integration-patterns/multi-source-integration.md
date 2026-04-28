# Multi-source Integration (Ingestion Patterns)

## ❓ Vấn đề

Trong thực tế doanh nghiệp, dữ liệu nằm rải rác ở nhiều hệ thống:

- CRM (Salesforce)
- ERP (SAP/Oracle)
- operational DB (PostgreSQL/MySQL)
- clickstream/events (Kafka)

Nếu analytics/query trực tiếp vào từng hệ thống nguồn, bạn sẽ gặp:

- load tăng làm hệ thống nguồn chậm/không ổn định
- logic “kéo dữ liệu” bị copy-paste và rất khó maintain
- dữ liệu không đồng bộ do mỗi nguồn có latency và schema khác nhau

Cần một pattern để đưa dữ liệu từ nhiều nguồn về một staging area thống nhất, dễ query và dễ governance.

## 💡 Giải pháp & Tư duy

Nguyên tắc cốt lõi là **decoupling**: tách ingestion khỏi analytics/serving.

- **Staging area**: Data Lake / Warehouse là nơi tập trung raw data
- **Standardized connectors**: giảm việc tự viết hàng trăm scripts
- **Phân loại theo velocity**:
  - batch (files, scheduled API pulls)
  - streaming/CDC (events/change stream)

## 🔧 Công cụ / Khái niệm ra đời

- **Managed ELT connectors**: Airbyte, Fivetran… (kéo dữ liệu từ SaaS/DB về warehouse)
- **Kafka Connect**: nguồn/sink connectors cho streaming ingestion
- **Cloud-native**: Glue/Dataflow… (tùy platform)

## 📌 Key Concepts

- **Data silos**: dữ liệu bị phân mảnh theo team/hệ thống
- **Connectors**: chuẩn hóa cách “đọc từ source” và “ghi vào sink”
- **CDC vs polling**: bắt thay đổi thay vì full refresh
- **Idempotency**: rerun ingestion không tạo duplicate
- **Raw-first**: lưu raw trước, transform sau (đặc biệt khi nhiều nguồn)

## 💻 Code Example

```json
{
  \"name\": \"postgres-source\",\n  \"config\": {\n    \"connector.class\": \"io.confluent.connect.jdbc.JdbcSourceConnector\",\n    \"connection.url\": \"jdbc:postgresql://db-host:5432/crm\",\n    \"table.whitelist\": \"users,orders\",\n    \"mode\": \"incrementing\",\n    \"incrementing.column.name\": \"id\"\n  }\n}\n```

```json
{
  \"name\": \"salesforce-source\",\n  \"config\": {\n    \"connector.class\": \"SalesforceSourceConnector\",\n    \"api.key\": \"SECRET_KEY\",\n    \"object\": \"Lead\",\n    \"poll.interval.ms\": \"3600000\"\n  }\n}\n```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"data ingestion architecture multiple sources"`
- `"airbyte fivetran connectors architecture"`
- `"kafka connect source sink architecture"`

## 🔗 Related Notes

- [[api-file-ingestion]] — lựa chọn API vs file-based ingestion.
- [[data-change-management]] — CDC patterns cho data movement.
- [[kafka-overview]] — backbone event streaming cho nhiều use cases ingestion.

## 🧠 Quiz

**Q1: Vì sao cần staging area thay vì query thẳng vào sources?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì query thẳng sẽ tăng load lên systems nguồn, khó đảm bảo performance và reliability. Staging area giúp tách analytics khỏi operational workloads và chuẩn hóa governance.
</details>

**Q2: Vì sao connectors quan trọng trong multi-source integration?**
<details>
<summary>👁️ Xem đáp án</summary>
Chúng chuẩn hóa cách kết nối/ingest cho nhiều loại nguồn, giảm việc tự viết và tự bảo trì scripts, đồng thời giúp vận hành và mở rộng ingestion dễ hơn.
</details>

---
**Tags:** #data-engineering #ingestion #integration #pattern #concept #intermediate

**Q1: Ti sao chng ta khng nn vit code Python th cng cho tng h thng ngun (Salesforce, Postgres, MySQL)  ly d liu?**

<details>
<summary> Xem p n</summary>

V n kh bo tr v khng m rng c. Khi API ca Salesforce thay i, code ca bn s v. Cc cng c nh Fivetran hoc Airbyte  ng gi sn cc "connectors", c test k v t cp nht khi API ngun thay i. K s DE nn tp trung vo x l d liu thay v bo tr script kt ni.

</details>

**Q2: Lm th no  gii quyt bi ton ly d liu lin tc t mt Database m khng lm qu ti n?**

<details>
<summary> Xem p n</summary>

S dng k thut **CDC (Change Data Capture)**. Thay v qut (query) trc tip bng d liu lin tc, CDC s c cc file nht k giao dch (nh WAL trong Postgres)  ly ra nhng dng d liu va b thay i (Insert/Update/Delete) mt cch nh nhng v theo thi gian thc.

</details>
