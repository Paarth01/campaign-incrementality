---
name: Campaign incrementality
description: Does the e-mail pay? A decision drawn to tolerance on a drafting sheet.
colors:
  drafting-white: "#eef1f5"
  sheet: "#ffffff"
  index-grey: "#e9edf2"
  hover: "#f1f2f4"
  press: "#e6e8eb"
  graphite: "#16181b"
  graphite-2: "#4b5260"
  graphite-3: "#5d6470"
  hairline: "#dcdfe4"
  hairline-2: "#c4c9d0"
  field-stroke: "#858b95"
  focus-blue: "#1d6fd8"
  series-mens: "#257de0"
  series-womens: "#e0601c"
  series-neutral: "#646b76"
  status-good: "#167a3a"
  status-warn: "#975a06"
  status-bad: "#c0352b"
  status-good-bg: "#e7f4ec"
  status-warn-bg: "#fbf1df"
  status-bad-bg: "#fbe9e7"
  hatch-unproven: "#c4c9d0"
  hatch-loss: "#8f959e"
  dark-drafting-black: "#0d0f12"
  dark-sheet: "#15181d"
  dark-index: "#101216"
  dark-raise: "#1b1f25"
  dark-graphite: "#e8eaed"
  dark-graphite-2: "#aeb4bd"
  dark-graphite-3: "#8e95a0"
  dark-hairline: "#2a2f37"
  dark-hairline-2: "#3b414b"
  dark-focus-blue: "#5aa2ff"
  dark-series-mens: "#338ced"
  dark-series-womens: "#e76624"
  dark-status-good: "#3fb950"
  dark-status-warn: "#d29922"
  dark-status-bad: "#f0625a"
  dark-hatch-loss: "#6b727d"
typography:
  headline:
    fontFamily: "Segoe UI Variable Text, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  figure:
    fontFamily: "Segoe UI Variable Text, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "30px"
    fontWeight: 600
    lineHeight: 1.1
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  title:
    fontFamily: "Segoe UI Variable Text, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "20px"
    fontWeight: 600
    lineHeight: 1.3
  subtitle:
    fontFamily: "Segoe UI Variable Text, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: 1.4
  body:
    fontFamily: "Segoe UI Variable Text, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "tnum"
  body-dense:
    fontFamily: "Segoe UI Variable Text, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Segoe UI Variable Text, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.5
  measurement:
    fontFamily: "ui-monospace, Cascadia Mono, SF Mono, Consolas, Liberation Mono, monospace"
    fontSize: "12px"
    fontWeight: 400
  title-block-label:
    fontFamily: "ui-monospace, Cascadia Mono, SF Mono, Consolas, Liberation Mono, monospace"
    fontSize: "11px"
    fontWeight: 400
    letterSpacing: "0.02em"
rounded:
  hairline: "2px"
  pill: "50%"
spacing:
  "1": "4px"
  "2": "8px"
  "3": "12px"
  "4": "16px"
  "5": "20px"
  "6": "24px"
  "8": "32px"
  "10": "40px"
components:
  button:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.hairline}"
    padding: "0 12px"
    height: "32px"
    typography: "{typography.body-dense}"
  button-hover:
    backgroundColor: "{colors.hover}"
  button-active:
    backgroundColor: "{colors.press}"
  button-primary:
    backgroundColor: "{colors.graphite}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.hairline}"
    padding: "0 12px"
    height: "32px"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.graphite}"
    rounded: "{rounded.hairline}"
    height: "32px"
  input:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.hairline}"
    padding: "0 8px"
    height: "32px"
  segmented-option-selected:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.hairline}"
    height: "26px"
    padding: "0 10px"
  nav-item:
    textColor: "{colors.graphite-2}"
    rounded: "{rounded.hairline}"
    height: "32px"
    padding: "0 8px"
  nav-item-current:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite}"
  badge-good:
    backgroundColor: "{colors.status-good-bg}"
    textColor: "{colors.status-good}"
    rounded: "{rounded.hairline}"
    height: "20px"
    padding: "0 6px"
  badge-warn:
    backgroundColor: "{colors.status-warn-bg}"
    textColor: "{colors.status-warn}"
    rounded: "{rounded.hairline}"
    height: "20px"
  badge-bad:
    backgroundColor: "{colors.status-bad-bg}"
    textColor: "{colors.status-bad}"
    rounded: "{rounded.hairline}"
    height: "20px"
  badge-descriptive:
    backgroundColor: "{colors.drafting-white}"
    textColor: "{colors.graphite-2}"
    rounded: "{rounded.hairline}"
    height: "20px"
  panel:
    backgroundColor: "{colors.sheet}"
    rounded: "{rounded.hairline}"
    padding: "16px 20px 20px"
  toast:
    backgroundColor: "{colors.graphite}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.hairline}"
    padding: "10px 12px 10px 16px"
---

# Design System: Campaign incrementality

## Overview

**Creative North Star: "The Drawing Set"**

The page is a sheet from an engineering drawing set. A decision is drawn to tolerance: every limit that matters (the proven cost c*, the best-estimate break-even, the visitor's own cost) is a dimension line with slash end ticks and a monospaced measurement, laid over a scale whose "not proven" and "loss" spans are section-hatched. Every figure carries provenance in a title block (plan commit, data hash, formula check, revision, status), exactly as a drawing carries its revision table.

The material is cool drafting white behind white sheets, graphite ink, and 1px hairline rules. Depth comes from rules and sheet-on-ground contrast, not from shadow. Colour is rationed: two data series (the Men's and Women's e-mails) and three status colours; everything else is graphite. Density is that of a working product dashboard (13-14px body, 32px controls), not an editorial page.

The world refuses the KPI-grid-with-donuts default: no donuts, no gradient cards, no decorative colour. The build does keep a four-cell figure strip under the verdict; it is drawn as hairline-divided cells on the sheet, not as floating cards.

**Key Characteristics:**
- Dimension lines with architect's slash ticks and mono labels carry every limit.
- Two hatch densities encode "not proven" (sparse, light) and "loss" (dense, darker); never colour alone.
- A title block (mono uppercase keys, ink-ruled frame) states provenance.
- 1px hairlines everywhere; one 2px radius; shadow only on floating layers.
- Colour only for the two e-mail series and good / warn / bad status.
- Light and dark themes are the same drawing in negative; print forces pure black on white.

## Colors

A graphite-on-drafting-white monochrome with two series hues and three status hues; nothing else carries chroma.

### Primary
- **Graphite Ink** (`graphite`): text, dimension lines, the "you" cost marker, primary button fill, title-block frame, verdict mark ring, selected-tab underline and segmented-control underline. In dark theme it inverts to `dark-graphite`.

### Secondary
- **Men's Series Blue** (`series-mens`): every mark, dot, bar and key belonging to the Men's e-mail. Data only.
- **Women's Series Orange** (`series-womens`): every mark belonging to the Women's e-mail. Data only.
- **No-email Grey** (`series-neutral`): the un-mailed comparison arm in funnels and charts.

### Tertiary (status)
- **Proven Green / Caution Amber / Loss Red** (`status-good`, `status-warn`, `status-bad`, each with a pale `-bg` tint): status icons, badges, invalid-field borders, the error banner. Always paired with an icon and words.
- **Focus Blue** (`focus-blue`): focus rings, text caret, selection tint, the active palette option. Never decorative.

### Neutral
- **Drafting White** (`drafting-white`): page ground, top bar, segmented-control track, pinned table row, neutral badge fill.
- **Sheet White** (`sheet`): sheets, panels, inputs, buttons, title block, the "proven" band.
- **Index Grey** (`index-grey`): the sidebar only.
- **Graphite 2 / Graphite 3** (`graphite-2`, `graphite-3`): secondary text, labels, axis ticks, title-block keys.
- **Hairline / Hairline 2** (`hairline`, `hairline-2`): section and row rules; panel and control borders, axes.
- **Field Stroke** (`field-stroke`): input borders and range tracks, darker than hairlines so form controls meet 3:1 non-text contrast.
- **Hatch Light / Hatch Dark** (`hatch-unproven`, `hatch-loss`): the two section hatches.

### Named Rules
**The Rationed Hue Rule.** Chroma belongs to the two e-mail series, status and focus. Chrome (nav, panels, buttons, headings) is graphite and white. A new surface that adds a brand colour or a coloured card has left the drawing set.

**The Same Drawing Rule.** Every token has a light and a dark value on `[data-theme]`; components never hardcode a theme colour. Print overrides ink to #000 on #fff and keeps the series hues.

## Typography

**Display Font:** none distinct; the system UI stack carries all text (product constraint: no web fonts, works offline).
**Body Font:** Segoe UI Variable Text (with system-ui, -apple-system, Helvetica Neue, Arial)
**Label/Mono Font:** ui-monospace (with Cascadia Mono, SF Mono, Consolas)

**Character:** A plain sans for reading and a mono for anything that is a measurement or a drawing annotation, the way a drafter letters dimensions and title blocks differently from notes. Tabular numerals are on globally.

### Hierarchy
- **Headline** (600, 24px, 1.25, -0.01em): the one page question per section ("Does the e-mail pay?").
- **Title** (600, 20px, 1.3): section headings and the verdict sentence (verdict capped at 62ch, line-height 1.35).
- **Subtitle** (600, 16px): panel titles.
- **Figure** (600, 30px, 1.1): the four headline figures in the figure strip only.
- **Body** (400, 14px, 1.5): running text; prose capped at 70-80ch. Dense UI text (controls, tables, notes) drops to 13px.
- **Label** (400, 12px): field labels, KPI labels, legends, table headers (600). 11px is the floor, used for chart ticks, badges, field messages.
- **Measurement** (mono 12px): dimension labels in SVG, haloed with a 3px sheet-coloured stroke so they read over hatching.
- **Title-block label** (mono 11px, uppercase, 0.02em): title-block keys and the verdict check codes ("RULE 1", "SPEND CAP").

### Named Rules
**The Lettering Rule.** Mono is for measurements and drawing annotations (dimension labels, title-block keys, check codes, the data hash), never for body text or headings. Uppercase appears only in that mono annotation role.

**The Tabular Rule.** Every number is tabular (`font-variant-numeric: tabular-nums` on body and tables) so columns and moving what-if values do not jitter.

## Layout

An app shell: a 244px sidebar (collapsible to a 60px rail with Ctrl/Cmd+\) holding the section index, project files and the title block pinned to its foot; a 52px sticky top bar (breadcrumb, search/command palette, share, theme); a sticky assumptions bar on the sheet colour holding the inputs; then `main` (max 1320px, 20px padding) containing one bordered sheet whose sections are separated by hairline rules (section padding 24px 24px 32px).

Spacing is a 4px-based scale (4, 8, 12, 16, 20, 24, 32, 40). Panels inside a section stack with 16px gaps; two-up panels use a 1.1fr / 1fr grid. Grids of cells (verdict checks, figure strip) are built with `gap: 1px` over a hairline-coloured background so the gaps draw the rules.

Breakpoints: at 1180px the assumptions fold to three columns and the figure strip to two; at 1024px the sidebar becomes an off-canvas drawer with a scrim and two-up grids stack (the title block moves to the page foot); at 760px the assumptions collapse behind a 44px summary toggle, tables gain a sticky first column and scroll shadows, and every control grows to 40px minimum height; at 400px key/value lists go single-column. Reflows to 320px.

## Elevation & Depth

Flat by default. Depth is conveyed by the ground/sheet contrast (drafting white behind white sheets, index grey sidebar) and by 1px hairlines. A single shadow token exists and is reserved for layers that float above the drawing: menus, popovers, tooltips, the command palette, the detail drawer, toasts and the off-canvas sidebar. Dialogs sit over a graphite scrim.

### Shadow Vocabulary
- **Float** (`box-shadow: 0 1px 2px rgba(16,18,22,0.06), 0 8px 24px rgba(16,18,22,0.12)`; dark: `0 1px 2px rgba(0,0,0,0.4), 0 12px 32px rgba(0,0,0,0.5)`): floating overlays only.

### Named Rules
**The Paper Doesn't Float Rule.** Sheets, panels, cards and table cells never cast shadows. If it is part of the drawing it is ruled; only things laid on top of the drawing (overlays) lift.

## Shapes

One corner: 2px on every rectangle (controls, panels, badges, menus, toasts, the title block). Circles appear only where a drawing would use them: the verdict mark ring (36px), range thumbs, the revision tick and series dots. Borders are always 1px; emphasis is carried by switching the stroke to graphite (title block, verdict mark, brand mark), never by thickening it, except the 2px "you" cost line and the 2px underline on selected tabs and segments. Dashed strokes mean "not in force": dimension extension lines (2 2), reference lines (4 3), the cost-parts box, and a toggled-off series chip.

## Components

### Buttons
Quiet, ruled, square-shouldered.
- **Shape:** gently squared (2px), 32px tall (40px under 760px), 13px weight-500 label, 6px icon gap.
- **Default:** sheet fill, `hairline-2` border; hover moves to `hover` fill and `field-stroke` border; active to `press`.
- **Primary:** graphite fill, sheet-coloured text; hover mixes 14% sheet into the ink. One per action row ("Copy link to this view").
- **Ghost / icon:** transparent until hover; icon buttons are 32px square (40px on touch widths).
- **Disabled:** 45% opacity, not-allowed cursor.

### Segmented controls and series toggles
- **Segmented:** drafting-white track with 2px inset; the selected option becomes a sheet tile with a `field-stroke` border and a 2px graphite inset underline, weight 600.
- **Series toggle:** 28px chip with a 14x2px series key; off state goes dashed border, transparent fill and a 35% key, so on/off is not colour-only.

### Inputs / Fields
- **Style:** sheet fill, 1px `field-stroke` border, 2px radius, 32px tall, 13px text; units sit outside the box ("$"). Label row above (12px graphite-2, current value right-aligned in 600), help or error message below at 11px.
- **Focus:** global 2px focus-blue outline, 2px offset.
- **Error:** `status-bad` border plus a 1px inner ring and a red message; `aria-invalid` drives it.
- **Range:** 2px `field-stroke` track, 14px hollow sheet thumb with a 2px graphite ring.

### Cards / Containers
- **Sheet:** the single page sheet, sheet fill, `hairline-2` border, no radius, sections divided by hairlines.
- **Panel:** sheet fill, 1px `hairline` border, 2px radius; head 16px 20px 0, body 16px 20px 20px, optional ruled foot.
- **Shadow Strategy:** none (see Elevation).

### Navigation
- **Sidebar index:** 32px rows, 13px graphite-2 text with 16px stroke icons; hover gets the `hover` fill; current item becomes a sheet tile with a hairline border and weight 600. External files carry a trailing external-link icon at 70%.
- **Breadcrumb:** 13px, "/" separators in `hairline-2`, current page graphite 600.
- **Tabs:** 40px, 13px, 2px graphite bottom border on the selected tab.
- **Mobile:** sidebar becomes a 300px (max 86vw) drawer over a scrim.

### Badges and status
- **Badge:** 20px, 2px radius, 11px 600 text with a 12px icon; good / warn / bad use the status colour on its pale tint; neutral and descriptive badges use drafting white with a hairline border at weight 500 (descriptive results must look different from decisive ones).
- **Status icon:** 16px stroke icon in the status colour, always beside words.

### Tables
13px tabular, right-aligned numbers, left-aligned first column, 8px 12px cells divided by bottom hairlines; header 12px graphite-2 600. Sortable headers carry a sort glyph at 35% that goes full ink when active. Rows are clickable (hover fill) and open the detail drawer; the "All customers" row is pinned on drafting white.

### Dimension (signature)
The tolerance drawing for each e-mail: a 16px scale bar framed by an `hairline-2` axis rect, filled sheet-white from 0 to c* (proven), sparse hatch from c* to break-even (not proven), dense hatch beyond (loss). Above it, dimension lines at two heights: a 1px graphite line from 0 to the limit, 6px architect's slash ticks at both ends, a dashed 0.75px extension line dropping to the scale, and a mono 12px label ("c* 13.5¢", "break-even 23.1¢") centred if it fits, else beside the end. The visitor's cost is a 2px graphite line through the bar with a filled triangle and a mono "you 0.0¢" call-out below. Lines draw on with a 700ms stroke animation on first render only. Each drawing has an `aria-label` stating every value and a sentence below restating the gaps in words.

### Hatching
Two diagonal (45 degree) section hatches, defined once as SVG patterns and mirrored as CSS repeating gradients for HTML cells and legend swatches: **not proven** = 1px line every 5px in `hatch-unproven`; **loss** = 1px line every 3.5px in `hatch-loss`. Scenario-grid cells use the same two hatches over sheet white plus a text state ("Not proven", "Loss") and icon.

### Title block
A framed `<dl>`: 1px graphite border, mono 11px uppercase header ruled off in graphite, then key / value rows divided by hairlines with a hairline between key and value columns. Keys are mono 11px uppercase graphite-3; values 12px. Rows: plan commit, data hash (truncated), formula check, revision (A base case / B your scenario), status. Pinned to the sidebar foot; moved to the page foot under 1024px and in print.

### Overlays
Command palette (640px, 12vh from top, 48px input at 16px), right-hand detail drawer (440px, slide-in 180ms), menus and popovers (220px min, `raise` fill, `hairline-2` border, float shadow), tooltips (max 340px), and graphite toasts bottom-right with outline action buttons.

## Do's and Don'ts

### Do:
- **Do** draw every limit or threshold as a dimension: 1px graphite line, slash end ticks, dashed extension line, mono label haloed in the sheet colour.
- **Do** encode "not proven" and "loss" with the two hatches (5px light, 3.5px dark) and say it in words; hatching is the world's colour-free status channel.
- **Do** give every figure provenance: link it to the title block or say where it comes from.
- **Do** keep chrome graphite and white; reserve `series-mens` / `series-womens` for the two e-mails and status colours for status, always with an icon and words.
- **Do** use 1px hairlines and `gap: 1px` grids for structure; use the one 2px radius.
- **Do** keep a visible 2px focus-blue outline on every interactive element, including chart hit targets and grid cells.
- **Do** grow controls to 40px and assumptions to a 44px toggle under 760px; provide a table view for every chart.
- **Do** honour `prefers-reduced-motion` (all animation and transitions collapse to 0.01ms); motion is 180ms on `cubic-bezier(0.16, 1, 0.3, 1)`.

### Don't:
- **Don't** add shadows, gradients or raised cards to anything that is part of the drawing; the float shadow is for overlays only.
- **Don't** introduce donuts, gauges, or a brand accent colour; colour that is not series, status or focus does not belong.
- **Don't** use mono or uppercase for body copy, headings or section labels above headings; mono uppercase is only the title-block / check-code annotation.
- **Don't** let a hatch or a series hue be the only signal; pair it with text, an icon, or a dashed/solid change.
- **Don't** use thicker borders or coloured side stripes for emphasis; switch the stroke to graphite instead.
- **Don't** load web fonts or icon fonts; icons are inline 16px stroke SVG at 1.5 width.
