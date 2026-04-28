---
tags:
  - java
  - collections
  - data-processing
---

# 3. Java Collections Framework - Trái Tim In-Memory Data

Khi load dữ liệu vào RAM để tính toán, bạn phải dùng **Collections Framework**.
> [!IMPORTANT] Quy tắc Vàng
> **Luôn khai báo biến bằng `Interface` (vế trái), và khởi tạo bằng `Class` (vế phải).**
> `List<String> list = new ArrayList<>(); // Chuẩn xác`
> `ArrayList<String> list = new ArrayList<>(); // Kém linh hoạt`

---

## 1. List (Danh sách có thứ tự)
- Cho phép chứa dữ liệu trùng lặp.
- Lấy phần tử theo chỉ mục (Index), ví dụ: `list.get(0)`.

| Cấu trúc (Implementation) | Đặc điểm | Khi nào dùng trong DE? |
|---|---|---|
| **`ArrayList`** | Lưu trữ dạng mảng liên tiếp dưới memory. Nhanh nhất khi đọc ngẫu nhiên (`O(1)`). Rất chậm khi chèn/xóa ở giữa. | **95% các trường hợp.** Đọc file CSV, lưu trữ các dòng dữ liệu để map/filter. |
| **`LinkedList`** | Lưu trữ dạng node nối nhau. Nhanh khi chèn/xóa ở hai đầu (`O(1)`). Chậm khi đọc ngẫu nhiên (`O(n)`). | Khi làm việc với hàng đợi tự chế, cần đẩy và rút liên tục ở đầu/cuối list. |

```java
List<String> logs = new ArrayList<>();
logs.add("Event_A");
System.out.println(logs.get(0)); // Cực nhanh
```

---

## 2. Set (Tập hợp không trùng lặp)
- Dùng để **lọc trùng (Deduplication)** dữ liệu rác. Không có index.

| Cấu trúc (Implementation) | Đặc điểm | Khi nào dùng trong DE? |
|---|---|---|
| **`HashSet`** | Lưu trữ dựa trên Hash. Tốc độ kiểm tra tồn tại `O(1)`. Không đảm bảo thứ tự. | Lọc ra danh sách UserID duy nhất từ hàng triệu records. |
| **`LinkedHashSet`** | Tương tự HashSet, nhưng **giữ lại thứ tự** chèn vào. | Lọc trùng nhưng cần in báo cáo theo đúng thứ tự thời gian. |
| **`TreeSet`** | Chậm hơn (`O(log n)`). **Tự động sắp xếp** các phần tử tăng dần. | Cần lấy tập hợp Unique nhưng đã được Sort sẵn. |

```java
List<String> rawIds = List.of("U1", "U2", "U1"); 
Set<String> uniqueIds = new HashSet<>(rawIds); // Kết quả: [U1, U2]
```

---

## 3. Map (Dictionary / Key-Value)
- Trong Map, **Key phải là duy nhất**. Dùng để lưu trạng thái tạm (state), đếm số lượng (aggregation).

| Cấu trúc (Implementation) | Đặc điểm | Khi nào dùng trong DE? |
|---|---|---|
| **`HashMap`** | Nhanh nhất (`O(1)`). Không có thứ tự. | Dùng 90% thời gian. Tra cứu bảng mapping (ID -> Name), Đếm tần suất (WordCount). |
| **`LinkedHashMap`** | Chậm hơn chút. Giữ đúng thứ tự `put`. | Ghi log thống kê theo thứ tự xử lý. |
| **`TreeMap`** | Chậm nhất (`O(log n)`). **Tự sắp xếp** theo Key (A-Z). | Lấy Top N, hiển thị danh sách theo bảng chữ cái. |
| **`ConcurrentHashMap`** | Thread-safe. An toàn khi chạy đa luồng. | Dùng trong Apache Flink/Spark khi nhiều thread cùng ghi vào một Map. |

```java
Map<String, Integer> wordCount = new HashMap<>();
wordCount.put("error", 5);
wordCount.put("warning", 12);

// Lấy an toàn (Nếu không có key thì trả về mặc định là 0)
int errors = wordCount.getOrDefault("error", 0);

// Duyệt Map tối ưu nhất bằng entrySet hoặc forEach
wordCount.forEach((key, value) -> {
    System.out.println(key + " : " + value);
});
```

---

## 4. Các cấu trúc khác (Queue / Stack)
Đôi khi bạn cần xử lý luồng dữ liệu liên tục:
- **`Queue` (Hàng đợi FIFO):** Điển hình là `PriorityQueue` (Dùng để tìm Top K phần tử lớn nhất từ một stream dữ liệu khổng lồ mà không cần Sort toàn bộ).
- **`Deque` (Double Ended Queue):** ArrayDeque thường dùng thay thế cho Stack (LIFO) cổ điển.
