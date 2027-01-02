---
name: cinematic-scroll-web-design
description: A reusable motion and interaction blueprint for building premium, editorial-style websites with smooth scrolling, scroll-driven storytelling, controlled reveals, parallax depth, sticky scenes, responsive motion, and polished micro-interactions. Use this skill when a website should feel modern, deliberate, cinematic, premium, and highly interactive without becoming distracting or "AI-generated" looking.
---

# Cinematic Scroll Web Design

## Purpose

Use this skill to create websites where motion feels integrated into the
layout rather than added as decoration.

The desired experience should feel:

- smooth
- premium
- editorial
- cinematic
- deliberate
- spatial
- responsive
- interactive
- modern
- restrained

Animation should help communicate hierarchy, progression, relationships,
and storytelling.

Do not animate elements simply because they exist.

---

# 1. Core Motion Philosophy

Motion should follow this priority:

1. Scroll progression
2. Content hierarchy
3. Spatial depth
4. User interaction
5. Decorative motion

The website should still look complete and polished if all animations
are disabled.

Animation enhances the design.

Animation must never become the design itself.

---

# 2. Primary Animation Types

The following animation systems should be considered when building
high-impact landing pages and marketing websites.

## 2.1 Scroll-Triggered Entrance Animations

Use when content first enters the viewport.

Typical properties:

- opacity
- translateY
- translateX
- scale
- blur
- clip-path
- mask reveal

Recommended behavior:

Initial state:

opacity: 0
transform: translateY(24px)

Visible state:

opacity: 1
transform: translateY(0)

Recommended duration:

600ms–1000ms

Recommended easing:

cubic-bezier(0.22, 1, 0.36, 1)

Avoid:

- large 100px+ movements
- excessive bouncing
- every element animating independently
- identical fade-ups across the entire website

Entrance animations should feel subtle.

---

# 3. Scroll-Driven Animation

Scroll-driven animation means the animation progress is directly connected
to the user's scroll position.

This is different from a simple IntersectionObserver reveal.

Example:

scroll position:
0% → animation progress 0%
50% → animation progress 50%
100% → animation progress 100%

Use for:

- large hero graphics
- image zooming
- text movement
- section transitions
- parallax
- rotating decorative objects
- mockup transformations
- horizontal sequences
- background transformations

Recommended tools:

Preferred:
- GSAP ScrollTrigger

Alternative:
- Framer Motion useScroll
- Motion
- native CSS scroll-driven animations where supported

Example conceptual implementation:

const progress = scrollProgress;

translateY = progress * 100;
scale = 1 + progress * 0.1;
opacity = interpolate(progress);

Do not trigger dozens of expensive React state updates during scroll.

Prefer transforms.

---

# 4. Smooth Scrolling

Use eased scrolling when the visual direction of the project benefits
from cinematic movement.

Recommended:

- Lenis
- native smooth scrolling for simpler websites

Preferred setup:

Lenis controls scroll interpolation.

GSAP controls animation.

ScrollTrigger listens to Lenis.

Avoid making scrolling feel heavy.

The user should still feel fully in control.

Recommended smoothness:

Moderate.

Do NOT use extremely delayed scrolling where the page continues moving
long after the user stops.

---

# 5. Hero Animation System

Hero sections should normally contain the strongest motion on the page.

Possible sequence:

Phase 1:
Navbar fades in.

Phase 2:
Eyebrow / label appears.

Phase 3:
Headline reveals.

Phase 4:
Description appears.

Phase 5:
CTA buttons appear.

Phase 6:
Hero visual enters.

Phase 7:
Ambient decorative motion begins.

Recommended timing:

0ms     Navbar
100ms   Eyebrow
200ms   Headline
500ms   Description
650ms   CTA
800ms   Hero visual

Animations should overlap.

Do not animate each piece sequentially with long delays.

Total hero reveal should generally finish in approximately:

1–1.5 seconds.

---

# 6. Large Typography Reveals

Large typography should use more sophisticated reveals than normal text.

Preferred techniques:

## Line Mask Reveal

Each text line lives inside:

overflow: hidden

The text begins below its container:

translateY(100%)

Then moves into position.

Example:

LINE CONTAINER
└── TEXT
    transform: translateY(110%)

Animate to:

transform: translateY(0%)

This creates an editorial reveal.

---

## Word Stagger

Split headings into words.

Example:

WE
BUILD
SYSTEMS
THAT
SCALE

Animate each word approximately:

40–80ms apart.

Use sparingly.

Good for:

- hero headlines
- major section statements
- concluding CTA sections

Avoid using word animation on body copy.

---

## Character Reveal

Only use character-level animation for very short display text.

Avoid character animations on long headings because they quickly
become visually noisy.

---

# 7. Scroll-Based Typography

Large display text may react to scrolling.

Possible transformations:

translateX
translateY
scale
opacity
letter-spacing

Example:

Section enters:
headline slightly below position.

Middle of section:
headline reaches normal position.

Section exits:
headline slowly moves upward.

Keep movements subtle.

Typography should remain readable at all times.

---

# 8. Parallax System

Use multiple depth layers.

Example:

Foreground:
moves 1.1x scroll speed

Content:
moves normally

Midground:
moves 0.6x

Background:
moves 0.3x

This creates depth.

Typical elements:

- photos
- gradients
- illustrations
- browser mockups
- floating labels
- oversized typography
- texture
- subtle decorative graphics

Recommended movement:

20px–120px depending on section size.

Avoid extreme parallax.

---

# 9. Image Scroll Effects

Images should not simply fade into view.

Consider:

## Image Mask Reveal

Parent:

overflow: hidden

Image initial state:

scale: 1.08
translateY: 8%

Container reveal:

clip-path or scaleY

Final image:

scale: 1
translateY: 0

---

## Scroll Zoom

At beginning:

scale: 1.1

As user scrolls:

scale: 1

Useful for:

- full-width imagery
- project showcases
- case studies
- visual storytelling

---

## Image Parallax Inside Container

Container stays fixed in layout.

Image itself moves slightly vertically inside the clipped container.

Recommended:

image height: 110–125%

Movement:

translateY(-5% → 5%)

---

# 10. Sticky / Pinned Storytelling Sections

One of the strongest patterns for premium websites.

Structure:

SECTION
├── Sticky visual
└── Scrolling content

Example:

LEFT SIDE
sticky mockup

RIGHT SIDE
01 Discovery
02 Design
03 Build
04 Launch

As each step becomes active:

- active item gains opacity
- visual changes
- labels update
- screenshot changes
- graphic transitions
- inactive items become subdued

Use:

position: sticky

or:

GSAP ScrollTrigger pin

Preferred when:

- explaining a process
- demonstrating a product
- presenting services
- showing before/after states

---

# 11. Section Pinning

Certain important sections may remain in the viewport while the user
continues scrolling.

During this scroll distance:

- text changes
- image transforms
- content progresses
- backgrounds shift
- cards move
- scenes transition

Example:

100vh viewport

but

300vh scroll section

The visual stays pinned for approximately 200vh.

Use this carefully.

Do not pin every section.

One or two significant pinned experiences per page is usually enough.

---

# 12. Horizontal Scroll Sections

Vertical scroll can control horizontal movement.

Example:

User scrolls down.

Project cards move:

right → left

Concept:

horizontalDistance =
contentWidth - viewportWidth

Animation:

x: -horizontalDistance

Recommended for:

- project showcases
- portfolio galleries
- timeline sequences
- service demonstrations

Do not replace normal vertical navigation with horizontal scrolling
for ordinary content.

---

# 13. Layered Section Transitions

Sections should visually connect.

Instead of:

SECTION
SECTION
SECTION
SECTION

Create transitions where the previous section naturally gives way
to the next.

Techniques:

- overlapping sections
- negative margins
- rounded section containers
- background color interpolation
- scale transitions
- large text crossing section boundaries
- image overlap
- sticky handoff
- clip-path transitions

Example:

Dark section

↓

next light section begins as a rounded panel

↓

panel gradually expands until it occupies the viewport

This creates continuity.

---

# 14. Background Color Transitions

Background colors may change when different sections become active.

Example:

Hero:
#061426

Services:
#F5F5F0

Projects:
#101010

CTA:
#EAE7DF

Animate color changes slowly.

Duration:

500–1000ms.

Avoid sudden theme switching unless intentional.

---

# 15. Scale-Based Section Transitions

Useful for creating depth between major sections.

Example:

Current section while leaving:

scale: 0.96
opacity: 0.8
border-radius: 24px

Next section moves above it.

This creates a layered card / cinematic transition.

Use only for major transitions.

---

# 16. Marquee Animation

Use for:

- clients
- partners
- technologies
- capabilities
- awards
- keywords
- short brand statements

Animation should loop infinitely.

Recommended speed:

20–60 seconds depending on width.

Create duplicate content groups to prevent gaps.

Pause or slow on hover if useful.

Avoid very fast marquees.

---

# 17. Infinite Ambient Motion

Some elements can move continuously without user interaction.

Examples:

- slow rotation
- floating objects
- gradient drift
- orbiting objects
- tiny vertical floating
- background grid movement

Recommended range:

translateY: ±4–12px

rotation:

±2–6 degrees

duration:

4–12 seconds

Ambient motion must be subtle.

---

# 18. Cards

Cards should not all perform dramatic hover animations.

Preferred hover behavior:

translateY(-4px)

scale(1.01)

border opacity increases

shadow becomes slightly stronger

internal arrow moves 3–6px

Duration:

200–350ms

Do not use:

scale(1.1)

large glowing effects

large rotations

springy bouncing

unless the visual direction specifically requires them.

---

# 19. Magnetic Buttons

Premium CTA buttons may respond slightly to cursor position.

Mouse moves near button:

button moves toward cursor approximately:

2–6px.

Button content may move slightly more than container.

Recommended:

Container movement:
4px maximum.

Inner text movement:
6px maximum.

Return smoothly when pointer leaves.

Never make buttons difficult to click.

---

# 20. Button Hover Animation

Recommended patterns:

## Sliding Background

A pseudo-element moves across the button.

## Text Swap

Current label moves up.

Duplicate label enters from below.

## Arrow Shift

Arrow moves:

translateX(4px)

## Border Morph

Border opacity or radius changes slightly.

Avoid combining all effects simultaneously.

---

# 21. Link Hover

Text links should feel intentional.

Preferred:

underline grows:

0% → 100%

or:

arrow shifts slightly.

Duration:

150–250ms.

Keep navigation interactions fast.

---

# 22. Navigation Animation

Navbar behavior may include:

- transparent over hero
- background appears after scrolling
- subtle blur
- height reduction
- logo scale reduction
- active navigation indicator

Example:

scrollY < 50:

background: transparent

scrollY > 50:

background: rgba(...)
backdrop-filter: blur(...)

Transition:

250–400ms.

---

# 23. Navbar Hide / Reveal

Optional behavior:

Scrolling downward:
navbar moves upward.

Scrolling upward:
navbar returns.

Use only for long pages.

The user should always be able to reach navigation easily.

---

# 24. Cursor Effects

Custom cursors are optional.

Recommended only for:

- portfolio websites
- creative agencies
- highly visual landing pages

Examples:

default:
small circle

hover project:
cursor grows
"View" appears

hover draggable area:
"Drag"

Do not use custom cursors if they harm accessibility or basic interaction.

Always retain native pointer functionality.

---

# 25. Project / Portfolio Hover

For portfolio-heavy websites:

When hovering project title:

corresponding image may:

- appear
- move with cursor
- scale slightly
- reveal through clip-path

Or:

project thumbnail enlarges while metadata fades in.

Keep transitions fast enough to feel responsive.

---

# 26. Scroll Progress Indicators

Optional.

Examples:

vertical progress line

horizontal progress bar

numbered process:

01
02
03
04

Active step changes based on scroll.

Useful for:

- long stories
- processes
- case studies
- onboarding explanations

---

# 27. Staggered Grids

When card groups enter:

Do not reveal all cards simultaneously.

Recommended stagger:

50–120ms.

Example:

Card 1
↓ 60ms
Card 2
↓ 60ms
Card 3

Keep total reveal under approximately 600ms.

---

# 28. Blur Reveal

Blur can add cinematic softness.

Initial:

filter: blur(8px)
opacity: 0

Final:

filter: blur(0)
opacity: 1

Use only on:

- hero text
- large display text
- major visual assets

Avoid applying blur to dozens of elements because it can become
expensive to render.

---

# 29. Clip-Path Reveals

Preferred for premium editorial layouts.

Examples:

inset(100% 0 0 0)

to:

inset(0 0 0 0)

or:

polygon based transitions.

Use for:

- images
- section titles
- video
- major cards

---

# 30. Video Motion

Video should preferably:

- autoplay muted
- loop when decorative
- pause when offscreen
- use poster image before loading
- respect reduced motion
- avoid loading unnecessarily on mobile

Video can also respond to scroll.

Example:

scroll controls:
currentTime

Use scroll-controlled video only when it materially improves
the storytelling experience.

---

# 31. Scroll-Scrubbed Motion

Some motion should use scrub rather than timed animation.

Example GSAP concept:

ScrollTrigger:
scrub: 1

Meaning:

animation follows scrolling with a small smoothing delay.

Recommended scrub:

0.3–1.5

Lower:

more responsive.

Higher:

more cinematic.

Avoid very high scrub values because the interface can feel disconnected
from the user's input.

---

# 32. Motion Hierarchy

Not every element deserves equal animation strength.

Use:

LEVEL 1
Major storytelling motion

Examples:
hero
pinned sections
project showcases

LEVEL 2
Section motion

Examples:
headings
images
feature groups

LEVEL 3
Micro-interaction

Examples:
buttons
links
cards

LEVEL 4
Ambient motion

Examples:
background gradients
floating graphics

Level 1 should be rare.

---

# 33. Motion Density Rule

At any moment:

Prefer one dominant animation.

Supporting animations should remain subtle.

Bad:

headline moving
background rotating
cards floating
image zooming
marquee moving
cursor glowing

all simultaneously.

Good:

one strong visual movement

+

small supporting motion.

---

# 34. Recommended Animation Stack

For React / Next.js projects:

## Core

GSAP

Use for:

- timelines
- ScrollTrigger
- pinned sections
- scroll scrubbing
- complex sequencing

## Smooth Scroll

Lenis

Use for:

- controlled smooth scrolling
- cinematic scroll feel

## UI Transitions

Framer Motion / Motion

Use for:

- component mounting
- dialogs
- menus
- tabs
- small interface transitions

Do not use GSAP and Framer Motion to control the exact same property
on the same element.

Assign clear responsibilities.

Example:

GSAP:
page storytelling

Motion:
component interactions

CSS:
simple hover states

---

# 35. Preferred Technical Architecture

Suggested structure:

src/
  components/
    motion/
      Reveal.tsx
      TextReveal.tsx
      Parallax.tsx
      MagneticButton.tsx
      SmoothScroll.tsx
      ScrollProgress.tsx

  hooks/
    useReducedMotion.ts
    useScrollDirection.ts
    useMediaQuery.ts

  lib/
    animations.ts
    motion-config.ts

Keep reusable animation behavior centralized.

Do not write unrelated GSAP timelines inside every component.

---

# 36. Global Motion Tokens

Create reusable motion variables.

Example:

const motion = {
  duration: {
    fast: 0.2,
    normal: 0.5,
    slow: 0.9,
    cinematic: 1.3
  },

  stagger: {
    tight: 0.04,
    normal: 0.08,
    loose: 0.14
  },

  distance: {
    small: 12,
    normal: 24,
    large: 48
  }
}

Recommended easing:

easeOut:
cubic-bezier(0.22, 1, 0.36, 1)

easeInOut:
cubic-bezier(0.76, 0, 0.24, 1)

---

# 37. Section Animation Template

For each major section determine:

## Entry

What happens when section first enters?

## Progress

Does anything respond continuously to scroll?

## Focus

What should receive the user's attention?

## Exit

How does the section transition into the next section?

Example:

SERVICES SECTION

Entry:
heading line reveal

Progress:
cards move upward slightly

Focus:
active service gets full opacity

Exit:
section background blends into portfolio

---

# 38. Scroll Storyboard Requirement

Before implementing complex animation, create a storyboard.

Example:

0–10%
Hero headline visible

10–25%
Hero image begins moving upward

25–40%
Hero scales down

40–55%
Next section title enters

55–75%
Feature graphic becomes pinned

75–100%
Feature content transitions

This prevents random animation decisions.

---

# 39. Desktop vs Mobile

Never simply shrink desktop animation.

Mobile requires its own motion strategy.

Desktop may use:

- pinning
- horizontal scroll
- large parallax
- cursor interaction
- complex layering

Mobile should prefer:

- fade + translate reveals
- smaller parallax
- reduced pin duration
- stacked content
- touch-friendly interactions

Disable complex cursor-dependent animation on touch devices.

---

# 40. Mobile Performance

On mobile:

Reduce:

- blur
- large fixed layers
- large shadows
- excessive backdrop-filter
- multiple parallax layers
- canvas animations
- continuous animation

Use:

transform
opacity

whenever possible.

---

# 41. Reduced Motion

Always support:

@media (prefers-reduced-motion: reduce)

When enabled:

- remove smooth scrolling
- remove parallax
- remove scrub animations
- disable decorative loops
- show content immediately
- preserve essential transitions only

Never hide content because its animation failed.

---

# 42. Animation Performance Rules

Prefer GPU-friendly properties:

transform
opacity

Avoid continuously animating:

width
height
top
left
margin
padding

when equivalent transform-based techniques exist.

Use:

will-change

only when necessary.

Do not apply it globally.

---

# 43. Scroll Performance

Do not attach large numbers of raw:

window.addEventListener("scroll")

handlers.

Preferred:

- ScrollTrigger
- requestAnimationFrame
- IntersectionObserver
- native scroll timelines

Batch measurements.

Avoid layout reads and writes repeatedly inside the same frame.

---

# 44. Lazy Animation Initialization

Initialize complex animations only when needed.

For below-the-fold sections:

create animations when section approaches viewport.

Destroy animations when components unmount.

For GSAP:

kill ScrollTriggers properly.

Avoid orphaned animation instances during route changes.

---

# 45. Accessibility

Motion must never:

- prevent reading
- interfere with keyboard navigation
- move buttons away from pointer
- trap focus
- cause required information to disappear
- rely exclusively on animation to communicate meaning

All content must exist semantically in the DOM.

---

# 46. Content Before Animation

Before implementing animation verify:

- typography hierarchy
- spacing
- section structure
- responsive layout
- visual hierarchy
- contrast
- component consistency

If static design looks weak:

DO NOT solve it with animation.

Fix the design first.

---

# 47. Anti-"AI Website" Rules

Avoid common overdesigned patterns.

Do NOT automatically add:

- glowing gradients everywhere
- glassmorphism on every card
- floating cards surrounding every mockup
- excessive blobs
- random floating icons
- exaggerated hover scaling
- gradient text everywhere
- constant bouncing
- unnecessary particle backgrounds
- excessive rounded containers
- identical fade-up animations on all content

Motion should feel authored.

Not generated.

---

# 48. Premium Motion Characteristics

Premium motion usually has:

- longer easing tails
- smaller distances
- fewer simultaneous effects
- precise sequencing
- restrained opacity changes
- consistent easing
- strong relationship to layout

Cheap-looking motion usually has:

- excessive bounce
- huge movement distances
- random timing
- fast looping animations
- too many animated objects
- inconsistent easing

---

# 49. Recommended Page Motion Structure

For a premium landing page:

## Navbar

Subtle load reveal.

Sticky behavior.

Background transition after scrolling.

---

## Hero

Typography mask reveal.

CTA reveal.

Hero visual entrance.

Very subtle ambient animation.

Scroll-driven exit.

---

## Introduction

Large statement reveal.

Slow typography motion.

Minimal supporting animation.

---

## Services

Staggered cards or sticky service storytelling.

Small hover interactions.

---

## Product / System Showcase

Pinned mockup.

Scroll-controlled UI transformations.

Labels or screenshots change with active step.

---

## Projects

Image reveals.

Parallax.

Optional horizontal scrolling.

Strong hover states.

---

## Process

Sticky timeline or scroll progress.

Active steps transition progressively.

---

## Social Proof / Partners

Slow marquee.

Minimal hover effects.

---

## CTA

Large typography reveal.

Background transition.

Strong but simple CTA interaction.

---

## Footer

Little or no scroll animation.

Keep footer stable and calm.

---

# 50. Animation Strength Distribution

Recommended:

Hero:
90%

Major showcase:
100%

Services:
50%

Portfolio:
70%

Process:
60%

Testimonials:
30%

CTA:
60%

Footer:
10%

Do not make every section animation-heavy.

The quieter sections make the cinematic sections feel stronger.

---

# 51. Animation Audit Before Development

Before modifying an existing website:

1. Scan every section.
2. Identify existing animations.
3. Identify existing animation libraries.
4. Check for CSS transitions.
5. Check for GSAP.
6. Check for ScrollTrigger.
7. Check for Framer Motion.
8. Check for Lenis or another smooth-scroll library.
9. Check for IntersectionObserver logic.
10. Check reduced-motion support.
11. Check mobile animation behavior.
12. Check animation cleanup.
13. Check scroll performance.
14. Check layout shifts.

Do not install a new animation library if the project already has
a suitable one.

---

# 52. Implementation Procedure

When asked to improve a website's animation:

## Phase 1 — Inspect

Do not immediately change code.

Determine:

- framework
- animation dependencies
- page structure
- existing motion
- performance constraints
- responsive behavior

---

## Phase 2 — Motion Map

Create a section-by-section motion map.

Example:

Hero:
text reveal + hero parallax

Intro:
simple reveal

Features:
sticky storytelling

Projects:
image parallax + hover

CTA:
large text reveal

---

## Phase 3 — Establish Global Motion

Implement:

- easing
- durations
- stagger
- reduced-motion handling
- smooth scrolling if appropriate

---

## Phase 4 — Implement Major Motion

Start with:

1. Hero
2. Major storytelling section
3. Portfolio/project showcase

Do not animate everything at once.

---

## Phase 5 — Micro-Interactions

Add:

- buttons
- links
- cards
- navigation
- form controls

---

## Phase 6 — Responsive Motion

Audit:

1440px
1280px
1024px
768px
430px
390px
375px

Complex desktop interactions should degrade gracefully.

---

## Phase 7 — Performance Audit

Verify:

- no scroll jank
- no hydration problems
- no layout shift
- no runaway RAF loops
- no duplicate ScrollTriggers
- no unnecessary React renders
- smooth 60fps where practical
- acceptable CPU usage

---

# 53. Decision Matrix

Use SCROLL TRIGGERED REVEAL when:

content simply needs to enter elegantly.

Use SCROLL DRIVEN / SCRUB when:

motion should follow scroll position.

Use PARALLAX when:

the section needs depth.

Use STICKY / PIN when:

one visual explains multiple pieces of content.

Use HORIZONTAL SCROLL when:

content is naturally sequential and visually oriented.

Use MARQUEE when:

showing repeated lightweight content.

Use AMBIENT MOTION when:

the composition needs subtle life while stationary.

Use HOVER MOTION when:

communicating interactivity.

Do not use all of them in one section.

---

# 54. Recommended Motion Recipe

For most modern premium websites use approximately:

40%
simple viewport reveals

20%
scroll-driven transformations

15%
sticky storytelling

10%
parallax

10%
micro-interactions

5%
ambient continuous motion

This produces motion-rich design without overwhelming the visitor.

---

# 55. Quality Standard

The final result should feel like:

the layout and animation were designed together.

Not:

a finished website where animations were added afterward.

Every major animation must answer at least one question:

- Does this guide attention?
- Does this explain progression?
- Does this establish hierarchy?
- Does this improve spatial understanding?
- Does this make an interaction clearer?
- Does this make a transition feel intentional?

If the answer is no:

remove the animation.

---

# 56. Final Review Checklist

Before considering animation complete:

- [ ] Hero animation is polished but fast.
- [ ] Scroll feels responsive.
- [ ] Major headings have consistent reveal behavior.
- [ ] Not every section uses the same entrance animation.
- [ ] Parallax is subtle.
- [ ] Sticky sections do not feel unnecessarily long.
- [ ] Animations work when scrolling quickly.
- [ ] Reverse scrolling behaves correctly.
- [ ] Navigation remains usable.
- [ ] Buttons respond immediately.
- [ ] Mobile animation has been intentionally redesigned.
- [ ] Touch devices do not depend on hover.
- [ ] Reduced-motion preference works.
- [ ] No content begins permanently hidden.
- [ ] No visible layout shifting occurs.
- [ ] Animations clean up during navigation.
- [ ] Scroll performance remains smooth.
- [ ] There are no unnecessary continuous loops.
- [ ] Motion hierarchy is obvious.
- [ ] Quiet sections exist between high-motion sections.
- [ ] The website still looks excellent without animation.

---

# 57. Agent Instructions

When this skill is invoked:

1. Inspect the existing website before modifying anything.
2. Preserve the website's established visual identity.
3. Do not redesign unrelated UI.
4. Do not change backend functionality.
5. Do not alter content unless needed for the animation implementation.
6. Reuse existing animation libraries whenever practical.
7. Create a motion map before implementation.
8. Prioritize scroll-driven storytelling over decorative animation.
9. Prefer transform and opacity animations.
10. Respect prefers-reduced-motion.
11. Design mobile motion separately from desktop.
12. Test scrolling upward and downward.
13. Test slow and aggressive scrolling.
14. Test page refresh at different scroll positions.
15. Test route navigation for animation cleanup.
16. Check performance after implementation.
17. Remove animations that add visual noise.
18. Keep the final motion system reusable.

The objective is not:

"add lots of animations."

The objective is:

"make movement feel like part of the website's design language."

---

# 58. Default Desired Experience

When no specific animation direction is supplied, default to:

- smooth but responsive scrolling
- masked hero typography
- subtle staggered entrance sequences
- restrained viewport reveals
- scroll-driven hero exit
- mild image parallax
- one strong sticky storytelling section
- sophisticated project image reveals
- restrained card hover states
- animated button details
- smooth section handoffs
- minimal ambient motion
- no excessive glowing or floating elements
- responsive and reduced-motion alternatives

The experience should feel premium and highly crafted while remaining
easy to understand and comfortable to use.
