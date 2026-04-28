# Audit Logging

## ❓ Vấn đề

Khi một pipeline fail, một bảng bị overwrite nhầm, hay một dashboard đột nhiên dùng sai dataset, câu hỏi quan trọng không chỉ là "cái gì đang sai", mà còn là:

- ai đã làm gì
- lúc nào xảy ra
- thay đổi đó đi qua hệ thống nào
- có thể chứng minh lại lịch sử hành động không

Nếu không có audit log đủ tốt, debugging, incident review và governance sẽ rất yếu.

## 💡 Giải pháp & Tư duy

Audit logging là việc ghi lại các hành động quan trọng trong hệ thống theo cách có thể truy vết được. Nó khác với application log thông thường ở chỗ audit log tập trung vào **hành động có ý nghĩa về vận hành, dữ liệu hoặc bảo mật**.

Ví dụ:

- ai trigger manual DAG run
- ai sửa dashboard/dataset
- ai đổi quyền truy cập
- pipeline nào overwrite một bảng vào thời điểm nào
- service nào ghi dữ liệu nhạy cảm vào location nào

## 🔧 Công cụ / Khái niệm ra đời

### 1. Audit log vs operational log

- **Operational log**: để debug kỹ thuật runtime.
- **Audit log**: để trả lời câu hỏi về hành vi, tác nhân và thay đổi có ý nghĩa nghiệp vụ/governance.

### 2. What should be logged

Audit logging tốt thường ghi:

- actor (`user`, `service account`, `system`)
- action (`create`, `update`, `delete`, `grant`, `run`, `publish`)
- target object (`table`, `dashboard`, `dataset`, `job`)
- timestamp
- context / metadata liên quan

### 3. Governance và compliance

Audit logs rất quan trọng cho:

- incident review
- security investigations
- compliance
- data governance
- accountability trong platform teams

## 📌 Key Concepts

- **Không phải cái gì cũng cần audit log**: chỉ những hành động quan trọng về data/system/control plane.
- **Audit log cần bền vững và khó sửa** hơn log thông thường.
- **Truy vết actor rất quan trọng**: service account nào, user nào, tool nào đã gây thay đổi.
- **Audit log và lineage bổ trợ nhau**: lineage nói dữ liệu đi đâu, audit log nói ai làm gì lên hệ thống đó.
- **Observability tốt không chỉ là metrics**: logs, audit trails và change history đều quan trọng.

## 💻 Code Example

```json
{
  "timestamp": "2026-04-28T09:30:00Z",
  "actor": "airflow-service-account",
  "action": "trigger_dag_run",
  "target": "daily_orders_pipeline",
  "status": "success",
  "metadata": {
    "run_id": "manual__2026-04-28T09:30:00Z"
  }
}
```

```sql
SELECT *
FROM audit_logs
WHERE action = 'grant_access'
  AND target = 'finance_dashboard';
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"audit logging architecture data platform"`
- `"audit trail vs application log"`
- `"data governance audit logging"`
- Nguồn gợi ý: cloud security best practices, data governance docs

## 🔗 Related Notes

- [[data-lineage]] — lineage và audit logging kết hợp rất mạnh trong governance và RCA.
- [[kibana-overview]] — audit logs thường được search và phân tích qua Elasticsearch/Kibana.
- [[airflow-overview]] — manual triggers, task runs và permission changes là ví dụ audit-worthy events.
- [[superset-overview]] — BI layer cũng cần audit về dataset, dashboard và access changes.

## 🧠 Quiz

**Q1: Audit log khác operational log ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Operational log phục vụ debugging runtime kỹ thuật. Audit log phục vụ truy vết hành động có ý nghĩa về governance, security hoặc vận hành hệ thống.
</details>

**Q2: Vì sao audit logging quan trọng trong data platform?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì data platform có nhiều thay đổi liên quan tới quyền truy cập, pipeline runs, publish/overwrite và schema changes. Audit log giúp điều tra, giải trình và kiểm soát rủi ro tốt hơn.
</details>

**Q3: Audit logging và lineage bổ trợ nhau thế nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Lineage giúp biết dữ liệu đi qua những bước nào. Audit logging giúp biết ai hoặc hệ thống nào đã thực hiện các thay đổi trên những bước đó.
</details>

---
**Tags:** #data-engineering #audit #logging #governance #concept #intermediate
