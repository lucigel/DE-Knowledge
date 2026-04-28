# Data Pipeline Reliability Patterns

## ❓ Vấn đề

Pipeline không fail "toàn phần" ngay lập tức; thường fail từng phần, fail ngầm, hoặc fail theo chu kỳ. Nếu thiếu reliability patterns, team khó:

- phát hiện lỗi sớm
- rollback an toàn
- giữ data quality ổn định

## 💡 Giải pháp & Tư duy

Reliability không phải một tool, mà là tập pattern xuyên suốt từ ingestion đến serving:

- validate sớm
- isolate lỗi
- có cơ chế retry/compensation
- có trạng thái rõ cho từng run

## 🔧 Công cụ / Khái niệm ra đời

- **Write-Audit-Publish (WAP)**
- **Dead-letter queue (DLQ)**
- **Retry with backoff + circuit breaker mindset**
- **Run metadata + lineage + observability**

## 📌 Key Concepts

- **Fail fast ở critical checks**: schema/contract mismatch nên dừng sớm
- **Fail soft ở bad records**: isolate records lỗi vào DLQ thay vì giết toàn pipeline
- **Immutable staging** giúp replay/backfill an toàn
- **Quality gates** trước publish giảm downstream blast radius

## 💻 Code Example

```text
Ingest -> Staging -> Validation -> Audit checks -> Publish -> Monitoring
                          | failed records |
                          +--> DLQ
```

```sql
-- Simple audit check example
SELECT COUNT(*) AS row_count
FROM staging.orders
WHERE order_id IS NULL;
```

## 🔗 Related Notes

- [[data-validation]] — quality dimensions và practical checks.
- [[airflow-overview]] — orchestration patterns cho retries/dependencies.
- [[audit-logging]] — reliability gắn liền với traceability.

## 🧠 Quiz

**Q1: Vì sao DLQ quan trọng trong production pipelines?**
<details>
<summary>👁️ Xem đáp án</summary>
DLQ giúp cô lập dữ liệu lỗi để pipeline chính tiếp tục chạy, giảm downtime và cho phép xử lý lỗi có kiểm soát sau đó.
</details>

---
**Tags:** #data-engineering #system-design #reliability #pipeline #concept #intermediate
