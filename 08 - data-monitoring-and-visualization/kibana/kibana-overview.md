# Kibana Overview

## ❓ Vấn đề Tool này giải quyết

Khi hệ thống gặp sự cố, metrics chỉ cho biết **có chuyện gì đó đang sai**, nhưng thường không nói chi tiết lỗi nào, request nào, log message nào hay trace nào gây ra vấn đề. Team cần một công cụ để:

- search logs nhanh
- lọc theo thời gian, service, level, request ID
- điều tra lỗi production
- dựng dashboard log-centric

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Kibana là giao diện trực quan đi cùng Elasticsearch.

### 1. Search UI cho logs/documents

Nó cho phép người dùng search, filter và explore dữ liệu đã được index vào Elasticsearch.

### 2. Discover, dashboards, visualizations

- **Discover** để search và inspect raw documents/logs
- **Dashboards** để tổng hợp visualizations
- **Saved searches / visualizations** để tái sử dụng

### 3. KQL và filters

Kibana thường dùng **KQL (Kibana Query Language)** hoặc filter UI để người dùng tương tác với log/search data.

### 4. Vai trò trong observability stack

Kibana rất mạnh khi làm:

- log analytics
- troubleshooting
- security event exploration
- search-driven dashboards

## 💻 Code Example

```text
service.name : "payment-service" and log.level : "ERROR"
```

```text
@timestamp >= now-15m and message : "timeout"
```

## ⚠️ Gotchas & Common Mistakes

- **Xem Kibana như storage**: nó chỉ là UI, dữ liệu nằm trong Elasticsearch.
- **Logs không có structure tốt**: Kibana search sẽ rất khó dùng nếu ingest logs lộn xộn.
- **Index design kém**: retention, mappings và shard strategy ảnh hưởng lớn đến usability.
- **Dùng Kibana cho BI kiểu warehouse**: không phải thế mạnh chính của nó.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"kibana elasticsearch architecture"`
- `"kibana discover dashboard workflow"`
- `"elk stack observability architecture"`
- Nguồn gợi ý: Elastic docs

## 🔗 Related Notes

- [[elasticsearch-overview]] — Kibana là lớp UI đi cùng Elasticsearch.
- [[elasticsearch-query-dsl]] — nhiều search/filter semantics trong Kibana dựa trên capabilities của Elasticsearch.
- [[audit-logging]] — audit logs thường được search và phân tích qua Kibana.
- [[grafana-overview]] — Grafana và Kibana giải quyết hai kiểu visualization khác nhau.

## 🧠 Quiz

**Q1: Kibana giải quyết bài toán gì mà metrics dashboard không làm tốt?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó giúp điều tra chi tiết ở mức log/document: message cụ thể, request cụ thể, exception cụ thể, và filter/search sâu theo nhiều trường metadata.
</details>

**Q2: Vì sao Kibana phụ thuộc mạnh vào chất lượng logs/indexing?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nếu logs thiếu structure, mapping kém hoặc ingest sai field types, việc search/filter/aggregate trong Kibana sẽ rất khó hoặc cho kết quả kém hữu ích.
</details>

**Q3: Kibana có phải BI tool kiểu Superset không?**
<details>
<summary>👁️ Xem đáp án</summary>
Không. Kibana mạnh nhất khi làm việc với search/log-centric workflows trên Elasticsearch, không phải semantic BI trên warehouse data như Superset.
</details>

---
**Tags:** #data-engineering #kibana #logging #observability #tool #intermediate
