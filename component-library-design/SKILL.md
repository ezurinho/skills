---
name: component-library-design
description: Use when building or maintaining a reusable component library — composition, polymorphism, accessibility, testing, and versioning.
---

# Component Library Design

## When to Use
- Building a shared UI library across multiple apps or teams.
- Extracting repeated patterns from product code into a design system package.
- Designing API shape for a new primitive (Button, Dialog, Combobox, DataTable).
- Publishing a component package to a registry (npm, private, JSR).
- Auditing an existing library for composition, a11y, and versioning problems.
- Migrating from an ad-hoc component folder to a formal system.

## When NOT to Use
- A single-app product that does not need reuse.
- Content-heavy marketing sites with no shared interactive elements.
- One-off dashboards with no plan to scale.
- Experimental prototypes where an existing library already fits.

## Core Principles
1. **Composition over configuration.** Expose slots and subcomponents, not 40-prop monoliths.
2. **Controlled and uncontrolled modes.** Components should work both ways with a clear default.
3. **Polymorphism where it helps.** An `as`/`asChild` prop lets consumers render the right element without duplication.
4. **Accessibility is a first-class contract.** Keyboard, focus, and ARIA are specified before visuals.
5. **Tokens flow in, not colors.** Components read from CSS custom properties or theme context, never hard-coded.
6. **Stable public API.** Internal refactors must not break consumers; breaking changes are major versions.
7. **Documentation is the product.** Stories, usage guidelines, and accessibility notes live next to code.

## Step-by-Step Execution
1. **Define the scope.** List primitives (Button, Input, Dialog) separately from patterns (Form, Card, Nav).
2. **Draft the API** with real consumer snippets before writing code. Include controlled, uncontrolled, and polymorphic usages.
3. **Pick accessibility patterns** from WAI-ARIA Authoring Practices for each interactive component.
4. **Choose a styling strategy** — CSS variables + CSS Modules, Tailwind recipes, Vanilla Extract, or CSS-in-JS.
5. **Build the primitive** with a focus trap, keyboard handling, and roles before adding visuals.
6. **Add stories** in Storybook (or similar) covering default, error, loading, disabled, RTL, and dark states.
7. **Write tests**: unit for logic, a11y snapshots with axe, interaction tests with Testing Library, visual with Chromatic/Percy.
8. **Version with semver** and a changelog (Changesets or similar); ship the first release as `0.x` until stable.
9. **Publish tree-shakeable ESM** with `sideEffects: false`, plus typed exports.
10. **Track adoption** with codemods for breaking changes and deprecation warnings on removed props.

## Key Patterns / Examples

**Compound components (Dialog with slots):**
```tsx
<Dialog open={isOpen} onOpenChange={setIsOpen}>
  <Dialog.Trigger asChild><Button>Open</Button></Dialog.Trigger>
  <Dialog.Portal>
    <Dialog.Overlay />
    <Dialog.Content aria-labelledby="dlg-title">
      <Dialog.Title id="dlg-title">Delete account</Dialog.Title>
      <Dialog.Description>This cannot be undone.</Dialog.Description>
      <Dialog.Close asChild><Button variant="ghost">Cancel</Button></Dialog.Close>
      <Button variant="danger" onClick={confirmDelete}>Delete</Button>
    </Dialog.Content>
  </Dialog.Portal>
</Dialog>
```

**Polymorphic `as` prop with proper types:**
```tsx
type PolymorphicProps<E extends React.ElementType, P> =
  P & Omit<React.ComponentPropsWithoutRef<E>, keyof P> & { as?: E };

export function Text<E extends React.ElementType = 'span'>(
  { as, ...props }: PolymorphicProps<E, { size?: 'sm' | 'md' | 'lg' }>
) {
  const Tag = as ?? 'span';
  return <Tag {...props} />;
}

// Usage: <Text as="h1" size="lg">Hello</Text>
```

**Controlled + uncontrolled pattern:**
```tsx
export function Switch({ checked, defaultChecked, onCheckedChange, ...rest }: SwitchProps) {
  const isControlled = checked !== undefined;
  const [internal, setInternal] = useState(defaultChecked ?? false);
  const value = isControlled ? checked : internal;

  const toggle = () => {
    if (!isControlled) setInternal(v => !v);
    onCheckedChange?.(!value);
  };
  return <button role="switch" aria-checked={value} onClick={toggle} {...rest} />;
}
```

**Tokens via CSS variables:**
```css
.button {
  background: var(--btn-bg, var(--color-accent-500));
  color: var(--btn-fg, white);
  padding-inline: var(--space-4);
  padding-block: var(--space-2);
  border-radius: var(--radius-md);
}
```

## Anti-Patterns

**Bad:**
```tsx
<Button variant="primary" size="lg" icon="arrow-right"
        iconPosition="right" loading rounded tooltip="Submit"
        tooltipPlacement="top" onClick={...} />
// 40 props, unscalable
```
**Good:**
```tsx
<Tooltip content="Submit"><Button variant="primary" size="lg">Submit <Icon name="arrow-right" /></Button></Tooltip>
```

**Bad:**
```tsx
// Uncontrolled only — no way to drive from parent
<Modal defaultOpen />
```
**Good:**
```tsx
<Modal open={open} onOpenChange={setOpen} />
```

**Bad:**
```tsx
const Button = ({ children }) => <div onClick={...}>{children}</div>;
// Not focusable, not keyboard, not a button
```
**Good:**
```tsx
const Button = (props) => <button type="button" {...props} />;
```

## Checklist
- [ ] Public API documented with real usage snippets.
- [ ] Every interactive component supports keyboard and screen reader.
- [ ] Controlled + uncontrolled both supported where relevant.
- [ ] `as`/`asChild` available for polymorphic rendering.
- [ ] Tokens flow in via CSS variables or theme context.
- [ ] Storybook covers default, error, loading, disabled, RTL, dark.
- [ ] Unit + interaction + a11y tests pass in CI.
- [ ] Visual regression tests cover critical states.
- [ ] Package is tree-shakeable (`sideEffects: false`).
- [ ] Types exported for every public prop and ref.
- [ ] Semver respected; changelog generated automatically.
- [ ] Deprecations warn before removal.

## Common Pitfalls
- **Too many variants as props** — explodes the matrix. Use composition and slots.
- **Missing `ref` forwarding** — consumers cannot focus programmatically. Always `forwardRef` for DOM components.
- **Leaking internal styles** — consumers cannot override. Expose parts via data attributes and allow `className`.
- **Breaking changes in minor versions** — erodes trust. Gate with Changesets and a strict semver policy.
- **Docs drifting from code** — use Storybook args and TSDoc so they can't.
- **Hard-coded theme colors** — impossible to rebrand. Use tokens for every visual value.

## Further Reading
- Radix UI Primitives — reference for compound components and accessibility.
- WAI-ARIA Authoring Practices — keyboard patterns for every common widget.
- Storybook docs — component explorer, interaction tests, visual tests.
- Changesets — versioning and changelog generation for libraries.
- Adam Wathan / Nicholas Gallagher on component API design.
