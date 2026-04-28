---
tags:
  - java
  - architecture
  - environment
  - foundation
---

# 1. Kiến trúc Java, Đặc điểm Cốt lõi & Môi trường Setup

## 1. Tại sao DE lại cần Java?
Ngôn ngữ "vua" trong Big Data là Java và Scala (dựa trên máy ảo Java). Hadoop, Spark, Flink, Kafka đều được viết bằng hệ sinh thái Java. 

Hiểu Java giúp bạn:
- Viết được mã xử lý (Data processing logic).
- Hiểu được **lỗi (Stack trace)** khi các framework Big Data bị crash.
- Tối ưu hóa được **bộ nhớ (Memory/RAM)** khi xử lý lượng lớn dữ liệu.

## 2. Kiến trúc & Cốt lõi: Java = Strongly Typed + OOP + JVM

Đây là 3 đặc điểm làm nên sự ổn định của Java trong xử lý dữ liệu lớn.

### Strongly Typed (Định kiểu mạnh)
Trong Python, bạn có thể gán `x = 5` rồi `x = "hello"`. Trong Java, **KHÔNG THỂ**.
Bạn bị ép phải khai báo kiểu dữ liệu tường minh từ đầu. Lợi ích cực lớn cho Data:
- Lỗi sai lệch kiểu dữ liệu được bắt ngay lúc **Compile** (trước khi chạy).
- Tránh được việc chạy pipeline 3 tiếng đồng hồ rồi mới báo lỗi `TypeError` như Python.

### Compile & JVM (Chạy mọi nơi)
Luồng chạy của Java:
`Source Code (.java)` -> **`Compiler (javac)`** -> `Bytecode (.class)` -> **`JVM (Java Virtual Machine)`** -> Máy tính thực thi.
- Code viết 1 lần, mang file `.class` chạy trên Linux (Server), Windows, hay Mac đều được.
- **JVM Garbage Collection:** Tự động dọn dẹp RAM. Tuy nhiên với Big Data, cần cẩn thận để không sinh quá nhiều rác khiến JVM bị nghẽn.

### Cấu trúc Thư mục (Packages)
- Java tổ chức file chặt chẽ theo **Package**. (Khai báo đầu file: `package com.myproject.data;`)
- Tránh trùng tên class. Muốn dùng từ package khác phải `import`.

## 3. Môi trường Cơ bản (JDK & IDE)
Để bắt đầu code, bạn cần cài đặt 2 công cụ cốt lõi:
1. **JDK (Java Development Kit):** Chứa Compiler và JVM. 
   - *Khuyên dùng:* **Java 11 hoặc Java 17** (Bản LTS, tương thích tốt với Hadoop/Spark).
   - *Download từ:* Amazon Corretto hoặc Adoptium.
2. **IDE (Trình soạn thảo):**
   - **IntelliJ IDEA (Community):** Công cụ đỉnh cao nhất cho Java. Khuyên dùng tuyệt đối.

## 4. Build Tools (Quản lý Dependency)
Làm Data Engineering, bạn sẽ cần hàng đống thư viện (Đọc CSV, JSON, Kafka client). Thay vì tải tay, hãy dùng Build Tools.

### Maven (Chuẩn mực)
- Cấu hình bằng file **`pom.xml`** (XML format).
- Mặc định trong 90% các dự án Enterprise Big Data (Hadoop, Flink).
```xml
<!-- Khai báo thư viện, Maven tự tải -->
<dependencies>
    <dependency>
        <groupId>com.fasterxml.jackson.core</groupId>
        <artifactId>jackson-databind</artifactId>
        <version>2.15.2</version>
    </dependency>
</dependencies>
```

### Gradle (Hiện đại)
- Cấu hình bằng file **`build.gradle`** (Groovy/Kotlin format).
- Cú pháp ngắn gọn, build nhanh. Cực kỳ phổ biến trong Android và các backend hiện đại.
```groovy
dependencies {
    implementation 'com.fasterxml.jackson.core:jackson-databind:2.15.2'
}
```
> [!TIP]
> Bắt đầu, hãy **chọn Maven**. Rất nhiều tutorial và repo mẫu của Spark, Flink đều sử dụng `pom.xml`.
