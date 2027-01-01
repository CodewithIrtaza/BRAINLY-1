# Brainly: Google Stitch prompts

## How to use

1. Start a new Stitch project in web mode. Attach both Brainly logo files and your palette image.
2. Use Stitch's higher quality mode if offered. Paste the master prompt once.
3. Paste one screen prompt at a time. Stitch may forget earlier screens, so each prompt repeats the design rules.
4. Generate S06-overview first and compare it with `DESIGN.md` before doing any other screen.
5. Ask for one or two fixes at a time. Then paste the mobile follow-up.
6. If Stitch skips a state frame, ask for it by name in a follow-up.

### Mobile follow-up

```text
Make the 375px version of this screen. Keep the same colors, fonts, copy and states. Follow the 375px notes in my last prompt. No horizontal page scroll. Tap targets at least 44px.
```

Every screen prompt is complete: layout, content, states, motion and mobile. Paste one per screen; the master prompt is optional.

## Images

Generate these in Stitch or any image tool, check hands, faces and lettering, then attach them to the matching screen prompt. They are illustrations of use, never customers: no names, quotes or ratings beside them.

**IMG1 owner** (use on S00 hero)

```text
A woman who owns a small clothing shop in Faisalabad, at a wooden counter, reading her phone with a relaxed half smile, fabric shelves behind, 4:5. Documentary photography, natural window light, candid, deep teal details, shallow depth of field, real skin texture, no text, no logos, no screens facing camera.
```

**IMG2 clinic** (use on S00 tabs, S01, S02)

```text
A receptionist at a bright small dental clinic in Pakistan greeting a patient, phone on the desk, 4:5. Documentary photography, natural window light, candid, deep teal details, shallow depth of field, real skin texture, no text, no logos, no screens facing camera.
```

**IMG3 parcels** (use on S00 tabs)

```text
A young man packing online orders into parcels in a small home workshop, 4:3. Documentary photography, natural window light, candid, deep teal details, shallow depth of field, real skin texture, no text, no logos, no screens facing camera.
```

**IMG4 academy** (use on S00 tabs)

```text
An academy front desk in Pakistan, a coordinator helping a student with a form, 4:3. Documentary photography, natural window light, candid, deep teal details, shallow depth of field, real skin texture, no text, no logos, no screens facing camera.
```

**IMG5 restaurant** (use on S00 tabs)

```text
A restaurant owner checking his phone beside the counter in warm evening light, 4:3. Documentary photography, natural window light, candid, deep teal details, shallow depth of field, real skin texture, no text, no logos, no screens facing camera.
```


## Master prompt

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCOPE: one rich landing page, the owner web app, and an embeddable customer chat widget. WhatsApp chat itself is not designed.
PLATFORM: responsive web, 1280px and 375px. App UI in English; widget in English, Urdu (right to left) and Roman Urdu. One login is one business; no team features, no live reply inbox.
USERS: busy owners of clinics, shops, academies and restaurants who often check on a phone.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

PRINCIPLES
1. What needs the owner comes first, numbers second.
2. Show where each AI answer came from.
3. Plain words: 'sources', 'credits', 'waiting'. No technical terms like embeddings or tokens.
4. Every screen has one strong focal visual: a banner, chart, board, map or live preview. Vary layouts.
5. Every action says what happens: 'Copy code', 'Save changes'.
6. Every screen has loading, empty, error and success states.

COMPONENTS: button (primary, secondary, danger, text), labelled field with helper and error, status label, data table that becomes stacked rows, metric card, chart, pipeline board, 400px drawer (full screen on mobile), transcript with source chips, credit meter, empty block, error banner, skeleton, confirm dialog, toast, tabs, code block, upgrade lock line.

Do not design screens yet. Confirm these rules; I will send one screen at a time.
```

## Screen prompts

### S00-landing-top

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S00-landing-top: Landing, top half (route /)
User: Visitor who may sign up. Main action: Start free.

SHELL: public page. Floating 64px header on deep: logo, How it works, Pricing, Questions, Sign in, red 'Start free'. Max 1200px, sections 96 to 128px apart. Hero 72/72, section headings 44/48.

COMPOSITION: 1. Matte header on deep teal. 2. Hero: centered 72px headline 'Every question, answered.', one line, 'Start free' and 'See how it works'; question bubbles in Urdu, Roman Urdu and English float around it; below, a huge dashboard in a 24px frame rising from deep teal.
3. Logo strip: one row of grey one-color logos with faded edges, moving left: WhatsApp, Shopify, WooCommerce, Calendly, WordPress, Stripe. Label 'Works with the tools you use'.
4. 'Watch one question get answered', 3 large steps, each with its own photo plus a floating UI card: 01 Ask (patient typing Roman Urdu on a phone; chat bubble), 02 Answer (receptionist at desk; reply with source file), 03 Save and hand off (owner checking phone; lead card, 'Needs your reply').
5. Signature flow band on deep teal: the Brainly B mark in a rounded dark tile at center with a soft halo. Left, 5 question pills ('Delivery kitne din mein?', 'کیا آج دکان کھلی ہے؟', 'Price for the wedding package?', 'Mera order kahan hai?', 'I want a refund'). Right, 4 result pills ('Answered with a source', 'Lead saved', 'Appointment booked', 'Sent to you'). Thin crossing curves join them with light pulses travelling in, then out.

CONTENT (fictional): Images: natural daylight photos of Pakistani clinic, shop and academy, green details, no text in them. Lead: Ayesha K., braces, 0300 0000001. No customer counts, ratings or quotes.

ACTIONS: Start free and plan buttons go to /signup. Sign in goes to /login. See how it works scrolls to 'One question, followed through'.

MOTION (CSS, respects reduced motion): Headline rises word by word; photos drift 6px; dashboard rises and its numbers count once; logo strip loops 30s with Pause; steps pin while scrolling, each photo scales 1.06 to 1 and its card slides in; bento plays on view.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: headline first; dashboard and photos reserve their space
- Empty: not applicable, static page
- Error: a photo that fails shows its alt text on teal
- Success: page as described; cookie bar 'We use cookies to run and measure this site' with Accept and Reject
- Validation: none, no form
- Limit reached: not applicable

375px: Single column: headline, buttons, dashboard. Logo strip keeps moving. Steps stack, photo then card. Flow stacks: questions, mark, results. Header: logo, Start free, menu.
ACCESSIBILITY: One h1, ordered headings, skip link, Urdu has lang=ur dir=rtl, Pause for every loop. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S00-landing-bottom

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S00-landing-bottom: Landing, bottom half (route /)
User: Visitor who may sign up. Main action: Start free.

SHELL: public page. Floating 64px header on deep: logo, How it works, Pricing, Questions, Sign in, red 'Start free'. Max 1200px, sections 96 to 128px apart. Hero 72/72, section headings 44/48.

COMPOSITION: Continues under the top half: no header or hero. 1. 'Built for your kind of business': wide story carousel with tabs Clinic, Real estate, Online store, Academy, Restaurant, each with a progress bar. Left: tall 4:5 photo. Right: large line about the problem, a short sample chat, then 'Before' and 'With Brainly' rows in words.
2. 'Connects in minutes', 3 animated cards: (a) WhatsApp connect with progress ring ending 'Connected'; (b) 'You decide what it does' switches: Answer questions on, Save leads on, Book visits on, Give discounts off; (c) deep code card typing the snippet, then 'Widget live'.
3. Uneven bento: language detection, handoff approval card, unanswered question becoming an FAQ.
4. Pricing with PKR/USD switch, Starter filled deep teal. 5. Expandable FAQ beside a 'Still have a question?' card with [TODO: support email]. 6. Deep closing band with large mark, 'Start free'. Footer.

CONTENT (fictional): Stories: Clinic, patients message after closing. Real estate, buyers repeat price questions. Store, 'Where is my order?'. Academy, fee questions. Restaurant, timing and booking questions.
Pricing: Free PKR 0 / $0: 500 credits, website chat, 5 sources, leads, basic analytics, email support. Starter about PKR 8,000 / $29: 5,000 credits, WhatsApp, booking, order lookup, 20 sources, priority email. Growth about PKR 22,000 / $79: 25,000 credits, custom actions, 100 sources, phone support.
FAQ: Need code? No, paste one snippet. Languages? English, Urdu, Roman Urdu. Unknown answer? It says so and offers to pass it to you. How do credits work? Reply 1, WhatsApp message 2, action 5. Payment? JazzCash, Easypaisa, Raast, card, bank transfer; abroad card or Apple Pay. Cancel? Yes, from Billing.
Quote slot: [TODO: Real Customer Quote].

ACTIONS: Start free and plan buttons go to /signup. Sign in goes to /login. Footer: Privacy, Terms.

MOTION (CSS, respects reduced motion): Carousel advances every 7s with Pause: photo cross-fades with slow zoom, text slides up 12px. Cards play in turn: ring fills, switches flip, code types. Leaf mark reveals once, then dots flow along the lines.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: photos reserve their space
- Empty: quote slot shows the TODO text
- Error: a failed photo shows alt text
- Success: page as described
- Validation: none, no form
- Limit reached: not applicable

375px: Tabs scroll sideways; story and cards stack; plans stack, Free first; footer in one column.
ACCESSIBILITY: h2 per section, tabs work with arrow keys, FAQ buttons expose expanded state, Pause on the carousel. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S01-signup

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S01-signup: Sign up and verify email (route /signup)
User: New business owner. Main action: Create account.

SHELL: no sidebar. Full-height split screen. Logo top left.

COMPOSITION: Split 50/50. Left: deep gradient panel with clinic reception photo, floating chat answering a Roman Urdu question and line 'Your agent can be live in about 10 minutes'. Right: spacious form: h1, Google and Microsoft buttons, divider, email, password with strength bar, terms checkbox, news checkbox, full-width 'Create account'.

CONTENT (fictional): Example email hina@sehatdental.example. Second frame: h1 'Check your email', 'We sent a sign-in link to hina@sehatdental.example. Open it to verify your account.', link 'Use a different email'.

ACTIONS: Create account shows Check your email. The emailed link verifies and opens /onboarding. Sign in goes to /login.

MOTION (CSS, respects reduced motion): Floating chat rises in once; button shows inline progress; email-check frame has an envelope line drawing.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: button spinner 'Creating account', fields locked; link screen 'Verifying your email'
- Empty: blank form, button enabled
- Error: banner 'An account with this email already exists. Sign in.'; expired link 'This link has expired. Sign up again.'
- Success: Check your email frame
- Validation: under field on blur: 'Enter an email like name@business.com', 'Use at least 8 characters', 'Accept the terms to continue'
- Limit reached: 'Too many attempts. Try again in a few minutes.'

375px: Panel becomes full width with 16px padding; buttons full width.
ACCESSIBILITY: Visible labels, errors linked to fields and announced, focus moves to first invalid field, email keyboard. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S02-login

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S02-login: Sign in and reset password (route /login)
User: Returning owner. Main action: Sign in.

SHELL: no sidebar. Full-height split screen. Logo top left.

COMPOSITION: Same split as signup: deep panel with photo and one floating 'New lead' card; right side compact form 'Welcome back' with social buttons, email, password, 'Forgot password?', 'Sign in'.

CONTENT (fictional): Extra frames: (a) two-step field '6-digit code from your authenticator app' with link 'Use a backup code'. (b) 'Reset your password' with email field and 'Send reset link'. (c) 'Set a new password' with one password field and 'Save password'.

ACTIONS: Sign in opens /overview, or /onboarding if setup is unfinished. Reset link opens frame c, then returns to sign in.

MOTION (CSS, respects reduced motion): Form steps cross-slide to the code and reset views.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: button spinner 'Signing in'
- Empty: blank form
- Error: banner 'Email or password is not correct.'; bad reset link 'This link is no longer valid. Request a new one.'
- Success: after reset request: 'If an account exists for that email, we sent a link.' After save: 'Password saved. Sign in.'
- Validation: 'Enter your email', 'Enter your password', 'The code has 6 digits'
- Limit reached: 'Too many attempts. Try again in a few minutes.'

375px: Full width panel, 16px padding.
ACCESSIBILITY: Labels visible, numeric keyboard for code, autofill attributes, errors announced. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S03-onboarding

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S03-onboarding: Website setup (route /onboarding)
User: Verified new owner. Main action: Build my agent.

SHELL: no sidebar. Logo top left; progress 'Website, Test, Install' top center, step 1 current. Full width, max 1280px.

COMPOSITION: Split 5/7. Left: large headline 'What is your website?', business type chips with small line drawings, big URL field with button inside, upload drop area. Right: deep 'Building your agent' stage: a browser frame of the clinic site being scanned, pages ticking off, then logo, color swatches and font snapping into a widget preview.

CONTENT (fictional): URL https://sehatdental.example, type Clinic. Progress frame: list with status per line: 'Reading pages' done, 'Finding logo and colors' in progress, 'Preparing answers' waiting. Beside it a brand preview: found logo, 2 colors, font name, filling in as found.

ACTIONS: Build my agent shows progress. When ready, 'Test your agent' opens /playground.

MOTION (CSS, respects reduced motion): Soft scan line down the page preview; items tick in order; widget recolors to the found brand.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: progress list with skeleton brand preview
- Empty: blank URL with placeholder 'https://yourbusiness.com'
- Error: 'We could not read this website. Check the address or upload files instead.' with Try again
- Success: 'Your agent is ready' with Test your agent
- Validation: 'Enter a full web address starting with https://', 'This file type is not supported'
- Limit reached: 'Free plan allows 5 knowledge sources. Remove one or upgrade.' with View plans

375px: Single column; brand preview below progress list.
ACCESSIBILITY: Progress changes announced politely; drop area also works as a keyboard file button. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S04-playground

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S04-playground: Test playground (route /playground)
User: Owner. Main action: Ask a question.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Three zones. Left 240px: suggested questions by language. Center: the widget at real size on a tinted stage with a Website/Mobile switch. Right panel 'How it answered': vertical answer trace from question to source extract with highlighted sentence, to answer; confidence bar; 'Add a correct answer'.

CONTENT (fictional): 3 suggested questions above the composer: 'Are you open on Sunday?', 'Braces ki qeemat kya hai?', 'کیا آنے سے پہلے اپائنٹمنٹ لینا ضروری ہے؟'. Sample answer: 'Jee, Sunday ko 10 se 2 baje tak.' Confidence 'High, 86%'. Source 'Clinic hours.pdf'. Correct answer panel: question (filled), answer textarea, 'Save to knowledge'.

ACTIONS: Ask sends the question. Source opens its extract. Save to knowledge adds an FAQ source. Install on website goes to /install.

MOTION (CSS, respects reduced motion): Reply streams; the trace draws node by node; source sentence highlights.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: typing indicator, right panel skeleton
- Empty: 'Ask a question your customers ask.' with the 3 suggestions
- Error: 'No answer came back. Try again.' keeping the typed text
- Success: answer with sources; after save 'Saved. It will be used once processing finishes.'
- Validation: send disabled when empty; 'Write the correct answer first'
- Limit reached: composer locked: 'You have used all credits this month.' with View billing

375px: Transcript full width; 'How it answered' opens as a sheet from a 'Sources' link under each answer.
ACCESSIBILITY: New answers announced; Urdu lines use dir=rtl; sheet traps focus and closes with Esc. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S05-install

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S05-install: Install the widget (route /install)
User: Owner. Main action: Copy code.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Top success headline 'Put your agent on your site'. Left: platform segmented control, numbered steps, deep code card with syntax colors and large 'Copy code'. Right: realistic browser frame with the clinic homepage and widget open. Bottom status bar with live connection indicator.

CONTENT (fictional): Code in IBM Plex Mono: <script src="https://widget.brainly.example/w.js" data-token="wt_demo_123" async></script>. Domain sehatdental.example. Status 'Waiting for your first website chat'.

ACTIONS: Copy code copies and says 'Copied'. Save domains updates settings. First chat shows link 'View conversation' to /conversations.

MOTION (CSS, respects reduced motion): Copy button morphs to a check; widget springs open in the preview; status turns live on first chat.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton code block and preview
- Empty: status 'Waiting for your first website chat'
- Error: 'Could not load your code. Try again.'
- Success: 'Your widget is live. First chat received.'
- Validation: 'Enter a domain like yourbusiness.com'
- Limit reached: not applicable

375px: Code block scrolls sideways inside itself; preview moves below steps; Copy code full width.
ACCESSIBILITY: Copy result announced; tabs work with arrow keys. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S06-overview

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S06-overview: Overview (route /overview)
User: Owner. Main action: Open the item that needs attention.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Calm, dense command center like a top product. 1. Title row: 'Overview', date range chips, 'Export'. 2. 'Needs you' queue, 3 compact rows with status chip, age and one action. 3. Four metrics in one panel split by rules, tabular numbers, change vs last week, sparkline each. 4. 8/4: stacked area chart 'Conversations per day' with hover tooltip; 'Agent activity' live feed. 5. Dense table of recent conversations with sortable headers, initials, channel, language, status; top topics bars beside it.

CONTENT (fictional): Needs you: '2 conversations are waiting for your reply on WhatsApp', '1 knowledge source failed', '12 questions had no answer this week'. Numbers: 142 conversations, 64% resolved without you, 31 leads, 9 handoffs. Topics: Prices 38, Timings 27, Braces 19, Location 11. Sentiment: Positive 88, Neutral 41, Negative 13. Rows: Ayesha K., 'Braces ki qeemat?', Website, Roman Urdu, Waiting; Bilal R., Urdu, WhatsApp, Ongoing; Sara N., English, Website, Ended. Change vs last week: +12%, +3 points, +5, -2. Activity: 'Lead saved, Usman T.', 'Answered from Price list.pdf', 'Sent to you, Ayesha K.'.

ACTIONS: Rows go to /conversations, /knowledge or /knowledge/gaps. A recent row opens its transcript.

MOTION (CSS, respects reduced motion): Numbers count once, chart draws 700ms, new feed row slides in and fades its tint, rows highlight on hover.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton rows in the same layout
- Empty: new account: checklist 'Add your website, Test 3 questions, Install the widget' with links
- Error: 'Could not load your numbers.' with Try again; nav still works
- Success: as described; when nothing is pending 'Nothing needs you right now.'
- Validation: none
- Limit reached: warning bar at 80%: '4,000 of 5,000 credits used'; at 100%: 'Credits used up. Add credits to keep replying.' with View billing

375px: Order: greeting banner, Needs you, metrics as a 2x2 grid, chart, conversations as stacked rows, topics.
ACCESSIBILITY: Real table markup, bars have text values, status uses icon and word. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S07-conversations

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S07-conversations: Conversations (route /conversations)
User: Owner. Main action: Read a transcript.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Three panes. Left 340px: search, segmented status filter, rich rows with initials, channel, language, preview, time, unread dot. Center: chat transcript with bubbles, source chips, confidence, a handoff divider 'Sent to you at 4:12 pm'. Right 300px: visitor card, lead details, tags, summary 'Why it came to you', sentiment.

CONTENT (fictional): Selected: Ayesha K., Website, Roman Urdu, Waiting, tags braces, pricing. Summary: 'Asked about paying for braces in instalments. No source covers instalments.' Visitor: 'Kya qiston mein payment ho sakti hai?'. Bot: 'Is bare mein mujhe maloomat nahi. Kya main clinic se baat karwa doon?'. Note under header: 'Reply from your WhatsApp. Replies appear here.' Each AI reply has 'Improve answer', which saves a corrected FAQ.

ACTIONS: Select a row to open. Export downloads a file. 'View lead' opens /leads.

MOTION (CSS, respects reduced motion): Pane content cross-fades on selection; new messages rise in.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton list and transcript
- Empty: 'No conversations yet.' with Install the widget
- Error: 'Could not load this conversation.' with Try again
- Success: as described; after export 'Export ready'
- Validation: export date range: 'Start date must be before end date'
- Limit reached: not applicable

375px: List only; tapping a row opens full screen transcript with Back.
ACCESSIBILITY: List is keyboard navigable, selected row announced, sender named in text and not shown by side or color alone. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S08-leads

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S08-leads: Leads (route /leads)
User: Owner. Main action: Send quote.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Sales pipeline board with columns New, Contacted, Quoted, Won, Lost, each with count. Lead cards: initials, name, what they asked, score meter, tags, channel, time. Board/Table switch and search on top. Right drawer with timeline of the chat and red 'Send quote' showing a WhatsApp-style message preview.

CONTENT (fictional): Rows: Ayesha K., 0300 0000001, Braces, high intent, 82, New; Usman T., 0300 0000002, Whitening, 61, Contacted; Sara N., 0300 0000003, Implant, 74, Quoted. Phones in IBM Plex Mono.

ACTIONS: Status change saves at once. Send quote opens a confirm dialog with the message, then sends on WhatsApp and sets Quoted. View conversation opens /conversations.

MOTION (CSS, respects reduced motion): Cards lift and tilt 1 degree when dragged, columns highlight on hover, drawer slides in, 'Sent' check draws.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton rows
- Empty: 'No leads yet. They appear when a visitor shares a phone number.'
- Error: 'Quote was not sent. Check your WhatsApp connection.' with Try again
- Success: toast 'Quote sent'
- Validation: 'Write a message before sending'
- Limit reached: Free plan: list works; Send quote shows 'Sending on WhatsApp starts on Starter.' with View plans

375px: Board shows one column at a time with a status switcher; drawer is a full screen sheet.
ACCESSIBILITY: Cards can be moved with a keyboard menu; column counts announced; dialog traps focus; table view has sortable headers. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S09-knowledge

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S09-knowledge: Knowledge sources (route /knowledge)
User: Owner. Main action: Add source.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Top deep banner 'What your agent knows': 4 of 20 sources, 96 sections ready, last update, small ring chart. Below: sources as rich rows with drawn file-type tiles (web, PDF, CSV, DOCX), status, stage progress bar Reading, Splitting, Ready, and row menu. Drag-and-drop zone at the end.

CONTENT (fictional): Rows: sehatdental.example, Website, Ready, 84; Price list.pdf, Ready, 12; Clinic FAQs.csv, Processing; Old brochure.docx, Failed, 'File is password protected'.

ACTIONS: Add source creates a row in Processing. Retrain reprocesses. Delete asks 'Delete this source? The agent will stop using it.' Unanswered tab goes to /knowledge/gaps.

MOTION (CSS, respects reduced motion): Processing bar advances by stage; new source row expands in; drop zone border animates on drag.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton rows; Processing rows show a progress spinner
- Empty: 'Add your website or a document so the agent can answer.' with Add source
- Error: failed row shows reason and Retrain; page error with Try again
- Success: toast 'Source added' or 'Source deleted'
- Validation: 'Enter a full web address', 'Choose a PDF, DOCX, TXT or CSV file'
- Limit reached: Add source disabled with '20 of 20 sources used. Delete one or upgrade.'

375px: Rows stack: name, status, menu. Panel is full screen.
ACCESSIBILITY: Row menus have names that include the source; status changes announced. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S10-gaps

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S10-gaps: Unanswered questions (route /knowledge/gaps)
User: Owner. Main action: Add to FAQ.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Headline '12 questions had no answer'. Left: uneven topic tiles sized by count (Insurance 5 large, Parking 4, Instalments 3) over a small trend strip. Selected tile lists real questions as chat bubbles. Right: editor with 'Suggest from my sources', draft and 'Approve and save', with a preview of how the answer will look in chat.

CONTENT (fictional): Groups: Insurance 5, Parking 4, Instalments 3. Question: 'Kya qiston mein payment ho sakti hai?'. Panel: question (editable), 'Suggest from my sources' button, answer textarea, 'Approve and save'.

ACTIONS: Approve and save adds an FAQ source and marks the row 'Saved'. Suggest fills a draft the owner must review.

MOTION (CSS, respects reduced motion): Saved question collapses with a check and the headline count steps down.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton groups; suggest button spinner
- Empty: 'Every question got an answer this week.'
- Error: 'No suggestion found in your sources. Write the answer yourself.'
- Success: toast 'Answer saved. Processing now.'
- Validation: 'Write an answer before saving'
- Limit reached: 'Source limit reached. Delete a source or upgrade.'

375px: Groups stack; panel is full screen with sticky Approve and save.
ACCESSIBILITY: Groups are buttons with expanded state; drafts labelled 'Suggested draft, review before saving'. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S11-integrations

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S11-integrations: Integrations and WhatsApp (route /integrations)
User: Owner. Main action: Connect WhatsApp.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Top: deep connection map, Brainly mark in center with curved lines to Website (live), WhatsApp, Calendly (connected), Shopify, WooCommerce, Payments. Below: large WhatsApp setup card with phone preview and 3 steps; integration tiles in an uneven bento; message template table with status.

CONTENT (fictional): Templates: lead_alert Approved; escalation_alert Pending; booking_confirm Rejected 'Edit and resubmit'; order_status Draft. Connected: Calendly. Template editor: name, language (English, Urdu), category, message with variables, preview, 'Submit for approval'.

ACTIONS: Connect WhatsApp opens Meta signup and returns here. Connect opens a side panel for that action's link or keys (keys masked).

MOTION (CSS, respects reduced motion): Connected lines carry a slow moving dash; a new connection draws its line; side drawer slides.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton sections
- Empty: 'Nothing connected yet. Start with WhatsApp.'
- Error: 'Meta did not finish the connection. Try again.'; 'Could not reach your store. Check the address and key.'
- Success: 'Connected. Send Hi to your number to test.'
- Validation: 'Enter your Calendly link', 'Template name uses lowercase letters and underscores'
- Limit reached: Free plan: WhatsApp and actions show a lock and 'Available on Starter' with View plans

375px: Sections stack; templates become rows; panels full screen.
ACCESSIBILITY: Lock state is text plus icon; masked keys have show/hide with a label. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S12-billing

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S12-billing: Usage and billing (route /billing)
User: Owner. Main action: Upgrade or add credits.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Top deep plan card: Starter, price, large credit ring with numbers, renewal date, 'Add credits'. Usage-by-type stacked bar and table. Three plan cards, Starter marked current, Growth with red 'Upgrade'. Payment choice tiles In Pakistan / International showing method names. Invoice link.

CONTENT (fictional): Starter, about PKR 8,000 a month, 3,120 of 5,000 credits, renews 1 February. Credits used by type: AI replies 2,410; WhatsApp messages 560; actions 150. Plans: Free PKR 0, Starter about PKR 8,000 / $29, Growth about PKR 22,000 / $79. Top-up: 10,000 credits for $15. PKR methods: JazzCash, Easypaisa, Raast, card, bank transfer. International: card, Apple Pay.

ACTIONS: Manage subscription opens the billing portal. Upgrade and Add credits open the chosen checkout, then return here.

MOTION (CSS, respects reduced motion): Ring fills once; selected payment tile gets a check.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton meter and table
- Empty: 'No usage yet this month.'
- Error: 'Payment did not go through. You were not charged.'; past due banner 'Payment failed. Update your payment method.'
- Success: 'Plan active. Invoice sent to your email.'
- Validation: 'Choose how you want to pay'
- Limit reached: 'All 5,000 credits used. Your agent has paused. Add credits or upgrade.'

375px: Plans stack with current first; usage table stays two columns.
ACCESSIBILITY: Meter has a text value; current plan marked in words. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S13-settings

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S13-settings: Settings (route /settings)
User: Owner. Main action: Save changes.

SHELL (identical on every app screen): 248px deep-teal sidebar with white logo mark; nav with icon and text: grouped Build (Playground, Knowledge, Integrations, Install), Monitor (Overview, Conversations, Leads), Account (Billing, Settings). Active item: raised deep pill with red dot. Sidebar bottom: plan card with red meter '3,120 of 5,000 credits'. Top bar 64px, white: page title, search, agent 'Live' status, notifications, one primary action, account 'Sehat Dental Clinic'. Content max 1280px, 32px padding. Below 1024px: no sidebar, 64px bottom bar (Overview, Conversations, Leads, Knowledge, More).

COMPOSITION: Left sub-nav with icons, center grouped form cards with helper text, right sticky live widget preview that reflects color, logo, welcome message and position. Handoff tab has a visual weekly hours grid. Danger zone separated at bottom.

CONTENT (fictional): Brand: logo, main color, font, welcome message, widget side, preview. Agent: tone, persona, topics to avoid, banned words, competitor names, 'Only answer from my sources' switch. Handoff: owner WhatsApp 0300 0000000, business hours per day, rules (no answer, visitor asks for a person), email me about new lead, escalation, daily digest, usage. Security: two-step sign-in with QR and backup codes, allowed domains. Data: Export conversations, red 'Delete account and data' at bottom.

ACTIONS: Save changes stays on the page. Delete asks the owner to type DELETE, then starts deletion and signs out.

MOTION (CSS, respects reduced motion): Preview updates as you type; save bar slides up only after a change.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: skeleton form
- Empty: defaults prefilled from website detection
- Error: 'Changes were not saved. Try again.' keeping input
- Success: toast 'Changes saved'
- Validation: 'Enter a phone number with country code', 'This color is hard to read. Text will switch to black.', 'Type DELETE to confirm'
- Limit reached: not applicable

375px: Sub-nav becomes a select at the top; Save changes sticks above the bottom bar.
ACCESSIBILITY: Fieldsets with legends, switches state on or off in words, QR code has a text key. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S14-widget-chat

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S14-widget-chat: Widget chat (embedded widget)
User: Website visitor. Main action: Send a message.

SHELL: chat widget on a plain dimmed clinic website. The widget uses the business color (here #0F5E73, white text) instead of Brainly primary. Panel 380x600 bottom right, 16px margin, 10px radius, rule border, shadow 0 8px 24px rgb(16 22 19 / 0.14). Launcher 56px round.

COMPOSITION: Premium chat: header with tonal gradient of the business color, clinic logo, name, 'AI assistant, replies in seconds', language menu. Welcome card with 3 suggestion chips. Bubbles with soft depth, source chips that expand, streaming cursor, rounded composer with send button. Show an open desktop panel and a phone beside it.

CONTENT (fictional): Welcome: 'Assalam o alaikum. Ask about timings, prices or appointments.' Visitor: 'کیا آپ اتوار کو کھلے ہوتے ہیں؟' Reply: 'جی، اتوار کو صبح 10 سے دوپہر 2 بجے تک۔' with chip 'Clinic hours.pdf'. Urdu in Noto Nastaliq Urdu 18px, line height 2.2, right-to-left. Also show a Roman Urdu and an English exchange.

ACTIONS: Send streams the reply. Source chip shows title and extract. Close returns to launcher and keeps history.

MOTION (CSS, respects reduced motion): Panel scales from launcher; typing dots; words stream; source chip expands.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: typing dots, then text appears word by word
- Empty: welcome plus 3 suggested questions
- Error: 'Message not sent.' with Retry; when the AI is down 'I can only answer common questions right now.'
- Success: reply with sources
- Validation: send disabled when empty; 'Message is too long'
- Limit reached: 'Please wait 30 seconds before sending more.'; business out of credits: 'Chat is unavailable right now. Please call 041 0000000.'

375px: Full screen with safe area padding; composer stays above the keyboard.
ACCESSIBILITY: Launcher labelled 'Open chat'; dialog traps focus, Esc closes; replies announced after they finish; each message has lang and dir. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

### S15-widget-actions

```text
PRODUCT: Brainly, an AI support agent for Pakistani small businesses. Use the attached one-color logo; never redraw it.
QUALITY: the finish of Linear, Stripe and Intercom. App screens: calm, dense, precise, tabular numbers, color only for state, search with Ctrl+K, clear hover and selected states. Marketing: rich real product UI and photography. Never a wireframe or template.
STYLE 'Tide and Brick': deep teal surfaces against warm stone, crisp panels, brick-red actions.
Colors: deep #182B30, raised #164346, on deep #F4F3EF and #D8D7D2, mint #D8D7D2; page #F4F3EF, surface #FFFFFF, text #182B30, muted #4A5A5E, border #6F7B7D, rules #D8D7D2; primary #7B241E (hover #641D18, tint #F3E7E5); accent #9E291E (white text on it), bright #E0685A for lines on deep; focus #164346 (#D8D7D2 on deep); warning #855300 on #FFF4E0; danger #B42318 on #FDECEA. Big surfaces may blend #182B30 to #164346.
Type: Bricolage Grotesque 700 for headings and big numbers, tight tracking; Instrument Sans 400/500/600 body; IBM Plex Mono for code and phones.
Depth: radius 10px controls, 16px panels, 24px hero frames. Panels: 1px rule plus shadow 0 8px 24px rgba(24,43,48,.06). Floating pieces: 0 24px 64px rgba(24,43,48,.18).
Signature: the 'answer trace', a thin leaf-shaped curve from the logo linking question, source and answer.
FINISH: matte, no gloss, 4% fine grain on large surfaces. Photos zoom slowly; charts draw, numbers count, cards lift 2px.
TEXTURE: layered paper-cut wave contours (teal, stone, brick bands, soft inner shadow) on hero, sign-in panel, section edges and closing band only, never behind data. Logo is one color: #7B241E on light, #F4F3EF on dark.
AVOID: purple or blue gradients, neon glow, grid or dot backgrounds, three identical cards, icons in colored boxes, blobs, robots, invented proof or partner logos, buzzwords, eyebrow labels, emoji, em dashes.

SCREEN S15-widget-actions: Widget lead, actions and handoff (embedded widget)
User: Website visitor. Main action: Submit details or ask for a person.

SHELL: chat widget on a plain dimmed clinic website. The widget uses the business color (here #0F5E73, white text) instead of Brainly primary. Panel 380x600 bottom right, 16px margin, 10px radius, rule border, shadow 0 8px 24px rgb(16 22 19 / 0.14). Launcher 56px round.

COMPOSITION: Same premium panel in four states side by side: lead form as an elevated card inside chat; booking reply with 'Choose a time'; order reply with a four-step shipping line in text; handoff with 'Talk to a person' and a reply from 'Clinic staff' with staff initials and a join divider.

CONTENT (fictional): Lead: 'Want a quote? Share your phone number.' with line 'The clinic will use this to contact you.' Booking: 'Pick a time that suits you.' Order (fictional store): 'Order 12345: shipped with TCS. Arrives Thursday.' Handoff: 'I do not know this one. Do you want a person to reply?'

ACTIONS: Send saves the lead. Links open in a new tab. Talk to a person marks the chat Waiting and alerts the owner.

MOTION (CSS, respects reduced motion): Form card rises; success check draws; 'staff joined' divider slides in.

STATES: after the main screen, draw each as a small labelled frame:
- Loading: button spinner 'Sending'
- Empty: blank form
- Error: 'Could not find that order. Check the number.'; 'Details not sent. Try again.'
- Success: 'Thank you. We will contact you.'; 'Sent to the clinic. They will reply here.'
- Validation: 'Enter a phone number like 0300 1234567'
- Limit reached: 'Please wait a moment before trying again.'

375px: Full screen; form fields full width, phone keyboard.
ACCESSIBILITY: Form labels visible, new staff reply announced, links say where they go. Visible focus ring, 44px tap targets, text contrast 4.5:1.

DELIVER NOW, all in this one pass: the 1280px screen, the state frames, a 375px version, and the motion as CSS with reduced-motion support.
```

## Consistency

Reuse on every screen: the shell for its type, the 4 to 96px spacing steps, one h1 per screen with the same size, the same button hierarchy (one primary per view), status labels as icon plus word, side panels for editing, and the same wording for the same action.

If a later screen drifts, attach the approved S06 image and write: "Match this screen's sidebar, top bar, type, spacing and buttons exactly."

## Generation order

| Step | Screens | Why |
|---|---|---|
| 1 | S06-overview | Fixes shell, table, status, meter and type |
| 2 | S00, S01, S03, S04, S05, S14 | Journey 1: signup to live widget |
| 3 | S11 | Journey 2: WhatsApp |
| 4 | S15, S08 | Journeys 3 and 4: leads and orders |
| 5 | S07 | Journey 5: handoff |
| 6 | S09, S10 | Journey 6: improving answers (S09 also backs Journey 1) |
| 7 | S02, S12, S13 | Account, billing and settings |

## Export

Save each approved screen as `design/<screen-id>.png`, and as `design/<screen-id>.html` if Stitch offers HTML. Save the mobile version as `design/<screen-id>-mobile.png`. Then update `design/INDEX.md`.

Stitch HTML is a visual reference. It is not React component code, so do not paste it into the app as is.

## Manual review checklist

- [ ] Sidebar, top bar, type and buttons match the approved S06.
- [ ] 1280px and 375px both work, with no sideways page scroll.
- [ ] Text is at least 4.5:1; borders and icons at least 3:1.
- [ ] Focus ring is visible and tap targets are at least 44px.
- [ ] Plan limits and prices match the PRD; no invented proof.
- [ ] Loading, empty, error, success, validation and limit states are present.
- [ ] Urdu reads right to left, with letters joined and nothing clipped.
- [ ] The logo is the supplied file, not redrawn.
