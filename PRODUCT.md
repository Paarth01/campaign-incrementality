# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primary (confirmed):** hiring managers and recruiters for business-analyst and data-analyst internships, opening the live dashboard from the README or a CV link and skimming it for one to three minutes on a laptop or a phone. Their job: judge quickly whether the author can turn an experiment into a sound business decision, and whether the interactivity is real.
- **Secondary:** a CRM or marketing lead who wants to see the method (break-even cost per contact, holdout sizing) applied at their own margin and cost. The page illustrates the method; it does not hold their data.

## Product Purpose

Answer "Does the e-mail pay?" for a randomised 2008 e-mail test of 64,000 customers (Hillstrom), using rules locked in git before any outcome was compared. Success: within a minute the visitor knows the verdict, why it holds, and how it moves when they change the margin, cost per contact or opt-outs; on a closer look, every number traces to `outputs/results.json`.

## Positioning

Incremental (caused) revenue, not attributed revenue; decisions made by pre-registered rules (Holm-corrected, spend-capped) rather than by eyeballing intervals; the page checks its own formulas against the analysis script on load. A typical marketing dashboard credits every purchase by a mailed customer; this one separates what the e-mail caused from what would have happened anyway.

## Operating Context

- Reached from the GitHub README (live link and screenshot) or a CV; hosted on GitHub Pages; also opened as a local file with no server or internet.
- Read alongside `MEMO.md` (one page), `campaign_breakeven.xlsx` (workbook), `ANALYSIS_PLAN.md` (the locked plan) and `README.md`.
- Views are shared as links (state in the URL hash), copied as text summaries, or printed to PDF.

## Capabilities and Constraints

- One self-contained `dashboard.html`: vanilla JavaScript and inline SVG, no framework, no build step, no network requests or web fonts. The user confirmed keeping this stack on 2026-12-29 (React/Tailwind/shadcn was offered and declined).
- `04_dashboard.py` rewrites only the JSON data block inside the page; `checks/dashboard_logic.js` cuts the page's decision code out between fixed section markers and tests it, so those markers and function names must survive.
- Numbers come only from `outputs/results.json`; the page recomputes formulas (rule 1, c*, r*, holdout and test sizes) and must not invent data.
- The base-case verdict (30% margin, $0 per message) is fixed; everything at other inputs is labelled an illustration, not part of the pre-registered plan.
- Terminology: "proven" means rule 1 passes (Holm-corrected, two-sided 5%); "unadjusted 95% range/interval" describes and never decides; cost per contact = message cost plus opt-outs × V when entered.
- `ANALYSIS_PLAN.md` is never edited.

## Evidence on Hand

- `outputs/results.json` (every estimate, interval and verdict), `outputs/report.md`, `MEMO.md`, `campaign_breakeven.xlsx`, `ANALYSIS_PLAN.md` (commit `6b9a211`, self-attested time), data SHA-256 in results.
- Absent, and not to be fabricated: dates or a time series (one two-week window), users or accounts, live or refreshable data, opt-out or complaint data, real margins, Indian-market data.

## Product Principles

1. Decision first, evidence one step away: the verdict and the what-if lead; method and caveats are always reachable, never in the way.
2. Never overstate: keep "proven", "best estimate" and "descriptive" visibly distinct everywhere, including in copied and printed text.
3. Interactive means the visitor can test the conclusion, not decorate it: every control changes a real computation or reveals real data.
4. Traceable: every figure maps to the script's output, and the page says so.
5. Works anywhere: offline, on a phone, by keyboard, with a screen reader, and on paper.

## Accessibility & Inclusion

WCAG 2.2 AA: keyboard operation of every control and chart, visible focus, sufficient text and non-text contrast in light and dark themes, no colour-only encoding, reflow to 320 px, reduced-motion support, and table views for every chart.
