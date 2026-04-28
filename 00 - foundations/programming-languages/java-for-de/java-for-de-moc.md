# Java for DE — MOC

> Track `java-for-de` tập trung vào những phần Java cần nhất cho Data Engineering, đặc biệt khi bạn làm việc với hệ sinh thái JVM như Spark, Flink, Kafka.

## Learning Flow

```text
java-for-de-core
→ java-for-de-data-processing
→ java-for-de-production-patterns
```

## Core Notes

- [[java-for-de-core]] — runtime mindset, data types, collections cho in-memory processing.
- [[java-for-de-data-processing]] — stream transformations, file I/O, exception strategy trong pipeline.
- [[java-for-de-production-patterns]] — modeling patterns, null safety, logging/libraries cho production.

## Related Notes

- [[python-for-de-moc]] — cách phối hợp Python và Java trong DE stack.
- [[sql-fundamentals]] — tư duy SQL mapping sang stream transformations.
- [[performance-scalability]] — nền tảng scale và tối ưu performance.

## 🧠 Quiz

**Q1: Vì sao Java track nên đi theo core → processing → production?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì bạn cần nắm runtime/data structures trước, rồi mới tối ưu logic xử lý dữ liệu, và cuối cùng mới harden code cho production với patterns/libraries phù hợp.
</details>

---
**Tags:** #data-engineering #java #foundation #moc #intermediate
