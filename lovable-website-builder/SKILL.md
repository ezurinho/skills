---
name: lovable-website-builder
description: Build production-quality websites using Lovable.dev with research-first, design-system approach and production architecture. Use when user asks to create a website, landing page, or web app using Lovable. Triggers on mentions of Lovable, lovable.dev, AI website builder, website prompts, design systems, or production web development.
---

# Lovable Website Builder v2

Build professional, production-ready websites with Lovable.dev using **research-first, design-system, component-first architecture**.

## Core Philosophy

**AI can design just fine. You are just prompting it wrong.**

Most people fail because they:
1. Describe layouts from scratch → messy output
2. Start with pages instead of components → no reusability
3. Use vague terms ("modern", "clean") → AI has to guess
4. Let Lovable invent design decisions → inconsistency
5. Don't establish patterns early → spaghetti code

**The Solution:** Feed Lovable clear rules, reference existing components by name, establish consistent state management patterns, and build component libraries before pages.

---

## Complete Workflow

### Phase 1: Research & Strategy (Before Lovable)

Use Claude/GPT to generate comprehensive design specifications BEFORE touching Lovable.

**Required Inputs:**
- Brand guidelines (colors, fonts, positioning)
- Target audience & pricing tier
- Offer/value proposition
- Competitive landscape
- Design references

**Research Prompt:**
```
I need deep research and analysis to create a production website using Lovable for [COMPANY_NAME].

We [OFFER_DESCRIPTION]. 
Target audience: [WHO]. 
Pricing: [PRICING_TIER].

Brand Guidelines:
- Company: [NAME]
- Theme: [LIGHT/DARK] with [ACCENT_COLOR]
- Style: [MINIMAL/BOLD/PLAYFUL/PROFESSIONAL]
- Font: [FONT_FAMILY]
- Positioning: [PREMIUM/VALUE/ENTERPRISE]

Research and provide:

1. Market Analysis
   - 5-10 competitor sites (strengths/weaknesses)
   - Industry design trends
   - Pain points our audience experiences
   - Trust signals that work in this space

2. Offer Optimization
   - Positioning statement
   - Key differentiators
   - Objections to address
   - Social proof formats

3. Website Strategy
   - Site architecture (pages + hierarchy)
   - Conversion paths (entry → action)
   - Essential features for credibility
   - Mobile-first considerations

4. Content & Messaging
   - Terminology that resonates
   - Testimonial formats
   - CTA strategies
   - Section-by-section copy direction

Then create a comprehensive Lovable prompt with:
- Exact hex codes for all brand colors
- Complete site architecture
- Component specifications with Tailwind classes
- Typography scale (xs → 4xl)
- Spacing system (4px/8px grid)
- Border radius standards
- Shadow depths
- Copy direction for each section
- Mobile responsive behavior
```

**Output should include:**
- Full color palette (hex codes)
- Typography scale (exact sizes)
- Component library spec
- Page-by-page structure
- Copy frameworks
- State management strategy

---

### Phase 2: Lovable Execution

**CRITICAL ORDER (Always):**
1. Define Global Design System
2. Build Component Library
3. Compose Pages from Components

Never start with full pages.

---

## Step 1: Define Global Design System

Start EVERY project by defining your design system. Paste this FIRST in Lovable.

### The 3 Layers of Design Systems

**Layer 1: Foundations (The Rules)**

Atomic decisions everything builds on:

```
Global Design System:

SPACING:
- Base unit: 4px
- Scale: 4, 8, 12, 16, 24, 32, 48, 64, 96
- Layout grid: 8pt spacing for major elements

TYPOGRAPHY:
- Font: [Inter/Geist/System]
- Scale:
  xs: 12px (0.75rem)
  sm: 14px (0.875rem)
  base: 16px (1rem)
  lg: 18px (1.125rem)
  xl: 20px (1.25rem)
  2xl: 24px (1.5rem)
  3xl: 30px (1.875rem)
  4xl: 36px (2.25rem)
- Weights: 400 (normal), 500 (medium), 600 (semibold), 700 (bold)

COLORS:
- Primary: #[HEX]
- Secondary: #[HEX]
- Neutral-50: #[HEX] (lightest)
- Neutral-100: #[HEX]
- Neutral-200: #[HEX]
- Neutral-800: #[HEX]
- Neutral-900: #[HEX] (darkest)
- Success: #22C55E
- Error: #EF4444
- Warning: #F59E0B

BORDERS:
- Radius scale:
  sm: 0.375rem (6px)
  md: 0.5rem (8px)
  lg: 0.75rem (12px)
  xl: 1rem (16px)
  2xl: 1.5rem (24px)
  full: 9999px (pill)
- Default: rounded-xl for cards, rounded-full for buttons

SHADOWS:
- sm: 0 1px 2px 0 rgb(0 0 0 / 0.05)
- md: 0 4px 6px -1px rgb(0 0 0 / 0.1)
- lg: 0 10px 15px -3px rgb(0 0 0 / 0.1)

LAYOUT:
- Container max-width: 1280px
- Grid: 12-column responsive
- Gutters: gap-4 (mobile), gap-6 (tablet+)
- Flex-based layouts, NO fixed widths
```

**Layer 2: Components (Building Blocks)**

Define these BEFORE building pages:

- **Buttons**: Primary, secondary, ghost variants with hover/active/disabled states
- **Cards**: Different padding/shadow levels for hierarchy
- **Inputs**: Text, email, textarea with validation states
- **Modals**: Backdrop, focus trap, keyboard navigation
- **Badges**: Status indicators, tags, labels
- **Navigation**: Desktop menu, mobile hamburger

**Layer 3: Layout (Assembly)**

How components combine:
- Dashboard layouts
- Form groupings
- Section spacing
- Empty states
- Loading states

---

## Step 2: Build Components (Not Pages)

Use component-first thinking: Atoms → Molecules → Organisms → Pages

### Component Hierarchy

**Atoms:** Buttons, inputs, badges, icons
**Molecules:** Search bars, card headers, form groups
**Organisms:** Navigation bars, pricing sections, feature grids
**Templates:** Page layouts, dashboard shells

### Component Prompting Pattern

Always describe:
1. **Purpose** - What does it do?
2. **States** - Loading, empty, error, success?
3. **Variants** - Size/style variations?
4. **Interactions** - Hover, click, focus behavior?

**Good Component Prompt:**
```
Create a pill-style button component with:
- flex justify-center gap-2 rounded-full
- bg-neutral-800 text-white text-sm font-medium
- Padding: px-6 py-3
- Hover: bg-neutral-700 with transition-colors
- Active: scale-95 transform
- Disabled: opacity-50 cursor-not-allowed
```

**Bad Prompt:**
```
Design a modern dashboard page
```

### Use Tailwind Terminology

Be explicit about layout logic, not vague descriptors.

| ❌ Vague | ✅ Explicit |
|----------|-------------|
| "clean layout" | "flex-row gap-4 justify-between items-center" |
| "subtle shadow" | "shadow-sm" |
| "rounded corners" | "rounded-xl" |
| "some padding" | "p-6" |
| "modern card" | "p-6 rounded-2xl bg-white border border-neutral-200 shadow-sm" |

---

## Step 3: Reference Existing Components

Lovable has memory. Once a component exists, reference it directly:

```
"Create a revenue chart using the same layout as TotalAmountCard.tsx"

"Use the same header structure as StatsHeader.tsx but with smaller text"

"Update this filter to match /dashboard filters — same padding, border radius, font weight"
```

This preserves:
- Spacing rules
- Visual rhythm
- Proportions
- System-level consistency

---

## Step 4: Copy Styling Logic

Your app already contains good decisions. Reuse them.

```
"Update all navbar paddings to match /dashboard"

"Change all modals to use rounded-2xl, consistent padding, same shadow depth"

"Make this table header match typography from analytics page"
```

You're not saying WHAT to design. You're saying WHERE to copy from.

---

## Step 5: Use Before/After Screenshots

Show Lovable visual deltas when iterating:

**Upload:**
- Old component screenshot
- New component (reference) screenshot

**Call out differences:**
```
"Update this filter to match the after version:
- Padding: p-4 → p-6
- Border radius: rounded-lg → rounded-2xl
- Font weight: font-normal → font-medium
- Border color: lighter (neutral-200 → neutral-100)"
```

Lovable understands deltas extremely well.

---

## Responsive Design Patterns

Lovable uses Tailwind's mobile-first approach. Describe breakpoint behavior:

```
"Create a feature grid:
- Mobile: 1 column
- Tablet (md:): 2 columns
- Desktop (lg:): 3 columns
Each card: icon, heading, description"
```

**Pro tip:** Describe mobile experience first, then explain how it adapts for larger screens.

---

## Advanced Patterns

### Custom Interactions

Describe interactions clearly:

```
"When hovering over a team member card:
- Scale up 5% (transform scale-105)
- Show subtle shadow (shadow-lg)
- Smooth transition (transition-all duration-200)

When clicked:
- 3D card-flip animation
- Reveal bio on back with fade-in"
```

**Common animation patterns:**
- Fade in/out transitions
- Slide animations (any direction)
- Scale and rotate effects
- Stagger animations for lists
- Parallax scrolling
- Skeleton loading states

### Quality Micro-Interactions

Small details create memorable experiences:

**Button states:**
```
"Button should have distinct states:
- Default: bg-blue-600 text-white
- Hover: bg-blue-700 scale-105
- Active: bg-blue-800 scale-95
- Disabled: bg-gray-300 cursor-not-allowed opacity-50"
```

**Form validation:**
```
"Real-time validation with smooth transitions:
- Valid: green border, checkmark icon
- Invalid: red border, error message slides in from top
- Typing: gray border, neutral state"
```

**Loading states:**
```
"Show skeleton screens while fetching:
- Card structure with animated gray bars
- Pulse animation (animate-pulse)
- Matches final content layout"
```

**Success states:**
```
"On form submit success:
- Checkmark animation (scale from 0 to 1)
- Form fades out
- Thank you message slides in from right
- Confetti effect (optional)"
```

---

## State Management Patterns

**CRITICAL:** Establish state patterns early and reference consistently.

### Local Component State

For UI-only concerns (not shared):

```typescript
const [isMenuOpen, setIsMenuOpen] = useState(false);
const [selectedTab, setSelectedTab] = useState('overview');
const [formData, setFormData] = useState({ name: '', email: '' });
```

Use for: modal visibility, form inputs, toggles, accordions, dropdown state

### Server State Pattern

For data from backend (needs caching, refetching, error handling):

```typescript
// Establish pattern once:
const fetchProjects = async (userId: string) => {
  const { data, error } = await supabase
    .from('projects')
    .select('*')
    .eq('user_id', userId);
  if (error) throw error;
  return data;
};

// Reference throughout app:
const { data: projects, isLoading, error } = useProjects(userId);
```

### Global Client State

For data shared across components:

```typescript
type AppState = {
  user: User | null;
  theme: 'light' | 'dark';
  sidebarOpen: boolean;
};
```

Use for: user data, theme preferences, navigation state, cart contents

### Pattern References

Once established, ALWAYS reference your patterns:

```
"Create a useNotifications hook that follows the same server state pattern as useProjects — include loading states, error handling, caching"

"Add global state for shopping cart using the same store structure we established for theme and user preferences"
```

---

## Production Checklist

### Environment Configuration

```
"Set up environment variables for production:
- Supabase URL
- Supabase anon key
- Stripe public key
- API endpoints

Include validation to catch missing keys before runtime"
```

### Performance Optimization

**Prevent unnecessary re-renders:**
```typescript
import { memo, useCallback } from 'react';

const ExpensiveListItem = memo(({ item, onUpdate }) => {
  // Only re-renders if item or onUpdate changes
  return <div>{item.title}</div>;
});
```

**Memoize expensive calculations:**
```typescript
const analytics = useMemo(() => {
  const total = transactions.reduce((sum, t) => sum + t.amount, 0);
  return { total, average: total / transactions.length };
}, [transactions]);
```

**Code splitting:**
```typescript
import { lazy, Suspense } from 'react';

const AnalyticsDashboard = lazy(() => import('./AnalyticsDashboard'));

<Suspense fallback={<LoadingSpinner />}>
  {showAnalytics && <AnalyticsDashboard />}
</Suspense>
```

### Accessibility

Lovable includes by default:
- Semantic HTML
- ARIA labels
- Keyboard navigation
- Color contrast
- Focus indicators

Enhance explicitly:
```
"Make this modal keyboard-navigable and announce to screen readers when opened"
```

---

## Reference Files

See `references/` directory for:
- `copy-templates.md` - Website section copy frameworks
- `design-system-guide.md` - Comprehensive design patterns
- `state-management-patterns.md` - Production state patterns
- `production-checklist.md` - Deployment and polish

---

## Quick Reference

**Color Tools:** coolors.co, realtime colors
**Design References:** Dribbble, Awwwards, UI/UX Savior on X
**Type Scales:** typescale.com

**Remember:**
1. Research FIRST (before Lovable)
2. Design System FIRST (before components)
3. Components FIRST (before pages)
4. Reference by NAME (Lovable has memory)
5. Use Tailwind TERMINOLOGY (not vague words)
6. Establish PATTERNS early (then reference them)

---

## Common Mistakes to Avoid

1. **Fixed widths** - Always use flex-based layouts
2. **Pages before components** - Build reusable pieces first
3. **Vague descriptors** - "modern", "clean" mean nothing
4. **No color palette** - Lock in colors BEFORE building
5. **No type scale** - Define exact sizes upfront
6. **Ignoring state patterns** - Establish early, reference always
7. **Guessing at screen priority** - Declare mobile-first or desktop-first explicitly

---

## Anti-Patterns

**❌ DON'T:**
- Start with "Create a dashboard for project management"
- Use "Make it look modern and professional"
- Build pages without component library
- Let Lovable guess design decisions
- Create new patterns every time

**✅ DO:**
- Start with "Define design system with these foundations..."
- Use "flex-row gap-4 justify-between items-center rounded-xl"
- Build atoms → molecules → organisms → pages
- Establish rules once, reference everywhere
- "Use the same pattern as [ComponentName]"
