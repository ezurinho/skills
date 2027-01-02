---
name: gen-regex-wizard
description: Trigger this Skill whenever a user needs a regular expression generated from a natural language description, sample text, or test cases. Use it for phrases such as “write a regex for,” “generate a regex that matches,” “regex for validating,” “create a pattern for,” “what regex matches,” “regex to extract,” “regular expression for phone/email/URL,” or “explain this regex.” The Skill produces a working regex pattern with full explanation of each component, flags, anchors, groups, quantifiers, lookaheads, and character classes. It should provide test cases showing what matches and what does not, flag common pitfalls like catastrophic backtracking, and offer language-specific escapes for JavaScript, Python, Go, and other engines. Not used for writing implementation code, debugging regex-unrelated issues, or generating regex for security-critical input sanitization without a strong warning. Do not use it when the user only wants to test a regex they already wrote.
---

# Regex Wizard

Users provide a natural language description of what to match or extract, plus optional sample text or test cases. This Skill generates a working regular expression, explains every component of the pattern, provides positive and negative test cases, flags pitfalls, and adapts escapes for the target regex engine.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Write a regex for matching email addresses"
- "Generate a regex that validates phone numbers"
- "What regex extracts the domain from a URL?"
- "Create a pattern for finding dates in text"
- "Regex to match Chinese mobile numbers"
- "Explain what this regex does: `^[a-z]+(?:\d{2})?$`"
- "Help me write a regex for CSV parsing"
- "What is the regex for a valid password with at least 8 characters?"

Do not use this Skill when the user only wants to test a regex they already wrote with no description, or when the task involves writing implementation code around the regex.

## Core Workflow

### 1. Understand the Requirements

Clarify exactly what needs to be matched, captured, or validated:

| Question | Example Answer |
|----------|---------------|
| What inputs should match? | "Chinese mobile numbers like 13812345678" |
| What inputs should NOT match? | "Numbers with fewer or more than 11 digits" |
| What needs to be captured? | "The area code and the subscriber number" |
| Full match or partial match? | "Full string validation — no extra characters allowed" |
| Target regex engine? | "JavaScript", "Python", "Go", "PCRE" |
| Case-sensitive? | "Yes" / "No" |
| Multiline? | "No — single-line input" |
| Performance-sensitive? | "Yes — will run on large datasets" |
| Need Unicode support? | "Yes — must handle non-ASCII characters" |

If the description is ambiguous, ask for examples of what should and should not match before generating the regex.

### 2. Compose the Pattern

Build the regex piece by piece from the description:

| Requirement | Regex Element | Example |
|-------------|--------------|---------|
| Match digit(s) | `\d` / `[0-9]` | `\d{3}` — exactly 3 digits |
| Match letter(s) | `[a-zA-Z]` / `\w` | `[A-Z][a-z]+` — capitalized word |
| Match whitespace | `\s` / `[ \t]` | `\s*` — optional whitespace |
| Match specific character | Literal with escapes if needed | `\.` — literal dot |
| Match any character | `.` (not `\n` by default) | `.` — any single character |
| Optional part | `?` | `https?` — http or https |
| Repeated N times | `{n}` | `\d{4}` — exactly 4 digits |
| Repeated N to M times | `{n,m}` | `\d{6,12}` — 6 to 12 digits |
| One or more | `+` | `[a-z]+` — one or more lowercase |
| Zero or more | `*` | `\s*` — zero or more spaces |
| Start of string | `^` | `^\d+` — starts with digits |
| End of string | `$` | `\.com$` — ends with .com |
| Word boundary | `\b` | `\bcat\b` — whole word "cat" |
| Group and capture | `(...)` | `(\d{3})-(\d{4})` — capture area and number |
| Non-capturing group | `(?:...)` | `(?:https?://)?` — optional protocol |
| Alternation | `\|` | `jpg\|png\|gif` — any of these |
| Character class | `[...]` | `[aeiou]` — any vowel |
| Negated class | `[^...]` | `[^0-9]` — anything except digits |
| Lookahead | `(?=...)` | `\d+(?=px)` — digits followed by "px" |
| Negative lookahead | `(?!...)` | `(?!-)\w+` — word not starting with dash |
| Lookbehind | `(?<=...)` | `(?<=\$)\d+` — digits after dollar sign |
| Named group | `(?<name>...)` | `(?<year>\d{4})` — capture as "year" |
| Backreference | `\1` / `\k<name>` | `(\w+)\s+\1` — repeated word |

### 3. Choose Flags

| Flag | JavaScript | Python | Meaning |
|------|-----------|--------|---------|
| Case-insensitive | `i` | `re.IGNORECASE` | `a` matches `A` and `a` |
| Global | `g` | `re.findall` | Find all matches |
| Multiline | `m` | `re.MULTILINE` | `^` and `$` match line boundaries |
| Dot-all | `s` | `re.DOTALL` | `.` matches newlines |
| Unicode | `u` | default in Python 3 | Unicode-aware matching |
| Extended | `x` | `re.VERBOSE` | Ignore whitespace and comments in pattern |

### 4. Adapt for the Target Engine

| Feature | JavaScript | Python | Go | PCRE |
|---------|-----------|--------|-----|------|
| Lookbehind | ES2018+ | Yes | No | Yes |
| Named groups | `(?<name>)` | `(?P<name>)` | `(?P<name>)` | `(?<name>)` |
| Unicode property | `\p{L}` with `u` flag | `\p{L}` (regex module) | `\p{L}` | `\p{L}` |
| Atomic groups | No | No | No | `(?>...)` |
| Recursive patterns | No | With regex module | No | Yes |
| Backreferences | `\1` | `\1` | `\1` | `\1` |

### 5. Provide Test Cases

Provide at least 5 positive and 5 negative test cases:

```markdown
| Input | Expected | Reason |
|-------|----------|--------|
| `13812345678` | Match | Valid Chinese mobile number |
| `1381234567` | No match | Only 10 digits |
| `23812345678` | No match | Does not start with 1 |
| `138123456789` | No match | 12 digits |
| `138-1234-5678` | No match | Contains hyphens |
```

### 6. Flag Pitfalls

| Pitfall | Detection | Fix |
|---------|----------|-----|
| Catastrophic backtracking | Nested quantifiers: `(a+)+b` | Use atomic groups or rewrite to avoid nested quantifiers. |
| Greedy vs lazy mismatch | `.*` consuming too much | Use `.*?` for lazy matching or `[^x]*` instead of `.*`. |
| Missing anchors | No `^` or `$` for validation | Add `^...$` for full-string validation. |
| Dot not matching newlines | `.` used in multiline text | Add `s` flag or use `[\s\S]` instead of `.`. |
| Unescaped special chars | `.`, `+`, `*`, `?`, `[`, `]` in literal text | Escape with `\`. |
| Engine-specific syntax | Using `(?P<name>)` in JavaScript | Adapt named group syntax for the target engine. |
| Unicode range mismatch | `[a-zA-Z]` for non-English text | Use `\p{L}` or specify Unicode ranges. |

## Output Template

```markdown
## Regex: <Short Description>

### Pattern

```regex
<the regex pattern>
```

### Flags

- `<flag>`: <purpose>
- `<flag>`: <purpose>

### Explanation

| Component | Matches | Example |
|-----------|---------|---------|
| `^` | Start of string | — |
| `\d{3}` | Exactly 3 digits | `138` |
| `-` | Literal hyphen | `-` |
| `\d{4}` | Exactly 4 digits | `1234` |
| `$` | End of string | — |

Full breakdown in plain English: <step-by-step walkthrough of the entire pattern.>

### Test Cases

| Input | Expected | Reason |
|-------|----------|--------|
| `13812345678` | Match | Valid input |
| `abc` | No match | No digits |
| ... | ... | ... |

### Code Examples

#### JavaScript

```js
const regex = /<pattern>/<flags>;
const result = "<test input>".match(regex);
```

#### Python

```python
import re
pattern = re.compile(r"<pattern>")
result = pattern.match("<test input>")
```

#### Go

```go
import "regexp"
re := regexp.MustCompile(`<pattern>`)
result := re.MatchString("<test input>")
```

### Pitfalls and Edge Cases

- **<Pitfall>**: <description and fix.>

### Related Patterns

- <link or description of a related regex>
```

## Common Pitfalls

### Pitfall 1: Forgetting Anchors for Validation

Bad:

```regex
\d{11}
```

Matches "abc13812345678xyz" (partial match).

Good:

```regex
^\d{11}$
```

Only matches strings that are exactly 11 digits.

### Pitfall 2: Catastrophic Backtracking

Bad:

```regex
^(a+)+b$
```

On input "aaaaaaaaaaaaaaaaaaaaaaaaaaaaac", the engine may freeze.

Good:

```regex
^a+b$
```

Avoid nested quantifiers when possible.

### Pitfall 3: Using Dot Where a Specific Class Is Needed

Bad:

```regex
"([^"]*)"
```

Good, but consider:

```regex
"(.+?)"
```

Lazy matching avoids over-consumption but can still be slow on large input. Prefer specific character classes when possible.

### Pitfall 4: Not Escaping Special Characters

Bad:

```regex
1+1=2
```

The `+` is a quantifier, not a literal plus sign.

Good:

```regex
1\+1=2
```

## Quick Reference

| You Say | Regex Hint |
|----------|-----------|
| "Match an email" | `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$` |
| "Match a URL" | `^https?://[^\s/$.?#].[^\s]*$` |
| "Match Chinese mobile number" | `^1[3-9]\d{9}$` |
| "Match a date YYYY-MM-DD" | `^\d{4}-(0[1-9]\|1[0-2])-(0[1-9]\|[12]\d\|3[01])$` |
| "Extract hashtags" | `#\w+` |
| "Match IPv4" | `^(?:(?:25[0-5]\|2[0-4]\d\|[01]?\d\d?)\.){3}(?:25[0-5]\|2[0-4]\d\|[01]?\d\d?)$` |
| "Match a hex color" | `^#?([a-fA-F0-9]{6}\|[a-fA-F0-9]{3})$` |
| "Match UUID" | `^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$` |
| "Match password (8+ chars, 1 upper, 1 digit)" | `^(?=.*[A-Z])(?=.*\d).{8,}$` |

## Automation

Use the included script to generate a regex pattern and test it against sample input:

```bash
python3 scripts/regex-generator.py "Chinese mobile phone number" --engine python
```

With test cases:

```bash
python3 scripts/regex-generator.py "match a valid email address" --engine javascript --positive user@example.com,admin@test.org --negative notanemail,@missing.com
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/regex-reference.md` | When you need a comprehensive quick reference of regex syntax elements, flags, and escape sequences. |
| `references/engine-differences.md` | When adapting a regex between JavaScript, Python, Go, Java, and PCRE engines. |
| `references/examples.md` | When you need worked examples for common patterns like email, phone, URL, date, CSV, and log parsing. |