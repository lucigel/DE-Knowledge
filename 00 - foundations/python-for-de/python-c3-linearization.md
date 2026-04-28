# C3 Linearization & MRO

## ❓ Vấn đề

Python hỗ trợ **đa kế thừa (multiple inheritance)** — một class có thể kế thừa từ nhiều parent classes. Điều này mạnh mẽ nhưng tạo ra **Diamond Problem:**

```python
class A:
    def greet(self): print("A")

class B(A):
    def greet(self): print("B")

class C(A):
    def greet(self): print("C")

class D(B, C):
    pass

D().greet()  # "B" hay "C"? Python quyết định thế nào?
```

Khi gọi `D().greet()`, Python phải quyết định tìm method ở đâu trước: B hay C? Nếu không có quy tắc rõ ràng → ambiguity, bugs khó debug.

## 💡 Giải pháp & Tư duy

Python dùng thuật toán **C3 Linearization** để tạo ra **MRO (Method Resolution Order)** — thứ tự tìm kiếm method duy nhất và xác định. Quy tắc:

1. Class con luôn đứng trước class cha
2. Thứ tự kế thừa được giữ nguyên (B trước C nếu viết `class D(B, C)`)
3. Mỗi class chỉ xuất hiện 1 lần trong MRO

## 🔧 Công cụ / Khái niệm ra đời

**MRO (Method Resolution Order)** — thứ tự Python tìm method khi gọi trên object. Xem MRO bằng:

```python
print(D.mro())
# [<class 'D'>, <class 'B'>, <class 'C'>, <class 'A'>, <class 'object'>]
# Thứ tự: D → B → C → A → object

print(D.__mro__)
# Tuple tương đương với D.mro(), useful khi introspect nhanh
```

**`super()`** không chỉ đơn giản là "gọi cha" — nó gọi **class tiếp theo trong MRO**. Trong đa kế thừa, `super()` đảm bảo mỗi class cha chỉ được gọi đúng 1 lần.

## 📌 Key Concepts

- **C3 Linearization** đảm bảo MRO luôn consistent, không có circular dependency, giữ đúng thứ tự khai báo.
- **`super()`** follow MRO chain, không phải parent chain. Trong `class D(B, C)`: `super()` trong B sẽ gọi C (không phải A) vì C đứng sau B trong MRO.
- **Diamond Problem** được giải quyết triệt để: mỗi class trong hierarchy chỉ được init đúng 1 lần nhờ MRO + cooperative `super()`.
- **Cooperative inheritance** yêu cầu mọi class trong chain đều dùng `super()` nhất quán. Nếu một class gọi trực tiếp parent class (`Base.__init__(self)`) sẽ phá MRO chain.
- **Practical use trong DE:** ORM models (SQLAlchemy), Mixin patterns cho ETL classes, plugin architectures.

## 💻 Code Example

```python
class Base:
    def __init__(self):
        print("Base init")

class ChildA(Base):
    def __init__(self):
        print("ChildA init start")
        super().__init__()  # Calls ChildB (next in MRO), NOT Base
        print("ChildA init end")

class ChildB(Base):
    def __init__(self):
        print("ChildB init start")
        super().__init__()  # Calls Base (next in MRO)
        print("ChildB init end")

class GrandChild(ChildA, ChildB):
    def __init__(self):
        print("GrandChild init start")
        super().__init__()  # Calls ChildA (next in MRO)
        print("GrandChild init end")

GrandChild()
# Output:
# GrandChild init start
# ChildA init start
# ChildB init start     ← super() in ChildA calls ChildB, not Base!
# Base init
# ChildB init end
# ChildA init end
# GrandChild init end
```

### MRO introspection for debugging

```python
class A: pass
class B(A): pass
class C(A): pass
class D(B, C): pass

print(D.mro())    # list format
print(D.__mro__)  # tuple format
```

## 🔗 Related Notes

- [[python-sqlalchemy]] — ORM models dùng class inheritance → MRO quan trọng
- [[sql-fundamentals]] — nền tảng SQL mà ORM models wrap lại

## 🧠 Quiz

**Q1: Trong ví dụ `class D(B, C)` với B và C cùng kế thừa A, `super()` trong B gọi đến class nào?**

<details>
<summary>👁️ Xem đáp án</summary>

`super()` trong B gọi **C** (không phải A). Vì MRO của D là: D → B → C → A → object. Trong MRO, class tiếp theo sau B là C. `super()` follow MRO chain, không phải parent chain.

</details>

---

**Q2: Tại sao Python dùng C3 Linearization thay vì DFS (depth-first search) đơn giản?**

<details>
<summary>👁️ Xem đáp án</summary>

DFS đơn giản gây ra vấn đề: trong Diamond Problem, class A (gốc) sẽ được gọi trước C — vi phạm quy tắc "class con trước class cha". C3 Linearization đảm bảo 3 điều: (1) con trước cha, (2) giữ thứ tự khai báo, (3) mỗi class chỉ xuất hiện 1 lần. DFS không đảm bảo được cả 3.

</details>

---
**Q3: Vì sao trong multiple inheritance nên tránh gọi trực tiếp `BaseClass.__init__(self)`?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì gọi trực tiếp parent class sẽ bỏ qua MRO chain và dễ làm một số class được gọi lặp lại hoặc bị bỏ sót. Trong cooperative inheritance, mọi class nên dùng `super()` để Python điều hướng đúng theo C3 Linearization.

</details>

---
**Tags:** #data-engineering #python #oop #foundation #concept #beginner
