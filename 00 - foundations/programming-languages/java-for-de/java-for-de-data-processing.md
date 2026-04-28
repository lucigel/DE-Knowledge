# Java for DE — Data Processing Patterns

## ❓ Vấn đề

Nhiều pipeline Java fail không phải vì business logic sai, mà vì “xử lý dữ liệu thiếu an toàn”:

- đọc file quá lớn → OOM
- stream pipeline khó debug nếu không có cấu trúc rõ
- dirty rows làm crash toàn batch

## 💡 Giải pháp & Tư duy

Chuẩn hóa một flow xử lý dữ liệu “production-friendly”:

- dùng Stream API để mô tả transformation rõ như SQL
- đọc file lớn theo streaming thay vì load toàn bộ
- bắt lỗi theo từng row/nhóm để **degrade gracefully**

Mục tiêu là giữ throughput ổn định và có thể truy vết khi có incident.

## 🔧 Công cụ / Khái niệm ra đời

- **Stream API**: `filter → map → group → aggregate → sort`
- **File I/O chiến lược**: file nhỏ dùng `Files.*`, file lớn dùng `BufferedReader`
- **Exception handling**: `try-with-resources` để tránh leak; catch ở row-level để skip/log

## 📌 Key Concepts

- **Stream là pipeline, không phải data store**: chỉ chạy khi có terminal operations (`collect`, `sum`, `forEach`)
- **Grouping trong Stream ~ SQL GROUP BY**: dễ map tư duy analytics sang code
- **`readAllLines()` chỉ hợp file nhỏ**: file GB-level phải đọc streaming để giữ memory footprint ổn định
- **Try-with-resources là default**: đảm bảo tài nguyên luôn được đóng
- **Dirty rows cần “cô lập”**: skip/log row lỗi thay vì giết cả batch

## 💻 Code Example

```java
import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.math.BigDecimal;
import java.util.HashMap;
import java.util.Map;

public class JavaDataProcessingExample {
    public static void main(String[] args) {
        Map<String, BigDecimal> revenueByCategory = new HashMap<>();

        try (BufferedReader br = new BufferedReader(new FileReader("orders.csv"))) {
            String line;
            br.readLine(); // skip header

            while ((line = br.readLine()) != null) {
                try {
                    String[] parts = line.split(",");
                    String category = parts[1].trim();
                    BigDecimal amount = new BigDecimal(parts[2].trim());
                    revenueByCategory.merge(category, amount, BigDecimal::add);
                } catch (RuntimeException rowError) {
                    System.err.println("Skip bad row: " + line);
                }
            }
        } catch (IOException e) {
            System.err.println("I/O error: " + e.getMessage());
        }

        revenueByCategory.forEach((k, v) -> System.out.println(k + " -> " + v));
    }
}
```

## 🔗 Related Notes

- [[java-for-de-core]] — nền tảng runtime/data types/collections.
- [[java-for-de-production-patterns]] — null-safety, logging, libraries.
- [[sql-fundamentals]] — map tư duy SQL sang Stream transformations.

## 🧠 Quiz

**Q1: Vì sao `try-with-resources` nên là mặc định khi đọc file hoặc mở DB connection?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Java tự động gọi `close()` khi kết thúc khối `try`, kể cả khi có exception. Điều này tránh resource leak và giảm rủi ro treo service do cạn file descriptors/connections.
</details>

**Q2: Điểm giống nhau quan trọng giữa Stream API và SQL là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Cả hai mô tả pipeline xử lý theo các bước lọc, biến đổi, gom nhóm, tính toán. Điều này giúp giữ tư duy analytics nhất quán khi chuyển sang Java code.
</details>

**Q3: Với file CSV 10GB, vì sao `readAllLines()` là anti-pattern?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó cố tải toàn bộ file vào RAM và dễ gây OOM. Cách đúng là đọc streaming theo dòng để giữ memory ổn định.
</details>

---
**Tags:** #data-engineering #java #batch-processing #concept #intermediate
