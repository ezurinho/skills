---
name: search-analyze-report
description: Search codebase for patterns, analyze findings, and generate structured reports. This skill should be used when users want to find code patterns, detect issues, or analyze codebase structure.
allowed-tools: "Grep, Read"
version: 1.0.0
---

# Search-Analyze-Report Skill

Search the codebase for patterns using Grep, read matching files for context, analyze findings, and generate structured reports.

## Overview

This skill demonstrates the **Search-Analyze-Report Pattern** - codebase analysis and pattern detection. Useful for finding vulnerabilities, code smells, or specific patterns across a codebase.

## Prerequisites

- Codebase accessible via file system
- Search patterns clearly defined
- Analysis criteria specified

## Instructions

### Step 1: Define Search Patterns

Identify what to search for:
- Function definitions
- API calls
- Security patterns
- Code smells
- Specific patterns or keywords

### Step 2: Execute Search

Use the Grep tool to find matches:

```
Grep pattern="<regex_pattern>" path="<directory>"
```

### Step 3: Read Context

For each significant match:
- Read the file containing the match
- Understand surrounding context
- Identify related code

### Step 4: Analyze Findings

Analyze each finding:
- Categorize by type
- Assess severity or importance
- Identify root causes
- Note dependencies

### Step 5: Generate Report

Create a structured report:
- Summary statistics
- Categorized findings
- File locations and line numbers
- Recommendations

## Example Usage

**User**: "Find all uses of eval() in the codebase"

**Process**:
1. Grep for `eval\(`
2. Read each file with matches
3. Analyze context and security implications
4. Generate report with findings and recommendations

## Output Format

### Report Structure

```markdown
# Analysis Report

## Summary
- Total matches: X
- Files affected: Y
- Categories: [list]

## Findings

### Category 1
- **File**: path/to/file.py:42
  - **Context**: [code snippet]
  - **Severity**: High/Medium/Low
  - **Recommendation**: [suggestion]

### Category 2
...
```

## Error Handling

If search fails:
1. Verify pattern syntax
2. Check path accessibility
3. Review file permissions
4. Suggest alternative approaches

## Resources

Reference patterns and examples are in `{baseDir}/references/`.
