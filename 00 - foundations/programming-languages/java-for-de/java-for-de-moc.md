## ❓ Vấn đề

Trong `programming-languages`, phần Java đang có nhiều note tốt nhưng tản ra, naming/link cũ dễ broken và khó nhìn thành một learning path thống nhất.

## 💡 Giải pháp & Tư duy

Dùng note này như MOC cho toàn bộ Java track: đi từ nền tảng runtime (JVM) -> data structures -> processing -> IO/error handling -> patterns/libraries. Cách này bám đúng luồng làm pipeline thực tế: đọc dữ liệu, chuẩn hóa model, xử lý in-memory, validate lỗi, rồi output.

## 🔧 Công cụ / Khái niệm ra đời

Java track cho Data Engineering gồm:
- JVM fundamentals để hiểu Spark/Flink/Kafka behavior.
- Core Java APIs (`Collections`, `Stream`, `NIO`) để viết data logic an toàn.
- Engineering patterns (`Optional`, `Enum`, logging, CSV/JSON libs) để code production-grade.

## 📌 Java Learning Path (MOC)

1. [[java-for-data-engineering]] — note tổng quan chuẩn hóa cho Java trong DE.
2. [[java-architecture-core]] — JVM, strongly typed, build tools.
3. [[java-data-types-for-de]] — primitives/wrappers, `StringBuilder`, `BigDecimal`.
4. [[java-collections-framework]] — `List`, `Set`, `Map`, chọn cấu trúc đúng bài toán.
5. [[java-stream-api]] — pipeline style (`filter/map/grouping/sort/aggregate`).
6. [[java-file-io]] — đọc ghi file nhỏ/lớn an toàn bộ nhớ.
7. [[java-exception-handling]] — try-catch, try-with-resources, chống crash pipeline.
8. [[java-de-patterns-libraries]] — POJO, Optional, Enum, Jackson, Commons CSV, JDBC.

## 🔗 Related Notes

- [[java-python-de]] — góc nhìn hybrid Python + JVM trong DE stack.
- [[sql-fundamentals]] — tư duy query/aggregation song song với Stream API.
- [[kafka-internals]] — ví dụ thực tế engine JVM trong ingestion layer.

---
**Tags:** #data-engineering #java #foundation #concept #intermediate
