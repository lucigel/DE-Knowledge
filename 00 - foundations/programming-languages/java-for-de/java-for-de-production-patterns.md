# Java for DE — Production Patterns

## ❓ Vấn đề

Code Java chạy được local chưa chắc chạy ổn trong production. Các vấn đề hay gặp trong data services/pipelines:

- data model khó maintain, dễ drift
- null handling lỏng lẻo gây NPE ở runtime
- parse CSV/JSON thủ công dễ sai với dirty/edge cases
- logging thiếu cấu trúc nên incident điều tra rất lâu

## 💡 Giải pháp & Tư duy

Dùng các patterns/libraries đã “battle-tested” trong Java ecosystem:

- chuẩn hóa data model (POJO/record, enum cho categorical fields)
- null-safety ở boundary bằng `Optional`
- dùng thư viện chuẩn cho CSV/JSON + logging

Mục tiêu là tăng maintainability và rút ngắn thời gian xử lý sự cố.

## 🔧 Công cụ / Khái niệm ra đời

- **Modeling patterns**: POJO/record, `Enum` cho trạng thái/loại
- **Null handling**: `Optional` encode “có thể thiếu kết quả” rõ ràng
- **Library stack phổ biến**: Jackson, Apache Commons CSV, JDBC + HikariCP, SLF4J/Logback

## 📌 Key Concepts

- **Enum giảm bug về data quality**: tránh typo khi dùng `String` cho status
- **Optional nên dùng ở boundary**: ví dụ lookup từ DB/API có thể không có dữ liệu
- **Không parse CSV phức tạp bằng `split(',')`**: quoted fields/newline sẽ phá logic
- **Connection pooling là bắt buộc**: HikariCP giảm chi phí mở/đóng connection liên tục
- **Structured logging quan trọng hơn print**: filter theo job/run/request id dễ hơn

## 💻 Code Example

```java
import java.util.Optional;

enum UserStatus { ACTIVE, INACTIVE, BANNED }

record Customer(String id, String name, UserStatus status) {}

public class JavaProductionPatternsExample {
    static Optional<Customer> findCustomerById(String id) {
        if ("C001".equals(id)) {
            return Optional.of(new Customer("C001", "An", UserStatus.ACTIVE));
        }
        return Optional.empty();
    }

    public static void main(String[] args) {
        Customer customer = findCustomerById("C404")
            .orElse(new Customer("UNKNOWN", "Unknown", UserStatus.INACTIVE));

        if (customer.status() == UserStatus.BANNED) {
            System.out.println("Block processing for banned customer");
            return;
        }

        // In production, replace with SLF4J logger
        System.out.println("Process customer: " + customer.id());
    }
}
```

## ⚠️ Gotchas & Common Mistakes

- dùng `Optional` làm field trong entity/JPA class thay vì boundary returns → gây rối serialization/ORM mapping
- catch `Exception` quá rộng → che root cause thật
- dùng `System.out.println()` thay vì logging framework có level/context

## 🔗 Related Notes

- [[java-for-de-core]] — nền tảng về kiểu dữ liệu và collections.
- [[java-for-de-data-processing]] — tổ chức pipeline an toàn khi đọc file/dirty data.
- [[java-for-de-moc]] — learning flow cho Java track.

## 🧠 Quiz

**Q1: Khi nào nên dùng `Enum` thay vì `String`?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi trường có tập giá trị hữu hạn (status/type/channel). `Enum` giúp compile-time safety và giảm typo bugs.
</details>

**Q2: Vì sao `Optional` nên xuất hiện ở return boundary thay vì fields?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó phù hợp để biểu diễn “có thể không có kết quả” ở API boundary. Đặt trong fields thường gây rối cho serialization và ORM mapping.
</details>

**Q3: Lợi ích chính của HikariCP là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó quản lý connection pooling, giảm latency và chi phí tạo connection liên tục, giúp tăng throughput và ổn định hệ thống.
</details>

---
**Tags:** #data-engineering #java #production #pattern #concept #intermediate
