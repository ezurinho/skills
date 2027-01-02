---
name: json-transformer
description: "Use this skill when asked to transform, reshape, flatten, filter, merge, or validate JSON data. Triggers: 'transform this JSON', 'flatten this nested JSON', 'convert JSON to CSV', 'filter this JSON', 'reshape this API response', 'merge these JSON files', 'validate this JSON against a schema'."
compatibility: "Claude Code, Cowork, API with python/bash tools"
version: 1.0.0
---

# JSON Transformer

## Why this skill exists

JSON transformations range from trivial (pretty print) to complex (deeply nested reshaping, schema validation, cross-file merging). This skill handles the full range with working code for each pattern.

## When to use

- User has JSON from an API and wants it in a different shape
- User wants to flatten nested JSON to a table / CSV
- User wants to filter, merge, or validate JSON data

## Step-by-step procedure

### Step 1 — Inspect the structure first

```bash
# Quick structure overview
jq 'if type == "array" then (length | tostring) + " items, first: " + (.[0] | keys | tostring) elif type == "object" then keys else type end' /mnt/user-data/uploads/data.json
```

```python
import json

with open("/mnt/user-data/uploads/data.json") as f:
    data = json.load(f)

print(f"Type: {type(data).__name__}")
if isinstance(data, list):
    print(f"Length: {len(data)}")
    print(f"First item keys: {list(data[0].keys()) if data else 'empty'}")
elif isinstance(data, dict):
    print(f"Keys: {list(data.keys())}")
```

### Step 2 — Common transformations

**Flatten nested JSON:**
```python
import pandas as pd

# Single level of nesting
df = pd.json_normalize(data)
df.to_csv("/mnt/user-data/outputs/flattened.csv", index=False)

# Deep nesting with custom separator
df = pd.json_normalize(data, sep="__")  # nested.key → nested__key
```

**Filter by condition:**
```python
# Filter array of objects
filtered = [item for item in data if item.get("status") == "active"]

# Filter with multiple conditions
filtered = [
    item for item in data
    if item.get("age", 0) >= 18
    and item.get("country") == "IN"
]

with open("/mnt/user-data/outputs/filtered.json", "w") as f:
    json.dump(filtered, f, indent=2)
print(f"Filtered: {len(data)} → {len(filtered)} items")
```

**Extract specific fields:**
```python
# Keep only certain keys
keys_to_keep = ["id", "name", "email"]
extracted = [{k: item[k] for k in keys_to_keep if k in item} for item in data]
```

**Rename keys:**
```python
key_map = {"firstName": "first_name", "lastName": "last_name", "emailAddr": "email"}
renamed = [
    {key_map.get(k, k): v for k, v in item.items()}
    for item in data
]
```

**Merge multiple JSON files:**
```python
import json
from pathlib import Path

merged = []
for path in Path("/mnt/user-data/uploads").glob("*.json"):
    with open(path) as f:
        content = json.load(f)
        if isinstance(content, list):
            merged.extend(content)
        else:
            merged.append(content)

with open("/mnt/user-data/outputs/merged.json", "w") as f:
    json.dump(merged, f, indent=2)
print(f"Merged {len(merged)} total records")
```

**JSON to CSV:**
```python
import pandas as pd, json

with open("/mnt/user-data/uploads/data.json") as f:
    data = json.load(f)

# Handle array of objects
if isinstance(data, list):
    df = pd.DataFrame(data)
else:
    # Single object — wrap in list or normalize
    df = pd.json_normalize(data)

df.to_csv("/mnt/user-data/outputs/data.csv", index=False)
print(f"Saved {len(df)} rows × {len(df.columns)} columns to CSV")
```

**Transform structure (reshape):**
```python
# Example: API response with nested results → flat list
# Input: {"meta": {...}, "results": [{"user": {"id": 1, "name": "..."}, "score": 95}]}
# Output: [{"user_id": 1, "user_name": "...", "score": 95}]

transformed = [
    {
        "user_id": item["user"]["id"],
        "user_name": item["user"]["name"],
        "score": item["score"]
    }
    for item in data["results"]
]
```

### Step 3 — Validate against schema

```python
pip_install = "pip install jsonschema --break-system-packages -q"

import jsonschema, json

schema = {
    "type": "array",
    "items": {
        "type": "object",
        "required": ["id", "name", "email"],
        "properties": {
            "id": {"type": "integer"},
            "name": {"type": "string"},
            "email": {"type": "string", "format": "email"}
        }
    }
}

try:
    jsonschema.validate(instance=data, schema=schema)
    print("✅ Valid JSON — matches schema")
except jsonschema.ValidationError as e:
    print(f"❌ Validation error: {e.message}")
    print(f"   At path: {list(e.path)}")
```

### Step 4 — Save output

```python
with open("/mnt/user-data/outputs/output.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
print(f"Saved to /mnt/user-data/outputs/output.json")
```

## Edge cases

| Situation | Fix |
|-----------|-----|
| JSONL (one object per line) | `[json.loads(line) for line in open(f) if line.strip()]` |
| Datetime objects | `json.dumps(data, default=str)` |
| NaN / Infinity values | `json.dumps(data, allow_nan=False)` — or sanitize first |
| Deeply nested (5+ levels) | Use recursive flattening function |
| Inconsistent keys across objects | `pd.DataFrame(data)` handles missing keys as NaN |
| Large file (>50MB) | Use `ijson` for streaming parse instead of `json.load` |

## Output format

Always report:
- Input: type (array/object), item count, key structure
- Transformation applied
- Output: item count, any dropped/added fields
- Output file path
