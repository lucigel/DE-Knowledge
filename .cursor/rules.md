# Rules

## File Naming

Format:

{prefix}-{number}-{topic-name}.md

Examples:

00-01-relational-databases.md
01-02-spark-rdd-basics.md

Rules:

- lowercase only
- hyphen-separated
- no spaces
- no Title Case

---

## Folder Structure

Never place notes in root.

Always use:

{category-prefix}-{number}-{topic}/

Example:

00-foundation/
01-batch-processing/
02-streaming/

---

## Frontmatter

Do not use YAML frontmatter.

No:

- created
- status
- difficulty
- sources

---

## Tags

Append tags at end of file:

---
**Tags:** #data-engineering #spark #batch-processing #intermediate

Include:

- category tags
- tool tags
- difficulty tag
- note type tag

---

## Code Rules

Always specify language:

```python
```sql
```bash
```

Code comments must be English.

Use smaller blocks if code is long.

---

## Diagram Rules

Do not generate diagrams.

Only suggest search keywords and sources.

---

## Forbidden

Never:

- create notes in root
- use frontmatter
- skip tags
- skip related notes
- skip quiz
- invent diagrams