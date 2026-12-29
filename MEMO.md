# Memo: send the Men's e-mail to everyone, and keep a holdout

**To:** CRM lead · **Date:** 29 Dec 2026 · **Basis:** a randomised 2008 e-mail test of 64,000 customers at a US retailer (Hillstrom): it shows the method, not your app's numbers. Plan locked in git (`6b9a211`, self-attested) before any outcome was compared between arms. Effects are per customer sent the e-mail, opened or not; 95% bootstrap intervals, uncorrected unless stated.

1. **Verdict: send the Men's e-mail to everyone**, except a holdout.
2. **Extra profit: about $231 per 1,000 customers per send** (95% interval $147 to $319), from extra spend over 2 weeks, at an assumed 30% margin and $0 per message.
3. **Holdout: keep about 28,400 customers un-mailed for 8 weeks** if far more are mailed (80% power for a $0.25 lift per customer, one-sided 2.5%). With n_c mailed, hold out n × n_c ÷ (n_c − n), n = 28,361: e.g. 34,200 of 200,000 in total (165,800 mailed). Below about 113,500 customers in total, 80% power is out of reach. Post hoc: each held-out customer forgoes about 23¢ of profit per send ($6,560 for 28,400), if sends lift as this one did.

## What a channel can cost per message
Break-even = 30% margin × extra spend per customer: the most a message could cost if a channel matched this e-mail's lift. For all customers, **profit is proven only below 13.5¢ (Men's) or 5.3¢ (Women's)**, after correcting for two e-mails (Men's, tested first, faces a two-sided 97.5% bar, so its limit sits below its 14.7¢ low end; "proven" = passes this rule, not certainty); up to 23.1¢ and 12.7¢ it is unproven. For your own paid channel, don't convert these cents: it pays only if your own test shows a net-spend lift above price ÷ margin (the dashboard sizes the test: 80% power only at twice that lift). Push needs its own test; one more message on your schedule is what the holdout measures. Group rows are uncorrected (negative = spend may fall): use them to pick the next test, not to target.

| Customers | Share | Men's e-mail | Women's e-mail |
|---|---:|---|---|
| **All customers** | 100% | **23.1¢ (14.7¢ to 31.9¢)** | **12.7¢ (5.3¢ to 20.5¢)** |
| New customers | 50% | 28.8¢ (17.9¢ to 40.1¢) | 22.0¢ (12.0¢ to 32.0¢) |
| Existing customers | 50% | 17.3¢ (4.3¢ to 30.4¢) | 3.4¢ (−8.3¢ to 15.2¢) |
| Bought men's only | 45% | 20.5¢ (7.2¢ to 34.0¢) | 8.4¢ (−3.8¢ to 20.5¢) |
| Bought women's only | 45% | 18.5¢ (8.3¢ to 29.1¢) | 18.9¢ (9.0¢ to 29.2¢) |
| Bought both | 10% | 54.7¢ (15.9¢ to 96.2¢) | 4.9¢ (−25.3¢ to 34.2¢) |
| Web buyers | 44% | 25.5¢ (11.8¢ to 39.4¢) | 12.5¢ (0.8¢ to 24.1¢) |
| Phone buyers | 44% | 16.9¢ (4.9¢ to 29.4¢) | 7.0¢ (−3.7¢ to 17.6¢) |
| Multichannel buyers | 12% | 36.3¢ (12.7¢ to 62.0¢) | 34.7¢ (9.3¢ to 62.5¢) |
| Last bought 1–3 months ago | 35% | 31.4¢ (14.3¢ to 49.1¢) | 10.8¢ (−3.2¢ to 25.1¢) |
| Last bought 4–6 months ago | 22% | 14.7¢ (0.7¢ to 29.4¢) | 20.0¢ (3.5¢ to 36.9¢) |
| Last bought 7–12 months ago | 43% | 20.6¢ (9.1¢ to 32.4¢) | 10.6¢ (0.2¢ to 21.1¢) |
| Past-year spend under $100 | 36% | 16.1¢ (3.7¢ to 29.1¢) | 18.8¢ (6.2¢ to 32.3¢) |
| Past-year spend $100–350 | 41% | 18.9¢ (6.3¢ to 31.9¢) | 3.0¢ (−7.5¢ to 13.2¢) |
| Past-year spend $350+ | 23% | 42.0¢ (20.8¢ to 64.0¢) | 21.0¢ (2.5¢ to 40.4¢) |

## Attributed vs incremental revenue, per 1,000 customers sent the Men's e-mail
A dashboard crediting every purchase by an e-mailed customer shows **$1,423**. The e-mail caused an estimated **$770** ($490 to $1,062), so attribution shows roughly 1.8 times what the e-mail caused. Last-click (no click data here) would credit no more.

## Why, and what to watch
- **Both e-mails raise spend:** Men's by $0.77 per customer ($0.49 to $1.06), Women's by $0.42 ($0.18 to $0.68); corrected p ≤ 0.0004 and 0.0008. Both survive capping spend at $362.20, so neither rests on a few big orders.
- **Men's beats Women's, though the gap is uncertain:** $0.35 more spend per customer ($0.03 to $0.67; p = 0.031, 0.028 capped), about $0.10 more profit. Send one only: sending both was not tested.
- **Targeting was not shown to beat sending Men's to everyone.** Matching each customer's past category (T1; "both" get Men's) adds an estimated $2 profit per 1,000 (−$53 to +$58); Women's for under-$100 spenders, Men's for the rest (T2, chosen on one half, tested on the other) adds $5 (−$82 to +$94); corrected p = 1.0. Both are low-priority next tests (post hoc: 80% power only for gains of $90 to $140 per 1,000 at Holm's 2.5% step; a new 5% test needs 11 to 69 million per arm to confirm $2 to $5, or about 128,000 to detect $50). No difference between levels of a customer group survived correction for 15 checks (e.g. Women's, new vs existing: raw p = 0.018, corrected 0.27): weak evidence at most.
- **Opt-outs (not in the data):** a send stops paying once the opt-out rate among mailed customers exceeds r\* = profit per message ÷ V (V = profit lost per opt-out): at V = $25, 0.92% for Men's (0.59% to 1.27%) and 0.51% for Women's (0.21% to 0.82%).
- **At week 8:** compare mailed vs held-out spend net of returns (one-sided 2.5%): lift significant and opt-outs below r\*, keep sending; lift positive but not significant and opt-outs below r\*, keep sending as "not proven"; otherwise stop. Then redraw it.
- **Caveats:** past-12-month buyers; one e-mail, not one more on an existing schedule (may lift less); 2 weeks (may over- or understate the long run); the 30% margin is illustrative (use yours net of returns, cancellations and failed cash-on-delivery orders, in the workbook or [live dashboard](https://paarth01.github.io/campaign-incrementality/dashboard.html)). The holdout uses this file's 2-week SD ($15.04) and d = 24% of mean spend: re-estimate both on your own 8-week data (8 weeks is a judgement call).
