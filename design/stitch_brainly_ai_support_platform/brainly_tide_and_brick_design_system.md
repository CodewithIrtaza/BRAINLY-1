---
name: "Brainly Tide and Brick"
description: "Matte deep-teal and warm-stone design system with brick-red actions for Brainly, an AI support agent for Pakistani small businesses."
---

## Overview

Brainly is built for busy owners of Pakistani clinics, shops, academies, and restaurants. The **Tide and Brick** system pairs calm, deep-teal surfaces and warm-stone grounds with crisp white panels and decisive brick-red actions. Every screen is matte, tactile, and high-craft, inspired by the precision of Linear, Stripe, and Intercom.

- **Audience:** Small business owners in Pakistan checking leads, conversations, and knowledge sources on desktop and mobile.
- **Signature:** The "answer trace" — a thin leaf-shaped curve drawn from the Brainly logo that links a customer question, its knowledge source, and the AI answer.
- **Explicit Don'ts:** Never use purple or blue gradients, neon glows, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, or em dashes. Keep the attached Brainly logo in its own green on light surfaces and white on deep teal; never redraw it.

## Colors

Deep teal anchors navigation and signature moments, warm stone grounds the page, crisp white holds data, and brick red marks primary actions. Semantic colors (warning amber, danger crimson) are reserved strictly for state.

```yaml
colors:
  deep: "#182B30"
  on-deep: "#F4F3EF"
  on-deep-muted: "#D8D7D2"
  raised: "#164346"
  on-raised: "#F4F3EF"
  mint: "#D8D7D2"
  page: "#F4F3EF"
  on-page: "#182B30"
  surface: "#FFFFFF"
  on-surface: "#182B30"
  muted: "#4A5A5E"
  border: "#6F7B7D"
  rules: "#D8D7D2"
  primary: "#7B241E"
  on-primary: "#FFFFFF"
  primary-hover: "#641D18"
  primary-tint: "#F3E7E5"
  accent: "#9E291E"
  on-accent: "#FFFFFF"
  bright: "#E0685A"
  focus: "#164346"
  warning: "#855300"
  warning-bg: "#FFF4E0"
  danger: "#B42318"
  danger-bg: "#FDECEA"
```

## Typography

**Bricolage Grotesque** (700) drives headings and large numbers with tight tracking. **Instrument Sans** (400, 500, 600) carries all interface and marketing body copy. **IBM Plex Mono** (400, 500) formats phone numbers, code snippets, and timestamps. All numbers use `tabular-nums`.

```yaml
typography:
  hero-display:
    fontFamily: "Bricolage Grotesque"
    fontSize: 72px
    fontWeight: 700
    lineHeight: 72px
    letterSpacing: -2.16px
  hero-display-mobile:
    fontFamily: "Bricolage Grotesque"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.96px
  section-heading:
    fontFamily: "Bricolage Grotesque"
    fontSize: 44px
    fontWeight: 700
    lineHeight: 48px
    letterSpacing: -1.1px
  section-heading-mobile:
    fontFamily: "Bricolage Grotesque"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.7px
  metric-lg:
    fontFamily: "Bricolage Grotesque"
    fontSize: 40px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -1px
  metric-lg-mobile:
    fontFamily: "Bricolage Grotesque"
    fontSize: 30px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.75px
  headline-lg:
    fontFamily: "Bricolage Grotesque"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.64px
  headline-md:
    fontFamily: "Bricolage Grotesque"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 28px
    letterSpacing: -0.48px
  headline-sm:
    fontFamily: "Bricolage Grotesque"
    fontSize: 20px
    fontWeight: 700
    lineHeight: 24px
    letterSpacing: -0.3px
  body-lg:
    fontFamily: "Instrument Sans"
    fontSize: 18px
    fontWeight: 400
    lineHeight: 28px
    letterSpacing: 0px
  body-md:
    fontFamily: "Instrument Sans"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Instrument Sans"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Instrument Sans"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
  label-sm:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
  mono-md:
    fontFamily: "IBM Plex Mono"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "IBM Plex Mono"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

Marketing pages cap content at `1200px` with `96px` to `128px` vertical rhythm between sections. Application screens cap content at `1280px` with `32px` padding inside a fixed `248px` deep-teal sidebar and `64px` white top bar (collapsing below `1024px` to a `64px` bottom bar). On `375px` mobile viewports, layouts collapse to a single column with `16px` horizontal padding and `44px` minimum tap targets.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 96px
  section-lg: 128px
  page-margin: 32px
```

## Elevation & Depth

Surfaces are matte with zero gloss and a subtle 4% fine grain on large deep-teal surfaces. Standard panels pair a `1px` rule (`#D8D7D2`) with a soft grounded shadow (`0 8px 24px rgba(24,43,48,.06)`). Floating UI cards and hero frames use `0 24px 64px rgba(24,43,48,.18)`. Layered paper-cut wave contours (teal, stone, brick bands with soft inner shadow) appear only on the hero, sign-in panel, section edges, and closing band, never behind data.

## Shapes

Controls use `10px` radius, panels use `16px`, and hero showcase frames use `24px`. Interactive pills and status badges use `9999px`.

```yaml
rounded:
  sm: 6px
  DEFAULT: 10px
  md: 10px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Motion is physical, restrained, and respects `prefers-reduced-motion: reduce`. Interactive controls respond within `120ms`; cards lift `2px` on hover; photos scale slowly from `1.06` to `1.0` on scroll; the integration logo strip loops smoothly over `30s` with a Pause control.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 300ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  card-lift:
    duration: 180ms
    delay: 0ms
    timingFunction: ease-out
  marquee:
    duration: 30000ms
    delay: 0ms
    timingFunction: linear
```

## Voice & Content Strategy

Copy is plain-spoken, direct, and grounded in real Pakistani business operations. Use everyday words like "sources", "credits", and "waiting" instead of technical jargon like embeddings or tokens. Every button states what happens next ("Start free", "Watch how it works", "Copy code", "Save changes"). Never use em dashes, emoji, or invented customer counts or quotes.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
