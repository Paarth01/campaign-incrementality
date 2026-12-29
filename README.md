# Does the e-mail pay? Campaign incrementality and break-even cost per message

- **Question:** a CRM team can send a men's e-mail, a women's e-mail or nothing. Which pays, for whom, and what is the most a message can cost before sending stops paying?
- **Answer:** send the Men's e-mail to everyone, keeping a random un-mailed holdout to keep measuring it. Over two weeks it adds $0.77 of spend per customer (95% interval $0.49 to $1.06) on top of the $0.65 spent without it: about $231 of extra profit per 1,000 customers at an assumed 30% margin and $0 per message. A paid channel with the same lift would break even at 23.1¢ per message, but profit is proven only below 13.5¢ (after correcting for testing two e-mails). Targeting by customer group was not shown to beat a blanket send.
- **Why trust it:** a randomised test of 64,000 customers, analysed under a plan committed to git before any outcome was compared between groups; rerunning the scripts on the public file rebuilds every number (`outputs/results.json` unchanged).

**Live dashboard:** [paarth01.github.io/campaign-incrementality/dashboard.html](https://paarth01.github.io/campaign-incrementality/dashboard.html). Set your own margin and cost per message and watch the verdict change.

> **Data:** Kevin Hillstrom's MineThatData E-Mail Analytics challenge (2008): 64,000 customers of a US retailer who bought in the previous 12 months, randomly sent a men's e-mail, a women's e-mail or nothing, with spend tracked for two weeks. **This is not Indian data.** The method (break-even cost per message, the holdout-sizing formula, the decision rules) carries over; the dollar figures, holdout size and group rankings do not.

## Start here
| File | What it is |
|---|---|
| [`MEMO.md`](MEMO.md) | One page for the CRM lead: verdict, profit, holdout, break-even table, attributed vs incremental revenue |
| [`dashboard.html`](dashboard.html) ([live](https://paarth01.github.io/campaign-incrementality/dashboard.html)) | Interactive version for the browser: set margin, cost per message, opt-out loss and customer base; profit, break-even, the send verdict and the holdout (or the test to run first) update live |
| [`campaign_breakeven.xlsx`](campaign_breakeven.xlsx) | Enter your own margin and cost per message; break-even, profit, opt-out break-even and the send verdict (PASS = profit proven) update live |
| [`ANALYSIS_PLAN.md`](ANALYSIS_PLAN.md) | The pre-registered plan: metrics, tests, decision rules, customer groups, power, limitations |
| [`outputs/report.md`](outputs/report.md) | Short results summary written by the analysis script |
| [`outputs/results.json`](outputs/results.json) | Every estimate, interval and verdict from `02_effects.py`; the workbook and dashboard are built from it and the memo quotes it |
| `01_checks.py` | Data-quality and randomisation checks, with no outcome comparisons |
| `02_effects.py` | All estimates and decisions, in the plan's order. If the workbook, dashboard or memo disagrees with it, the script wins |
| `03_workbook.py` | Builds the workbook from `outputs/results.json` |
| `04_dashboard.py` | Copies `outputs/results.json` into the dashboard's data block |

## Checking the pre-registration
```
git log --oneline -- ANALYSIS_PLAN.md
git log --oneline
git diff 6b9a211 -- ANALYSIS_PLAN.md
```
The plan has a single commit (`6b9a211`), which comes before the analysis script and its results (`ef90566`), and the diff is empty: the plan has not changed since. Its change log is empty too. Commit order is what git can show; the dataset is public and has been analysed since 2008, so the lock fixes my analysis choices and does not claim the results were unknown.

## Reproducing the results
Clone the repository and run every command below from its folder (`cd campaign-incrementality`). Tested with Python 3.12.7; the pinned packages need Python 3.11 or later. On macOS or Linux, type `python3` where it says `python`, or first create and activate a virtual environment: `python3 -m venv .venv && source .venv/bin/activate`.
```
python -m pip install -r requirements.txt
```

**1. Download the data.** It has no stated licence, so it is not redistributed here (`data/` is git-ignored).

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
```
- `01_checks.py` ends with "All checks passed."
- `02_effects.py` takes from about 30 seconds to a few minutes (10,000 bootstrap resamples) and rewrites `outputs/`. With the pinned packages, `git status` shows `outputs/` unchanged; NumPy does not promise identical random streams across versions.
- `03_workbook.py` rewrites `campaign_breakeven.xlsx` with the same content in every cell. Git will still show it as modified, because the committed copy was saved in Excel with computed values; `git checkout campaign_breakeven.xlsx` restores it.
- `04_dashboard.py` rewrites only the data block inside `dashboard.html`; the page needs no server or internet connection.
- `02_effects.py` imports `statsmodels.formula.api` because `import statsmodels.api` fails with pandas 3.0.2; keep it that way if you edit the script.
- The workbook was built and tested in Excel and uses only basic functions.

## Method in brief
- **Primary metric:** spend per customer in the 2 weeks after the e-mail, counting non-buyers as $0, for everyone sent the e-mail (intention to treat).
- **Estimates:** difference in mean spend between each e-mail group and the no-e-mail group, with 95% percentile-bootstrap intervals (resampling within each group) and a Holm correction across the two e-mails. A sensitivity check caps each customer's spend at $362.20.
- **Decision:** break-even cost per message = margin × extra spend per customer. An e-mail passes at a given margin and cost only if its profit is positive and significant after the Holm correction; the workbook recomputes this for any inputs.
- **Targeting:** 15 checks (3 comparisons × 5 customer groups) of whether the effect differs between a group's levels, e.g. new vs existing customers (Benjamini–Hochberg at q = 0.10). Two targeted policies were tested against the blanket send: one fixed in advance, and one chosen on half the data and tested on the other half.
- **Pre-outcome checks:** group sizes match the 1:1:1 design (χ² p = 0.90), and pre-campaign attributes are balanced (largest standardised difference 0.014).

## Limitations
- A US retailer in 2008, one e-mail and a 2-week window: the lift may overstate or understate the long-run effect, and one e-mail is not the same as one more message on an existing schedule.
- No profit, cost or opt-out data: the 30% margin is an illustrative assumption, and the memo shows how opt-outs would change the answer.
- Spend appears to be cut off at $499 (12 orders).
- Full list: [`ANALYSIS_PLAN.md`](ANALYSIS_PLAN.md), section 9.
