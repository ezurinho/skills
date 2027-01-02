---
name: piglet-97__opencode-skill
description: Run OpenCode AI coding agent for programmatic code generation, review, and editing tasks.
metadata: {"clawdbot":{"emoji":"🤖","requires":{"bins":["opencode"]}}}
---

# OpenCode AI Agent

OpenCode is an AI coding agent that can assist with code generation, refactoring, reviews, and automated development tasks. This skill provides structured access to OpenCode's capabilities.

## Basic Usage Pattern

OpenCode works best with clear, specific prompts in a dedicated working directory:

```bash
# Run OpenCode in a specific project directory
bash workdir:~/project/background:true command:"opencode run \"Implement feature X\""

# Run with specific model (if supported)
bash workdir:~/project/background:true command:"opencode -m gpt-4 run \"Refactor this module\""

# Run with DeepSeek model (as shown in examples)
bash workdir:~/project/background:true command:"opencode -m deepseek/deepseek-coder run \"Fix bug in authentication\""
```

## Running OpenCode Tasks

### Code Generation
```bash
# Generate new functionality
bash workdir:~/my-project background:true command:"opencode run \"Create a React component for user profile with avatar, name, and settings\""

# Generate tests
bash workdir:~/my-project background:true command:"opencode run \"Write unit tests for the user service module\""
```

### Code Review
```bash
# Review current changes
bash workdir:~/my-project background:true command:"opencode run \"Review the staged changes and suggest improvements\""

# Review specific files
bash workdir:~/my-project background:true command:"opencode run \"Review auth.js and suggest security improvements\""
```

### Refactoring
```bash
# Refactor for performance
bash workdir:~/my-project background:true command:"opencode run \"Optimize the database queries in the reporting module\""

# Update dependencies/api usage
bash workdir:~/my-project background:true command:"opencode run \"Update deprecated React lifecycle methods to hooks\""
```

## Background Process Management

Since OpenCode may take time to analyze and generate code, use the process tool to monitor:

```bash
# Start OpenCode task
SESSION_ID=$(bash workdir:~/project background:true command:"opencode run \"Implement user login feature\"")

# Check status
process action:poll sessionId:$SESSION_ID

# View progress/output
process action:log sessionId:$SESSION_ID

# Send additional input if OpenCode prompts for clarification
process action:write sessionId:$SESSION_ID data:"Yes, use JWT tokens for authentication"

# Kill if needed
process action:kill sessionId:$SESSION_ID
```

## Best Practices

1. **Specific Prompts**: Be as specific as possible about requirements, constraints, and desired outcomes.

2. **Focused Scope**: Limit tasks to manageable chunks rather than asking for entire applications.

3. **Context Directory**: Always run in the appropriate project directory so OpenCode can reference existing code.

4. **Iterative Development**: Start with basic implementations and refine with follow-up prompts.

5. **Security Review**: Always review generated code for security implications before merging.

## Model Selection

OpenCode supports various models, including DeepSeek variants:

```bash
# Use DeepSeek Coder model
bash workdir:~/project background:true command:"opencode -m deepseek/deepseek-coder run \"Implement the API endpoint\""

# Use DeepSeek Chat model  
bash workdir:~/project background:true command:"opencode -m deepseek/deepseek-chat run \"Explain how this legacy code works\""
```

## Integration with ACP Protocol

OpenCode includes ACP (Automated Control Protocol) capabilities for web application interaction:

```bash
# For projects that support ACP integration
bash workdir:~/project background:true command:"opencode run \"Connect to the web app using ACP and automate the data export process\""
```

## Error Handling

If OpenCode fails to complete a task:

1. Check the project context and ensure proper working directory
2. Verify file permissions in the target directory
3. Try breaking the task into smaller, more specific prompts
4. Consider using a different model if the default doesn't work well for your codebase