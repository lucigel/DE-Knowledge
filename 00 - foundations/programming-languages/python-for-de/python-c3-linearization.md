# C3 Linearization & MRO (Python)

## ❓ Vấn đề

Python hỗ trợ multiple inheritance. Nếu không có quy tắc resolve methods rõ ràng, bạn sẽ gặp ambiguity (Diamond Problem), gọi method sai thứ tự và bug rất khó debug.

## 💡 Giải pháp & Tư duy

Python dùng **C3 Linearization** để tạo **MRO (Method Resolution Order)** nhất quán:

- class con luôn trước class cha
- giữ thứ tự khai báo (`class D(B, C)` thì B trước C)
- mỗi class chỉ xuất hiện một lần trong MRO

`super()` gọi class **tiếp theo trong MRO**, không đơn thuần là "parent trực tiếp".

## 🔧 Công cụ / Khái niệm ra đời

- `Class.mro()` để inspect method resolution chain
- `Class.__mro__` để xem tuple MRO nhanh
- cooperative inheritance: mọi class trong chain dùng `super()` nhất quán

## 📌 Key Concepts

- **C3 đảm bảo MRO nhất quán** và tránh circular inconsistencies
- **`super()` follow MRO chain**: trong `D(B, C)`, `super()` trong B có thể gọi C trước A
- **Cooperative inheritance bắt buộc dùng `super()`** đồng nhất
- gọi trực tiếp `BaseClass.__init__(self)` dễ phá chain

## 💻 Code Example

```python
class Base:
    def __init__(self):
        print("Base init")

class ChildA(Base):
    def __init__(self):
        print("ChildA init start")
        super().__init__()
        print("ChildA init end")

class ChildB(Base):
    def __init__(self):
        print("ChildB init start")
        super().__init__()
        print("ChildB init end")

class GrandChild(ChildA, ChildB):
    def __init__(self):
        print("GrandChild init start")
        super().__init__()
        print("GrandChild init end")

print(GrandChild.mro())
GrandChild()
```

## 🔗 Related Notes

- [[python-sqlalchemy]] — model inheritance trong ORM cũng chịu ảnh hưởng từ MRO.
- [[python-for-de-moc]] — vị trí của note này trong Python learning track.

## 🧠 Quiz

**Q1: Trong `class D(B, C)`, `super()` trong B gọi class nào tiếp theo?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó gọi class tiếp theo trong MRO, thường là C (không nhất thiết là A).
</details>

**Q2: Vì sao không nên gọi trực tiếp `Base.__init__(self)` trong multiple inheritance?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó có thể phá cooperative MRO chain, làm class bị gọi lặp hoặc bị bỏ sót.
</details>

---
**Tags:** #data-engineering #python #oop #mro #concept #intermediate
