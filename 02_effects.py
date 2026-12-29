"""Estimates and decisions for the Hillstrom e-mail experiment, exactly as set out in ANALYSIS_PLAN.md.

Usage:  python 02_effects.py data/raw/hillstrom.csv
Writes outputs/results.json (every number, for the workbook) and outputs/report.md (readable summary).
Section numbers in comments refer to ANALYSIS_PLAN.md.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf  # not statsmodels.api: it fails to import with pandas 3.0.2 (section 8)
from scipy import stats

EXPECTED_SHA256 = "0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece"
if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
    sys.exit(__doc__ + "\nThe data file is missing: see README.md, step 1.")
if hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() != EXPECTED_SHA256:
    sys.exit("Input file differs from the one ANALYSIS_PLAN.md was locked against (SHA-256 mismatch).")

B = 10_000
CAP = 362.20                       # section 7
M0, C0 = 0.30, 0.00                # base case (section 6)
MARGINS = [0.10, 0.20, 0.30, 0.40, 0.50]
COSTS = [0.00, 0.01, 0.02, 0.05, 0.10, 0.20, 0.50]
D_FREE = 0.25                      # holdout power target for a free channel (section 6)
V_OPTOUT = [10, 25, 50]
NO, MEN, WOM = "No E-Mail", "Mens E-Mail", "Womens E-Mail"
ARMS = [NO, MEN, WOM]
EMAILS = {"Mens": MEN, "Womens": WOM}

df = pd.read_csv(sys.argv[1])
df["spend_cap"] = df.spend.clip(upper=CAP)
hs = df.history_segment.str[0].astype(int)
cat = np.where((df.mens == 1) & (df.womens == 1), "both", np.where(df.mens == 1, "mens_only", "womens_only"))
GROUPS = {  # section 5: name -> (level series, level order)
    "a_customer_type": (pd.Series(np.where(df.newbie == 1, "new", "existing")), ["new", "existing"]),
    "b_category": (pd.Series(cat), ["mens_only", "womens_only", "both"]),
    "c_channel": (df.channel, ["Web", "Phone", "Multichannel"]),
    "d_recency": (pd.Series(np.where(df.recency <= 3, "1-3", np.where(df.recency <= 6, "4-6", "7-12"))), ["1-3", "4-6", "7-12"]),
    "e_history": (pd.Series(np.where(hs == 1, "<100", np.where(hs <= 3, "100-350", "350+"))), ["<100", "100-350", "350+"]),
}
for g, (s, levels) in GROUPS.items():
    df[g] = s.values
    assert set(df[g]) == set(levels), g


# ---------- helpers ----------
def lo(x, k):  # k-th smallest of the resamples (section 4)
    return float(np.sort(x)[k - 1])


def hi(x, k):  # k-th largest
    return float(np.sort(x)[len(x) - k])


def p_send(x):  # section 4: one-direction two-sided p, cap 1, floor 2/B
    return float(min(1.0, max(2 / B, 2 * np.mean(x <= 0))))


def p_two(x):  # rule 4: no preferred direction
    return float(min(1.0, 2 * min(np.mean(x <= 0), np.mean(x >= 0))))


def holm(ps):
    order = np.argsort(ps)
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def bh(ps, q):
    n, order = len(ps), np.argsort(ps)
    adj = [0.0] * n
    running = 1.0
    for rank in range(n - 1, -1, -1):
        i = order[rank]
        running = min(running, ps[i] * n / (rank + 1))
        adj[i] = min(1.0, running)
    return adj, [a <= q for a in adj]


def bootstrap(data, cells, seed):
    """Section 4: for b in 1..B, cells in the given order, idx = rng.integers(0, n_cell, size=n_cell)."""
    rng = np.random.default_rng(seed)
    raw = [data.loc[m, "spend"].to_numpy() for m in cells.values()]
    cap = [data.loc[m, "spend_cap"].to_numpy() for m in cells.values()]
    out_raw, out_cap = np.empty((B, len(cells))), np.empty((B, len(cells)))
    for b in range(B):
        for j, (r, c) in enumerate(zip(raw, cap)):
            idx = rng.integers(0, len(r), size=len(r))
            out_raw[b, j], out_cap[b, j] = r[idx].mean(), c[idx].mean()
    keys = list(cells)
    return ({k: out_raw[:, j] for j, k in enumerate(keys)}, {k: out_cap[:, j] for j, k in enumerate(keys)})


def summary(x, point):
    return {"point": point, "lo125": lo(x, 125), "lo250": lo(x, 250), "hi250": hi(x, 250)}


def wilson(k, n, z=1.959964):
    p = k / n
    centre, half = (p + z * z / (2 * n)) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, centre - half, centre + half


def newcombe(k1, n1, k0, n0):  # method 10, no continuity correction
    p1, l1, u1 = wilson(k1, n1)
    p0, l0, u0 = wilson(k0, n0)
    d = p1 - p0
    return {"diff": d, "lo": d - math.sqrt((p1 - l1) ** 2 + (u0 - p0) ** 2), "hi": d + math.sqrt((u1 - p1) ** 2 + (p0 - l0) ** 2)}


def welch(a, b):
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se, d = math.sqrt(va + vb), a.mean() - b.mean()
    dof = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    t = d / se
    tq = stats.t.ppf(0.975, dof)
    return {"diff": d, "lo": d - tq * se, "hi": d + tq * se,
            "p_send": min(1.0, 2 * stats.t.sf(t, dof)), "p_two": 2 * stats.t.sf(abs(t), dof)}


def interaction_p(data, group, arm_a, arm_b):
    """Section 5: OLS spend ~ arm x level on two arms, joint Wald test of the interaction terms, HC1, chi-square."""
    sub = data[data.segment.isin([arm_a, arm_b])].copy()
    sub["arm"] = pd.Categorical(sub.segment, categories=[arm_b, arm_a])
    sub["level"] = pd.Categorical(sub[group], categories=GROUPS[group][1])
    fit = smf.ols("spend ~ arm * level", data=sub).fit(cov_type="HC1")
    names = list(fit.params.index)
    inter = [i for i, n in enumerate(names) if ":" in n]
    R = np.zeros((len(inter), len(names)))
    for row, i in enumerate(inter):
        R[row, i] = 1
    w = fit.wald_test(R, use_f=False, scalar=True)
    return float(w.pvalue), len(inter)


COMPARISONS = [("Mens vs No", MEN, NO), ("Womens vs No", WOM, NO), ("Mens vs Womens", MEN, WOM)]


def heterogeneity(data):
    rows = []
    for comp, a, b in COMPARISONS:
        for g in GROUPS:
            p, dof = interaction_p(data, g, a, b)
            rows.append({"comparison": comp, "group": g, "df": dof, "p": p})
    return rows


res = {"data_sha256": EXPECTED_SHA256, "plan_commit": "6b9a211", "n": len(df), "arm_sizes": df.segment.value_counts().reindex(ARMS).to_dict()}

# ---------- descriptive totals by arm (and by arm x level, for the workbook) ----------
def totals(data, by):
    t = data.groupby(by, observed=True).agg(customers=("spend", "size"), visitors=("visit", "sum"),
                                            converters=("conversion", "sum"), total_spend=("spend", "sum"))
    return t.reset_index().to_dict("records")


res["totals_by_arm"] = totals(df, ["segment"])
res["totals_by_arm_level"] = {g: totals(df, ["segment", g]) for g in GROUPS}
mean = df.groupby("segment").spend.mean()

# ---------- section 4: full-sample bootstrap [2027, 0] ----------
full_raw, full_cap = bootstrap(df, {a: df.segment == a for a in ARMS}, [2027, 0])
delta = {e: full_raw[a] - full_raw[NO] for e, a in EMAILS.items()}
delta_cap = {e: full_cap[a] - full_cap[NO] for e, a in EMAILS.items()}
dhat = {e: mean[a] - mean[NO] for e, a in EMAILS.items()}
dhat_cap = {e: df.loc[df.segment == a, "spend_cap"].mean() - df.loc[df.segment == NO, "spend_cap"].mean() for e, a in EMAILS.items()}
res["spend"] = {e: summary(delta[e], dhat[e]) for e in EMAILS}
res["relative_lift"] = {e: {"point": dhat[e] / mean[NO], "lo250": lo(delta[e] / full_raw[NO], 250),
                            "hi250": hi(delta[e] / full_raw[NO], 250)} for e in EMAILS}
res["mens_minus_womens_spend"] = summary(delta["Mens"] - delta["Womens"], dhat["Mens"] - dhat["Womens"])

# secondary metrics (descriptive)
res["secondary"] = {}
for metric in ["visit", "conversion"]:
    k = df.groupby("segment")[metric].sum()
    n = df.segment.value_counts()
    res["secondary"][metric] = {comp: newcombe(k[a], n[a], k[b], n[b]) for comp, a, b in COMPARISONS}

# ---------- rule 1 at the base case, with Holm ----------
def rule1_pvals(dlt, m, c):
    return {e: p_send(m * dlt[e] - c) for e in EMAILS}


p_raw = rule1_pvals(delta, M0, C0)
adj_raw = dict(zip(EMAILS, holm([p_raw[e] for e in EMAILS])))
pass_raw = {e: (M0 * dhat[e] - C0 > 0) and adj_raw[e] < 0.05 for e in EMAILS}
# Welch check (reported only)
welch_res = {e: welch(df.loc[df.segment == a, "spend"], df.loc[df.segment == NO, "spend"]) for e, a in EMAILS.items()}
adj_welch = dict(zip(EMAILS, holm([welch_res[e]["p_send"] for e in EMAILS])))
welch_pass = {e: dhat[e] > 0 and adj_welch[e] < 0.05 for e in EMAILS}

# ---------- section 7 cap check (base case) ----------
p_cap = rule1_pvals(delta_cap, M0, C0)
adj_cap = dict(zip(EMAILS, holm([p_cap[e] for e in EMAILS])))
downgraded = {e: pass_raw[e] and adj_cap[e] >= 0.05 for e in EMAILS}
passes = {e: pass_raw[e] and not downgraded[e] for e in EMAILS}
res["rule1"] = {e: {"profit_per_contact_point": M0 * dhat[e], "p": p_raw[e], "holm_p": adj_raw[e], "passes_raw": pass_raw[e],
                    "capped_point": dhat_cap[e], "capped_p": p_cap[e], "capped_holm_p": adj_cap[e],
                    "downgraded_by_cap": downgraded[e], "passes": passes[e],
                    "welch": welch_res[e], "welch_holm_p": adj_welch[e],
                    "welch_disagrees": welch_pass[e] != pass_raw[e]} for e in EMAILS}

# ---------- rule 4: lead e-mail L, comparator C ----------
pe = {e: M0 * dhat[e] for e in EMAILS}
rule4 = {"tested": False}
passing = [e for e in EMAILS if passes[e]]
if len(passing) == 1:
    L = passing[0]
elif len(passing) == 2:
    diff = M0 * (delta["Mens"] - delta["Womens"])
    p4, p4_cap = p_two(diff), p_two(M0 * (delta_cap["Mens"] - delta_cap["Womens"]))
    L = max(EMAILS, key=lambda e: pe[e])
    w4 = welch(df.loc[df.segment == MEN, "spend"], df.loc[df.segment == WOM, "spend"])  # section 4: two-sided check
    rule4 = {"tested": True, "p": p4, "significant": p4 < 0.05, "capped_p": p4_cap,
             "significant_but_not_capped": p4 < 0.05 and p4_cap >= 0.05,
             "welch": w4, "welch_disagrees": (w4["p_two"] < 0.05) != (p4 < 0.05)}
else:
    L = max(EMAILS, key=lambda e: pe[e])
C_sends = pe[L] > 0
res["lead_email"] = L
res["comparator_sends_L"] = C_sends
res["rule4"] = rule4

# ---------- rule 1 grid over margins x costs (cᵢ* formula, cross-checked against direct Holm) ----------
grid = {}
for e in EMAILS:
    j = [x for x in EMAILS if x != e][0]
    grid[e] = {}
    for m in MARGINS:
        cstar = m * max(lo(delta[e], 125), min(lo(delta[e], 250), lo(delta[j], 125)))
        row = []
        for c in COSTS:
            formula = (not downgraded[e]) and (m * dhat[e] > c) and (c < cstar)
            pv = rule1_pvals(delta, m, c)
            adj = dict(zip(EMAILS, holm([pv[x] for x in EMAILS])))
            direct = (not downgraded[e]) and (m * dhat[e] - c > 0) and adj[e] < 0.05
            assert formula == direct, (e, m, c)  # plan's closed form must match the direct Holm test
            row.append({"cost": c, "profit_per_1000": 1000 * (m * dhat[e] - c), "passes": formula})
        changes = next((r["cost"] for r in row if r["passes"] != row[0]["passes"]), "none")
        grid[e][f"{m:.2f}"] = {"c_star": cstar, "point_breakeven": m * dhat[e], "cells": row, "cost_at_which_verdict_changes": changes}
    if downgraded[e]:
        grid[e]["heading"] = "not proven: rests on a few large orders"
res["grid"] = grid

# ---------- section 5: per-level bootstraps [2027, k], descriptive level effects ----------
level_boot, level_effects = {}, {}
for k, (g, (_, levels)) in enumerate(GROUPS.items(), start=1):
    cells = {(a, l): (df.segment == a) & (df[g] == l) for a in ARMS for l in levels}
    br, bc = bootstrap(df, cells, [2027, k])
    level_boot[g] = (br, bc)
    level_effects[g] = {}
    for l in levels:
        base = df.loc[(df.segment == NO) & (df[g] == l), "spend"].mean()
        level_effects[g][l] = {e: summary(br[(a, l)] - br[(NO, l)], df.loc[(df.segment == a) & (df[g] == l), "spend"].mean() - base)
                               for e, a in EMAILS.items()}
        for e in EMAILS:
            del level_effects[g][l][e]["lo125"]  # section 8: levels get point, lo(250), hi(250) only, no verdict
        level_effects[g][l]["share_of_customers"] = float((df[g] == l).mean())
res["level_effects"] = level_effects  # descriptive: unadjusted 95% intervals, no p-values

# heterogeneity screen (full data)
het = heterogeneity(df)
adj_bh, rej_bh = bh([r["p"] for r in het], 0.10)
for r, a, rj in zip(het, adj_bh, rej_bh):
    r["bh_adjusted"], r["bh_significant"] = a, rj
res["heterogeneity"] = het

# ---------- rule 2: targeted policies ----------
def policy_gain(policy, comparator, levels, shares, boot, data_means, m, c):
    """P(π) − P(C) per 1,000 customers; returns (point, resampled array, spend-gain G point and resamples, contact shares)."""
    def arm_of(choice):
        return {"Mens": MEN, "Womens": WOM}.get(choice)
    G_pt, G_bs, contact_pi, contact_c = 0.0, np.zeros(B), 0.0, 0.0
    for l in levels:
        for choice, sign in [(policy[l], 1), (comparator[l], -1)]:
            a = arm_of(choice)
            if a is not None:
                G_pt += sign * shares[l] * (data_means[(a, l)] - data_means[(NO, l)])
                G_bs += sign * shares[l] * (boot[(a, l)] - boot[(NO, l)])
        contact_pi += shares[l] * (policy[l] != "none")
        contact_c += shares[l] * (comparator[l] != "none")
    gain = lambda g: 1000 * (m * g - c * (contact_pi - contact_c))  # noqa: E731
    return gain(G_pt), gain(G_bs), G_pt, G_bs, contact_pi, contact_c


def cell_means(data, g, col="spend"):
    return {(a, l): data.loc[(data.segment == a) & (data[g] == l), col].mean() for a in ARMS for l in GROUPS[g][1]}


def comparator_policy(levels):
    return {l: (L if C_sends else "none") for l in levels}


def policy_block(policy, comp, levels, shares, boot, means):
    """Gain over C and P(π) itself (= the policy against sending nothing), on the same resamples."""
    g_pt, g_bs, G_pt, G_bs, cp, cc = policy_gain(policy, comp, levels, shares, boot, means, M0, C0)
    v_pt, v_bs, *_ = policy_gain(policy, {l: "none" for l in levels}, levels, shares, boot, means, M0, C0)
    return {"gain_point": g_pt, "gain_lo250": lo(g_bs, 250), "gain_hi250": hi(g_bs, 250), "p": p_send(g_bs),
            "P_pi": {"point": v_pt, "lo250": lo(v_bs, 250), "hi250": hi(v_bs, 250)},
            "G_point": G_pt, "G_lo250": lo(G_bs, 250), "G_hi250": hi(G_bs, 250),
            "share_contacted_policy": cp, "share_contacted_C": cc, "_G_bs": G_bs}


# T1 (group b, full data, resamples [2027, 2])
gb = "b_category"
lv = GROUPS[gb][1]
t1_policy = {"mens_only": "Mens", "womens_only": "Womens", "both": (L if C_sends else "none")}
shares_full = {l: float((df[gb] == l).mean()) for l in lv}
t1 = {label: policy_block(t1_policy, comparator_policy(lv), lv, shares_full, level_boot[gb][boot_ix], cell_means(df, gb, col))
      for label, col, boot_ix in [("raw", "spend", 0), ("capped", "spend_cap", 1)]}
t1["policy"] = t1_policy

# T2: split [2027, 6], choose on half A, estimate on half B with resamples [2027, 7]
rng_split = np.random.default_rng([2027, 6])
half = np.empty(len(df), dtype=object)
for a in ARMS:
    rows = np.flatnonzero((df.segment == a).to_numpy())
    perm = rows[rng_split.permutation(len(rows))]
    cut = len(rows) // 2
    half[perm[:cut]], half[perm[cut:]] = "A", "B"
A, Bh = df[half == "A"], df[half == "B"]
het_a = heterogeneity(A)
order_comp = {c: i for i, (c, _, _) in enumerate(COMPARISONS)}
order_grp = {g: i for i, g in enumerate(GROUPS)}
best = min(het_a, key=lambda r: (r["p"], order_comp[r["comparison"]], order_grp[r["group"]]))
g2 = best["group"]
lv2 = GROUPS[g2][1]
ma = cell_means(A, g2)
t2_policy = {}
for l in lv2:
    prof = {e: M0 * (ma[(a, l)] - ma[(NO, l)]) for e, a in EMAILS.items()}
    top = max(prof, key=prof.get)
    t2_policy[l] = top if prof[top] > 0 else "none"
comp2 = comparator_policy(lv2)
t2 = {"chosen_group": g2, "chosen_test": best, "policy": t2_policy, "half_A_heterogeneity": het_a}
if t2_policy == comp2:
    t2.update({"no_targeting_found": True, "raw": {"gain_point": 0.0, "p": 1.0}, "capped": {"gain_point": 0.0, "p": 1.0}})
else:
    cells_b = {(a, l): (Bh.segment == a) & (Bh[g2] == l) for a in ARMS for l in lv2}
    bb_raw, bb_cap = bootstrap(Bh, cells_b, [2027, 7])
    shares_b = {l: float((Bh[g2] == l).mean()) for l in lv2}
    t2["no_targeting_found"] = False
    for label, col, boot in [("raw", "spend", bb_raw), ("capped", "spend_cap", bb_cap)]:
        t2[label] = policy_block(t2_policy, comp2, lv2, shares_b, boot, cell_means(Bh, g2, col))

for label in ["raw", "capped"]:
    adj = holm([t1[label]["p"], t2[label]["p"]])
    t1[label]["holm_p"], t2[label]["holm_p"] = adj
for t in (t1, t2):
    t["wins"] = all(t[label]["gain_point"] > 0 and t[label]["holm_p"] < 0.05 for label in ["raw", "capped"])
    t["wins_raw_only"] = (t["raw"]["gain_point"] > 0 and t["raw"]["holm_p"] < 0.05) and not t["wins"]

# other-cost table for T1/T2 at 30% margin (policies and C fixed)
for t in (t1, t2):
    if "_G_bs" in t["raw"]:
        Gb, Gp = t["raw"]["_G_bs"], t["raw"]["G_point"]
        dc = t["raw"]["share_contacted_policy"] - t["raw"]["share_contacted_C"]
        t["other_costs"] = [{"cost": c, "gain_point": 1000 * (M0 * Gp - c * dc),
                             "lo250": lo(1000 * (M0 * Gb - c * dc), 250), "hi250": hi(1000 * (M0 * Gb - c * dc), 250)} for c in COSTS]
    for label in ["raw", "capped"]:
        t[label].pop("_G_bs", None)
res["T1"], res["T2"] = t1, t2

# ---------- final decision (section 6 order: rule 1, cap check, rule 4, rule 2, rule 3) ----------
winners = [n for n, t in [("T1", t1), ("T2", t2)] if t["wins"]]
lead = res["spend"][L]
blanket_L = {k: 1000 * (M0 * lead[k] - C0) for k in ["point", "lo250", "hi250"]}
if winners:
    chosen = max(winners, key=lambda n: (t1 if n == "T1" else t2)["raw"]["gain_point"])
    t_ch = t1 if chosen == "T1" else t2
    verdict = f"send policy {chosen}"
    recommended = t_ch["raw"]["P_pi"]  # memo line 2: P(π) for T1 or T2
else:
    chosen = None
    recommended = blanket_L  # blanket send of L; for "do not send", L's blanket estimate
    if passes[L]:
        verdict = f"send {L} e-mail to everyone"
    elif pe[L] > 0:
        verdict = f"send {L} e-mail to everyone, \"not proven\"" + (": rests on a few large orders" if downgraded[L] else "")
    else:
        verdict = "do not send"
res["decision"] = {
    "verdict": verdict,
    "lead_email": L,
    "profit_per_1000_recommended": recommended,
    "profit_per_1000_customers_L": blanket_L,
    "next_tests": [n for n, t in [("T1", t1), ("T2", t2)] if (not t["wins"]) and t["raw"]["gain_point"] > 0],
}

# holdout (section 6) and opt-out break-even (missing guardrails)
sd = float(df.spend.std(ddof=1))
n_hold = (2.8 * sd / D_FREE) ** 2
res["holdout"] = {"sd_pooled": sd, "d": D_FREE, "n": n_hold, "N_needed": 4 * n_hold, "weeks": 8,
                  "applies": verdict != "do not send",
                  # memo line 3 for "do not send": section 4b test size at δ = d, α = 0.05
                  "followup_n_per_arm": 2 * (1.959964 + 0.84) ** 2 * sd ** 2 / D_FREE ** 2}


def r_star(profit_per_contact):  # missing guardrails: end-points <= 0 shown as "none"
    return {f"V={v}": {k: (x / v if x > 0 else "none") for k, x in profit_per_contact.items()} for v in V_OPTOUT}


res["optout_breakeven"] = {}
for e in EMAILS:
    s = res["spend"][e]
    if M0 * s["point"] - C0 > 0:
        res["optout_breakeven"][e] = r_star({k: M0 * s[k] - C0 for k in ["point", "lo250", "hi250"]})
if chosen and recommended["point"] > 0:  # targeted policy: profit per customer ÷ share contacted
    sc = t_ch["raw"]["share_contacted_policy"]
    res["optout_breakeven"][chosen] = r_star({k: x / 1000 / sc for k, x in recommended.items()})

# attributed vs incremental revenue per 1,000 e-mailed customers (lead e-mail)
res["attributed_vs_incremental"] = {"attributed_per_1000": 1000 * mean[EMAILS[L]],
                                    "incremental_per_1000": {k: 1000 * lead[k] for k in ["point", "lo250", "hi250"]}}

# break-even cost per contact table (base margin), all customers + 14 levels
be = {"all": {e: {k: M0 * res["spend"][e][k] for k in ["point", "lo250", "hi250"]} for e in EMAILS}}
for g, levels in level_effects.items():
    for l, v in levels.items():
        be[f"{g}:{l}"] = {e: {k: M0 * v[e][k] for k in ["point", "lo250", "hi250"]} for e in EMAILS}
res["breakeven_cost_per_contact"] = be

# ---------- write outputs ----------
out = Path(__file__).resolve().parent / "outputs"
out.mkdir(exist_ok=True)


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.bool_):
        return bool(o)
    return o


(out / "results.json").write_text(json.dumps(clean(res), indent=1), encoding="utf-8", newline="\n")  # same bytes on every OS

f = lambda x: f"{x:+.3f}"  # noqa: E731
lines = [
    "# Results (generated by 02_effects.py; follows ANALYSIS_PLAN.md)", "",
    f"**Verdict:** {verdict}", "",
    "| E-mail | Δ spend / customer | 95% CI | Holm p | Capped Holm p | Passes rule 1 |", "|---|---|---|---|---|---|",
    *[f"| {e} | ${res['spend'][e]['point']:.3f} | ${res['spend'][e]['lo250']:.3f} to ${res['spend'][e]['hi250']:.3f} | "
      + ("≤ " if p_raw[e] <= 2 / B else "") + f"{adj_raw[e]:.4f} | " + ("≤ " if p_cap[e] <= 2 / B else "")  # at the 2/B floor, p is a bound
      + f"{adj_cap[e]:.4f} | {passes[e]} |" for e in EMAILS],
    "", f"Lead e-mail L = {L}; comparator sends L to everyone: {C_sends}. Rule 4 tested: {rule4.get('tested')}"
    + (f" (p = {rule4['p']:.4f}; Welch check p = {rule4['welch']['p_two']:.4f}, disagrees: {rule4['welch_disagrees']})"
       if rule4.get("tested") else ""), "",
    f"Profit per 1,000 customers of the recommended action, 30% margin and $0 cost: ${recommended['point']:.0f} "
    f"(95% CI ${recommended['lo250']:.0f} to ${recommended['hi250']:.0f})", "",
    f"T1 gain over C per 1,000: {f(t1['raw']['gain_point'])} (Holm p {t1['raw']['holm_p']:.4f}); wins: {t1['wins']}",
    f"T2 ({t2['chosen_group']}, policy {t2['policy']}) gain: {f(t2['raw']['gain_point'])} (Holm p {t2['raw']['holm_p']:.4f}); wins: {t2['wins']}",
    "", "Heterogeneity screen (BH q = 0.10): " + (", ".join(f"{r['comparison']} × {r['group']} (adj {r['bh_adjusted']:.3f})"
                                                       for r in het if r["bh_significant"]) or "nothing significant"),
    "", (f"Holdout: about {math.ceil(n_hold / 100) * 100:,} customers un-mailed for 8 weeks if far more are mailed "
         f"(d = ${D_FREE}, 80% power, one-sided 2.5%, sized on this file's 2-week spend SD); with n_c mailed, hold out "
         f"n × n_c ÷ (n_c − n), n = {n_hold:,.0f}; below about {math.ceil(4 * n_hold / 100) * 100:,} customers in total, "  # N >= 4n is a floor
         "80% power is out of reach" if verdict != "do not send" else
         f"Follow-up test: about {math.ceil(res['holdout']['followup_n_per_arm'] / 100) * 100:,} customers per arm (δ = ${D_FREE})"),
]
sec, arm_tot = res["secondary"], {t["segment"]: t for t in res["totals_by_arm"]}
ci = lambda d: f"{100 * d['diff']:+.2f} pts ({100 * d['lo']:+.2f} to {100 * d['hi']:+.2f})"  # noqa: E731
lines += [
    "", "## Secondary and descriptive (no decision rests on these; ANALYSIS_PLAN.md sections 3-4)", "",
    "| Comparison | Visit rate difference (95%, Newcombe) | Conversion difference (95%, Newcombe) |", "|---|---|---|",
    *[f"| {comp} | {ci(sec['visit'][comp])} | {ci(sec['conversion'][comp])} |" for comp, _, _ in COMPARISONS], "",
    *[f"- Relative lift in spend, {e}: {100 * res['relative_lift'][e]['point']:+.0f}% "
      f"(95% {100 * res['relative_lift'][e]['lo250']:+.0f}% to {100 * res['relative_lift'][e]['hi250']:+.0f}%)" for e in EMAILS],
    *[f"- Welch check of rule 1, {e}: Holm p {res['rule1'][e]['welch_holm_p']:.2g}; disagrees with the bootstrap: "
      f"{res['rule1'][e]['welch_disagrees']}" for e in EMAILS],
    "- Spend per converting customer (conditions on conversion, so not causal): "
    + "; ".join(f"{a} ${arm_tot[a]['total_spend'] / arm_tot[a]['converters']:.2f}" for a in ARMS),
]
(out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252, which has no "Δ"
print("\n".join(lines))
