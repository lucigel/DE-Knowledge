---
tags:
  - java
  - pattern
  - libraries
  - data-processing
---

# 7. Java DE Patterns & Libraries

Trong quá trình xử lý dữ liệu với Java, có một số "Pattern" (Khuôn mẫu thiết kế) và Thư viện được dùng đi dùng lại ở khắp mọi dự án.

## 1. POJO (Plain Old Java Object) & Lombok
Trong Data Engineering, chúng ta thường "Map" một dòng dữ liệu (từ CSV/JSON/DB) thành một Object (Đối tượng) để dễ thao tác thay vì xử lý chuỗi trực tiếp. Dạng Object này được gọi là POJO (chỉ chứa Data, không chứa Logic phức tạp).

**Cách viết truyền thống (Dài dòng):**
```java
public class Customer {
    private String id;
    private String name;

    public Customer(String id, String name) {
        this.id = id;
        this.name = name;
    }
    public String getId() { return id; }
    public void setId(String id) { this.id = id; }
    // ... thêm Getter/Setter cho name
}
```

**Cách viết với thư viện Lombok:**
Sử dụng Annotation `@Data`, Lombok tự động sinh ra Get/Set/Constructor khi biên dịch, code cực kỳ gọn:
```java
import lombok.Data;

@Data // Tự sinh mọi thứ cần thiết
public class Customer {
    private String id;
    private String name;
}
```

## 2. Xử lý Null an toàn bằng Optional
`NullPointerException` (NPE) là lỗi phổ biến nhất trong Java (được gọi là sai lầm tỷ đô). Để tránh việc code sập khi lấy ra dữ liệu bị thiếu (`null`), Java 8 giới thiệu `Optional`.

```java
// Giả sử hàm lookupDatabase có thể không tìm thấy User và trả về null
String username = lookupDatabase("U123"); 

// Dùng Optional bọc biến đó lại
Optional<String> optName = Optional.ofNullable(username);

// Lấy giá trị an toàn, nếu null thì gán bằng "Unknown"
String finalName = optName.orElse("Unknown"); 
```

## 3. Quản lý Categorical Data bằng Enum
Với những trường dữ liệu có số lượng giá trị cố định (VD: Trạng thái đơn hàng, Phân loại người dùng), tuyệt đối không dùng String để so sánh (vì rất dễ gõ sai chính tả `ACTIVE` thành `ACTVE`).

```java
// Khai báo Enum
public enum Status { 
    ACTIVE, 
    INACTIVE, 
    PENDING,
    BANNED
}

// Xử lý dữ liệu
Status userStatus = Status.ACTIVE;
if (userStatus == Status.BANNED) {
    System.out.println("Tài khoản bị khóa");
}
```

## 4. Hệ Sinh Thái Thư Viện DE Cực Phổ Biến
Thay vì code tay, hãy import (qua Maven/Gradle) các thư viện sau:

| Thư Viện | Dùng Để Làm Gì? |
|---|---|
| **Jackson / Gson** | Xử lý file JSON cực mạnh (Parse JSON string thành POJO). Mặc định dùng trong nhiều Framework. |
| **Apache Commons CSV** | Đọc ghi file CSV, tự động xử lý các rắc rối (dấu phẩy nằm trong ngoặc kép, ký tự xuống dòng). |
| **Apache POI** | Xử lý file Excel (`.xlsx`, `.xls`). |
| **JDBC + HikariCP** | Kết nối Database Relational (PostgreSQL, MySQL). HikariCP dùng để quản lý Connection Pool cực kỳ nhanh. |
| **SLF4J / Logback** | Thư viện ghi Log hệ thống thay vì dùng `System.out.println()`. |
