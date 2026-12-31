# Campaign Incrementality & Break-even

Helps a CRM team decide whether to send a marketing message, which version to send and to whom, and the most each message can cost before sending stops paying.

**[Live dashboard](https://paarth01.github.io/campaign-incrementality/dashboard.html)** · [Memo](MEMO.md) · [Excel workbook](campaign_breakeven.xlsx) · [Analysis plan](https://github.com/Paarth01/campaign-incrementality/blob/main/ANALYSIS_PLAN.md) · [Results summary](outputs/report.md)

[![Screenshot of the dashboard: a sidebar of sections, what-if inputs for margin, cost per message and opt-outs, and the verdict: send the Men's e-mail to everyone, keeping a random un-mailed holdout](docs/dashboard.png)](https://paarth01.github.io/campaign-incrementality/dashboard.html)

## In one minute

- **The question:** in a randomised test of 64,000 customers, did a men's or a women's e-mail cause extra spend (its *incremental* effect: spend that would not have happened without it), and is that worth paying for?
- **The answer:** send the Men's e-mail to everyone except a random un-mailed *holdout* (customers deliberately not mailed, so the e-mail's effect can keep being measured). Over the 2 weeks after the e-mail it added $0.77 of spend per customer mailed (95% interval $0.49 to $1.06), on top of $0.65 per customer with no e-mail: about **$231 extra profit per 1,000 customers per send** (95% interval $147 to $319), at an assumed 30% margin and $0 per message.
- **Why it matters:** a dashboard that credits every purchase by a mailed customer would show $1,423 per 1,000 customers; the e-mail caused an estimated $770 of it ($490 to $1,062), so attribution shows roughly 1.8 times the revenue the e-mail caused. The project turns the caused lift into a price ceiling per message, and finds no evidence that targeting customer groups beats sending to everyone (the tests could only have detected large gains).

## Key results

All figures are 2008 US dollars, per customer sent the e-mail (opened or not), over the 2 weeks after it; ranges are 95% intervals.

- **Both e-mails raised spend, and both held up** after correcting for testing two e-mails (Holm correction) and after capping each customer's spend at $362.20 (so neither result rests on a few big orders): Men's +$0.77 (corrected p ≤ 0.0004), Women's +$0.42 ($0.18 to $0.68; corrected p = 0.0008). A Welch t-test cross-check agreed with both send decisions and with the Men's-vs-Women's test. *Source: [outputs/report.md](outputs/report.md).*
- **Break-even cost per message** (30% margin × extra spend per customer): 23.1¢ for Men's (14.7¢ to 31.9¢) and 12.7¢ for Women's (5.3¢ to 20.5¢): the most a channel could cost per message if it produced the same lift as the e-mail, not a forecast for SMS or push. Profit is *proven* (passes the plan's corrected test, a statistical bar rather than certainty) only below 13.5¢ and 5.3¢. *Source: [MEMO.md](MEMO.md), `grid` in [outputs/results.json](outputs/results.json).*
- **Men's beat Women's, narrowly:** $0.35 more spend per customer ($0.03 to $0.67; p = 0.031). Sending both was not tested. *Source: [MEMO.md](MEMO.md).*
- **What did not hold up: targeting.** Two targeted policies added an estimated $2 (−$53 to +$58) and $5 (−$82 to +$94) profit per 1,000 customers over sending Men's to everyone; corrected p = 1.0. These tests could detect only gains of about $90 to $140 per 1,000 (post hoc), so this is no evidence of a gain, not evidence of no gain. None of 15 checks of whether the effect differs between customer groups survived correction (for example, Women's e-mail, new vs existing customers: raw p = 0.018, corrected 0.27). *Source: [MEMO.md](MEMO.md), [outputs/report.md](outputs/report.md).*
- **Holdout to keep measuring:** about 28,400 customers un-mailed for 8 weeks, if far more are mailed, to detect a $0.25 lift per customer with 80% power; below about 113,500 customers in total that power is out of reach. It is sized on this file's 2-week spend spread (SD $15.04); re-estimate it on your own 8-week data (8 weeks is a judgement call). *Source: [MEMO.md](MEMO.md).*

## What's in the repo

| File | What it is |
|---|---|
| [`dashboard.html`](dashboard.html) ([live](https://paarth01.github.io/campaign-incrementality/dashboard.html)) | Interactive dashboard in one offline HTML file: set your own margin, cost per message and opt-out rate and see whether profit is still proven; tables download as CSV |
| [`MEMO.md`](MEMO.md) | One-page memo for a CRM lead: verdict, profit, holdout, break-even by customer group, attributed vs incremental revenue |
| [`campaign_breakeven.xlsx`](campaign_breakeven.xlsx) | Excel workbook (sheets Summary, Break-even, Grid, Policies, Totals, From script, About): enter margin and cost; break-even, profit and the pass/fail check update live |
| [`ANALYSIS_PLAN.md`](https://github.com/Paarth01/campaign-incrementality/blob/main/ANALYSIS_PLAN.md) | The pre-registered plan (written and committed before any outcome was compared): metrics, tests, decision rules, customer groups, limitations |
| [`outputs/`](outputs/) | `results.json` (every estimate, interval and verdict) and `report.md` (short summary); the workbook and dashboard are built from `results.json`, and the memo quotes it |
| `01_checks.py`, `02_effects.py` | Data-quality and randomisation checks (no outcomes); then all estimates and decisions, in the plan's order |
| `03_workbook.py`, `04_dashboard.py`, `checks/dashboard_logic.js` | Build the workbook and the dashboard's data from `results.json`; test the dashboard's decision code against it |

## How I approached it

- **Plan first.** I wrote the analysis plan (metric, tests, decision rules, customer groups) and committed it to git (`6b9a211`) before comparing any outcome between the e-mail groups; the analysis followed in `ef90566`. Commit times are set locally, so this order is self-attested, and the data have been public since 2008: the lock fixes my choices, not what was knowable.
- **Data checks before results.** I checked the file's SHA-256 fingerprint (proves it is the exact file), that the three groups are the planned equal size (chi-square test, p = 0.90), and that customers' pre-campaign attributes are balanced across groups (largest standardised mean difference 0.014, against a limit of 0.1). The 6,562 exact-duplicate rows are identical customer profiles, not errors, so all rows were kept.
- **Method.** I compared mean spend per customer (non-buyers count as $0) between each e-mail group and the no-e-mail group, with 95% bootstrap intervals (10,000 resamples of the data), a Holm correction for two e-mails, and a spend cap as a sensitivity check; then break-even = margin × extra spend.
- **Checking.** Two independent audits, one of plan compliance and one recomputing every number from scratch, matched every number, and the plan-compliance gaps they found were fixed in the analysis commit (`ef90566`); the seeded scripts rebuild `outputs/` unchanged; the workbook's live formulas match the script's pass/fail marks in all 70 cells of the margin × cost grid; `checks/dashboard_logic.js` tests the dashboard's decision code against `results.json`.
- **Communicating.** A one-page memo for the decision-maker, a workbook and a dashboard for "what if our margin or cost differs?", with the headline verdict fixed at the plan's 30% margin and $0, and post-hoc additions labelled as such.

## Skills shown

- **Experiment analysis:** randomisation checks, bootstrap intervals, Holm and Benjamini–Hochberg corrections in `01_checks.py` and `02_effects.py`.
- **Business translation:** break-even cost per message, profit per 1,000 customers, holdout sizing and an opt-out stop rule in `MEMO.md`.
- **Spreadsheet modelling:** `campaign_breakeven.xlsx`, with live formulas and self-checks ("Disagreements" on Grid and "Mismatches" on Totals should read 0).
- **Dashboarding:** `dashboard.html`, a single offline page in plain JavaScript with what-if inputs, shareable links and CSV export.
- **Reproducibility:** plan locked in git, pinned packages (`requirements.txt`), data hash checks and seeded scripts.

## Check it yourself

Open the [live dashboard](https://paarth01.github.io/campaign-incrementality/dashboard.html) (no install).

To rebuild the numbers, clone the repo, install the packages, then follow step 1 (download the data) and step 2 (run the scripts), from the repo's folder (Python 3.11 or later; tested with 3.12.7; on macOS or Linux type `python3` where it says `python`):

```
python -m pip install -r requirements.txt
```

**1. Download the data.**

```bash
mkdir -p data/raw && curl -L -o data/raw/hillstrom.csv "http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv"
```

**2. Run the scripts.**

```
python 01_checks.py data/raw/hillstrom.csv
python 02_effects.py data/raw/hillstrom.csv
```

`01_checks.py` should end with "All checks passed."; `02_effects.py` rewrites `outputs/`, and `git status` should show it unchanged. Both scripts stop if the data file's SHA-256 differs from `0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece` (check it with `sha256sum data/raw/hillstrom.csv`). PowerShell commands, an archived copy of the data and the workbook and dashboard steps are in [the full analysis below](#full-analysis).

## Data and limits

- **Dataset:** Kevin Hillstrom's MineThatData E-Mail Analytics challenge (2008): 64,000 customers of a US retailer who bought in the previous 12 months, randomly sent a men's e-mail, a women's e-mail or nothing, with visits and spend tracked for 2 weeks. [Source file](http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv); it has no stated licence, so it is not redistributed here.
- **Not Indian data.** The method (break-even cost per message, holdout sizing, decision rules) carries over; the dollar figures, holdout size and group rankings do not.
- **Assumed, not measured:** the 30% margin is illustrative, and there is no cost or opt-out data (the memo shows how opt-outs would change the answer).
- **What it cannot answer:** the long-run effect (one e-mail, 2 weeks), the effect of one more message on an existing schedule, or the effect of reading the e-mail (no open or click data). Spend appears to be cut off at $499.

## How this was built

I built this with an AI coding agent (Claude); the commits carry `Co-Authored-By` trailers. I directed, reviewed and checked the work. The plan's two blind reviews (described in it as a statistician's and a CRM lead's) were AI agents prompted to take those roles, and the two audits of the analysis (commit `ef90566`) and the six-agent review of the dashboard (commit `9f9fff6`) were also AI agents, not independent people.

Licence: MIT for the code and documents ([LICENSE](LICENSE)); it does not cover the Hillstrom source data.

Full method and reproduction steps: [the full analysis below](#full-analysis). Every estimate, interval and verdict: [outputs/results.json](outputs/results.json).

---

## Full analysis

The detailed write-up: method, sources, checks and how to reproduce the results.

- **Question:** a CRM team can send a men's e-mail, a women's e-mail or nothing. Which pays, for whom, and what is the most a message can cost before sending stops paying?
- **Answer:** send the Men's e-mail to everyone, keeping a random un-mailed holdout to keep measuring it. Over two weeks it adds $0.77 of spend per customer (95% interval $0.49 to $1.06) on top of the $0.65 spent without it: about $231 of extra profit per 1,000 customers at an assumed 30% margin and $0 per message. A paid channel with the same lift would break even at 23.1¢ per message, but profit is proven only below 13.5¢ (after correcting for testing two e-mails). Targeting by customer group was not shown to beat a blanket send.
- **Why trust it:** a randomised test of 64,000 customers, analysed under a plan committed to git before any outcome was compared between arms (self-attested: see below); rerunning the scripts on the public file rebuilds every number (`outputs/results.json` unchanged).

**Live dashboard:** [paarth01.github.io/campaign-incrementality/dashboard.html](https://paarth01.github.io/campaign-incrementality/dashboard.html). Set your own margin and cost per message and see whether profit is still proven (rule 1) and what holdout or test you would need; the headline verdict stays the script's, at 30% margin and $0. It also shows why the verdict holds (each pre-registered check), each e-mail's proven limit and break-even drawn as tolerances, what the e-mail changed (visits, buyers, spend), a clickable margin × cost grid, an opt-out guardrail, the cost of learning more, a searchable customer-group table with a detail view, and attributed revenue bridged to profit. Navigate with the sidebar or the command palette (Ctrl K or /); copy any view as a link or a text summary, download the tables as CSV, print, or switch between light and dark themes. It is one offline HTML file with no framework or network requests.

[![Dashboard drawn like an engineering sheet: a sidebar of sections with a title block (plan commit, data hash, formula check, revision), the assumptions bar, the script's verdict with a ruled table of its pre-registered checks, and tolerance drawings that dimension each e-mail's proven cost limit and break-even against your cost per contact](docs/dashboard.png)](https://paarth01.github.io/campaign-incrementality/dashboard.html)

> **Data:** Kevin Hillstrom's MineThatData E-Mail Analytics challenge (2008): 64,000 customers of a US retailer who bought in the previous 12 months, randomly sent a men's e-mail, a women's e-mail or nothing, with spend tracked for two weeks. **This is not Indian data.** The method (break-even cost per message, the holdout-sizing formula, the decision rules) carries over; the dollar figures, holdout size and group rankings do not.

### Start here

| File | What it is |
|---|---|
| [`MEMO.md`](MEMO.md) | One page for the CRM lead: verdict, profit, holdout, break-even table, attributed vs incremental revenue, read-out rule |
| [`dashboard.html`](dashboard.html) ([live](https://paarth01.github.io/campaign-incrementality/dashboard.html)) | Interactive version for the browser, added after the analysis (not pre-registered): set margin, cost per message, opt-out loss, your opt-out rate and customer base; profit, break-even, the rule-1 check (profit proven?), the holdout or the test to run first, the scenario grid, the group table and a plain-language summary update live; the view can be shared as a link, and tables download as CSV |
| [`campaign_breakeven.xlsx`](campaign_breakeven.xlsx) | Enter your own margin and cost per message; break-even, profit, opt-out break-even and the rule-1 check (PASS = profit proven; the headline verdict is fixed) update live |
| [`ANALYSIS_PLAN.md`](https://github.com/Paarth01/campaign-incrementality/blob/main/ANALYSIS_PLAN.md) | The pre-registered plan: metrics, tests, decision rules, customer groups, power, limitations |
| [`outputs/report.md`](outputs/report.md) | Short results summary written by the analysis script, with the plan's secondary and descriptive outputs (visits, conversion, relative lift, Welch check) |
| [`outputs/results.json`](outputs/results.json) | Every estimate, interval and verdict from `02_effects.py`; the workbook and dashboard are built from it and the memo quotes it |
| `01_checks.py` | Data-quality and randomisation checks, with no outcome comparisons; exits with status 1 if a check fails |
| `02_effects.py` | All estimates and decisions, in the plan's order. If the workbook, dashboard or memo disagrees with it, the script wins |
| `03_workbook.py` | Builds the workbook from `outputs/results.json` |
| `04_dashboard.py` | Copies `outputs/results.json` into the dashboard's data block |
| `checks/dashboard_logic.js` | Runs the dashboard's own decision code against `outputs/results.json` (needs Node.js) |

### Checking the pre-registration
```
git log --oneline -- ANALYSIS_PLAN.md
git log --oneline
git diff 6b9a211 -- ANALYSIS_PLAN.md
```
The plan has a single commit (`6b9a211`), which comes before the analysis script and its results (`ef90566`), and the diff is empty: the plan has not changed since. Its change log is empty too. These are local commit times, which the author sets, and the repository was first pushed at 13:25 IST on 29 Dec 2026, after the analysis; so the order is self-attested and cannot be checked independently. The dataset is public and has been analysed since 2008, so the lock fixes my analysis choices and does not claim the results were unknown.

**After the lock (not pre-registered):**
- `02_effects.py` was revised after its first run to close plan-compliance gaps found in review, listed in commit `ef90566` (the Welch check for rule 4, P(π) and r* for a winning policy, the cap-downgrade grid heading, the follow-up test size, holdout rounding). The audits matched every number; the fixes added outputs the plan requires and rounded the holdout base up. Later edits changed only its report text, input checks and line endings.
- `outputs/report.md` is a convenience summary, not a plan deliverable. Its holdout sentence was corrected to the plan's finite-base rule, and it now lists the plan's secondary and descriptive outputs.
- `dashboard.html` and `04_dashboard.py` are a presentation layer with numbers from `results.json`. They apply rule 1, rule 3 (do not send, or test a paid channel first) and the holdout rules at any margin, cost and customer base, and count opt-outs you enter as a cost per contact (r × V, as the plan's section 6 says); the plan applies rule 3 at the base case only.
- Post-hoc arithmetic in the memo is labelled as such (the targeting tests' detectable gains and sample sizes, the holdout's cost). Its week-8 read-out rule is the analyst's addition: it applies rules 1 and 3 to the holdout and adds an opt-out stop (r*) that the plan lists only as a guardrail.
- `requirements.txt` also pins openpyxl, patsy and et-xmlfile (the plan lists four pins), and `01_checks.py` now exits with status 1 when a check fails (its checks and thresholds are unchanged).

### Reproducing the results
Clone the repository and run every command below from its folder (`cd campaign-incrementality`). Tested with Python 3.12.7; the pinned packages need Python 3.11 or later. On macOS or Linux, type `python3` where it says `python`, or first create and activate a virtual environment: `python3 -m venv .venv && source .venv/bin/activate`.
```
python -m pip install -r requirements.txt
```

**1. Download the data.** It has no stated licence, so it is not redistributed here (`data/` is git-ignored). The source serves it over http (https may fail with a certificate error); the SHA-256 check in step 2, which both analysis scripts enforce, is what proves the file is right. Expected size: 3,964,977 bytes. If the source is down, use the Internet Archive's copy in either command below; it is the same file (same SHA-256, checked on 29 Dec 2026): `https://web.archive.org/web/20260512130028id_/http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv`

PowerShell:
```powershell
New-Item -ItemType Directory -Force data/raw | Out-Null; Invoke-WebRequest -Uri "http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv" -OutFile data/raw/hillstrom.csv
```
bash:
```bash
mkdir -p data/raw && curl -L -o data/raw/hillstrom.csv "http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv"
```

**2. Check its SHA-256.** It must be `0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece`; both analysis scripts stop if it differs.

PowerShell:
```powershell
(Get-FileHash data/raw/hillstrom.csv -Algorithm SHA256).Hash.ToLower()
```
bash (on macOS: `shasum -a 256 data/raw/hillstrom.csv`):
```bash
sha256sum data/raw/hillstrom.csv
```

**3. Run the scripts:**
```
python 01_checks.py data/raw/hillstrom.csv
python 02_effects.py data/raw/hillstrom.csv
python 03_workbook.py
python 04_dashboard.py
node checks/dashboard_logic.js
```
- `01_checks.py` ends with "All checks passed." and exits with status 1 if any check fails.
- `02_effects.py` takes from about 30 seconds to a few minutes (10,000 bootstrap resamples) and rewrites `outputs/`. With the pinned packages its outputs are byte-for-byte the same on every operating system (they are written with Unix line endings), so `git status` shows `outputs/` unchanged; NumPy does not promise identical random streams across versions.
- `03_workbook.py` rewrites `campaign_breakeven.xlsx` with the same content in every cell. Git will still show it as modified, because the committed copy was saved in Excel with computed values; `git checkout campaign_breakeven.xlsx` restores it. The workbook checks itself: once a spreadsheet app has calculated it, "Disagreements" on the Grid sheet and "Mismatches" on the Totals sheet should both read 0.
- `04_dashboard.py` rewrites only the data block inside `dashboard.html`; the page needs no server or internet connection.
- `node checks/dashboard_logic.js` (optional, needs Node.js) runs the dashboard's own decision code against `outputs/results.json` and ends with "0 failed".
- `02_effects.py` imports `statsmodels.formula.api` because `import statsmodels.api` fails with pandas 3.0.2; keep it that way if you edit the script.
- The workbook was built and tested in Excel and uses only basic functions.

### Method in brief
- **Primary metric:** spend per customer in the 2 weeks after the e-mail, counting non-buyers as $0, for everyone sent the e-mail (intention to treat).
- **Estimates:** difference in mean spend between each e-mail arm and the no-e-mail arm, with 95% percentile-bootstrap intervals (resampling within each arm) and a Holm correction across the two e-mails. A sensitivity check caps each customer's spend at $362.20.
- **Decision:** break-even cost per message = margin × extra spend per customer. An e-mail passes at a given margin and cost only if its profit is positive and significant after the Holm correction ("proven" in these documents means exactly this: a statistical bar, not certainty); the workbook and dashboard recompute it for any inputs.
- **Targeting:** 15 checks (3 comparisons × 5 customer groups) of whether the effect differs between a group's levels, e.g. new vs existing customers (Benjamini–Hochberg at q = 0.10). Two targeted policies were tested against the blanket send: one fixed in advance, and one chosen on half the data and tested on the other half.
- **Pre-outcome checks:** arm sizes match the 1:1:1 design (χ² p = 0.90), and pre-campaign attributes are balanced (largest standardised difference 0.014).

### What I would do differently
- Push the plan to a public repository, or register it on OSF or AsPredicted, before comparing any outcome, so that its timestamp is not self-attested.
- Size the targeting tests in the plan. T1 and T2 could only have detected gains of about $90 to $140 per 1,000 customers, far above the most that one-attribute targeting could have gained in this sample (about $12 per 1,000, an optimistic in-sample figure), so they had little chance of finding one.
- Measure what an app actually decides: one more message on an existing schedule, read over 8 weeks, with spend net of returns and opt-outs recorded.

### Limitations
- A US retailer in 2008, one e-mail and a 2-week window: the lift may overstate or understate the long-run effect, and one e-mail is not the same as one more message on an existing schedule.
- No profit, cost or opt-out data: the 30% margin is an illustrative assumption (a fashion app should use its margin net of returns), and the memo shows how opt-outs would change the answer.
- Spend appears to be cut off at $499 (12 orders).
- Stage B, set out in the plan (the same break-even logic, plus uplift models, on X5 RetailHero's randomised SMS campaign), is not in this repository.
- Full list: [`ANALYSIS_PLAN.md`](https://github.com/Paarth01/campaign-incrementality/blob/main/ANALYSIS_PLAN.md), section 9.

### Licence
Code and documents in this repository are under the MIT licence ([`LICENSE`](LICENSE)). It does not cover the Hillstrom data, which is not redistributed here; `outputs/` and the workbook contain aggregates derived from it (data: Kevin Hillstrom, MineThatData).
