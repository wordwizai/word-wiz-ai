---
name: Word Wiz AI
description: A free reading tutor that hears which sound in a word slipped.
colors:
  wizard-hat-violet: "oklch(0.54 0.16 280)"
  chalk-white: "oklch(0.985 0 0)"
  morning-paper: "oklch(0.99 0.005 240)"
  card-white: "oklch(1 0 0)"
  pencil-black: "oklch(0.145 0 0)"
  graphite: "oklch(0.52 0 0)"
  cloud: "oklch(0.97 0.02 240)"
  box-line: "oklch(0.92 0.02 240)"
  sidebar-paper: "oklch(0.98 0.01 240)"
  lavender-wash: "oklch(0.95 0.05 280)"
  pen-ink: "#5a4fcf"
  warning-red: "oklch(0.577 0.245 27.325)"
  chart-teal: "oklch(0.6 0.118 184.704)"
  read-well-mint: "#d1fae5"
  read-well-mint-ink: "#1a5d4a"
  almost-yellow: "#fef3c7"
  almost-yellow-ink: "#854d0e"
  practice-pink: "#fce7f3"
  practice-pink-ink: "#8b1a3a"
  keep-going-blue: "#e0f2fe"
  keep-going-blue-ink: "#1e3a8a"
  try-this-orange: "#ffedd5"
  try-this-orange-ink: "#9a3412"
typography:
  display:
    fontFamily: "Poppins, sans-serif"
    fontSize: "3.75rem"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "Poppins, sans-serif"
    fontSize: "2.75rem"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.025em"
  page-title:
    fontFamily: "Poppins, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.025em"
  title:
    fontFamily: "Poppins, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.4
  card-title:
    fontFamily: "Poppins, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 600
    lineHeight: 1.375
  body:
    fontFamily: "Poppins, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  lead:
    fontFamily: "Poppins, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "Poppins, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 500
    lineHeight: 1.43
  eyebrow:
    fontFamily: "Poppins, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.33
  reading:
    fontFamily: "Poppins, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 500
    lineHeight: 1.25
  ipa:
    fontFamily: "Andika, Charis SIL, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  hand:
    fontFamily: "Nanum Pen Script, Caveat, cursive"
    fontSize: "1.875rem"
    fontWeight: 400
    lineHeight: 1
rounded:
  sm: "8px"
  md: "10px"
  lg: "12px"
  xl: "16px"
  3xl: "24px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  2xl: "40px"
components:
  button-primary:
    backgroundColor: "{colors.wizard-hat-violet}"
    textColor: "{colors.chalk-white}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "oklch(0.54 0.16 280 / 0.9)"
  button-outline:
    backgroundColor: "{colors.morning-paper}"
    textColor: "{colors.pencil-black}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
    height: "44px"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.pencil-black}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
    height: "44px"
  mic-button:
    backgroundColor: "{colors.wizard-hat-violet}"
    textColor: "{colors.chalk-white}"
    rounded: "{rounded.full}"
    size: "96px"
  word-tile:
    backgroundColor: "{colors.card-white}"
    textColor: "{colors.pencil-black}"
    typography: "{typography.reading}"
    rounded: "{rounded.xl}"
    padding: "8px 16px"
  word-tile-read-well:
    backgroundColor: "{colors.read-well-mint}"
    textColor: "{colors.read-well-mint-ink}"
  word-tile-almost:
    backgroundColor: "{colors.almost-yellow}"
    textColor: "{colors.almost-yellow-ink}"
  word-tile-practice:
    backgroundColor: "{colors.practice-pink}"
    textColor: "{colors.practice-pink-ink}"
  sentence-card:
    backgroundColor: "{colors.card-white}"
    rounded: "{rounded.3xl}"
    padding: "20px"
  card:
    backgroundColor: "{colors.card-white}"
    textColor: "{colors.pencil-black}"
    rounded: "{rounded.xl}"
    padding: "24px"
  input:
    backgroundColor: "transparent"
    textColor: "{colors.pencil-black}"
    rounded: "{rounded.md}"
    padding: "4px 12px"
    height: "36px"
  nav-row:
    textColor: "{colors.graphite}"
    typography: "{typography.label}"
    rounded: "{rounded.xl}"
    padding: "0 12px"
    height: "44px"
  nav-row-active:
    backgroundColor: "{colors.lavender-wash}"
    textColor: "{colors.pencil-black}"
  status-chip:
    typography: "{typography.eyebrow}"
    rounded: "{rounded.full}"
    padding: "2px 10px"
---

# Design System: Word Wiz AI

## Overview

**Creative North Star: "Sound Boxes"**

A reading teacher draws one box for each sound in a word, and Word Wiz is built the same way. Words a child reads sit in soft, chunky boxes. The sounds inside a word sit in smaller boxes. Cards, chips and navigation rows are the same rounded box at different sizes. The page around them stays pale and quiet, so the boxes and the words inside them carry the whole screen.

The system is soft and chunky without being loud. Corners are generous, borders on reading tiles are a full 2px, and every control a child touches is at least 44px, with the mic at 96px. Surfaces are flat at rest. Depth is saved for things that actually float over the page. One violet, Wizard Hat Violet, means "do this". The pastels are where the personality lives. Every activity wears its own pastel on every screen it appears on, and on word tiles mint, yellow and pink say how a sound went.

Two layers sit on top of the boxes and stay in their lanes. The wizard-hat mascot appears at moments (listening, talking, celebrating) and holds still beside a sentence. The teacher's pen, handwriting and loose ink strokes, marks up marketing pages only, never the practice screen or anything a child reads. Gradient headline text and gradient buttons are retired, but soft color is welcome around them on marketing pages, like the violet glow behind each demo card and the colored icon and social tiles on About and Contact.

**Key Characteristics:**
- Every word and every sound lives in a rounded box.
- One action color, Wizard Hat Violet, on a pale morning-paper page.
- Every activity wears its own pastel, and the same pastels mark read well, almost and practice this on word tiles.
- White surfaces are flat at rest. Pastel activity cards rest with a soft shadow and lift on hover, and marketing demo cards float on a soft violet glow.
- Big type for anything a child reads, and big targets for anything a child taps.
- Poppins everywhere, with IPA set in fonts that have the glyphs.

## Colors

A pale, cool page with one confident violet and a full set of pastels, each paired with a dark ink of its own hue for text.

### Primary
- **Wizard Hat Violet** (oklch(0.54 0.16 280)): Buttons, the mic, links, focus rings, the active sidebar icon, and the second line of two-line section headlines. Lightness 0.54 keeps white text on it, and it as text on the page, above 4.5:1. Hover is the same violet at 90% opacity.
- **Chalk White** (oklch(0.985 0 0)): Text and icons on Wizard Hat Violet.

### Secondary
- **Pen Ink** (#5a4fcf): The teacher's pen only, its handwritten notes and its loops, ticks, underlines and arrows on marketing pages. It is a little bluer than Wizard Hat Violet so a mark reads as ink on top of the product rather than part of it.

### Tertiary
- **Read Well Mint** (#d1fae5, ink #1a5d4a): A word or sound read right, a pattern marked "Got it".
- **Almost Yellow** (#fef3c7, ink #854d0e): A word that was close, a pattern marked "Try again". Always with a dashed outline.
- **Practice Pink** (#fce7f3, ink #8b1a3a): A word to practice and the sound that slipped. Always with a solid outline.
- **Keep Going Blue** (#e0f2fe, ink #1e3a8a): A pattern in progress.
- **Try This Orange** (#ffedd5, ink #9a3412): The "try this sound" feedback pill and the spoken-feedback speaker badge.
- **Activity Pastels** (blue, mint, peach, purple, pink, lavender, yellow, coral and teal in `index.css`, each with its `-foreground` ink): Every activity, class and assignment takes one by `id % 9` through `activityPastel` in `lib/activities.ts`, so a story keeps its color on every screen. The card fills with the pastel, and its title, icon and Start link use the ink.

### Neutral
- **Morning Paper** (oklch(0.99 0.005 240)): The page background everywhere.
- **Card White** (oklch(1 0 0)): Cards, word tiles, the sentence card, popovers.
- **Pencil Black** (oklch(0.145 0 0)): Headings, body text, the words a child reads.
- **Graphite** (oklch(0.52 0 0)): Secondary text, descriptions, inactive nav. 0.52 keeps 4.5:1 on the page and on the light pastels except peach.
- **Cloud** (oklch(0.97 0.02 240)): Secondary buttons, muted fills, the resting fill of sound tiles.
- **Box Line** (oklch(0.92 0.02 240)): Borders on tiles, cards and inputs, and dividers.
- **Sidebar Paper** (oklch(0.98 0.01 240)) and **Lavender Wash** (oklch(0.95 0.05 280)): The sidebar surface and its active row.
- **Warning Red** (oklch(0.577 0.245 27.325)): Destructive actions and field errors only. Never a score.
- **Chart Teal** (oklch(0.6 0.118 184.704)): The second series in progress charts (the running average beside each sentence's violet line).

**Dark mode** swaps every role rather than inverting it. The page becomes oklch(0.12 0.02 240), cards oklch(0.18 0.02 240), text oklch(0.985 0 0), muted text oklch(0.708 0 0), and Wizard Hat Violet lifts to oklch(0.65 0.18 280) with near-black text on it. Pen Ink lifts to #a9a4f0. The pastels become deep tints of the same hue (mint #2d4a3e, yellow #4a3d1a, pink #4a2b35, blue #2d3a4a) with their light ink as the text color. Borders become white at 15%.

### Named Rules
**The One Voice Rule.** Wizard Hat Violet is the only color that means "act here". Nothing else is filled violet, and no second accent competes with it.

**The Same Color Everywhere Rule.** An activity's pastel comes from its id through `activityPastel`, never picked by hand, so a story, class or assignment keeps one color on every screen it appears on.

**The Never Color Alone Rule.** Every score also changes its outline (none for read well, dashed for almost, solid for practice) and carries a spoken or written label, so no child has to tell red from green.

**The Pen Ink Rule.** Pen Ink is never a fill, a button or a link color. It only draws.

## Typography

**Display Font:** Poppins (with sans-serif)
**Body Font:** Poppins (with sans-serif)
**Label/Mono Font:** Andika, then Charis SIL, for IPA. Nanum Pen Script for the teacher's pen.

**Character:** One geometric, round sans for everything gives the whole product the same friendly voice, from a 60px headline to a 12px eyebrow. Its open, simple letterforms (a single-story feel at large sizes, clear word shapes) suit early readers. IPA and handwriting are the only departures, and each exists for a reason Poppins can't cover.

### Hierarchy
- **Display** (700, 1.875rem on phones up to 3.75rem at large widths, 1.25): The home page hero headline only, with its last line in Wizard Hat Violet.
- **Headline** (700, 1.875rem up to 2.75rem, 1.1, tracking -0.025em): Two-line marketing section titles, first line Pencil Black, second line Wizard Hat Violet.
- **Page Title** (700, 1.875rem up to 2.25rem, tracking -0.025em): The single h1 at the top of each signed-in page.
- **Title** (600, 1.25rem): Section headers inside app pages ("Today's picks", "Recent").
- **Card Title** (600, 1.125rem, 1.375): Activity and content card titles.
- **Body** (400, 1rem, 1.5): Running text, never smaller than 16px on any screen. Descriptions keep to about 65ch.
- **Lead** (400, 1.25rem, 1.4, Graphite): The paragraph under a hero or section headline.
- **Label** (500, 0.875rem): Buttons, nav rows, form labels.
- **Eyebrow** (500, 0.75rem): The small kind-of-thing line above a card title ("Free practice", "Story").
- **Reading** (500, 1.5rem on phones, 2.25rem from 768px): Words a child reads aloud, inside word tiles.
- **IPA** (Andika, sized to match its neighbors): Phoneme labels like /aʊ/ under sound tiles and in feedback. Charis SIL is the serif fallback.
- **Hand** (Nanum Pen Script, 30px notes, 104px step numbers): Teacher's-pen notes on marketing pages, lowercase, one short phrase, rotated between -4° and 2°.

### Named Rules
**The One Family Rule.** Poppins sets everything except IPA and the teacher's pen. No third UI font.

**The IPA Glyph Rule.** IPA is always set in Andika or Charis SIL, never in Poppins or the pen font, since they lack the glyphs.

**The Big Words Rule.** Any word a child is asked to read is at least 24px (36px from 768px up), weight 500, in Pencil Black.

## Layout

Signed-in pages share one frame. Content is centered at a 1152px maximum (768px for narrow pages like settings), with a 16px side gutter on phones and 32px from 640px up, 24px of top padding on phones and 40px from 640px, and 40px between page sections. On screens 768px and wider a 256px sidebar sits on the left and collapses to 76px. Below 768px it is replaced by a floating bottom navigation bar of icon buttons.

The practice screen drops the sidebar entirely. A slim top bar holds Home, the activity name and one helper button. The sentence card is centered at up to 896px, and the mic sits centered below it with a smaller "hear what to do" button beside it. Nothing else shares the screen with the sentence.

Marketing pages use a two-column hero above 1024px (text left, a live demo card right) that stacks on phones. Sections alternate between Morning Paper and a barely tinted band, each with a two-line headline, a lead paragraph and a demo card or list. Content grids go from one column on phones to three at large widths.

Spacing follows a 4px base with steps at 8, 16, 24, 32 and 40px. Cards pad 20px (32px for the large dashboard "pick up where you left off" card), and items inside a card sit 24px apart.

## Elevation & Depth

The system is flat at rest. Surfaces are told apart by tone (Morning Paper page, Card White card, Cloud fill) and by a 1px Box Line border or a faint 5% black inset ring, not by shadow. Shadow belongs only to things that truly float over the page, which are menus, popovers, dialogs, toasts, the mic button, and the navigation bars that stay pinned over scrolling content.

There are two exceptions, and both are where the personality lives. The pastel cards (activity cards, assignment cards and the dashboard's "pick up where you left off" card) rest with a small shadow and a 5% black inset ring and lift 2px on hover, which is part of what makes the dashboard feel alive. On marketing pages the demo cards float on a large soft shadow over a blurred violet, pink and blue glow (`cardGlow` and `floatingCard` in `landing/styles.ts`), and the home page's three step cards rest on a large shadow.

### Shadow Vocabulary
- **Floating control** (`box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1)`): The mic button at rest and while recording, where it also gains an 8px Wizard Hat Violet ring at 20%.
- **Frosted navbar** (`box-shadow: 0 4px 30px oklch(0.54 0.16 280 / 0.12), inset 0 -1px 0 oklch(0.54 0.16 280 / 0.10), inset 0 1px 0 oklch(1 0 0 / 0.85)`): The sticky marketing navbar, over a 72% lavender-tinted background blurred 24px.
- **Frosted bottom nav** (`box-shadow: 0 8px 32px oklch(0 0 0 / 0.10), 0 2px 8px oklch(0 0 0 / 0.06), inset 0 1px 0 oklch(1 0 0 / 0.75)`): The floating mobile navigation pill, over 72% white blurred 20px.
- **Demo card float** (`box-shadow: 0 25px 50px -12px rgb(0 0 0 / 0.25)`): Marketing demo cards, at 85% white with a 2px soft violet border, over the violet glow.

### Named Rules
**The Flat At Rest Rule.** A white card, tile or panel that sits in the page has no drop shadow. If it doesn't float, it doesn't cast. Pastel activity cards and marketing demo cards are the exceptions.

## Shapes

Everything is a rounded box. The base radius is 12px, and the scale runs 8px for small inner pieces, 10px for buttons and inputs, 16px for cards, word tiles and nav rows, and 24px for the big containers (the sentence card, the dashboard hero card, marketing demo cards). Full circles are kept for the mic, the help button beside it, avatars and status chips. Borders are 1px Box Line on cards and inputs and 2px on word tiles, where the outline also carries score meaning. Sound tiles inside a word are smaller 12px boxes with their own 2px border, set 4px apart in a row, like the boxes a teacher draws.

The Open line icon set follows the same idea. Each icon is a single 2.2px stroke (2.8px on kid screens) on a 24-unit grid with round caps and joins, 3-unit box corners, and exactly one break, either an opening on a straight run near the upper right or a loose dot one space past a line's end. The break stands for the sound that slipped.

### Named Rules
**The Box Rule.** Content goes in a rounded rectangle. Circles are for the mic and its help button, avatars and pills, nothing else.

**The One Break Rule.** Every icon has exactly one break. A new icon is drawn on the icon canvas first, then added to `icons.tsx`.

## Components

### Buttons
Soft, chunky and plain, solid color with no gradient.
- **Shape:** Gently rounded (10px), at least 44px tall and wide everywhere, 48px for large.
- **Primary:** Wizard Hat Violet with Chalk White label text, 500 weight at 14px (600 at 16px for large hero calls to action), 16px side padding (32px for large).
- **Hover / Focus:** Hover drops the fill to 90% opacity. Focus shows a 3px Wizard Hat Violet ring at 50%. No scaling on hover.
- **Outline / Secondary / Ghost:** Outline is a Box Line border on the page color, hovering to a half-strength Cloud fill. Secondary is a Cloud fill. Ghost has no fill until hover. Link buttons are Wizard Hat Violet text with an underline on hover.

### Chips
- **Style:** Fully rounded pills, 12px at 500 weight, in a meaning pastel with its own ink, often with a small leading icon ("✓ Got it", "↻ Try again", "Keep going"). "New" uses Cloud and Graphite.
- **State:** Status chips are read-only labels. The "try this sound" feedback pill is the larger 15px orange version, with a speaker icon.

### Cards / Containers
- **Corner Style:** 16px for standard cards, 24px for the big feature card and the sentence card.
- **Background:** Card White on Morning Paper, except activity, assignment and "pick up where you left off" cards, which fill with their activity pastel. Class cards and recent rows show the pastel in their 40px icon tile.
- **Shadow Strategy:** None at rest for white cards, which take their definition from a 1px Box Line border. Pastel cards keep a small shadow, a 5% black inset ring and a 2px lift on hover (see Elevation & Depth).
- **Border:** 1px Box Line on white cards.
- **Internal Padding:** 20px, 32px for the large dashboard card. On a pastel card the icon sits in a 40px tile of white at 60%.

### Inputs / Fields
- **Style:** 1px Box Line stroke on a transparent fill, 10px corners, 36px tall, 16px text on phones so iOS never zooms.
- **Focus:** The border shifts to Wizard Hat Violet with a 3px ring at 50%.
- **Error / Disabled:** Errors turn the border Warning Red with a faint red ring. Disabled fields drop to 50% opacity.

### Navigation
- **Sidebar (768px and up):** Sidebar Paper panel, 256px wide (76px collapsed). Rows are 44px tall with 16px corners, 14px labels at 500 weight in Graphite with a 20px icon. Hover fills Cloud. The active row fills Lavender Wash and its icon turns Wizard Hat Violet. Settings, theme and the account sit at the bottom under a divider.
- **Mobile bottom nav (below 768px):** A floating frosted pill of icon buttons with the account avatar at the end. The active icon sits in a soft violet circle.
- **Marketing navbar:** Sticky frosted bar with the logo left, two text links center in Graphite, and Log In plus a primary Sign Up button right.

### Word Tile
The signature component. Each word a child reads is its own tappable box (tap to hear it), Card White with a 2px Box Line border and 16px corners, in Reading type. After a reading it takes its score color and outline (mint with no outline, yellow with a dashed outline, pink with a solid outline) and can open into a row of sound tiles with IPA labels beneath. Skipped words show dashed and struck through, and extra words show dashed in italic Graphite. Feedback sweeps across the sentence left to right, 80ms per word, with color and outline easing over 300ms, and sound tiles spring in 80ms apart. With Reduce Motion tiles appear without scaling.

### Mic Button
A 96px Wizard Hat Violet circle with a 40px mic icon, centered under the sentence. Recording adds an 8px violet ring and swaps the icon for live level bars. While a reading is checked it turns Cloud with a spinner. It shrinks to 95% on press. Beside it, a 56px outlined circle speaks "what to do" for children who can't read the instructions yet.

### Mascot
The wizard-hat mascot is the logo in its still mood. Its other moods each belong to one moment, listening while the mic is on, talking while feedback plays, celebrating a great read, and idle for screens with no reading task. It never moves steadily beside a sentence for longer than the short wait while a reading is checked.

### Teacher's Pen
Marketing pages only, as if a reading teacher had marked up the real product UI. It is what keeps the home page from looking like a template, so it stays rare.
- **Marks:** inline SVG strokes in Pen Ink, 2.5 to 3.5px wide with round caps and joins, slightly irregular and overshooting where they started (a loop around the sound that slipped, a wavy underline, a tick, an arrow). No filled shapes and no icon-library glyphs. At most 3 or 4 marks per section.
- **Notes:** Nanum Pen Script at 30px, lowercase, one short phrase, rotated between -4° and 2°, usually pointing at something with a short arrow.
- **Step numbers:** 104px, overlapping the top-left corner of a step card, rotated between -6° and 4°.
- **Motion:** each stroke draws itself along its length (ease-in-out, 0.3 to 0.9s by length) when its section scrolls in, and a note fades up after the stroke it belongs to. With Reduce Motion the marks appear already drawn.
- **Limits:** the pen font loads from Google Fonts only on pages that use it. Never on forms, the practice screen, or anything a child reads, and never for IPA, since the font has no IPA glyphs.

## Do's and Don'ts

### Do:
- **Do** put every word a child reads in its own word tile, at least 24px (36px from 768px) in Pencil Black.
- **Do** keep Wizard Hat Violet (oklch(0.54 0.16 280)) as the only fill for primary actions, the mic and links.
- **Do** pair every score color with its outline (none, dashed, solid) and a label.
- **Do** give every activity, class and assignment its pastel from `activityPastel`.
- **Do** keep white surfaces flat at rest and separate them with tone and a 1px Box Line border.
- **Do** give every touch target at least 44px, and the mic 96px.
- **Do** set IPA in Andika or Charis SIL.
- **Do** use Open line icons from `icons.tsx` at a 2.2px stroke, and 2.8px on kid screens.
- **Do** honor Reduce Motion everywhere, and keep motion tied to a moment (recording, feedback, a new result).
- **Do** design both themes, using the dark-mode roles rather than inverting colors.

### Don't:
- **Don't** use gradient headline text or gradient buttons. They are retired.
- **Don't** strip the activity pastels to make a screen calmer. The color is the personality.
- **Don't** add drop shadows or hover lifts to white cards that sit in the page.
- **Don't** scale buttons or cards up on hover in the app. The colored tiles on About and Contact are the only things that grow on hover.
- **Don't** put teacher's-pen marks or handwriting on the practice screen, on forms, or on anything a child reads.
- **Don't** use Pen Ink as a fill, a button or a link color.
- **Don't** use Warning Red for scores. A word to practice is Practice Pink.
- **Don't** add icons from Lucide or another library, except the five brand logos.
- **Don't** animate the mascot or anything else steadily beside a sentence a child is reading.
