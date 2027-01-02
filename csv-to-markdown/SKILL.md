---
name: csv-to-markdown
description: Convert a CSV file into a clean Markdown table, with optional column selection and row limit. Use when the user wants a CSV shown as a table in docs, a README, an issue or a chat reply.
license: MIT
compatibility: Requires Python 3.9+. Works with any agent that can run shell commands.
metadata:
  author: ralpberry-labs
  version: "1.0"
---

# CSV to Markdown

Run the bundled script (path relative to this skill's folder):

```bash
python3 scripts/csv_to_md.py data.csv
python3 scripts/csv_to_md.py data.csv --columns name,price --limit 20
```

- Pipes (`|`) inside cells are escaped, newlines inside cells become spaces.
- Numeric columns are right-aligned.
- If the file has more rows than `--limit` (default 50), the script says how many were omitted; tell the user.

Paste the output as-is. Do not reformat numbers.
