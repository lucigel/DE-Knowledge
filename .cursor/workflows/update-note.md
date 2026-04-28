# Workflow  Compare And Merge Existing Notes

Khi user cung cp:

- mt note c (old version)
- mt note mi (new version)

th lun xem note mi l canonical base (ngun gc chnh).

Mc tiu khng phi thay th note mi bng note c.

Mc tiu l:

1. So snh old note v new note.

2. Xc nh ni dung c trong old note nhng thiu trong new note:
- missing concepts
- missing explanations
- missing examples
- missing gotchas
- missing links
- missing quiz items

3. Merge cc phn thiu  vo note mi.

4. ng thi chnh sa ni dung note mi nu note c c gii thch tt hn, chnh xc hn hoc su hn.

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

- compare hai note ny
- merge bn c vo bn mi
- sa bn mi da trn bn c
- reconcile these notes

activate this workflow.