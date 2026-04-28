# Elasticsearch Mapping & Analyzers

## ❓ Vấn đề Tool này giải quyết

Trong CSDL quan hệ, bạn phải khai báo kiểu dữ liệu (Schema) cho bảng (ví dụ: `VARCHAR`, `INT`, `DATE`) trước khi lưu dữ liệu. Với Elasticsearch, cấu trúc JSON có thể được lưu tự do, nhưng nếu không khai báo cách ES bẻ nhỏ văn bản, kết quả tìm kiếm sẽ sai lệch trầm trọng. 
Ví dụ: Field `category` mang giá trị `"Laptop Gaming"`. Nếu không cấu hình, ES sẽ tự cắt nó thành `"laptop"` và `"gaming"`. Khi bạn chạy hàm Thống kê đếm số lượng (Aggregation) sản phẩm theo `category`, bạn sẽ nhận được 2 category rời rạc là `"laptop"` và `"gaming"` thay vì chính xác cụm `"Laptop Gaming"`. Đó là lý do ta cần **Mapping** (Khai báo schema) và **Analyzers** (Bộ xử lý chuỗi).

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Mapping (Định nghĩa Schema)
Là quá trình định nghĩa các Field (Trường) trong Document thuộc kiểu dữ liệu gì. Khác với RDBMS, **bạn không thể đổi kiểu dữ liệu của một field** sau khi Index đã chứa dữ liệu (Bắt buộc phải Re-index toàn bộ data sang Index mới nếu muốn đổi).
- **Kiểu `text`**: ES sẽ quăng nội dung qua bộ phân tách từ (Analyzer) trước khi nhét vào Inverted Index. Dùng cho Full-text search (Tìm theo từ).
- **Kiểu `keyword`**: ES sẽ giữ nguyên xi 100% nội dung (kể cả dấu cách, viết hoa). Không bị bẻ nhỏ. Dùng cho việc Lọc chính xác (Filter), Gom nhóm (Aggregation) và Sắp xếp (Sorting).
- Các kiểu khác: Numeric, Date, Boolean, Geo, Object, Nested.

### 2. Analyzer (Bộ phân tách văn bản)
Khi một field là `text`, giá trị của nó sẽ được đưa qua Analyzer với 3 bước:
1. **Character Filters:** Lọc thô (Ví dụ: Bóc tách loại bỏ các thẻ HTML `<b>`, `<br>`).
2. **Tokenizer:** Bộ chặt từ. Chặt nguyên đoạn văn thành các từ nhỏ. (VD: Standard Tokenizer chặt theo dấu cách và dấu câu).
3. **Token Filters:** Bộ lọc tinh. Biến đổi các từ nhỏ (VD: Lowercase viết thường toàn bộ, loại bỏ Stop words "và, hoặc, bị, được", Stemming, Synonym thay thế từ đồng nghĩa).

## 💻 Cú pháp / Code Examples

### Định nghĩa Mapping chứa cả Text và Keyword (Multi-field)

Đây là trick cực kỳ phổ biến trong Data Engineering: Một field nhưng lưu 2 định dạng khác nhau để vừa phục vụ tìm kiếm, vừa phục vụ thống kê.

```json
PUT /products
{
  "mappings": {
    "properties": {
      "product_name": {
        "type": "text",            // Phục vụ tìm kiếm: Gõ "Laptop" sẽ ra
        "fields": {
          "raw": {
            "type": "keyword"      // Phục vụ thống kê: product_name.raw giữ nguyên "Laptop Gaming ASUS"
          }
        }
      },
      "price": { "type": "float" },
      "created_at": { "type": "date" }
    }
  }
}
```

### Xây dựng Custom Analyzer cho Tiếng Việt

Bộ phân tách từ mặc định (Standard) của ES khá vô dụng với tiếng Việt (VD: "Máy tính xách tay" bị tách thành 4 từ riêng rẽ). Chúng ta cần cấu hình Custom Analyzer bằng việc tự thiết lập Tokenizer, Filter (Loại bỏ từ nối, Gom từ đồng nghĩa).

```json
PUT /products_v2
{
  "settings": {
    "analysis": {
      "filter": {
        "vietnamese_stop": {
           "type": "stop",
           "stopwords": ["và", "của", "để", "những", "các"]
        },
        "product_synonym": {
           "type": "synonym",
           "synonyms": ["laptop, máy tính xách tay, notebook"]
        }
      },
      "analyzer": {
        "vn_custom_analyzer": {
          "type": "custom",
          "tokenizer": "standard",     // Tốt nhất nên xài plugin tokenizer Tiếng Việt thay vì standard
          "filter": ["lowercase", "vietnamese_stop", "product_synonym"]
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "description": {
        "type": "text",
        "analyzer": "vn_custom_analyzer"  // Trỏ field về Analyzer tự tạo
      }
    }
  }
}
```

## ⚠️ Gotchas & Common Mistakes

- **Thảm họa Dynamic Mapping:** Mặc định nếu bạn không cấu hình Mapping, cứ đẩy JSON vào ES nó sẽ tự đoán kiểu dữ liệu (Dynamic Mapping). Điều này rất rủi ro. VD: Giá tiền `price = 100` ban đầu đẩy vào, ES đoán là Integer. Ngày mai bạn đẩy `price = 100.50`, ES sẽ quăng lỗi và từ chối lưu vì không đúng kiểu Integer nữa. Hãy luôn tắt Dynamic Mapping cho Production.
- **`object` vs `nested`:** Khi có mảng dữ liệu phức tạp (Array of JSON Objects), dùng kiểu `object` mặc định sẽ bị Flattening (làm phẳng mảng), làm hỏng quan hệ logic giữa các trường. Phải khai báo là `nested` để ES hiểu mỗi phần tử mảng là một cấu trúc độc lập.
- **Refresh Interval cho Bulk Indexing:** Quá trình Analyzer tốn khá nhiều CPU. Khi bạn cần đẩy 1 cục dữ liệu khổng lồ vào ES, hãy tạm thời tắt `refresh_interval` và `number_of_replicas` đi để đẩy tốc độ lên tối đa, sau đó bật lại khi hoàn tất.

## 🔗 Related Notes

- [[elasticsearch-overview]] — Inverted Index là thứ tiếp nhận các mảnh từ vựng (Tokens) chui ra từ Analyzer.
- [[elasticsearch-query-dsl]] — Để tìm kiếm được trên các Field Keyword và Text, ta cần sử dụng Query DSL.

## 🧠 Quiz

**Q1: Nếu bạn cấu hình field `brand` (Thương hiệu) bằng type `text` và có data là "Apple" (A viết hoa). Khi người dùng query tìm `"apple"` (a viết thường) bằng Exact match thì có ra kết quả không?**

<details>
<summary>👁️ Xem đáp án</summary>

KHÔNG. Vì field là `text`, nó bị đẩy qua Analyzer và chuyển thành `"apple"`. Do đó lệnh truy vấn EXACT MATCH (tìm chính xác bằng Exact match - Term Query) không hoạt động tốt trên các trường Text. 
Nếu field `brand` được cấu hình là `keyword` ngay từ đầu, nó sẽ lưu nguyên vẹn là `"Apple"`, lúc đó dùng EXACT MATCH `"Apple"` mới ra kết quả. Nếu muốn tìm kiếm không phân biệt hoa thường, phải dùng Full-text query (Match Query).

</details>

---

**Q2: Việc thay đổi Mapping (ví dụ đổi kiểu dữ liệu từ `text` sang `float`) trên một Index đã có dữ liệu đang vận hành production có thực hiện được bằng lệnh `ALTER` không?**

<details>
<summary>👁️ Xem đáp án</summary>

KHÔNG THỂ. Khác với cơ sở dữ liệu quan hệ, bạn không thể thay đổi Field Type của một Index trong ES một khi nó đã có dữ liệu. Bạn bắt buộc phải tạo một Index mới với cấu trúc chuẩn, sau đó dùng lệnh `_reindex` để copy toàn bộ dữ liệu từ Index cũ sang Index mới. Đây là lúc khái niệm "Alias" (tên giả) cực kỳ quan trọng để hệ thống không bị sập (downtime).

</details>

---
**Tags:** #data-engineering #querying #elasticsearch #mapping #search #tool #advanced
