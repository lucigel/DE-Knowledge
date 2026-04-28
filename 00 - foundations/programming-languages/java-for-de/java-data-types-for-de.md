---
tags:
  - java
  - datatype
  - data-processing
---

# 2. Kiểu dữ liệu trong Java cho Data Engineering

Khác với Python (kiểu tự do), Java phân biệt rất rõ ràng giữa các loại dữ liệu. Trong Data Engineering, chọn sai kiểu không chỉ làm tốn RAM mà còn gây sai số tính toán.

## 1. Primitives (Nguyên thủy) vs Wrapper Classes

| Kiểu dữ liệu | Primitives (Nhanh, nhẹ) | Wrapper Class (Nặng hơn, dùng làm Object) |
|---|---|---|
| Số nguyên | `int`, `long` | `Integer`, `Long` |
| Số thực | `double`, `float` | `Double`, `Float` |
| Đúng/Sai | `boolean` | `Boolean` |

- **Primitives (`int`, `double`...):** Không thể chứa giá trị `null`. Cực kỳ nhẹ trong RAM. Thường dùng trong các vòng lặp tính toán hiệu suất cao.
- **Wrapper Classes (`Integer`, `Double`...):** CÓ THỂ chứa giá trị `null`. BẮT BUỘC phải dùng Wrapper khi làm việc với `Collections` (List, Map).

```java
// KHÔNG THỂ DÙNG primitive trong List
// List<int> numbers = new ArrayList<>(); -> BÁO LỖI

// BẮT BUỘC dùng Wrapper
List<Integer> numbers = new ArrayList<>();
```

## 2. Xử lý Text (Chuỗi)
Dữ liệu văn bản (Log, CSV) chiếm 80% công việc DE.
- **`String`**: Bất biến (Immutable). Nghĩa là mỗi lần bạn cộng chuỗi (`str = str + "a"`), Java sẽ tạo ra một bản copy mới trong RAM. Rất tốn bộ nhớ nếu lặp hàng triệu dòng.
- **`StringBuilder`**: Thay đổi được (Mutable). **Luôn dùng StringBuilder khi cần nối chuỗi nhiều lần (VD: Tạo câu SQL insert hàng loạt).**

```java
// Kém hiệu quả nếu chạy 1 triệu lần
String query = "INSERT INTO users VALUES ";
for(int i=0; i<1000; i++) {
    query += "(" + i + "); "; // Tốn RAM!
}

// Hiệu quả cực cao
StringBuilder sb = new StringBuilder("INSERT INTO users VALUES ");
for(int i=0; i<1000; i++) {
    sb.append("(").append(i).append("); ");
}
String result = sb.toString();
```

## 3. Chú ý tử huyệt: Tiền tệ và Độ chính xác cao
> [!WARNING]
> **TUYỆT ĐỐI KHÔNG DÙNG `double` hay `float`** để tính tiền (Price, Balance). Chúng là dấu phẩy động (floating-point) và bị sai số làm tròn. (Ví dụ: `0.1 + 0.2` có thể ra `0.30000000000000004`).

Giải pháp: Sử dụng **`BigDecimal`** cho dữ liệu tài chính.
```java
// Sai số có thể xảy ra
double p1 = 19.99;

// Khai báo chuẩn tài chính (luôn khởi tạo bằng String)
BigDecimal price = new BigDecimal("19.99");
BigDecimal tax = new BigDecimal("1.05");
BigDecimal total = price.multiply(tax);
```
