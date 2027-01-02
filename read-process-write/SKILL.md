---
name: read-process-write
description: Transform files by reading input, processing content, and writing output. This skill should be used when users want to convert file formats, clean data, or transform content.
allowed-tools: "Read, Write"
version: 1.0.0
---

# Read-Process-Write Skill

Transform files by reading input, processing content according to specifications, and writing the transformed output.

## Overview

This skill demonstrates the **Read-Process-Write Pattern** - the simplest pattern for file transformation and data processing. Useful for format conversions, data cleanup, or report generation.

## Prerequisites

- Input file exists and is readable
- Output location is writable
- Processing requirements are clear

## Instructions

### Step 1: Read Input File

Use the Read tool to load the input file:

```
Read <input_file_path>
```

### Step 2: Parse Content

Parse the content according to its format:
- JSON: Parse as structured data
- YAML: Parse as structured data
- CSV: Parse as tabular data
- Text: Process line by line or as a whole

### Step 3: Transform Data

Apply transformations following specifications:
- Convert format (JSON to YAML, CSV to JSON, etc.)
- Clean data (remove duplicates, fix formatting)
- Extract information
- Restructure data

### Step 4: Write Output

Use the Write tool to save the transformed content:

```
Write <output_file_path> <transformed_content>
```

### Step 5: Report Completion

Provide a summary:
- Input file processed
- Transformations applied
- Output file location
- Any issues encountered

## Example Usage

**User**: "Convert config.json to config.yaml"

**Process**:
1. Read `config.json`
2. Parse JSON content
3. Convert to YAML format
4. Write to `config.yaml`
5. Report completion

## Output Format

Present results clearly:
- Source file: `<input_file>`
- Transformations: List of changes made
- Output file: `<output_file>`
- Status: Success or errors

## Error Handling

If processing fails:
1. Check input file format
2. Verify transformation logic
3. Check output path permissions
4. Provide specific error messages

## Resources

Reference files with transformation examples are in `{baseDir}/references/`.
