---
tags:
  - java
  - stream
  - data-processing
---

# 4. Java Stream API - Trái Tim Xử Lý Dữ Liệu

Stream API (giới thiệu từ Java 8) là cách cực kỳ mạnh mẽ, ngắn gọn để xử lý dữ liệu hàng loạt. Tư duy của Stream trong Java gần như giống hệt cách bạn sử dụng RDD/DataFrame trong Apache Spark hoặc Pandas.

> [!NOTE] Cốt lõi của Stream
> Stream **không lưu trữ** dữ liệu, nó chỉ là một đường ống (pipeline) định nghĩa các phép biến đổi. Dữ liệu gốc trong List/Set ban đầu sẽ không bao giờ bị sửa đổi.

## 1. Vòng đời của một Stream
Chuỗi xử lý Stream luôn có 3 bước bắt buộc:
1. **Source (Tạo Stream):** Khởi nguồn từ một `List`, `Set` bằng cách gọi hàm `.stream()`.
2. **Intermediate Operations (Xử lý trung gian):** Các thao tác biến đổi như Lọc (Filter), Ánh xạ (Map). Đặc điểm là chúng *Lazy* (Chưa chạy ngay). Bạn có thể nối nhiều hàm trung gian lại với nhau.
3. **Terminal Operation (Thao tác kết thúc):** Thu thập dữ liệu về lại List (`collect`), in ra màn hình (`forEach`), hoặc tính tổng (`sum`). **Nếu không có bước này, toàn bộ đường ống sẽ không hoạt động.**

---

## 2. Thao tác Cốt lõi: Filter, Map & Collect
Đây là bộ 3 quyền lực nhất mà bạn sẽ dùng 90% thời gian.

```java
List<String> rawData = List.of("1,Apple", "2,Banana", "3,Avocado");

// Nhiệm vụ: Lấy các dòng bắt đầu bằng chữ A, cắt lấy tên quả, và trả về List
List<String> results = rawData.stream()
    // 1. Lọc (Filter)
    .filter(line -> line.contains("A")) 
    // 2. Biến đổi (Map): Tách chuỗi bằng dấu phẩy và lấy phần tử số 1
    .map(line -> line.split(",")[1])    
    // 3. Kết thúc (Collect)
    .collect(Collectors.toList());

System.out.println(results); // Output: [Apple, Avocado]
```

---

## 3. Tính toán thống kê (Aggregation)
Khi bạn cần tính tổng (sum) hoặc trung bình (average), bạn phải chuyển Stream của Object về dạng số học bằng `mapToDouble`, `mapToInt`.

```java
List<Order> orders = getOrders(); 

// Tính tổng giá trị tất cả đơn hàng
double totalRevenue = orders.stream()
    .mapToDouble(Order::getAmount) // Trích xuất field 'amount' thành luồng Double
    .sum();                        // Cộng dồn lại

// Lấy đơn hàng có giá trị lớn nhất (Max)
double maxOrder = orders.stream()
    .mapToDouble(Order::getAmount)
    .max()
    .orElse(0.0); // Bắt buộc có orElse đề phòng trường hợp List bị rỗng
```

---

## 4. Gom nhóm dữ liệu (Grouping By)
Tương đương với mệnh đề `GROUP BY` trong SQL. Dùng để phân loại và đếm dữ liệu cực kỳ lợi hại.

```java
// 1. Nhóm toàn bộ Order theo Category (Map<String, List<Order>>)
Map<String, List<Order>> ordersByCategory = orders.stream()
    .collect(Collectors.groupingBy(Order::getCategory));
    
// 2. Tương đương SQL: SELECT category, COUNT(*) GROUP BY category
Map<String, Long> countByCategory = orders.stream()
    .collect(Collectors.groupingBy(
        Order::getCategory, 
        Collectors.counting() 
    ));

// 3. Tương đương SQL: SELECT category, SUM(amount) GROUP BY category
Map<String, Double> revenueByCategory = orders.stream()
    .collect(Collectors.groupingBy(
        Order::getCategory,
        Collectors.summingDouble(Order::getAmount)
    ));
```

---

## 5. Sắp xếp (Sorting)
Tương đương với mệnh đề `ORDER BY` trong SQL.

```java
// Sắp xếp danh sách tên (String) theo bảng chữ cái A-Z
List<String> sortedNames = names.stream()
    .sorted() 
    .collect(Collectors.toList());

// Sắp xếp các Object Order theo Amount giảm dần (Tương đương ORDER BY amount DESC)
List<Order> sortedOrders = orders.stream()
    .sorted(Comparator.comparingDouble(Order::getAmount).reversed())
    .collect(Collectors.toList());
```
