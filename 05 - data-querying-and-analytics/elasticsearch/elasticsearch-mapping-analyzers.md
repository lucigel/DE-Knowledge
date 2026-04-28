# Elasticsearch Mapping & Analyzers

## ❓ Vấn đề Tool này giải quyết

Elasticsearch có thể nhận JSON khá linh hoạt, nhưng nếu bạn để mapping và text analysis mặc định cho mọi field, kết quả search, filter và aggregation rất dễ sai nghĩa.

Ví dụ cùng một field `category = "Laptop Gaming"`:

- nếu xử lý như `text`, nó có thể bị tách thành `laptop` và `gaming`
- nếu bạn cần filter hoặc aggregation theo đúng cụm `Laptop Gaming`, cách đó lại không phù hợp

Vấn đề cốt lõi là: cùng là chuỗi text, nhưng search semantics và aggregation semantics thường khác nhau.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Mapping

Mapping là schema của index. Nó định nghĩa kiểu field như:

- `text`
- `keyword`
- `date`
- `long`, `double`
- `boolean`
- `object`, `nested`

### 2. `text` vs `keyword`

- **`text`**: field đi qua analyzer, phù hợp cho full-text search.
- **`keyword`**: giữ nguyên giá trị, phù hợp cho exact filtering, sorting, aggregation.

### 3. Analyzer pipeline

Một analyzer thường gồm ba bước:

- **character filters**
- **tokenizer**
- **token filters**

Ví dụ analyzer có thể lowercase, bỏ stop words, hoặc thêm synonym handling.

### 4. Multi-fields

Một pattern rất phổ biến là lưu cùng một field dưới cả hai dạng:

- `text` cho search
- `keyword` cho aggregation/filter

## 💻 Cú pháp / Code Examples

```json
PUT /products
{
  "mappings": {
    "properties": {
      "product_name": {
        "type": "text",
        "fields": {
          "raw": {
            "type": "keyword"
          }
        }
      },
      "price": { "type": "float" },
      "created_at": { "type": "date" }
    }
  }
}
```

```json
PUT /products_v2
{
  "settings": {
    "analysis": {
      "analyzer": {
        "custom_text_analyzer": {
          "type": "custom",
          "tokenizer": "standard",
          "filter": ["lowercase"]
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "description": {
        "type": "text",
        "analyzer": "custom_text_analyzer"
      }
    }
  }
}
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng `text` cho field cần aggregation**: rất dễ cho ra kết quả sai hoặc không usable.
- **Dùng `keyword` cho field cần full-text search**: search experience sẽ rất kém.
- **Đổi type field sau khi đã index data**: thường không làm trực tiếp được, phải reindex.
- **Analyzer không phù hợp với ngôn ngữ**: đặc biệt quan trọng với tiếng Việt và multi-language data.
- **Dynamic mapping quá lỏng**: ban đầu tiện, về lâu dài dễ làm schema lộn xộn.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"elasticsearch text vs keyword field"`
- `"elasticsearch analyzer tokenizer filter pipeline"`
- `"elasticsearch multi field mapping"`
- Nguồn gợi ý: Elastic docs

## 🔗 Related Notes

- [[elasticsearch-overview]] — bức tranh tổng thể về inverted index và cluster model.
- [[elasticsearch-query-dsl]] — query semantics phụ thuộc rất mạnh vào mapping đúng.
- [[data-validation]] — schema discipline và validation cũng quan trọng với search indexing pipelines.
- [[file-formats]] — dù khác lớp abstraction, cả hai đều nói về cách dữ liệu được biểu diễn để phục vụ access pattern.

## 🧠 Quiz

**Q1: Vì sao một field thường cần cả `text` và `keyword` representation?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì search theo ngôn ngữ tự nhiên cần `text` đã qua analyzer, còn filtering/sorting/aggregation chính xác lại cần `keyword` giữ nguyên giá trị.
</details>

**Q2: Analyzer gồm ba bước cơ bản nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Character filters, tokenizer, và token filters.
</details>

**Q3: Vì sao thay đổi mapping type sau khi đã index data thường khó?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì mapping ảnh hưởng trực tiếp đến cách dữ liệu đã được index vào inverted index. Khi semantics thay đổi, thường phải reindex sang index mới thay vì sửa tại chỗ.
</details>

---
**Tags:** #data-engineering #elasticsearch #mapping #analyzer #tool #intermediate
