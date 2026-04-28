# Python for DE — Runtime & Concurrency

## ❓ Vấn đề

Nhiều pipeline Python chậm không phải vì business logic phức tạp, mà vì chọn sai mô hình concurrency:

- dùng threads cho CPU-bound nên không nhanh hơn
- viết async sai cách làm code phức tạp nhưng throughput không tăng
- mix nhiều model mà không hiểu trade-off → khó debug production

## 💡 Giải pháp & Tư duy

Bước đầu là phân loại workload:

- **CPU-bound**: ưu tiên `multiprocessing` hoặc offload sang native engine
- **I/O-bound**: ưu tiên threading hoặc `asyncio`

Sau đó hiểu đúng vai trò của **GIL** để tránh “parallel giả”.

## 🔧 Công cụ / Khái niệm ra đời

- **GIL (Global Interpreter Lock)**: CPython chỉ cho 1 thread chạy bytecode tại một thời điểm
- **Threading**: hợp cho I/O-bound vì threads nhường nhau khi chờ I/O
- **Multiprocessing**: chạy CPU-bound song song thật, đổi lại có overhead IPC
- **Asyncio**: event loop cho high-concurrency I/O không block

## 📌 Key Concepts

- **GIL chủ yếu ảnh hưởng CPU-bound** (Python bytecode)
- **Threading tốt cho I/O-bound** (API calls, disk/network I/O)
- **Multiprocessing có overhead** nhưng cần cho CPU-heavy workloads
- **Async không tự nhiên “faster”**: nó tăng concurrency cho I/O, không tăng tốc CPU tasks
- **Mix model hợp lý**: async orchestration + process pool cho CPU-heavy là pattern phổ biến

## 💻 Code Example

```python
import asyncio
from concurrent.futures import ProcessPoolExecutor

def cpu_heavy(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i
    return total

async def io_task(task_id: int) -> str:
    await asyncio.sleep(0.1)
    return f"io-{task_id}-done"

async def main() -> None:
    io_results = await asyncio.gather(*(io_task(i) for i in range(5)))
    print(io_results)

    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor() as pool:
        cpu_result = await loop.run_in_executor(pool, cpu_heavy, 2_000_000)
    print(cpu_result)

if __name__ == "__main__":
    asyncio.run(main())
```

## 🔗 Related Notes

- [[python-for-de-dataframes]] — transform layer thường cần quyết định concurrency đúng.
- [[python-for-de-performance-patterns]] — profiling để biết bottleneck là CPU hay I/O.
- [[performance-scalability]] — mở rộng từ runtime optimization sang system-level scalability.

## 🧠 Quiz

**Q1: Vì sao threads trong CPython không lý tưởng cho CPU-bound tasks?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì GIL khiến Python bytecode CPU-bound không chạy song song thật sự trên nhiều threads. Threads vẫn hữu ích cho I/O-bound vì có thời gian chờ I/O.
</details>

**Q2: Khi nào nên chọn `asyncio` thay vì `multiprocessing`?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi workload chủ yếu là I/O-bound với rất nhiều kết nối đồng thời (API calls, network I/O). `multiprocessing` phù hợp hơn cho CPU-bound.
</details>

---
**Tags:** #data-engineering #python #concurrency #runtime #concept #intermediate
