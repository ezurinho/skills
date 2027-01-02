---
name: command-chain
description: Execute a sequence of commands where each step depends on the previous one's success. This skill should be used for multi-step operations, CI/CD-like workflows, or build processes.
allowed-tools: "Bash(npm install:*), Bash(npm run:*), Bash(python -m *:*), Read"
version: 1.0.0
---

# Command Chain Execution Skill

Execute a sequence of commands where each step depends on the previous one's success. Common for CI/CD-like workflows, build processes, or multi-step operations.

## Overview

This skill demonstrates the **Command Chain Execution Pattern** - multi-step operations with dependencies. Each command must succeed before the next one executes.

## Prerequisites

- Required tools installed (npm, python, etc.)
- Dependencies available
- Clear sequence of steps defined

## Instructions

### Step 1: Define Command Sequence

Identify the sequence of commands:
- Installation: `npm install`
- Linting: `npm run lint`
- Testing: `npm test`
- Building: `npm run build`

### Step 2: Execute Sequentially

Execute each command in order:
1. Run first command
2. Check for success
3. If successful, proceed to next
4. If failed, stop and report error

### Step 3: Report Results

For each stage:
- Command executed
- Exit code
- Output summary
- Success/failure status

### Step 4: Final Summary

Provide overall status:
- All steps completed successfully, OR
- Failed at step X with error Y
- Next steps or recommendations

## Example Usage

**User**: "Run the full test suite"

**Process**:
1. Execute: `npm install`
2. If success, execute: `npm run lint`
3. If success, execute: `npm test`
4. Report results from each stage

## Output Format

### Execution Report

```markdown
# Command Chain Execution Report

## Step 1: npm install
- Status: ✓ Success
- Output: [summary]

## Step 2: npm run lint
- Status: ✓ Success
- Output: [summary]

## Step 3: npm test
- Status: ✗ Failed
- Error: [error message]
- Exit Code: 1

## Summary
Execution stopped at Step 3. Fix test failures before proceeding.
```

## Error Handling

If a command fails:
1. Stop execution immediately
2. Report the failed command
3. Include error output
4. Suggest fixes
5. Do not proceed to next steps

## Best Practices

- Always check exit codes
- Capture both stdout and stderr
- Provide clear error messages
- Allow user to resume from failure point
- Log all command outputs

## Resources

Example scripts for common workflows are in `{baseDir}/scripts/`.
