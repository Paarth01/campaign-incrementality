"""Pre-outcome checks on the Hillstrom e-mail experiment: data quality and randomisation.

Usage:  python 01_checks.py data/raw/hillstrom.csv
Exits with status 1 if any check fails.
Deliberately does NOT compare outcomes between arms: run this before the analysis plan is locked.
"""
import hashlib
import math
import sys
from pathlib import Path

import pandas as pd

EXPECTED_SHA256 = "0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece"  # stated in ANALYSIS_PLAN.md
if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
    sys.exit(__doc__ + "\nThe data file is missing: see README.md, step 1.")
if hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() != EXPECTED_SHA256:
    sys.exit("Input file differs from the one ANALYSIS_PLAN.md was locked against (SHA-256 mismatch).")

df = pd.read_csv(sys.argv[1])
ARMS = ["No E-Mail", "Mens E-Mail", "Womens E-Mail"]
problems = []


def check(ok, msg):
    print(("OK   " if ok else "FAIL ") + msg)
    if not ok:
        problems.append(msg)


# ---------- data quality ----------
print(f"rows {len(df):,}, columns {list(df.columns)}")
check(df.isna().sum().sum() == 0, "no missing values")
# No customer id, so identical profiles look like duplicates. Almost all share the common $29.99
# single-purchase history; outside that value, duplicates must be rare.
rest = df[df.history != 29.99]
check(rest.duplicated().sum() < len(rest) * 0.001,
      f"exact duplicate rows: {df.duplicated().sum():,}, of which {rest.duplicated().sum()} outside history = $29.99 "
      "(identical profiles, not errors: all rows kept)")
check(set(df.segment) == set(ARMS), f"arms are exactly {ARMS}")
check(df.recency.between(1, 12).all(), "recency is 1-12 months")
check((df.history >= 0).all(), "history (past-year spend) is non-negative")
for c in ["mens", "womens", "newbie", "visit", "conversion"]:
    check(set(df[c].unique()) <= {0, 1}, f"{c} is 0/1")
check((df.spend >= 0).all(), "spend is non-negative")
# outcome logic only (no comparison between arms)
check(((df.conversion == 1) & (df.visit == 0)).sum() == 0, "every conversion also has a visit")
check(((df.spend > 0) & (df.conversion == 0)).sum() == 0, "every spend > 0 has a conversion")
check(((df.conversion == 1) & (df.spend == 0)).sum() == 0, "every conversion has spend > 0")
print("zip_code values:", df.zip_code.value_counts().to_dict(), "(note the 'Surburban' spelling in the source)")
print("channel values:", df.channel.value_counts().to_dict())
print("customers who bought neither men's nor women's last year:", int(((df.mens == 0) & (df.womens == 0)).sum()))

# history_segment label must agree with the history amount
bounds = df.history_segment.str.extract(r"\$([\d,]+)\s*-\s*\$([\d,]+)").replace(",", "", regex=True).astype(float)
plus = df.history_segment.str.contains(r"\+")
lo = bounds[0].fillna(df.history_segment.str.extract(r"\$([\d,]+)\s*\+")[0].str.replace(",", "").astype(float))
hi = bounds[1].fillna(float("inf"))
inside = (df.history >= lo - 0.01) & ((df.history <= hi + 0.01) | plus)
check(inside.mean() > 0.999, f"history_segment agrees with history for {inside.mean():.2%} of rows")

# ---------- randomisation ----------
counts = df.segment.value_counts().reindex(ARMS)
expected = len(df) / 3
chi2 = ((counts - expected) ** 2 / expected).sum()
p_srm = math.exp(-chi2 / 2)  # chi-square survival function for 2 degrees of freedom
print("arm sizes:", counts.to_dict())
check(p_srm > 0.001, f"no sample-ratio mismatch (chi2 = {chi2:.2f}, p = {p_srm:.3f}; stop if p < 0.001)")

X = pd.get_dummies(df[["recency", "history", "mens", "womens", "newbie", "zip_code", "channel"]], dtype=float)
ctrl = X[df.segment == "No E-Mail"]
worst = 0.0
for arm in ARMS[1:]:
    t = X[df.segment == arm]
    smd = (t.mean() - ctrl.mean()) / ((t.var() + ctrl.var()) / 2) ** 0.5
    worst = max(worst, smd.abs().max())
    print(f"  {arm}: largest |standardised mean difference| = {smd.abs().max():.3f} ({smd.abs().idxmax()})")
check(worst < 0.1, f"covariates balanced across arms (worst |SMD| = {worst:.3f}; threshold 0.1)")

print("\nAll checks passed." if not problems else f"\n{len(problems)} check(s) failed: {problems}")
sys.exit(1 if problems else 0)
