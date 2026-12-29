# Analysis plan: does the e-mail campaign pay, and for whom?

**Status: locked before any outcome is compared between arms.** Drafted 29 Dec 2026, revised the same day after a blind review by a statistician and a CRM lead, and revised again the same day after a second blind review (a three-part bug hunt whose findings were each checked by an adversarial verifier). No reviewer saw any outcome broken down by arm. Any change made after results are seen goes in the change log at the bottom, with the reason. The git commit of this file is the timestamp that proves it came first.

## Plan on one page
- **Decision:** a CRM team can send a men's e-mail, a women's e-mail, or nothing. Which should it send, to whom, and what is the most a contact can cost before sending stops paying?
- **Evidence:** a 2008 test in which 64,000 US customers were split at random into three equal groups. Because the split was random, any gap in spend between the groups is caused by the e-mail, not by who received it.
- **Main number:** extra spend per customer in the two weeks after the e-mail. It is turned into profit using an assumed margin (section 6).
- **Rules:**
  - If the extra profit is reliably above zero, send to everyone except a holdout that keeps measuring it.
  - If it is positive but not reliably so: e-mail and push (no per-message cost) are still sent to everyone except a holdout, labelled "not proven"; a paid channel is not scaled, and a larger test is run.
  - If it is zero or negative, do not send.
  - Send to a subset only if it reliably earns more in total than the better of sending to everyone and sending to no one.
- **What carries over to an Indian app:** the method (break-even cost per contact = margin × incremental spend per customer, the holdout-sizing formula and the decision rules) and the customer-group definitions to test. No dollar figure, holdout size or group ranking carries over; each must come from the company's own test.
- **Not covered:** opt-outs, long-run effects and real margins (section 9).

Sections 4, 4b and 5, and the formulas in rules 1 and 2 (cᵢ*, P(π), the T2 split), hold the statistical detail and can be skipped.

## 1. Business question
A retailer's CRM team can send a men's e-mail, a women's e-mail, or nothing.
- Does either e-mail make money?
- If so, which version should it send, and to which customers?
- What is the most it could pay per contact and still profit?

At an Indian consumer app, the same send / target / don't-send decision comes up for SMS, WhatsApp and push. This project provides the method, centred on the **break-even cost per contact**: the most worth paying per message for a channel that produces the same lift as this e-mail.
- **It is not a forecast of SMS or push lift.** Each channel needs its own test.
- **Push** has no per-message price, so its cost is the opt-outs it causes (see "Missing guardrails" in section 6).
- **Coupons are out of scope.** A coupon is paid on every redeeming order, including orders that would have happened anyway, and the coupon itself changes the lift.

This project is Stage A (Hillstrom e-mail test). Stage B, a separate follow-up, applies the same break-even logic to X5 RetailHero, a randomised SMS campaign.

## 2. Data and design
- **Source:** Kevin Hillstrom's MineThatData E-Mail Analytics challenge (2008): 64,000 customers who bought in the previous 12 months.
- **Design:** customers were randomly assigned to *Men's e-mail*, *Women's e-mail* or *No e-mail*. Visits, conversions and spend were recorded for the **two weeks** after the e-mail.
- **Terms:** "arm" means the experiment group (data column `segment`). The attributes a–e in section 5 are called "customer groups", and their values "levels".
- **What is being measured:** the effect of being **sent** the e-mail (intention to treat). Opens and clicks are not recorded, so the effect of *reading* the e-mail cannot be estimated.
- **Unit of analysis:** the customer. There is no customer ID.
- **Licence:** none stated. The raw file is not redistributed (it is git-ignored); `README` explains how to download it. SHA-256 of the file used: `0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece`. `01_checks.py` and `02_effects.py` both stop if the input's SHA-256 differs from this value.
- **Pre-outcome checks (`01_checks.py`), all passed:**
  - Arm sizes are No e-mail 21,306, Men's 21,307, Women's 21,387. A sample-ratio-mismatch test gives χ² = 0.20, p = 0.90 (the stop rule is p < 0.001).
  - Pre-campaign covariates are balanced: the worst standardised mean difference is 0.014 (the threshold is 0.1).
  - 6,562 rows are exact duplicates. They are identical profiles, not errors: 99% share the common $29.99 single-purchase history. All rows are kept.
  - The source spells one location "Surburban". It is left as is.

## 3. Metrics
| Role | Metric | Why |
|---|---|---|
| **Primary** | **Spend per customer** in the 2 weeks after the e-mail, in $, counting customers who spent nothing as 0 | The decision is about money. Conversion alone ignores basket size. |
| Secondary | Visit rate; conversion rate | Shows where in the funnel the e-mail acts. Never drives a decision. |
| Descriptive only | Spend per converting customer | It conditions on conversion, which happens after the e-mail, so it is **not** a causal comparison. |
| Guardrails | None in the data (no unsubscribes, complaints or later purchases) | Handled in section 6 under "Missing guardrails". At a real company: opt-out rate, spam complaints, uninstalls (for push) and 8-week spend per customer, all tracked in the holdout. |

## 4. Comparisons and tests
- **Two primary comparisons:** Men's vs No e-mail, and Women's vs No e-mail. They use a **Holm correction at α = 0.05** across the two.
- **Secondary comparison:** Men's vs Women's. It is tested only as set out in rule 4, and is descriptive otherwise.
- **Spend estimate:** the difference in mean spend per customer, with a **95% percentile-bootstrap interval** from 10,000 resamples that **resample customers within each arm**, so arm sizes stay fixed. Per-level estimates resample within arm × level.
  - **Interval end-points** are order statistics of the 10,000 sorted resamples: lo(k) is the k-th smallest and hi(k) the k-th largest. The 95% interval is lo(250) to hi(250); Holm's first step uses lo(125).
  - **Test for a send decision** (the two primary comparisons, rules 1 and 2): p = 2 × (share of resampled values ≤ 0), capped at 1, with a floor of 2/10,000. This is the two-sided p in the one direction that can lead to a send. It equals the usual two-sided p whenever fewer than half the resamples are ≤ 0, and it makes each verdict change at most once as cost rises. So p < 0.05 exactly when lo(250) > 0, and p < 0.025 exactly when lo(125) > 0. Holm is applied to the pair of p-values.
  - **Rule 4's Men's vs Women's test** has no preferred direction: p = 2 × min(share ≤ 0, share ≥ 0), capped at 1, so p < 0.05 exactly when the 95% interval excludes 0.
  - A Welch t interval and a Welch p-value computed the same way (send decisions: 2 × the one-sided p for an increase, capped at 1; rule 4: two-sided) are reported alongside as a check only. If the Welch result would lead to a different Holm decision, that is reported, but the bootstrap decision stands.
  - Relative lift is reported with its own bootstrap interval, as a description only.
  - **Random numbers:** `numpy.random.default_rng`, one generator per step, so results do not depend on run order: full-sample bootstrap `[2027, 0]`; per-level bootstrap for customer groups a–e `[2027, k]`, k = 1–5 (T1 uses k = 2); T2 split `[2027, 6]`; half-B bootstrap `[2027, 7]`. In each step, for b = 1 … 10,000, cells are taken by arm (No, Men's, Women's) and, within arm, by level (section 5 table order); each cell draws `idx = rng.integers(0, n_cell, size=n_cell)` over its rows in file order. Every statistic in a step (both e-mails, relative lift, profit at every margin and cost, capped spend, Men's vs Women's, T1/T2 gains) uses the same resamples.
- **Visit and conversion estimates:** the difference in proportions with a Newcombe hybrid-score interval (method 10, no continuity correction), two-sided 95%, not adjusted for multiplicity. They explain the spend result and never drive a decision.

## 4b. Power
Computed from pooled data only, before any arm comparison. Pooled spend has mean $1.05 and SD $15.04; 99.1% of customers spent nothing, and 578 (0.90%) converted. All figures below assume about 21,300 customers per arm, two-sided thresholds and 80% power.
- **Spend:** the minimum detectable effect (MDE) is **$0.45 per customer** at α = 0.025 (Holm's first step) and $0.41 at α = 0.05. That is about 40% of the pooled mean.
- **Conversion:** the MDE is 0.26 percentage points (28% relative).
- **Visit:** the MDE is 0.96 percentage points (7% relative).
- **Single levels:** using each level's own pooled SD, the MDE at α = 0.05 ranges from $0.52 (women's-only buyers) to $1.76 (the "both categories" level; Multichannel $1.34). These two levels have only about 33–35 converting customers per arm (pooled converters ÷ 3: 104 and 98), so their intervals will be the widest. Like every level estimate (section 5), they are descriptive.
- **Interactions:** for the declared Wald test at α = 0.05 (1 df for customer type, 2 df for the others), using each level's own SD, one level's effect must differ from the others' (taken as equal) by about $0.82 (new vs existing) to $2.00 ("both" vs the other two category levels) to be detected. BH sets a per-test threshold between 0.10/15 ≈ 0.007 and 0.10, so a lone real interaction needs an even larger difference. That is larger than the plausible average effect. **A non-significant interaction means "no evidence of a difference", not "the same effect".**
- **No covariate adjustment:** the pooled R² of spend on pre-campaign covariates is 0.001, so adjusting for covariates would not narrow the intervals.
- **Sample size for a follow-up test:** n per arm = 2 × (z₁₋α/₂ + 0.84)² × 15.04² / δ². For example, detecting δ = $0.20 at α = 0.05 needs about 89,000 per arm.

## 5. Who to target: customer groups declared now
All five are pre-campaign attributes that a CRM tool can select on, so randomisation holds within each one.

| Customer group | Levels |
|---|---|
| a. Customer type | new (`newbie` = 1) vs existing |
| b. Past purchase category | men's only / women's only / both (from `mens`, `womens`) |
| c. Purchase channel | Web / Phone / Multichannel (from `channel`) |
| d. Recency | 1–3 / 4–6 / 7–12 months since last purchase |
| e. Past-year spend | under $100 / $100–350 / $350 and over (from `history_segment` 1 / 2–3 / 4–7) |

- **Effect within each level:** for each e-mail, compare that level's e-mail arm with the same level's no-e-mail arm, using the section 4 spend method.
  - Report unadjusted 95% intervals and **no p-values**. These 28 estimates (14 levels × 2 e-mails) are descriptive.
  - No level gets its own send verdict except through rule 2.
- **Does the effect differ across levels?**
  - **The test:** for each customer group and each comparison, fit an OLS regression of spend on arm × level, using only the two arms being compared. Run a joint Wald test of the interaction terms with HC1 robust standard errors, referred to the chi-square distribution (1 df for customer type, 2 df for the others).
  - **The family:** three comparisons (Men's vs No e-mail, Women's vs No e-mail, Men's vs Women's) × 5 customer groups = **15 heterogeneity tests**, controlled together with **Benjamini–Hochberg at q = 0.10**.
  - **How results are used:** they are a screen, not a recommendation. Any other cut is exploratory and labelled as such.
- **What Stage A does not include:** uplift models and Qini curves. Those are Stage B, on X5 RetailHero, a randomised **SMS** campaign. That stage tests the same break-even logic on a channel that charges per message.

## 6. Decision rule
Profit per contacted customer = (incremental spend × contribution margin) − cost per contact.

**Inputs.** These are assumptions, because the data has no costs or margins. They are editable cells in the workbook.
| Input | Base case | Sensitivity range |
|---|---|---|
| Contribution margin on incremental spend: what is left of each $ of order value after cost of goods, returns and cancellations, shipping and payment fees | 30% (illustrative assumption, not a figure from any company) | 10, 20, 30, 40, 50% |
| Cost per contact | $0.00 for e-mail. For a channel that charges per message, use its price (see section 1 for push and coupons) | $0.00, 0.01, 0.02, 0.05, 0.10, 0.20, 0.50 |

The data does not say whether spend is net of returns, so a fashion app should enter its own net-of-returns margin.

**Outputs:**
- **Incremental profit per 1,000 customers** for the recommended action (for "do not send", L's blanket send), with its unadjusted 95% interval: 1,000 × (margin × Δspend − cost) for a blanket send, P(π) for a targeted policy (rule 2).
- **Break-even cost per contact** (= incremental spend × margin) with its unadjusted 95% interval, for all customers and for each customer-group level, one column per e-mail. This is the memo's main table. Read it as: the most a channel could cost per contact for this group if it produced the same lift as this e-mail. For all customers, a paid channel at a given cost passes only through rule 1 (m × Δ̂ᵢ > c and c < cᵢ*, and not downgraded by the section 7 cap check), not through this interval. Level intervals are unadjusted and descriptive (section 5): they rank groups for the next test and are not a send verdict; level-specific sending goes only through rule 2.
- **A margin × cost grid** for each e-mail sent to everyone: profit per 1,000 customers, with rows for margins 10, 20, 30, 40 and 50% and columns for the seven listed costs. A cell is marked only where rule 1 passes at that margin and cost. `02_effects.py` computes the marks, and they are pasted into the workbook as values. An unadjusted 95% interval above zero is not by itself a pass. The section 7 cap check is made at the base case only. An e-mail it downgrades gets no marks, and its grid is headed "not proven: rests on a few large orders".

**How the rules fit together.** `02_effects.py` applies them in this order: (1) rule 1 on raw spend at the base case; (2) the section 7 cap check, after which an e-mail that fails its capped test no longer counts as passing rule 1; (3) rule 4, which fixes the lead e-mail L; (4) rule 2 (T1 and T2 against the comparator C, with their own cap check); (5) rule 3 for L, if L did not pass rule 1.
- **Lead e-mail (L):** if at least one e-mail passes rule 1, the e-mail rule 4 picks. If neither passes, the e-mail with the higher raw-spend profit point estimate at the base case.
- **Comparator (C):** send L to everyone if L's profit point estimate is > 0; otherwise send nothing (profit 0). L and C are fixed at the base case and are used for T1, T2, the other-cost table and the memo.

**Rules:**
1. **Blanket send.**
   - For each e-mail, test profit per contact (margin × Δspend − cost) against zero at the base case (30% margin, $0.00 cost). Use the section 4 send-decision p-value computed on the resampled profit, with Holm across the two e-mails. At $0.00 cost this is exactly the primary spend test.
   - An e-mail passes rule 1 if and only if its point estimate is positive and its Holm-adjusted p < 0.05, subject to the section 7 cap check.
   - **Other costs and margins:** report the verdict at every cost and margin in the output grid. At margin m and cost c, e-mail i passes if and only if it was not downgraded by the cap check, m × Δ̂ᵢ > c and c < cᵢ*, where cᵢ* = m × max(loᵢ(125), min(loᵢ(250), loⱼ(125))) is its break-even cost under Holm (j is the other e-mail; lo(k) as in section 4). The verdict therefore changes at most once as cost rises. "The cost at which it changes" is the lowest listed cost whose verdict differs from the $0.00 verdict ("none" if none does). Also report the point-estimate break-even m × Δ̂ᵢ, at or above which the point-estimate profit is ≤ 0.
   - The grid and "the cost at which it changes" use the rule-1 verdict only (pass / not pass). Rule 3 is applied at the base case only. The memo notes that an L labelled "send, not proven" at $0.00 would fall under rule 3's paid-channel branch ("run a test") at any positive cost, so that switch reflects the channel type, not the data.
2. **Targeted send.** Policies are compared on **profit per 1,000 customers in the base (contacted or not)**, never per 1,000 contacts.
   - **Value of a policy:** a policy π gives each level l of one customer group the arm π(l): Men's, Women's or none. P(π) = 1,000 × Σₗ wₗ × [margin × Δ(π(l), l) − cost × 1{π(l) ≠ none}]. Here Δ(e, l) is mean spend in e-mail e's arm minus the no-e-mail arm within level l, Δ(none, l) = 0, and wₗ is level l's share of the customers in the sample used (all 64,000 for T1; half B for T2), held fixed. C is valued the same way (π(l) = L for every l, or 0 if C sends nothing), so the gain P(π) − P(C) sums only over the levels where they differ. Intervals and p-values come from the section 4 bootstrap for that customer group (resampling within arm × level), with every Δ computed from the same resample.
   - **The comparison:** the verdict is the gain over C at the base case. At the 30% margin and each of the other six listed costs, π and C stay as chosen at the base case and only the cost changes. The gain (m × G − c × change in share contacted) and its unadjusted 95% interval are reported in a table and are not used to choose the headline. (At $0.00 cost, a targeted policy can beat C only if, for some level, C's choice is not the best option there: the other e-mail does better, C's e-mail lowers spend, or C sends nothing where an e-mail raises spend.)
   - **The two policies evaluated:**
     - **T1, matched e-mail (fixed now).** Customers who bought only men's get the Men's e-mail, those who bought only women's get the Women's e-mail, and "both" get what C gives them (L, or nothing if C sends nothing). Estimated on all the data.
     - **T2, data-chosen.** Customers are split at random, stratified by arm only. For each arm in the order No, Men's, Women's, that arm's rows in file order are reordered with `rng.permutation` (section 4 generator); the first ⌊n_arm / 2⌋ go to half A and the rest to half B.
       - Half A only chooses. Re-run the 15 heterogeneity tests (section 5 method) on half A and take the customer group of the test with the smallest raw (not BH-adjusted) p-value, whether or not any test is significant. Break ties by comparison (Men's vs No, Women's vs No, Men's vs Women's), then by group a–e. Give each level the e-mail with the higher half-A profit point estimate at the base case, or none if neither is positive. The policy is then fixed: it is evaluated as chosen at every cost, and if it wins it is deployed exactly as chosen.
       - Half B only estimates the fixed policy's gain over C. C comes from the full data, which is the only way half B touches a choice; because L was picked partly on half B, this tends to make T2's gain look smaller, not larger. If the policy equals C on every level, report "no targeting found" (gain 0, p = 1).
   - **The verdict:** recommend a targeted policy only if its gain over C is positive, its Holm-adjusted p < 0.05 across T1 and T2, and the same holds on capped spend (section 7). If both pass, recommend the one with the larger gain point estimate. Otherwise the headline is the blanket decision from rules 1, 3 and 4; a targeted policy with a positive but non-significant gain is named in the memo as the next test, not recommended.
3. **Inconclusive, or do not send.** This applies only to the blanket decision for L when L does not pass rule 1. It never applies to the other e-mail (which is never recommended alongside L), to T1/T2 or to single levels. It uses the raw-spend point estimate.
   - **If L's profit point estimate is positive** (Holm-adjusted p ≥ 0.05, or downgraded by the section 7 cap check):
     - for a channel with no per-contact cost (e-mail, push), send to everyone except the holdout below, labelled "not proven";
     - for a paid channel (SMS, WhatsApp), do not scale. Run a test sized with the section 4b formula at α = 0.05 and δ = cost per contact ÷ margin (the holdout's b below), read as H0: profit ≤ 0. This gives 80% power to show the channel profitable only if its true lift is at least twice break-even; the memo states this.
   - **If the point estimate is ≤ 0,** recommend "do not send" and keep no holdout.
4. **Which e-mail.**
   - If only one e-mail passes rule 1, it is L.
   - If both pass, test Men's vs Women's on profit per contact (section 4 two-sided bootstrap p, α = 0.05). This test runs only when both pass rule 1 (serial gatekeeping), so the family-wise error rate stays at 5%.
     - If it is significant, L is the better e-mail.
     - If not, say the two cannot be told apart, take the one with the higher point estimate as L, and name a head-to-head test as the next experiment.
   - If neither passes, L is the e-mail with the higher point estimate (see above), and no claim is made that it beats the other.
   - Sending both e-mails to the same customer was not tested and is not recommended.

**Holdout to keep (stated in the memo).** Every send, blanket or targeted, keeps a holdout; "do not send" keeps none.
- **Size:** set the holdout as a count of customers: n = (2.8 × SD of spend per customer / d)². This gives 80% power for a one-sided 2.5% test (2.8 = 1.96 + 0.84) and assumes the contacted group is much larger than the holdout. Let b = cost per contact ÷ margin, the break-even lift.
  - **Paid channel:** the read-out tests H0: lift ≤ b (profit ≤ 0), with power at a lift of 2b (profit equal to cost), so d = b. For example, $0.15 per contact at a 30% margin gives b = $0.50 and about 7,100 held-out customers.
  - **Free channel (e-mail, push):** b = 0, so the read-out tests H0: lift ≤ 0, with power at d = $0.25 per customer, fixed now. That is 24% of this file's mean spend of $1.05; a company uses 24% of its own mean. This is the memo's holdout: about 28,400 customers. A company that knows its opt-out rate r and the profit V lost per opt-out treats r × V as the cost per contact and uses the paid-channel line.
  - SD, b and d refer to the read-out window. With s sends in the window, b = s × cost per contact ÷ margin. This file has only two-week spend, so the memo's figure uses the two-week SD ($15.04); re-estimate it on the company's own 8-week data. If the contacted group n_c is not much larger than n, hold out n × n_c / (n_c − n) customers instead, which requires n_c > n. With N customers in total (holdout plus contacted), this needs N ≥ 4n: about 113,500 at n = 28,400. A smaller base cannot reach 80% power at this d, and the memo says so.
- **Duration:** keep each holdout for 8 weeks (four of the two-week outcome windows), so that opt-outs and purchases pulled forward from later weeks show up. Then draw a new one, so that no customer is held out for good.
- **Caveat:** the 8 weeks is a judgement call; lengthen it if the company's purchase cycle is longer.

**Missing guardrails.** For each e-mail's blanket send and for any recommended T1/T2, the memo reports the opt-out rate at which it stops paying: r* = base-case profit per contact ÷ V (for a targeted policy, profit per customer ÷ share contacted). It is given for the point estimate and both 95% interval end-points (an end-point ≤ 0 is shown as "none"), and is not reported when the point estimate is ≤ 0. V is the future profit lost when one customer opts out. V is a company input; the workbook shows V = $10, $25 and $50 as illustrations only.

## 7. Sensitivity checks and what would change my mind
**Declared sensitivity checks:**
- **Spend cap.** Cap each customer's spend at **$362.20** and rerun the section 4 method, Holm included, on the same resamples: for rule 1, for rule 4's Men's vs Women's test, and for the T1/T2 gains (same policies, same C). This is a sensitivity check, not the primary estimate.
  - $362.20 is the 95th percentile of spend among the 578 converting customers, pooled across all three arms. It was computed on 29 Dec 2026 before any arm comparison, and 28 orders lie above it.
  - The 99th percentile cannot be used because it equals the maximum, $499.00. The source appears top-coded: 12 orders are exactly $499.00, and the next highest is $482.31.
- **Margin.** Rule-1 verdicts and cᵢ* at margins 10, 20, 30, 40 and 50% × the seven listed costs (the output grid). At $0.00 cost the margin cannot change a verdict.

**What would change my mind:**
- If an e-mail passes rule 1 on raw spend but its capped comparison has a Holm-adjusted p ≥ 0.05, the result rests on a few large orders. That e-mail no longer counts as passing rule 1 (for rule 4 and for choosing L). If that e-mail is L, rule 3 is applied to it using the raw-spend point estimate, and the memo labels the result "not proven: rests on a few large orders"; for e-mail, everyone except the holdout is still sent L. If it is not L, it is simply not recommended.
- A T1/T2 that wins rule 2 on raw spend but fails it on capped spend is not recommended; it is named as the next test. If Men's vs Women's is significant on raw spend but not on capped spend, the memo says the two cannot be reliably told apart (L is unchanged).
- A targeted or group-by-version recommendation is made only through rule 2 (T1 or T2). A BH-significant interaction without a winning policy is reported as the next thing to test, not acted on.

## 8. Deliverables
| Deliverable | What it is |
|---|---|
| `01_checks.py` | Data quality and randomisation checks, with no outcomes (done) |
| `02_effects.py` | All estimates in sections 4–7, in the order set out in section 6. **The reference: if the workbook and the script disagree, the script wins.** |
| `requirements.txt` | Pinned package versions |
| `campaign_breakeven.xlsx` | Totals, pasted interval end-points and live break-even formulas (details below) |
| `MEMO.md` | One page for the CRM lead (details below) |
| `README.md` | A three-line summary, how to download the data and check its SHA-256, and how to rerun the scripts |

- **Software:** `requirements.txt` pins numpy==2.3.3, pandas==3.0.2, scipy==1.16.2 and statsmodels==0.14.5. The README states Python 3.12.7.
  - NumPy does not promise identical random streams across versions.
  - `02_effects.py` imports statsmodels submodules (e.g. `statsmodels.formula.api`), not `statsmodels.api`, which fails to import with pandas 3.0.2.
- **Workbook (`campaign_breakeven.xlsx`):**
  - **Exported totals:** by arm and customer-group level (customers, visitors, converters, total spend). There are no customer rows, so the raw data is not redistributed.
  - **Pasted as values:**
    - for each e-mail overall: the point estimate and lo(125), lo(250), hi(250) of the resampled Δspend, and whether the base-case cap check downgraded it;
    - for each e-mail and level: the point estimate, lo(250) and hi(250) only (levels get no verdict);
    - for T1 and T2: the spend-gain point estimate G with its lo(250) and hi(250), the base-case Holm-adjusted p and verdict, and the shares of customers contacted by the policy and by C;
    - the rule-1 grid marks.
  - **Live formulas:** margin m, cost c, break-even m × Δ̂, profit intervals m × end-point − c, policy gain m × G − c × (share contacted by the policy − share contacted by C), and each e-mail's rule-1 verdict at the edited inputs (not downgraded, m × Δ̂ᵢ > c and c < cᵢ*).
    - Live intervals are labelled "unadjusted".
    - Because profit is linear in margin and cost, these stay exact when the inputs are edited.
    - Capped and Welch results appear only in the script output.
- **Memo (`MEMO.md`), one page:**
  - **Line 1:** the verdict (send [e-mail] to everyone / send policy T1 or T2 / send [e-mail] to everyone, "not proven" / do not send).
  - **Line 2:** profit per 1,000 customers of the recommended action, with its 95% interval: 1,000 × (m × Δ̂ − c) for a blanket send, P(π) for T1 or T2, and L's blanket estimate for "do not send".
  - **Line 3:** the holdout count, its d and 8 weeks (section 6). For "do not send", give the section 4b test size at δ = d instead.
  - **Then:** the break-even table (one row per group: all customers plus the 14 levels; one column per e-mail), noting that an unadjusted 95% interval above zero is not by itself a pass.
  - **Then: attributed vs incremental revenue per 1,000 e-mailed customers.**
    - Attributed: 1,000 × mean spend in L's arm. This is what a dashboard that credits every purchase by an e-mailed customer would show. Last-click would need click data this file lacks, and would credit no more than this.
    - Incremental: 1,000 × (that arm's mean spend − the no-e-mail arm's mean spend), with its section 4 interval.

## 9. Limitations (stated up front)
- **Old, foreign setting.** A US retailer in 2008; Stage B (X5 RetailHero) is a Russian retailer. I found no public randomised CRM test from an Indian app.
  - The project shows a method and a decision template. Every dollar figure must be replaced by the company's own test.
  - Money stays in 2008 US dollars and is not converted to rupees, because a converted figure would look transferable when it is not.
- **Short window, single send.** Two weeks after one e-mail.
  - The two-week lift may overstate the long-run effect (purchases pulled forward from later weeks) or understate it (later purchases missed).
  - It is the effect of one e-mail, not of adding one more message to an existing schedule, which is the usual decision at an app and may be smaller. The holdout in section 6 is how a company would measure that.
- **No profit data.** Spend is revenue, not profit, and there are no costs or opt-outs. Margin and cost are assumptions until a company supplies real figures.
- **Top-coded spend.** 12 orders sit at exactly $499.00, so the largest baskets are understated.
- **Population.** Only customers active in the past 12 months, with no customer ID.
- **Prior analyses exist.** This dataset has been analysed publicly since 2008. Locking this plan fixes my own analysis choices before I compare arms; it does not claim the results are unknown.

## Change log
*(empty: nothing changed after results were seen)*
