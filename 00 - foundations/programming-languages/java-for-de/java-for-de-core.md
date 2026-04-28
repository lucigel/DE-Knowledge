# Java for DE — Core

## ❓ Vấn đề

Nhiều bạn học Java theo kiểu rời rạc: JVM một chút, data types một chút, collections một chút. Đến lúc pipeline chậm hoặc OOM thì khó nối các mảnh kiến thức để debug nhanh.

## 💡 Giải pháp & Tư duy

Gộp phần nền tảng thành một flow liền mạch:

- hiểu JVM để biết code chạy thế nào ở runtime
- chọn data types đúng để giảm memory overhead và lỗi số học
- chọn collections theo access pattern để tối ưu in-memory processing

## 🔧 Công cụ / Khái niệm ra đời

`Java core` cho DE có 3 lớp:

- **Runtime layer**: JDK/JVM, compile-time type checking, garbage collection
- **Data representation**: primitive/wrapper, `StringBuilder`, `BigDecimal`
- **In-memory processing**: `List`, `Set`, `Map`, và lựa chọn implementation theo workload

## 📌 Key Concepts

- **Strong typing giúp fail sớm**: nhiều lỗi schema/type được bắt ở compile-time thay vì fail sau nhiều giờ chạy job
- **JVM là nền của Spark/Flink/Kafka**: hiểu heap/object allocation giúp phân tích nguyên nhân chậm/OOM
- **Primitive vs Wrapper**: primitives nhẹ hơn; wrappers cần khi làm việc với collections hoặc nullable values
- **StringBuilder cho heavy concatenation**: nối chuỗi trong loop bằng `+` tạo nhiều object rác
- **BigDecimal cho finance metrics**: tránh sai số floating-point khi tính revenue/tax/balance
- **Chọn collection theo access pattern**: lookup nhanh dùng `HashMap`, deduplicate dùng `HashSet`, cần order dùng `LinkedHash*`

## 💻 Code Example

```java
import java.math.BigDecimal;
import java.util.*;

public class JavaCoreForDEExample {
    public static void main(String[] args) {
        List<String> rawUserIds = List.of("U1", "U2", "U1", "U3");
        Set<String> uniqueUserIds = new HashSet<>(rawUserIds);

        Map<String, BigDecimal> revenueByCategory = new HashMap<>();
        revenueByCategory.merge("books", new BigDecimal("19.99"), BigDecimal::add);
        revenueByCategory.merge("books", new BigDecimal("10.01"), BigDecimal::add);

        StringBuilder sb = new StringBuilder("INSERT INTO audit_log(event) VALUES ");
        int index = 0;
        for (String userId : uniqueUserIds) {
            if (index++ > 0) sb.append(", ");
            sb.append("('processed_").append(userId).append("')");
        }

        System.out.println(uniqueUserIds);
        System.out.println(revenueByCategory);
        System.out.println(sb);
    }
}
```

## 🔗 Related Notes

- [[java-for-de-data-processing]] — bước tiếp theo: stream API, file I/O, exception handling.
- [[java-for-de-production-patterns]] — hardening code cho production.
- [[java-for-de-moc]] — learning flow tổng thể của Java track.

## 🧠 Quiz

**Q1: Khi nào nên dùng `BigDecimal` thay vì `double` trong DE?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi xử lý dữ liệu tài chính hoặc KPI cần độ chính xác decimal cao. `double` có sai số nhị phân nên dễ lệch tổng.
</details>

**Q2: Vì sao `StringBuilder` tốt hơn `+` trong loop lớn?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì `String` immutable, mỗi lần nối bằng `+` tạo object mới. `StringBuilder` mutable nên giảm allocation và giảm áp lực GC.
</details>

---
**Tags:** #data-engineering #java #foundation #concept #intermediate
