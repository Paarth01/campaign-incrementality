"""Writes the data block of dashboard.html from outputs/results.json.

Usage:  python 04_dashboard.py
dashboard.html is both the template and the output: only the JSON inside its
<script id="data"> tag changes. The page recomputes everything else in the browser.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "outputs" / "results.json").read_text(encoding="utf-8"))
E = ["Mens", "Womens"]
GROUPS = {"a_customer_type": "Customer type", "b_category": "Category bought before",
          "c_channel": "Purchase channel", "d_recency": "Months since last purchase",
          "e_history": "Past-year spend"}
LEVELS = {"new": "New customers", "existing": "Existing customers", "mens_only": "Bought men's only",
          "womens_only": "Bought women's only", "both": "Bought both", "Web": "Web buyers",
          "Phone": "Phone buyers", "Multichannel": "Multichannel buyers", "1-3": "1–3 months ago",
          "4-6": "4–6 months ago", "7-12": "7–12 months ago", "<100": "Under $100",
          "100-350": "$100–350", "350+": "$350 and over"}
GETS = {"Mens": "the Men's e-mail", "Womens": "the Women's e-mail", "none": "no e-mail"}
ARM = {"No E-Mail": "No", "Mens E-Mail": "Mens", "Womens E-Mail": "Womens"}


def interval(d, keys=("point", "lo250", "hi250")):
    return {k: d[k] for k in keys}


t2 = R["T2"]
t2_def = ("No targeting found: the chosen policy equals C" if t2["no_targeting_found"] else
          GROUPS[t2["chosen_group"]] + ": " + "; ".join(f"{LEVELS[l].lower()} get {GETS[e]}" for l, e in t2["policy"].items())
          + " (chosen on half the data, tested on the other half)")
data = {
    "verdict": R["decision"]["verdict"],
    "lead": R["lead_email"],
    "comparatorSends": R["comparator_sends_L"],
    "planCommit": R["plan_commit"],
    "customers": R["n"],
    "spend": {e: {**interval(R["spend"][e], ("point", "lo125", "lo250", "hi250")),
                  "downgraded": R["rule1"][e]["downgraded_by_cap"], "holmP": R["rule1"][e]["holm_p"],
                  "pAtFloor": R["rule1"][e]["p"] <= 2 / 10_000 + 1e-12,  # p is a bound at the floor
                  "passes": R["rule1"][e]["passes"], "cappedHolmP": R["rule1"][e]["capped_holm_p"],
                  "cappedAtFloor": R["rule1"][e]["capped_p"] <= 2 / 10_000 + 1e-12,
                  "welchHolmP": R["rule1"][e]["welch_holm_p"], "welchDisagrees": R["rule1"][e]["welch_disagrees"]} for e in E},
    "noEmailMean": next(t["total_spend"] / t["customers"] for t in R["totals_by_arm"] if t["segment"] == "No E-Mail"),
    "rule4": {"tested": R["rule4"]["tested"], "p": R["rule4"].get("p"), "significant": R["rule4"].get("significant", False),
              "cappedP": R["rule4"].get("capped_p"), "welchDisagrees": R["rule4"].get("welch_disagrees")},
    "mensMinusWomens": interval(R["mens_minus_womens_spend"]),
    "dataSha256": R["data_sha256"],
    "armSizes": {ARM[a]: n for a, n in R["arm_sizes"].items()},
    "armTotals": {ARM[t["segment"]]: {"customers": t["customers"], "visitors": t["visitors"],
                                      "converters": t["converters"], "spend": t["total_spend"]} for t in R["totals_by_arm"]},
    "secondary": {m: {e: {k: R["secondary"][m][f"{e} vs No"][k] for k in ("diff", "lo", "hi")} for e in E}
                  for m in ("visit", "conversion")},
    "relativeLift": {e: interval(R["relative_lift"][e]) for e in E},
    "grid": {e: [{"m": float(mk), "cstar": row["c_star"], "be": row["point_breakeven"],
                  "cells": [{"c": c["cost"], "profit": c["profit_per_1000"], "passes": c["passes"]} for c in row["cells"]]}
                 for mk, row in sorted(R["grid"][e].items()) if mk[0].isdigit()] for e in E},
    "optout": {e: R["optout_breakeven"][e] for e in E},
    "levels": [{"group": GROUPS[g], "level": LEVELS[l], "share": v["share_of_customers"],
                **{e: interval(v[e]) for e in E},
                "counts": {ARM[t["segment"]]: {"customers": t["customers"], "converters": t["converters"]}
                           for t in R["totals_by_arm_level"][g] if t[g] == l}}
               for g in GROUPS for l, v in R["level_effects"][g].items()],
    "policies": [{"name": t, "definition": d,
                  "G": interval(R[t]["raw"], ("G_point", "G_lo250", "G_hi250")) if "G_point" in R[t]["raw"]
                  else {"G_point": 0.0, "G_lo250": 0.0, "G_hi250": 0.0},
                  "sharePolicy": R[t]["raw"].get("share_contacted_policy", 1.0 if R["comparator_sends_L"] else 0.0),
                  "shareC": R[t]["raw"].get("share_contacted_C", 1.0 if R["comparator_sends_L"] else 0.0),
                  "holmP": R[t]["raw"]["holm_p"], "wins": R[t]["wins"]}
                 for t, d in [("T1", "Each customer gets the e-mail for the category they bought before; "
                                     "\"both\" buyers get " + GETS[R["T1"]["policy"]["both"]]), ("T2", t2_def)]],
    "heterogeneity": {"tests": len(R["heterogeneity"]),
                      "minAdjusted": min(h["bh_adjusted"] for h in R["heterogeneity"]),
                      "anySignificant": any(h["bh_significant"] for h in R["heterogeneity"]),
                      "rows": [{"comparison": h["comparison"], "group": GROUPS[h["group"]], "adj": h["bh_adjusted"],
                                "sig": h["bh_significant"]} for h in R["heterogeneity"]]},
    "holdout": {k: R["holdout"][k] for k in ("n", "sd_pooled", "d", "weeks", "followup_n_per_arm", "N_needed")},
    "attribution": {"attributed": R["attributed_vs_incremental"]["attributed_per_1000"],
                    "incremental": R["attributed_vs_incremental"]["incremental_per_1000"]},
}
assert len(data["levels"]) == 14 and all(len(lv["counts"]) == 3 for lv in data["levels"])
assert len(data["grid"]["Mens"]) == 5 and all(len(r["cells"]) == 7 for e in E for r in data["grid"][e])
men = data["armTotals"]["Mens"]
assert abs(1000 * men["spend"] / men["customers"] - data["attribution"]["attributed"]) < 1e-6

page = HERE / "dashboard.html"
html = page.read_text(encoding="utf-8")
block = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html, k = re.subn(r'(<script id="data" type="application/json">).*?(</script>)',
                  lambda m: m.group(1) + block + m.group(2), html, flags=re.S)
assert k == 1, "data block not found in dashboard.html"
page.write_text(html, encoding="utf-8", newline="\n")
print("wrote the data block of dashboard.html")
