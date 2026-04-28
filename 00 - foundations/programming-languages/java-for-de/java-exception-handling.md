---
tags:
  - java
  - exception
  - data-processing
---

# 6. Java Exception Handling - Xử Lý Ngoại Lệ

Khi làm Data Pipeline, dữ liệu rác (Dirty Data) là điều không thể tránh khỏi. Dòng thứ 1 triệu có thể chứa chữ "NaN" thay vì một số nguyên. Nếu không bắt lỗi (Catch), pipeline của bạn sẽ **chết ngang (Crash)**.

## 1. Cơ chế Try - Catch - Finally
Đây là cách cơ bản nhất để "bọc" vùng code có khả năng sinh lỗi.

```java
String rawSalary = "1000A"; // Dữ liệu bị lỗi (có chữ A)

try {
    // Cố gắng chuyển string thành số nguyên
    int salary = Integer.parseInt(rawSalary); 
    System.out.println("Lương là: " + salary);
    
} catch (NumberFormatException e) {
    // Nếu bị lỗi định dạng số, sẽ nhảy vào đây
    // Thay vì crash, chúng ta có thể ghi log hoặc gán giá trị mặc định
    System.err.println("Dữ liệu rác không thể parse: " + rawSalary);
    System.err.println("Lỗi chi tiết: " + e.getMessage());
    
} catch (Exception e) {
    // Bắt toàn bộ các lỗi khác không lường trước được
    e.printStackTrace(); 
    
} finally {
    // Khối code NÀY LUÔN CHẠY dù có lỗi hay không.
    // Thường dùng để dọn dẹp hoặc đóng kết nối mạng.
    System.out.println("Kết thúc xử lý dòng dữ liệu.");
}
```

## 2. Tử Huyệt Resource Leak & Try-with-resources
> [!CAUTION] Lỗi cực kỳ nguy hiểm
> Khi bạn mở 1 file để đọc, hoặc mở 1 kết nối đến Database (JDBC), bạn chiếm dụng 1 "cổng" (Resource / File Descriptor) của Hệ điều hành. Nếu code chạy xong mà bạn **quên đóng**, OS sẽ hết cổng và server bị treo cứng.

Để giải quyết triệt để, Java 7 đưa ra cú pháp **Try-with-resources**. Bất cứ đối tượng nào được khai báo trong dấu `(...)` của `try`, Java sẽ **tự động gọi hàm `close()`** khi kết thúc hoặc khi bị lỗi.

```java
// Khai báo việc mở file ngay trong ngoặc đơn của "try"
try (BufferedReader br = new BufferedReader(new FileReader("data.csv"))) {
    
    String line = br.readLine();
    // Gặp lỗi crash ở đây cũng không sao...
    // Java vẫn TỰ ĐỘNG ĐÓNG BufferedReader và FileReader
    
} catch (IOException e) {
    System.out.println("Không tìm thấy file: " + e.getMessage());
}
// KHÔNG cần khối finally để close() thủ công nữa.
```
