# Brainly design specification

Direction: **Tide and Brick**, version 3. It uses your palette and replaces the earlier green directions.

## Goals and principles

- Get an owner from signup to a live widget in about 10 minutes.
- Put what needs the owner before reporting.
- Show the source of every AI answer and admit when there is none.
- Use plain words, one strong focal visual and one primary action per view.
- Design read: premium, trust-first SaaS. Landing page is rich and animated; the app is layered and data-rich with short, useful motion.

## Users and platforms

| User | Surface | Language |
|---|---|---|
| Business owner (single login) | Web app, 375px and up | English |
| Website visitor | Widget in vanilla TypeScript | English, Urdu (RTL), Roman Urdu |
| WhatsApp customer and owner alerts | Meta's own app, not designed here | As received |

## Screen inventory

Story IDs US1 to US10 are assigned here in PRD table order, because the PRD has none. Frontend routes are proposals; the tech design defines API routes only.

| ID | Route | Purpose | User | Entry | Main action | Key content | Trace |
|---|---|---|---|---|---|---|---|
| S00-landing-top | / | Explain the product with real UI and get sign-ups | Visitor who may sign up | Search, referral or shared link | Start free | Layered hero, questions, trace, use cases, integrations, pricing | J1; US1, US7 |
| S00-landing-bottom | / | Explain the product with real UI and get sign-ups | Visitor who may sign up | Search, referral or shared link | Start free | Layered hero, questions, trace, use cases, integrations, pricing | J1; US1, US7 |
| S01-signup | /signup | Create the account and verify the email | New business owner | Start free | Create account | Sign-up form, email check | J1; US1 |
| S02-login | /login | Sign in safely | Returning owner | Sign in link | Sign in | Sign in, 2FA, reset | US8 |
| S03-onboarding | /onboarding | Build the first agent from a website or files | Verified new owner | Email verification link | Build my agent | URL, business type, progress | J1; US1 |
| S04-playground | /playground | Check answers before going live | Owner | Setup finished or nav | Ask a question | Test chat, sources, confidence | J1; US1, US2 |
| S05-install | /install | Copy one snippet onto the website | Owner | Playground or nav | Copy code | Snippet, domains, preview | J1; US1 |
| S06-overview | /overview | Show what happened and what needs the owner | Owner | Sign in | Open the item that needs attention | Greeting banner, metrics, chart, needs you, activity | J3; US3 |
| S07-conversations | /conversations | Review transcripts and handoffs | Owner | Nav, overview or WhatsApp alert link | Read a transcript | List, transcript, summary | J5; US6 |
| S08-leads | /leads | Follow up on captured leads | Owner | Nav or new lead email | Send quote | Pipeline board, table view, drawer | J3; US3 |
| S09-knowledge | /knowledge | See and manage what the agent knows | Owner | Nav | Add source | Sources and status | J1; US1 |
| S10-gaps | /knowledge/gaps | Turn missed questions into answers | Owner | Weekly email 'View gaps' or Knowledge tab | Add to FAQ | Missed questions by topic | J6; US2 |
| S11-integrations | /integrations | Connect WhatsApp and actions | Owner | Nav or setup checklist | Connect WhatsApp | WhatsApp, templates, actions | J2, J4; US4, US5 |
| S12-billing | /billing | Show credits and price, pay without surprises | Owner | Sidebar meter or nav | Upgrade or add credits | Credits, plans, payment | US7, US9, US10 |
| S13-settings | /settings | Control brand, behaviour, handoff and data | Owner | Nav | Save changes | Brand, agent, handoff, security, data | J5; US6, US8 |
| S14-widget-chat | embedded | Answer visitors in their language with sources | Website visitor | Launcher button | Send a message | Transcript, sources, composer | J1; US2 |
| S15-widget-actions | embedded | Collect details, show results, reach a person | Website visitor | A reply inside chat | Submit details or ask for a person | Lead form, booking, order, handoff | J3, J4, J5; US3, US4, US5, US6 |

Stories: US1 upload and go live, US2 language and sources, US3 leads, US4 booking, US5 order status, US6 escalation, US7 pricing, US8 security, US9 PKR payment, US10 global payment.

### API use

| Screen | Endpoints |
|---|---|
| S00-landing-top | None (static) |
| S00-landing-bottom | None (static) |
| S01-signup | `POST /auth/register`, `POST /auth/verify`, `POST /auth/oauth/{google,microsoft}`, `POST /api/v1/legal/accept` |
| S02-login | `POST /auth/login`, `POST /auth/forgot-password`, `POST /auth/reset-password`, `POST /auth/oauth/{google,microsoft}` |
| S03-onboarding | `POST /api/v1/brand/detect`, `POST /api/v1/onboarding/template/{slug}`, `POST /api/v1/knowledge/sources`, `GET /api/v1/knowledge/sources/{id}` |
| S04-playground | `POST /api/v1/playground/ask`, `GET /api/v1/org`, `POST /api/v1/knowledge/sources` |
| S05-install | `GET /api/v1/widget/config`, `GET /api/v1/org`, `PATCH /api/v1/org`, `GET /api/v1/conversations` |
| S06-overview | `GET /api/v1/analytics/summary`, `GET /api/v1/analytics/intelligence`, `GET /api/v1/billing/usage`, `GET /api/v1/conversations` |
| S07-conversations | `GET /api/v1/conversations`, `GET /api/v1/conversations/{id}`, `GET /api/v1/exports/conversations`, `POST /api/v1/knowledge/sources` |
| S08-leads | `GET /api/v1/leads`, `PATCH /api/v1/leads/{id}`, `GET /api/v1/actions`, `POST /api/v1/actions/execute` |
| S09-knowledge | `GET /api/v1/knowledge/sources`, `POST /api/v1/knowledge/sources`, `GET /api/v1/knowledge/sources/{id}`, `DELETE /api/v1/knowledge/sources/{id}`, `POST /api/v1/knowledge/sources/{id}/retrain`, `GET /api/v1/org` |
| S10-gaps | `GET /api/v1/analytics/unanswered`, `POST /api/v1/faq/generate`, `POST /api/v1/knowledge/sources` |
| S11-integrations | `GET /api/v1/actions`, `POST /api/v1/actions`, `GET /api/v1/whatsapp/templates`, `POST /api/v1/whatsapp/templates`, `POST /api/v1/whatsapp/templates/{id}/submit`, `POST /api/v1/whatsapp/templates/sync` |
| S12-billing | `GET /api/v1/billing/usage`, `GET /api/v1/billing/portal` |
| S13-settings | `GET /api/v1/org`, `PATCH /api/v1/org`, `POST /auth/2fa/enable`, `POST /auth/2fa/verify`, `POST /api/v1/data-deletion`, `GET /api/v1/exports/conversations` |
| S14-widget-chat | `GET /api/v1/widget/config`, `POST /api/v1/widget/conversations`, `POST /api/v1/widget/conversations/{id}/messages`, `GET /api/v1/widget/conversations/{id}/messages` |
| S15-widget-actions | `POST /api/v1/actions/lead_capture`, `POST /api/v1/widget/conversations/{id}/escalate`, `POST /api/v1/widget/conversations/{id}/messages`, `GET /api/v1/widget/conversations/{id}/messages` |

## Information architecture

```text
Public      /  ->  /signup, /login
Setup       /onboarding -> /playground -> /install
Daily work  /overview, /conversations, /leads
Teaching    /knowledge, /knowledge/gaps, /playground
Setup later /install, /integrations
Account     /billing, /settings
Embedded    widget: chat, lead form, action replies, handoff
```

## Shell and navigation

- Desktop (1024px and up): 248px deep-teal sidebar with plan card and credit meter, 64px top bar with title, one primary action and account menu.
- Sidebar order: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings).
- Below 1024px: bottom bar with Overview, Conversations, Leads, Knowledge, More. More opens a sheet with the rest.
- Sign-in screens have no navigation. Onboarding shows Website, Test, Install.
- Side panels handle detail and editing, so the list stays in place.

## Design tokens

Define colors as CSS variables and map them in `tailwind.config`. The widget declares the same variables inside its own root.

### Color

| CSS variable | Value | Tailwind key | Role |
|---|---|---|---|
| `--color-deep` | #182B30 | `colors.deep.DEFAULT` | Sidebar, hero, banners |
| `--color-deep-raised` | #164346 | `colors.deep.raised` | Cards and code on deep |
| `--color-deep-end` | #164346 | `colors.deep.end` | End of tonal gradient |
| `--color-on-deep` | #F4F3EF | `colors.ondeep.DEFAULT` | Text on deep |
| `--color-on-deep-muted` | #D8D7D2 | `colors.ondeep.muted` | Secondary text on deep |
| `--color-mint` | #D8D7D2 | `colors.mint` | Highlights, chart fill, focus on deep |
| `--color-bg` | #F4F3EF | `colors.bg` | Page background |
| `--color-surface` | #FFFFFF | `colors.surface` | Panels, fields, text on primary |
| `--color-text` | #182B30 | `colors.ink` | Main text |
| `--color-muted` | #4A5A5E | `colors.muted` | Secondary text |
| `--color-border` | #6F7B7D | `colors.line` | Field and control borders |
| `--color-divider` | #D8D7D2 | `colors.divider` | Panel rules and row lines |
| `--color-primary` | #7B241E | `colors.primary.DEFAULT` | Primary buttons and links |
| `--color-primary-hover` | #641D18 | `colors.primary.hover` | Hover and pressed |
| `--color-primary-tint` | #F3E7E5 | `colors.primary.tint` | Selected rows, visitor bubble |
| `--color-accent` | #9E291E | `colors.accent` | Main call to action, chart series on light surfaces |
| `--color-accent-bright` | #E0685A | `colors.accent.bright` | Flow lines and pulses on deep |
| `--color-focus` | #164346 | `colors.focus` | Focus ring on light |
| `--color-warning` | #855300 | `colors.warning.DEFAULT` | Warning text |
| `--color-warning-tint` | #FFF4E0 | `colors.warning.tint` | Warning fill |
| `--color-danger` | #B42318 | `colors.danger.DEFAULT` | Errors, destructive |
| `--color-danger-tint` | #FDECEA | `colors.danger.tint` | Error fill |
| `--widget-brand` | business color, fallback `var(--color-primary)` | widget only | Header, launcher, send button. Mockups use #0F5E73 for the fictional clinic |
| `--widget-on-brand` | #FFFFFF or #101613 | widget only | Pick the one with 4.5:1 or better; if neither, use the fallback brand |

### Checked contrast

| Foreground | Background | Ratio | Minimum |
|---|---|---|---|
| text | bg | 13.3:1 | 4.5:1 |
| muted | bg | 6.5:1 | 4.5:1 |
| muted | surface | 7.2:1 | 4.5:1 |
| muted | primary-tint | 6.0:1 | 4.5:1 |
| surface | primary | 9.9:1 | 4.5:1 |
| surface | primary-hover | 12.1:1 | 4.5:1 |
| primary | bg | 8.9:1 | 4.5:1 |
| primary | primary-tint | 8.2:1 | 4.5:1 |
| border | surface | 4.4:1 | 3:1 |
| border | bg | 3.9:1 | 3:1 |
| focus | bg | 9.8:1 | 3:1 |
| warning | warning-tint | 6.0:1 | 4.5:1 |
| danger | danger-tint | 5.7:1 | 4.5:1 |
| surface | danger | 6.6:1 | 4.5:1 |
| on-deep | deep | 13.3:1 | 4.5:1 |
| on-deep | deep-end | 9.8:1 | 4.5:1 |
| on-deep-muted | deep | 10.2:1 | 4.5:1 |
| on-deep-muted | deep-end | 7.6:1 | 4.5:1 |
| on-deep-muted | deep-raised | 7.6:1 | 4.5:1 |
| surface | accent | 7.5:1 | 4.5:1 |
| accent-bright | deep | 4.4:1 | 3:1 |
| mint | deep | 10.2:1 | 3:1 |

Brick red is for actions. Errors use the same family, so they always carry an icon and words, and destructive buttons are outlined. Red is never text on deep teal. The logo is one color: brick on light, off-white on dark, with the wordmark in Bricolage Grotesque 700.

### Type

| Variable | Value | Use |
|---|---|---|
| `--font-heading` | 'Bricolage Grotesque', sans-serif | Headings, big numbers |
| `--font-body` | 'Instrument Sans', sans-serif | Body and controls |
| `--font-mono` | 'IBM Plex Mono', monospace | Snippet, phone numbers |
| `--font-urdu` | 'Noto Nastaliq Urdu', serif | Urdu text |
| `--text-sm` | 0.875rem / 1.25rem | Meta, helper text |
| `--text-base` | 1rem / 1.5rem | Body, controls |
| `--text-lg` | 1.25rem / 1.75rem | Panel headings |
| `--text-xl` | 2rem / 2.25rem | Page title, stat numbers |
| `--text-section` | 2.75rem / 3rem | Landing section headings |
| `--text-hero-mobile` | 2.5rem / 2.625rem | Landing h1 at 375px |
| `--text-hero` | 4.5rem / 4.5rem | Landing h1 at 1280px |
| `--text-urdu` | 1.125rem / 2.5rem | Urdu messages |

Weights: 400, 500 and 600 for body, 700 for headings. Map to `theme.extend.fontFamily` and `fontSize`.

### Space, shape, layout

| Variable | Value | Role |
|---|---|---|
| `--space-1` | 4px | Icon to text (Tailwind `1`) |
| `--space-2` | 8px | Tight gaps (Tailwind `2`) |
| `--space-3` | 12px | Field padding (Tailwind `3`) |
| `--space-4` | 16px | Mobile padding (Tailwind `4`) |
| `--space-6` | 24px | Panel padding (Tailwind `6`) |
| `--space-8` | 32px | Desktop padding (Tailwind `8`) |
| `--space-12` | 48px | Mobile section gap (Tailwind `12`) |
| `--space-24` | 96px | Landing section gap (Tailwind `24`) |
| `--radius-control` | 10px | Buttons, fields |
| `--radius-panel` | 16px | Panels, widget |
| `--radius-full` | 9999px | Launcher, meter ends |
| `--border-width` | 1px | All borders and rules |
| `--shadow-card` | 0 8px 24px rgb(24 43 48 / 0.06) | Panels |
| `--radius-frame` | 24px | Hero and photo frames |
| `--shadow-float` | 0 24px 64px rgb(24 43 48 / 0.18) | Drawers, dialogs, widget, floating scene pieces |
| `--focus-ring` | 2px solid var(--color-focus), offset 2px | All focusable elements; use `--color-mint` on deep surfaces |
| `--sidebar-width` | 248px | Sidebar |
| `--topbar-height` | 64px | Top bar |
| `--header-height` | 64px | Landing header |
| `--bottombar-height` | 64px | Mobile nav |
| `--content-max` | 1280px | App content |
| `--landing-max` | 1200px | Landing content |
| `--form-max` | 640px | Settings form |
| `--auth-max` | 440px | Sign-in column |
| `--onboarding-max` | 720px | Setup column |
| `--panel-width` | 400px | Side panel |
| `--control-height` | 44px | Minimum control and tap size |
| `--widget-width` | 380px | Widget panel |
| `--widget-height` | 600px | Widget panel |
| `--launcher-size` | 56px | Widget launcher |
| `--motion-fast` | 150ms cubic-bezier(0.2, 0.7, 0.2, 1) | Hover, press |
| `--motion-panel` | 240ms cubic-bezier(0.2, 0.7, 0.2, 1) |
| `--motion-draw` | 900ms cubic-bezier(0.2, 0.7, 0.2, 1) | Panels and sheets |

Grid: 12 columns with 24px gutters at 1280px; 4 columns with 16px margins at 375px.

Icons: Lucide (already in the dashboard), 16px or 20px, 1.5px stroke, inline with text. Icon-only buttons need a label.

## Motion

Motion answers an action or explains the product. It is built with CSS and the Web Animations API, so no new dependency is required. The `motion` library is an option for React and needs your approval.

| ID | Where | What moves | Timing |
|---|---|---|---|
| M1 | Hero, playground | Answer trace draws from question to source to answer | `--motion-draw`, once |
| M2 | Hero | Typing dots, reply, then lead card slides in | One 8s cycle, then holds |
| M3 | Landing questions | Two rows drift in opposite directions | 40s linear, Pause button |
| M4 | Landing sections | Trace advances with scroll | Scroll linked |
| M5 | Overview | Chart lines and numbers draw in | 700ms, first load only |
| M6 | Credit meter and ring | Fill to value | 600ms |
| M7 | New conversation or lead | Slide in with fading tint | 1200ms |
| M8 | Drawers and sheets | Slide and fade | `--motion-panel` |
| M9 | Lead board | Card lifts while dragged; keyboard move also offered | `--motion-fast` |
| M10 | Buttons, cards | 1px press, 2px hover lift | `--motion-fast` |
| M11 | Widget | Scales from launcher 0.96 to 1 | `--motion-panel` |
| M12 | Loading | Skeleton shimmer | 1.4s loop |

```css
.trace path { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw var(--motion-draw) forwards; } /* set pathLength="1" */
@keyframes draw { to { stroke-dashoffset: 0; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } .trace path { stroke-dashoffset: 0; } }
```

Animate only `transform`, `opacity` and SVG stroke. Anything moving for more than 5 seconds has a Pause control. The widget stays CSS only to keep it light.

## Landing storyboard

Based on the structure of the Metrivo page. Its fonts, colors and easing were not visible, so ours are our own.

| Metrivo section | Brainly version | Motion |
|---|---|---|
| Hero with floating pieces and product board | Headline, floating question bubbles, dashboard | Word rise, drift, count once |
| Integration logo loop | Grey logos of tools we connect to, faded edges | 30s linear loop, Pause |
| One request in three steps | Ask, answer, hand off, each with photo and card | Pinned scroll, photo scale, card slide |
| Customer stories | Industry stories, no invented quotes or numbers | 7s auto advance, cross-fade, progress bars |
| Three integration cards | WhatsApp connect, permissions, snippet | Ring fill, switches, typing |
| Closing band | Leaf mark and Start free | Mark reveal once |

Logo strip: use official SVGs from each brand's press kit, in one gray. Never show a company as a customer unless it is one. `design/motion-preview.html` shows the mark reveal, connection flow and strip.

## Signature flow animation

Landing page, directly after the three steps. Questions flow into the logo and leave as outcomes. On phones, stack it vertically: questions, mark, outcomes.

```html
<svg viewBox='0 0 1000 400' class='flow'>
  <path class='in' d='M220 60 C380 10 440 200 500 200'/><path class='out' d='M500 200 C620 200 660 60 780 60'/>
  <!-- repeat per pill; add pathLength='100' to every path; logo image at center -->
</svg>
<style>.flow path{fill:none;stroke-width:1.5;stroke-dasharray:12 88;animation:run 2.8s linear infinite}
.flow .in{stroke:#D8D7D2}.flow .out{stroke:#E0685A}@keyframes run{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
@media(prefers-reduced-motion:reduce){.flow path{animation:none;stroke-dasharray:none}}</style>
```

Draw a faint solid copy of each path underneath. Stagger delays by 0.35s, and give the band a Pause button.

## Texture

Layered paper-cut wave contours in `--color-deep`, `--color-deep-raised`, `--color-divider` and `--color-primary`. Export as one SVG or WebP under 150 KB. Use on the hero edge, sign-in panel and closing band.

```text
Top-down layered paper-cut landscape, flowing wave contours, deep teal #182B30 and #164346, a ridge of stone white #D8D7D2, brick red #7B241E and #9E291E, soft inner shadows, matte grain, no objects, no text, wide 16:9.
```

## Product flow (checked against Chatbase and Botpress)

| Step | They do | Brainly screen |
|---|---|---|
| Sign up | Account, then a new agent | S01 |
| Add knowledge | Website, files, Q&A | S03, S09 |
| Test | Playground or emulator | S04 |
| Deploy | Copy embed code or connect a channel | S05, S11 |
| Improve | Review activity and correct answers | S07, S10 |
| Measure | Topics, sentiment, leads | S06, S08 |

## Color keys

```js
const colors = { ink:'#182B30', teal:'#164346', stone:'#D8D7D2', brick:'#7B241E', red:'#9E291E', paper:'#F4F3EF', white:'#FFFFFF', coral:'#E0685A' };
const brand = ['#182B30','#164346','#D8D7D2','#7B241E','#9E291E'];
```

The first five are your palette. Paper, white and coral are added for readability. Aim for about 60% paper or white, 30% ink and teal, 10% red.

| Text | On | Contrast | Use |
|---|---|---|---|
| ink | paper | 13.3:1 | Body text |
| paper | ink | 13.3:1 | Hero, sidebar |
| stone | teal | 7.6:1 | Banners |
| white | red | 7.5:1 | Primary button |
| white | brick | 9.9:1 | Hover |
| ink | stone | 10.2:1 | Chips |
| coral | ink | 4.4:1 | Lines, highlights |

Never put red or brick text on ink or teal.

## Matte finish and dashboard motion

- Grain: an SVG `feTurbulence` layer at 4 to 6% opacity, `pointer-events:none`. No gloss, sheen or glass blur.
- Dashboard: numbers count up (900ms), chart line draws (1.2s), bars grow (700ms), cards lift 2px on hover.
- Images: 8s slow zoom from 1.06 to 1, revealed by a soft wipe. Wave texture drifts over 20s.
- All of it stops under reduced motion.

## Imagery

- Real moments of Pakistani small businesses in natural light, listed as IMG1 to IMG5 in `STITCH_PROMPTS.md`.
- Product UI is the main visual. Photos support it and are never presented as customers.
- Export WebP or AVIF, under 200 KB each, lazy load below the hero, write real alt text.
- Text never sits on a photo without a solid panel behind it.

## Components

| Component | States | Rules |
|---|---|---|
| Button (primary, secondary, danger, text) | default, hover, focus, pressed, disabled, loading | One primary per view; loading keeps width |
| Field (text, select, textarea, switch, checkbox, file) | default, focus, error, disabled | Visible label; error below |
| Status label | ready, processing, failed, waiting, ongoing, ended, lead and template statuses | Icon and word |
| Data table | loading, empty, error, sorted | Stacked rows below 640px |
| Metric cards | loading, value | Uneven widths, one mini chart each |
| Charts (area, bar, segmented, ring, sparkline) | loading, empty, hover | Direct labels, tooltip, table alternative |
| Lead board and card | idle, dragging, saving | Keyboard move menu |
| Greeting and summary banners | normal, warning | Deep surface, one action |
| Connection map | connected, available, locked | Labels in text |
| Answer trace | idle, drawing, complete | Only where it links real items |
| Side panel | open, saving, error | Full screen on mobile; Esc closes; focus returns |
| Transcript and source chip | streaming, complete, failed | Sender named; per-message `lang` and `dir` |
| Composer | empty, typing, sending, locked | Enter sends; Shift+Enter adds a line |
| Credit meter | normal, warning at 80%, used up | Always prints numbers |
| Tabs and sub-nav | selected, focus | Arrow key support |
| Progress steps | done, current, waiting | Only for real sequences |
| Code block | idle, copied | Scrolls inside itself |
| Empty block and error banner | with action | Say what to do next |
| Skeleton | loading | Matches final layout |
| Confirm dialog | open, working | Names what will be lost |
| Toast | success | `aria-live=polite`, 4 seconds; errors stay inline |
| Upgrade lock line | locked | Names the plan; links to billing |
| Widget launcher, lead form, handoff prompt | see S14, S15 | Use widget brand |

## Responsive behavior

| Element | 375px | 1280px |
|---|---|---|
| Navigation | Bottom bar and More sheet | Sidebar |
| Tables | Stacked rows | Full table |
| Split and multi-pane screens | One column | As composed per screen |
| Side panel | Full screen | 400px |
| Widget | Full screen | 380 x 600px |

## Accessibility

- Text contrast at least 4.5:1; large text, control borders and icons at least 3:1.
- Visible focus ring everywhere; full keyboard use; tab order follows reading order.
- Targets at least 44 x 44px with 8px between them.
- Color never carries meaning alone.
- Urdu uses `lang="ur" dir="rtl"`; layout uses logical CSS properties.
- Streaming replies are announced once complete. Respect `prefers-reduced-motion`.

## UI states

| State | Rule |
|---|---|
| Loading | Skeleton in the final layout; button spinner for actions |
| Empty | One sentence and one action |
| Error | What failed and how to fix it; keep typed input |
| Success | Short confirmation with the same verb as the button |
| Validation | On blur, under the field |
| Limit reached | Say the limit and the way out; never show billing details to visitors |

API codes: VALIDATION_ERROR shows field errors; UNAUTHORIZED returns to sign in; RATE_LIMITED asks to wait; QUOTA_EXCEEDED shows the limit state; PROVIDER_ERROR and INTERNAL_ERROR show retry with the request ID.

## Reference analysis

These notes come from page text and image descriptions of all four sites. Their visuals and animations were not viewed, so compare by eye.

| Reference | Learn | Do not copy |
|---|---|---|
| Metrivo | A work queue with counts and filters; items waiting on a person | Count-up vanity stats, testimonials, numbered section labels |
| Runline | UI panels that show a task step by step; approval card; activity log; use-case tabs; before and after | Logo wall, quotes, compliance badges we do not hold, all caps labels |
| PayFlux | Product shown in a hand on a green backdrop; charts in feature blocks; highlighted price; big closing band | Ratings, user counts, partner logos, buzzwords |
| Vaynex | Dense product mockups in every section; moving strip of words; integration map; security band | Big unproven numbers, eyebrow labels, finance identity |

## Anti-patterns for Brainly

- An answer with no source and no 'I do not know'.
- A chat bubble hero with no real business question in it.
- Tokens, chunks, embeddings or model names in owner or visitor UI.
- A reply box in Conversations: replies happen on WhatsApp.
- Telling a visitor that the business ran out of credits or missed a payment.
- Brainly red overriding the business's own widget color.
- Urdu set at Latin line height, clipping Nastaliq.
- Four identical stat cards with no chart or hierarchy.
- Motion on every element, or motion that delays a task.
- A photo used as filler with no link to the section.

## Open decisions and conflicts

Before launch: confirm cancellation, keep only working integrations and payment methods on the landing page, and add a support email.

| # | Issue | Design choice for now | Needed |
|---|---|---|---|
| 1 | PRD plan table puts lead capture on Starter; Journey 1 needs it for new owners | Leads on Free; WhatsApp and actions locked (approved) | Update PRD |
| 2 | Journey 2 and M46 say WhatsApp-first; WhatsApp starts at Starter and auth is email only | Email signup, WhatsApp upgrade | Decide onboarding for Pakistan |
| 3 | No endpoint to connect WhatsApp or read channel status | S11 designs it | Add endpoints |
| 4 | No checkout, top-up or XPay session endpoint | S12 designs it; portal covers part | Add endpoints |
| 5 | `GET /api/v1/widget/config` needs the token the dashboard expects it to return | S05 shows a snippet | Add a JWT endpoint for the token |
| 6 | No FAQ approve or append; `faq/generate` takes source IDs, not a question | Save through `POST knowledge/sources` type faq; each save may use one source | Add FAQ create and edit |
| 7 | M12 asks to flag answers; no endpoint | Flag button left out | Add endpoint |
| 8 | No resend-verification endpoint | No resend button | Add endpoint |
| 9 | Login has no 'code required' response for 2FA | S02 shows a code step | Add an error code |
| 10 | Forgot-password returns NOT_FOUND, which reveals registered emails | UI shows one neutral message | Make API return success always |
| 11 | `onboarding/template` creates an org that registration already created | Business type is optional | Make it update the org |
| 12 | Source types lack TXT and product catalog listed in M1 | S09 accepts TXT | Extend the type list |
| 13 | No PATCH or DELETE for actions; no Sheets or Airtable action types (M51) | No disconnect; those two omitted | Add endpoints |
| 14 | Conversation has no summary field | S07 shows summary when present | Store the summary |
| 15 | Analytics summary has totals only | No time chart | Add a series if wanted |
| 16 | M29, M30, M42 are Must, but MVP is single-user | Excluded | Move to Phase 2 in PRD |
| 17 | M36 audit log and M37 API keys and webhooks have endpoints but no journey | No screens | Decide before launch |
| 18 | Growth plan lists team seats, Slack alerts, API access; Slack is a non-goal | Not advertised on landing | Fix plan table |
| 19 | US4 needs booking in chat; booking widget S12 is Phase 2 | Link in a message | Confirm |
| 20 | Privacy and Terms pages are linked but have no content | Footer links only | Write the text |
| 21 | PRD says live in 5 and in 10 minutes | 'About 10 minutes' | Confirm |
| 22 | Overview charts need daily counts; analytics summary returns totals only | Charts designed | Add a daily series, or aggregate from the conversations list |
| 23 | 'Brainly' is already a known homework help platform | Name kept | Trademark check |

Sources read: PRD, tech design, this brief, two logo files. No `docs/adr/` was supplied.
