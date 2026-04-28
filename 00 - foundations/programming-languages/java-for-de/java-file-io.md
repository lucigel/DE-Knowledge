---
tags:
  - java
  - io
  - data-processing
---

# 5. Java File IO - Nhập Xuất Dữ Liệu

Đọc/Ghi file là công việc hàng ngày của một Data Engineer. 
Có 2 chiến lược đọc file: Đọc file nhỏ (load hết vào RAM) và Đọc file khổng lồ (đọc từng dòng một để tránh `OutOfMemoryException`).

## 1. Đọc/Ghi File Nhỏ (Java 11+)
Nếu file cấu hình, file log dung lượng vài MB, dùng bộ thư viện `java.nio.file.Files` là nhanh và ngắn gọn nhất.

```java
import java.nio.file.Files;
import java.nio.file.Path;

// --- ĐỌC FILE ---
Path path = Path.of("data/config.json");

// Cách 1: Đọc toàn bộ thành 1 String
String content = Files.readString(path);

// Cách 2: Đọc toàn bộ, mỗi dòng là 1 phần tử trong List
List<String> lines = Files.readAllLines(path);


// --- GHI FILE ---
Path outPath = Path.of("data/output.txt");

// Ghi toàn bộ chuỗi
Files.writeString(outPath, "Nội dung cần ghi");

// Ghi danh sách các dòng
List<String> results = List.of("Dòng 1", "Dòng 2");
Files.write(outPath, results);
```

## 2. Đọc File Khổng Lồ (Big Data CSV/Log)
> [!WARNING] Cảnh báo RAM
> Nếu bạn dùng `readAllLines()` cho một file CSV nặng 10GB, chương trình sẽ crash ngay lập tức vì không đủ RAM.

Giải pháp: Sử dụng **`BufferedReader`**. Nó mở một "đường ống", chỉ lấy một lượng nhỏ dữ liệu mỗi lần để xử lý, sau đó vứt đi và lấy tiếp.

```java
import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;

// Sử dụng Try-with-resources để TỰ ĐỘNG ĐÓNG file sau khi đọc xong
try (BufferedReader br = new BufferedReader(new FileReader("data/huge_data.csv"))) {
    String line;
    // Đọc từng dòng cho đến khi hết file (line = null)
    while ((line = br.readLine()) != null) {
        
        // --- Xử lý Data ngay tại đây ---
        // (Ví dụ: parse dòng, tính toán, hoặc đẩy vào Kafka)
        
    }
} catch (IOException e) {
    System.err.println("Lỗi khi đọc file: " + e.getMessage());
}
```

> [!TIP]
> Trong thực tế, để parse CSV file lớn một cách an toàn (tránh lỗi dấu phẩy nằm trong ngoặc kép), chúng ta hiếm khi code tay bằng `readLine()`, mà sẽ dùng các thư viện chuyên dụng như **Apache Commons CSV** hoặc **OpenCSV** bọc bên ngoài.
