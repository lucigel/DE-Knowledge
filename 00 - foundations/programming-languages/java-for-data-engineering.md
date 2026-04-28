## ❓ Vấn đề

Nhiều bạn làm Data Engineering dùng Python rất nhanh, nhưng khi pipeline chạy ở quy mô lớn thì gặp bottleneck về hiệu năng, memory, và khả năng đọc lỗi runtime từ các engine JVM (Spark, Flink, Kafka). Nếu chỉ biết API bề mặt mà không hiểu Java/JVM, việc debug production incident sẽ rất chậm.

## 💡 Giải pháp & Tư duy

Không cần trở thành Java backend engineer full-time, nhưng Data Engineer nên nắm "Java đủ sâu để vận hành hệ thống data": hiểu JVM, kiểu dữ liệu, collections, stream processing, file IO, và exception handling.

Tư duy thực tế:
- Python giúp tăng tốc development.
- Java/JVM giúp hiểu engine internals và viết thành phần hiệu năng cao.
- Kết hợp hai lớp này giúp bạn vừa ship nhanh vừa giữ ổn định production.

## 🔧 Công cụ / Khái niệm ra đời

Java trong DE thường xuất hiện ở 3 lớp:
- **Engine layer:** Spark, Flink, Kafka, Hadoop đều JVM-based.
- **Processing layer:** xử lý in-memory bằng `Collections` và `Stream API`.
- **Integration layer:** đọc/ghi file, parse JSON/CSV, kết nối DB qua JDBC.

## 📌 Key Concepts

- **JVM-first mindset:** hiểu GC, heap pressure, object allocation giúp giải thích vì sao job bị chậm hoặc OOM.
- **Type safety:** Java bắt lỗi kiểu ngay lúc compile, giảm rủi ro fail trễ ở runtime sau nhiều giờ chạy pipeline.
- **Data structure choice matters:** chọn sai `List/Set/Map` có thể làm pipeline chậm đáng kể khi dữ liệu tăng.
- **Stream API gần với SQL/Spark mindset:** `filter -> map -> group -> aggregate -> sort` giúp code data transformation rõ ràng.
- **I/O strategy quyết định độ ổn định:** file nhỏ có thể load hết, file lớn phải đọc streaming để tránh tràn RAM.
- **Exception handling là bắt buộc:** dữ liệu bẩn luôn tồn tại; code cần fail-safe thay vì crash toàn job.
- **Production libraries giảm rủi ro:** dùng Jackson, Commons CSV, SLF4J, HikariCP thay vì tự viết parser/kết nối thủ công.

## 💻 Code Example

```java
import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.math.BigDecimal;
import java.util.HashMap;
import java.util.Map;

public class RevenueAggregator {
    public static void main(String[] args) {
        Map<String, BigDecimal> revenueByCategory = new HashMap<>();

        // Stream large CSV line-by-line to avoid loading whole file into memory
        try (BufferedReader br = new BufferedReader(new FileReader("orders.csv"))) {
            String line;
            br.readLine(); // skip header

            while ((line = br.readLine()) != null) {
                String[] parts = line.split(",");
                if (parts.length < 3) {
                    continue; // dirty row, skip safely
                }

                String category = parts[1].trim();
                BigDecimal amount = new BigDecimal(parts[2].trim());

                // Aggregate like SQL: SUM(amount) GROUP BY category
                revenueByCategory.merge(category, amount, BigDecimal::add);
            }
        } catch (IOException e) {
            System.err.println("I/O error while processing file: " + e.getMessage());
        } catch (NumberFormatException e) {
            System.err.println("Invalid numeric value in input data: " + e.getMessage());
        }

        revenueByCategory.forEach((category, total) ->
            System.out.println(category + " -> " + total)
        );
    }
}
```

## 🔗 Related Notes

- [[java-for-de-moc]] — lộ trình chi tiết cho toàn bộ Java track.
- [[java-python-de]] — khi nào dùng Python, khi nào dựa vào JVM engines.
- [[sql-fundamentals]] — mapping giữa SQL aggregation và Java Stream/data structures.
- [[advanced-sql-technique]] — tư duy phân tích dữ liệu nâng cao trước khi tối ưu runtime.

## 🧠 Quiz

**Q1: Vì sao Data Engineer cần hiểu Java dù viết pipeline chủ yếu bằng Python?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì phần lớn data engines chạy trên JVM. Hiểu Java/JVM giúp debug stack trace, đọc hành vi memory/GC, và tối ưu job ở production thay vì chỉ sửa ở layer API Python.
</details>

**Q2: Khi xử lý file CSV rất lớn trong Java, vì sao không nên dùng cách đọc toàn bộ file vào RAM?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì dễ gây `OutOfMemoryError` và làm job không ổn định. Nên đọc theo dòng (`BufferedReader`) để giữ memory footprint thấp và xử lý streaming.
</details>

**Q3: Tại sao `BigDecimal` phù hợp hơn `double` cho dữ liệu tài chính?**
<details>
<summary>👁️ Xem đáp án</summary>
`double` dùng floating-point nên có sai số nhị phân; `BigDecimal` cho phép tính toán decimal chính xác, tránh sai lệch tổng tiền/revenue.
</details>

---
**Tags:** #data-engineering #java #foundation #concept #intermediate
