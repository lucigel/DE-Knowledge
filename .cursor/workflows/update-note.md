# Workflow — Compare And Merge Existing Notes

Khi user cung cấp:

- một note cũ (old version)
- một note mới (new version)

thì luôn xem note mới là canonical base (nguồn gốc chính).

Mục tiêu không phải thay thế note mới bằng note cũ.

Mục tiêu là:

1. So sánh old note và new note.

2. Xác định nội dung có trong old note nhưng thiếu trong new note:
- missing concepts
- missing explanations
- missing examples
- missing gotchas
- missing links
- missing quiz items

3. Merge các phần thiếu đó vào note mới.

4. Đồng thời chỉnh sửa nội dung note mới nếu note cũ có giải thích tốt hơn, chính xác hơn hoặc sâu hơn.

---

## Merge Principles

Use new note as base.

Do:

- Preserve structure of new note.
- Add missing value from old note.
- Refine wording where old version is stronger.
- Remove duplication.
- Resolve contradictions in favor of technically more correct explanation.

Do not:

- Replace whole new note with old note.
- Blindly append everything from old note.
- Duplicate overlapping content.
- Break naming or formatting conventions.

---

## Compare Checklist

Always check differences in:

### Concept Coverage
Does old note contain concepts new note misses?

### Depth
Does old note explain reasoning or trade-offs better?

### Examples
Does old note contain code examples absent in new note?

### Gotchas
Does old note mention pitfalls missing in new note?

### Related Notes
Are useful backlinks missing?

### Quiz
Are useful questions missing?

---

## Output Format

Return:

## Missing from New Note
[List what old note has that new lacks]

## Recommended Merges
[List changes to apply]

## Merged Final Note
[Produce updated note using new note as base plus merged improvements]

---

## Priority Order

When conflicts exist prioritize:

1 Correctness  
2 Conceptual clarity  
3 Better explanation  
4 Completeness  
5 Brevity

---

## Instruction Trigger

When user says:

- compare hai note này
- merge bản cũ vào bản mới
- sửa bản mới dựa trên bản cũ
- reconcile these notes

activate this workflow.