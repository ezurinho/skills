---
name: scaffold-component
description: Scaffold a new React component with test and story files following the project's conventions. Use when the user asks to create, add or scaffold a component.
argument-hint: "<ComponentName> [directory]"
arguments: [component, directory]
---

# Scaffold component

Component name: `$component`
Directory: `$directory` (if empty, use `src/components`)
Everything the user typed: `$ARGUMENTS`

1. If the component name is missing or not PascalCase, ask for it and stop.
2. Look at two existing components in the target directory and copy their structure (file naming, export style, styling approach, test framework).
3. Create:
   - `<directory>/$component/$component.tsx`
   - `<directory>/$component/$component.test.tsx` with one render test and one accessibility-relevant test (role or label query)
   - `<directory>/$component/$component.stories.tsx` only if the project already has Storybook stories
   - an `index.ts` re-export only if sibling components have one
4. Run the new test file and report the result.
