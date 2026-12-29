"""Builds campaign_breakeven.xlsx from outputs/results.json, as set out in ANALYSIS_PLAN.md section 8.

Usage:  python 03_workbook.py
Pasted values come from 02_effects.py. Live formulas recompute break-even, profit, opt-out break-even and
rule-1 verdicts when the yellow inputs on the Summary sheet are edited. If the workbook and the script
disagree, the script wins. openpyxl stores formulas without values; Excel computes them on open.
"""
import json
import math
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.utils.indexed_list import IndexedList
from openpyxl.workbook.defined_name import DefinedName

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "outputs" / "results.json").read_text(encoding="utf-8"))
EMAILS = ["Mens", "Womens"]
EM = {"Mens": "Men's", "Womens": "Women's", "none": "no e-mail"}
ARMS = ["No E-Mail", "Mens E-Mail", "Womens E-Mail"]
MARGINS = [0.10, 0.20, 0.30, 0.40, 0.50]
COSTS = [0.00, 0.01, 0.02, 0.05, 0.10, 0.20, 0.50]
GROUP_NAMES = {"a_customer_type": "Customer type", "b_category": "Category bought before",
               "c_channel": "Purchase channel", "d_recency": "Months since last purchase",
               "e_history": "Past-year spend"}
LEVEL_LABEL = {"new": "New", "existing": "Existing", "mens_only": "Men's only", "womens_only": "Women's only",
               "both": "Both", "Web": "Web", "Phone": "Phone", "Multichannel": "Multichannel", "1-3": "1–3",
               "4-6": "4–6", "7-12": "7–12", "<100": "under $100", "100-350": "$100–350", "350+": "$350 or more"}
LEVELS = [(g, l) for g in GROUP_NAMES for l in R["level_effects"][g] if l != "share_of_customers"]
assert len(LEVELS) == 14

L, C_SENDS, VERDICT = R["lead_email"], R["comparator_sends_L"], R["decision"]["verdict"]
C_TEXT = f"send {EM[L]} e-mail to everyone" if C_SENDS else "send nothing"
WINNERS = [t for t in ("T1", "T2") if R[t]["wins"]]
CAVEAT = ("2008 US dollars from a US retailer: a method and decision template, not figures to transfer or convert "
          "to rupees. The 30% margin is illustrative.")

# ---------- styles (legend on the About sheet) ----------
A = "Arial"
FONTS = {"base": Font(name=A, size=10), "bold": Font(name=A, size=10, bold=True),
         "title": Font(name=A, size=13, bold=True), "head": Font(name=A, size=10, bold=True),
         "input": Font(name=A, size=10, color="0000FF"), "pasted": Font(name=A, size=10, color="0000FF"),
         "const": Font(name=A, size=10, color="0000FF"),  # fixed by the plan (grid margins, costs)
         "formula": Font(name=A, size=10), "link": Font(name=A, size=10, color="008000"),
         "note": Font(name=A, size=9, italic=True, color="595959")}
FILLS = {"input": PatternFill("solid", fgColor="FFFF00"), "pasted": PatternFill("solid", fgColor="EDEDED"),
         "head": PatternFill("solid", fgColor="D9E1F2")}
PASS_FILL = PatternFill("solid", start_color="C6EFCE", end_color="C6EFCE")  # conditional formats read bgColor
USD6, USD3, USD0 = "$0.000000;($0.000000)", '$0.000;($0.000);"-"', '$#,##0;($#,##0);"-"'
COST, COST_IN, PCT1, PCT2, P4, INT = "$0.00", "$0.00##", "0.0%", "0.00%", "0.0000", "#,##0"
LINK = re.compile(r"='[^']+'!\$?[A-Z]+\$?\d+|=(Margin|Cost)")  # pure link to another sheet


def put(ws, row, col, value, kind=None, fmt=None):
    """Write a cell. Formulas: green if a pure link to another sheet, black otherwise."""
    if kind is None:
        is_f = isinstance(value, str) and value.startswith("=")
        kind = ("link" if LINK.fullmatch(value) else "formula") if is_f else "base"
    c = ws.cell(row=row, column=col, value=value)
    c.font = FONTS[kind]
    if kind in FILLS:
        c.fill = FILLS[kind]
    if kind == "head":
        c.alignment = Alignment(wrap_text=True, vertical="top")
    if fmt:
        c.number_format = fmt
    return c


def note(ws, row, text, ncols):
    """A wrapped note merged across the table's width, with the row tall enough to show all of it."""
    put(ws, row, 1, text, "note").alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    width = sum(ws.column_dimensions[get_column_letter(j)].width for j in range(1, ncols + 1))
    ws.row_dimensions[row].height = 12 * math.ceil(len(text) / (width * 1.1)) + 3


def heads(ws, row, col, labels):
    """Wrapped header cells; the row is made tall enough for the longest label (openpyxl does not auto-fit)."""
    lines = 1
    for j, h in enumerate(labels):
        put(ws, row, col + j, h, "head")
        w = ws.column_dimensions[get_column_letter(col + j)].width
        lines = max(lines, math.ceil(len(str(h)) / max(w - 1, 1)))
    ws.row_dimensions[row].height = 13 * lines + 2


def align(ws, rng, **kw):
    for row in ws[rng]:
        for c in row:
            c.alignment = Alignment(**kw)


def widths(ws, w):
    for j, x in enumerate(w, start=1):
        ws.column_dimensions[get_column_letter(j)].width = x


def cell(row, col, sheet=None):
    a = f"${get_column_letter(col)}${row}"
    return f"'{sheet}'!{a}" if sheet else a


def yes_no(ref):
    return f'=IF({ref},"yes","no")'


wb = Workbook()
# Arial as the workbook default (Normal style and font 0), so blank cells and new entries are Arial too.
wb._fonts = IndexedList([Font(name=A, size=10)])
wb._named_styles["Normal"].font = Font(name=A, size=10)
names = ["Summary", "Break-even", "Grid", "Policies", "Totals", "From script", "About"]
wb.active.title = names[0]
for n in names[1:]:
    wb.create_sheet(n)
S, BE, GR, PO, TO, FS, AB = (wb[n] for n in names)
P = {}  # pasted value key -> absolute address on 'From script'

# ---------- From script: every pasted value (codes as in results.json) ----------
widths(FS, [44, 100, 34, 14, 14, 14, 16, 14, 14, 14])
put(FS, 1, 1, "Values pasted from 02_effects.py (outputs/results.json). Do not edit: rerun the scripts instead.", "title")
r = 3
meta = [("Data SHA-256 (hillstrom.csv)", R["data_sha256"], None), ("Plan commit (ANALYSIS_PLAN.md)", R["plan_commit"], None),
        ("Customers", R["n"], INT), ("Bootstrap resamples per estimate", 10_000, INT),
        ("Verdict at the base case (30% margin, $0.00 cost)", VERDICT, None),
        ("Lead e-mail L", L, None), ("Comparator C sends L to everyone", C_SENDS, None),
        ("Named as next tests (positive gain, not significant)", ", ".join(R["decision"]["next_tests"]) or "none", None)]
for k, v, f in meta:
    put(FS, r, 1, k)
    put(FS, r, 2, v, "pasted", f)
    P[k] = cell(r, 2, FS.title)
    r += 1

r += 1
put(FS, r, 1, "Δ spend per customer ($): e-mail arm minus no-e-mail arm, with end-points of the 10,000 resamples within arm", "bold")
r += 1
heads(FS, r, 1, ["E-mail", "Point", "lo(125)", "lo(250)", "hi(250)", "Downgraded by cap check"])
r += 1
for e in EMAILS:
    put(FS, r, 1, e)
    for j, k in enumerate(["point", "lo125", "lo250", "hi250"]):
        put(FS, r, 2 + j, R["spend"][e][k], "pasted", USD6)
        P[(e, k)] = cell(r, 2 + j, FS.title)
    put(FS, r, 6, R["rule1"][e]["downgraded_by_cap"], "pasted")
    P[(e, "dg")] = cell(r, 6, FS.title)
    r += 1

r += 1
put(FS, r, 1, "Level effects: Δ spend per customer ($) within each level, resampled within arm × level; descriptive, unadjusted, no verdict", "bold")
r += 1
heads(FS, r, 1, ["Group", "Level (code)", "Share of customers", "Mens point", "Mens lo(250)", "Mens hi(250)",
                 "Womens point", "Womens lo(250)", "Womens hi(250)"])
r += 1
for g, l in LEVELS:
    v = R["level_effects"][g][l]
    put(FS, r, 1, GROUP_NAMES[g])
    put(FS, r, 2, l)
    put(FS, r, 3, v["share_of_customers"], "pasted", PCT1)
    P[(g, l, "share")] = cell(r, 3, FS.title)
    for i, e in enumerate(EMAILS):
        for j, k in enumerate(["point", "lo250", "hi250"]):
            put(FS, r, 4 + 3 * i + j, v[e][k], "pasted", USD6)
            P[(g, l, e, k)] = cell(r, 4 + 3 * i + j, FS.title)
    r += 1

r += 1
put(FS, r, 1, "Targeted policies (rule 2): G = spend gain per customer over C, resampled within arm × level", "bold")
r += 1
heads(FS, r, 1, ["Policy", "Definition", "Estimated on", "G point", "G lo(250)", "G hi(250)",
                 "Holm-adjusted p (raw spend, base case)", "Wins rule 2", "Share contacted by policy", "Share contacted by C"])
r += 1
c_share = 1.0 if C_SENDS else 0.0
t1_def = ("Category bought before: Men's only → Men's e-mail; Women's only → Women's e-mail; Both → "
          + (f"{EM[L]} e-mail (L)" if C_SENDS else "no e-mail"))
t2 = R["T2"]
t2_def = ("no targeting found: the chosen policy equals C" if t2["no_targeting_found"] else
          f"{GROUP_NAMES[t2['chosen_group']]}: " + "; ".join(
              f"{LEVEL_LABEL[l]} → {EM[e]}" + (" e-mail" if e != "none" else "") for l, e in t2["policy"].items()))
DEFS = {"T1": (t1_def, "all 64,000 customers"), "T2": (t2_def, "half B (policy chosen on half A)")}
for t in ["T1", "T2"]:
    raw = R[t]["raw"]  # "no targeting found" carries only gain 0 and p 1
    put(FS, r, 1, t)
    put(FS, r, 2, DEFS[t][0], "pasted")
    put(FS, r, 3, DEFS[t][1], "pasted")
    for j, (k, f) in enumerate([("G_point", USD6), ("G_lo250", USD6), ("G_hi250", USD6), ("holm_p", P4)]):
        put(FS, r, 4 + j, raw.get(k, 0.0), "pasted", f)
        P[(t, k)] = cell(r, 4 + j, FS.title)
    put(FS, r, 8, R[t]["wins"], "pasted")
    P[(t, "wins")] = cell(r, 8, FS.title)
    for j, k in enumerate(["share_contacted_policy", "share_contacted_C"]):
        put(FS, r, 9 + j, raw.get(k, c_share), "pasted", PCT1)
        P[(t, k)] = cell(r, 9 + j, FS.title)
    P[(t, "def")], P[(t, "on")] = cell(r, 2, FS.title), cell(r, 3, FS.title)
    r += 1

r += 1
put(FS, r, 1, "Rule-1 grid marks, with the base-case cap check: PASS where rule 1 passes at that margin and cost", "bold")
r += 1
for e in EMAILS:
    heads(FS, r, 1, [f"{e}: margin \\ cost"] + [f"${c:.2f}" for c in COSTS] + ["First listed cost where the verdict changes"])
    r += 1
    for mi, m in enumerate(MARGINS):
        row = R["grid"][e][f"{m:.2f}"]
        put(FS, r, 1, m, "pasted", PCT1)
        for ci, c in enumerate(row["cells"]):
            assert abs(c["cost"] - COSTS[ci]) < 1e-12
            put(FS, r, 2 + ci, "PASS" if c["passes"] else "", "pasted")
            P[(e, "mark", mi, ci)] = cell(r, 2 + ci, FS.title)
        put(FS, r, 9, row["cost_at_which_verdict_changes"], "pasted", COST)
        P[(e, "changes", mi)] = cell(r, 9, FS.title)
        r += 1
    r += 1
if WINNERS:  # plan section 6: r* for a recommended T1/T2 (profit per customer ÷ share contacted)
    put(FS, r, 1, "Opt-out break-even r* for the recommended policy (base case)", "bold")
    r += 1
    for v, vals in R["optout_breakeven"][WINNERS[0]].items():
        put(FS, r, 1, f"{WINNERS[0]}, {v}")
        for j, k in enumerate(["point", "lo250", "hi250"]):
            put(FS, r, 2 + j, vals[k], "pasted", PCT2)
        r += 1

# ---------- Summary: inputs and live results ----------
widths(S, [90, 17, 17, 17, 17, 17, 17])
put(S, 1, 1, "Does the e-mail pay? Break-even workbook (Hillstrom e-mail test, Stage A)", "title")
note(S, 2, "A US retailer's 2008 test: 64,000 customers, spend over the 2 weeks after one e-mail. " + CAVEAT
     + " Sources, glossary and colour legend: About.", 7)
put(S, 4, 1, "Script verdict at the base case only (30% margin, $0.00 cost)", "bold")
put(S, 5, 1, "Verdict (fixed: at your inputs, read rule 1 in row 22)")
put(S, 5, 2, VERDICT.replace("Womens", "Women's").replace("Mens", "Men's"), "pasted")
put(S, 6, 1, "Lead e-mail L")
put(S, 6, 2, EM[L], "pasted")
hold = R["holdout"]
if hold["applies"]:
    # Plan section 6: n assumes far more are mailed; with n_c mailed, hold out n*n_c/(n_c - n). For a total base N,
    # n_c is the larger root of n_c^2 - N*n_c + N*n = 0, which needs N >= 4n.
    n_h, base = hold["n"], 200_000
    held = base - (base + math.sqrt(base * base - 4 * base * n_h)) / 2
    n_r = math.ceil(n_h / 100) * 100
    hold_text = (f"Every send keeps a holdout: about {n_r:,} customers not e-mailed for {hold['weeks']} weeks if far more "
                 f"are mailed (80% power to detect ${hold['d']:.2f} per customer, one-sided 2.5%). With n_c mailed, hold "
                 f"out n × n_c ÷ (n_c − n) with n = {n_h:,.0f} before rounding, e.g. about {round(held, -2):,.0f} of {base:,} in total "
                 f"({round(base - held, -2):,.0f} mailed). Below about "
                 f"{math.ceil(hold['N_needed'] / 100) * 100:,} customers in total, 80% power is out of reach. Sized on this "
                 f"file's 2-week spend SD (${hold['sd_pooled']:.2f}): re-estimate the SD and d (24% of mean spend) on your own "
                 "8-week, net-of-returns data. Post hoc: each held-out customer forgoes about "
                 f"{100 * 0.30 * R['spend'][L]['point']:.0f}¢ of profit per send (about ${round(n_r * 0.30 * R['spend'][L]['point'], -1):,.0f} "
                 f"for {n_r:,}; ${round(round(held, -2) * 0.30 * R['spend'][L]['point'], -2):,.0f} for the {round(held, -2):,.0f} in the "
                 f"{base:,} example), if each send lifts as this one did.")
else:
    hold_text = (f"Do not send keeps no holdout. A follow-up test needs about "
                 f"{math.ceil(hold['followup_n_per_arm'] / 100) * 100:,} customers per arm (δ = ${hold['d']:.2f}).")
note(S, 7, hold_text, 7)

put(S, 9, 1, "Inputs: edit the yellow cells", "bold")
put(S, 10, 1, "Contribution margin m on incremental spend")
put(S, 10, 2, 0.30, "input", PCT1)
put(S, 11, 1, "Cost per contact (message) c (2008 US $)")
put(S, 11, 2, 0.00, "input", COST_IN)
put(S, 12, 1, "Profit lost per opt-out V ($): three illustrative values")
for j, v in enumerate([10, 25, 50]):
    put(S, 12, 2 + j, v, "input", COST)
note(S, 13, "Margin: enter your own net-of-returns margin (what is left of each $ of order value after cost of goods, "
            "returns, shipping and payment fees). Cost: $0.00 for e-mail; for a paid channel, its price per message. "
            "V is a company input.", 7)
wb.defined_names["Margin"] = DefinedName("Margin", attr_text="Summary!$B$10")
wb.defined_names["Cost"] = DefinedName("Cost", attr_text="Summary!$B$11")

put(S, 15, 1, "Blanket send: each e-mail to everyone, live at your inputs", "bold")
heads(S, 15, 2, [EM[e] for e in EMAILS])
labels = {16: "Δ spend per customer, point (pasted)",
          17: "Break-even cost per contact if the point estimate is exactly right (best estimate, not tested): m × Δ",
          18: "  unadjusted 95% interval, low: m × lo(250)",
          19: "  unadjusted 95% interval, high: m × hi(250)",
          20: "Most you can pay per contact with profit proven: c* (Holm-corrected)",
          21: "Downgraded by the cap check (base case)",
          22: "Rule 1 at your inputs (PASS = profit proven)",
          23: "Profit per 1,000 customers, point: 1,000 × (m × Δ − c)",
          24: "  unadjusted 95% interval, low",
          25: "  unadjusted 95% interval, high"}
for rr, label in labels.items():
    put(S, rr, 1, label, "bold" if rr in (20, 22) else None)
for i, e in enumerate(EMAILS):
    col, o = 2 + i, EMAILS[1 - i]
    x = get_column_letter(col)
    put(S, 16, col, "=" + P[(e, "point")], fmt=USD3)
    put(S, 17, col, f"=Margin*{x}16", fmt=USD3)
    put(S, 18, col, f"=Margin*{P[(e, 'lo250')]}", fmt=USD3)
    put(S, 19, col, f"=Margin*{P[(e, 'hi250')]}", fmt=USD3)
    put(S, 20, col, f"=Margin*MAX({P[(e, 'lo125')]},MIN({P[(e, 'lo250')]},{P[(o, 'lo125')]}))", fmt=USD3)
    put(S, 21, col, yes_no(P[(e, "dg")]))
    put(S, 22, col, f'=IF(AND(NOT({P[(e, "dg")]}),Margin*{x}16>Cost,Cost<{x}20),"PASS","not passed")')
    put(S, 23, col, f"=1000*(Margin*{x}16-Cost)", fmt=USD0)
    put(S, 24, col, f"=1000*(Margin*{P[(e, 'lo250')]}-Cost)", fmt=USD0)
    put(S, 25, col, f"=1000*(Margin*{P[(e, 'hi250')]}-Cost)", fmt=USD0)
S.conditional_formatting.add("B22:C22", CellIsRule(operator="equal", formula=['"PASS"'], fill=PASS_FILL))
note(S, 26, "c* = m × max(lo(125), min(lo(250), the other e-mail's lo(125))). Rule 1 passes only if the e-mail was not "
            "downgraded, m × Δ > c and c < c*. A channel costing between c* and the point break-even might pay, but "
            "this test cannot show it. An unadjusted interval above zero is not by itself a pass.", 7)
r4 = R["rule4"]
passing = [e for e in EMAILS if R["rule1"][e]["passes"]]
if r4["tested"]:
    which = (f"The script's Men's-vs-Women's test (rule 4, p = {r4['p']:.3f}) makes {EM[L]} the lead e-mail." if r4["significant"]
             else f"Rule 4 cannot tell them apart (p = {r4['p']:.3f}); {EM[L]} has the higher point estimate, and a "
                  "head-to-head test is the next experiment.")
    note(S, 27, f"Both e-mails pass rule 1 at the base case. {which} Only L is sent; sending both e-mails to the "
                "same customer was not tested.", 7)
else:
    note(S, 27, f"{EM[L]} is the lead e-mail L ({'the only one passing rule 1' if passing else 'neither passes rule 1; higher point estimate'}). "
                "Only L is sent; sending both e-mails was not tested.", 7)

put(S, 29, 1, "Opt-out rate at which the send stops paying: r* = (m × Δ − c) ÷ V", "bold")
heads(S, 30, 1, ["V ($)", "Men's point", "Men's unadjusted low", "Men's unadjusted high",
                 "Women's point", "Women's unadjusted low", "Women's unadjusted high"])
for vi in range(3):
    rr = 31 + vi
    put(S, rr, 1, f"={get_column_letter(2 + vi)}12", fmt=COST)
    for i, e in enumerate(EMAILS):
        pt = f"(Margin*{P[(e, 'point')]}-Cost)"
        for j, k in enumerate(["point", "lo250", "hi250"]):
            end = f"(Margin*{P[(e, k)]}-Cost)"
            put(S, rr, 2 + 3 * i + j, f'=IF({pt}<=0,"not reported",IF({end}<=0,"none",'
                                      f'IF($A{rr}<=0,"enter V > 0",{end}/$A{rr})))', fmt=PCT2)
rec_note = ("For the recommended policy, the script's base-case r* is on From script." if WINNERS
            else "No targeted policy is recommended here, so no policy r* is shown.")
note(S, 34, "r* is the share of customers contacted in one send who would have to opt out to wipe out its profit. "
            '"none": profit at that interval end is ≤ 0. "not reported": the point estimate\'s profit is ≤ 0. ' + rec_note, 7)

put(S, 36, 1, f"Targeted policies vs C ({C_TEXT}), live at your inputs; details on Policies", "bold")
heads(S, 37, 1, ["Policy", "Profit gain per 1,000 customers, point", "unadjusted low", "unadjusted high",
                 "Holm p (raw spend, base case)", "Wins rule 2 (base case)"])
same_share = all(abs(R[t]["raw"].get("share_contacted_policy", c_share) - R[t]["raw"].get("share_contacted_C", c_share)) < 1e-9
                 for t in ("T1", "T2"))
cost_note = (" T1, T2 and C all contact every customer, so cost per contact cancels out of the gain; C itself may lose "
             "money at your cost (row 23)." if same_share else "")
note(S, 40, "A policy wins only with a positive gain and Holm p < 0.05 on raw and capped spend. A positive gain that is "
            "not significant names the next test; it is not a recommendation." + cost_note, 7)
S.freeze_panes = "A4"

# ---------- Policies ----------
widths(PO, [8, 66, 30, 15, 12, 12, 13, 13, 15, 12, 12, 13, 11])
put(PO, 1, 1, f"Targeted policies (rule 2) vs C = {C_TEXT}", "title")
note(PO, 2, "Profit gain per 1,000 customers in the base (contacted or not) = 1,000 × (m × G − c × (share contacted by "
            "the policy − share contacted by C)). Intervals are unadjusted 95%. Verdicts are the script's Holm test "
            "across T1 and T2 at the base case, on raw and capped spend. " + CAVEAT, 13)
heads(PO, 4, 1, ["Policy", "Definition", "Estimated on", "Spend gain G per customer ($, before margin): point",
                 "G unadjusted low", "G unadjusted high", "Share contacted: policy", "Share contacted: C",
                 "Profit gain per 1,000 customers at your inputs: point", "unadjusted low", "unadjusted high",
                 "Holm p (raw spend, base case)", "Wins rule 2"])
for i, t in enumerate(["T1", "T2"]):
    rr = 5 + i
    put(PO, rr, 1, t, "bold")
    put(PO, rr, 2, "=" + P[(t, "def")]).alignment = Alignment(wrap_text=True, vertical="top")
    PO.row_dimensions[rr].height = 28
    put(PO, rr, 3, "=" + P[(t, "on")])
    for j, k in enumerate(["G_point", "G_lo250", "G_hi250"]):
        put(PO, rr, 4 + j, "=" + P[(t, k)], fmt=USD3)
    put(PO, rr, 7, "=" + P[(t, "share_contacted_policy")], fmt=PCT1)
    put(PO, rr, 8, "=" + P[(t, "share_contacted_C")], fmt=PCT1)
    for j, gcol in enumerate("DEF"):
        put(PO, rr, 9 + j, f"=1000*(Margin*{gcol}{rr}-Cost*(G{rr}-H{rr}))", fmt=USD0)
    put(PO, rr, 12, "=" + P[(t, "holm_p")], fmt=P4)
    put(PO, rr, 13, yes_no(P[(t, "wins")]))
    put(S, 38 + i, 1, f"={cell(rr, 1, PO.title)}")
    for j in range(3):
        put(S, 38 + i, 2 + j, f"={cell(rr, 9 + j, PO.title)}", fmt=USD0)
    put(S, 38 + i, 5, f"={cell(rr, 12, PO.title)}", fmt=P4)
    put(S, 38 + i, 6, f"={cell(rr, 13, PO.title)}")

put(PO, 8, 1, "Other costs: profit gain per 1,000 customers at margin m (Summary) and each listed cost; the policy and C "
              "stay as chosen at the base case (unadjusted 95% interval)", "bold")
heads(PO, 9, 1, ["Policy", "Estimate"])
for ci, c in enumerate(COSTS):
    put(PO, 9, 3 + ci, c, "const", COST)
for i, t in enumerate(["T1", "T2"]):
    for j, (lab, gcol) in enumerate([("point", "D"), ("unadjusted low", "E"), ("unadjusted high", "F")]):
        rr = 10 + 3 * i + j
        put(PO, rr, 1, t, "bold")
        put(PO, rr, 2, lab)
        for ci in range(len(COSTS)):
            cc = get_column_letter(3 + ci)
            put(PO, rr, 3 + ci, f"=1000*(Margin*${gcol}${5 + i}-{cc}$9*($G${5 + i}-$H${5 + i}))", fmt=USD0)
if same_share:
    note(PO, 16, "The seven cost columns are equal because T1, T2 and C all contact every customer, so cost per "
                 "contact cancels out of the gain. C itself may lose money at a high cost (Summary row 23).", 13)

# ---------- Break-even table (memo's main table) ----------
widths(BE, [28, 16, 12, 13, 13, 13, 13, 13, 13])
put(BE, 1, 1, "Break-even cost per contact = m × Δ spend per customer (the memo's main table)", "title")
note(BE, 2, "Read: the most a channel could cost per contact for this group if it gave the same lift as this e-mail, "
            "if the estimate were exactly right. Intervals are unadjusted 95% and descriptive: an interval above zero is "
            "not by itself a pass. For all customers, the proven limit is c* (row 4). Levels rank groups for the next "
            "test; sending to a level goes only through rule 2. " + CAVEAT, 9)
put(BE, 3, 1, "Margin m (from Summary)")
put(BE, 3, 2, "=Margin", fmt=PCT1)
put(BE, 4, 1, "Proven maximum cost per contact, all customers (c*)", "bold")
put(BE, 4, 4, "='Summary'!$B$20", fmt=USD3)
put(BE, 4, 7, "='Summary'!$C$20", fmt=USD3)
heads(BE, 6, 1, ["Group", "Level", "Share of customers", "Men's: point", "Men's: unadjusted 95% low",
                 "Men's: unadjusted 95% high", "Women's: point", "Women's: unadjusted 95% low", "Women's: unadjusted 95% high"])
put(BE, 7, 1, "All customers", "bold")
put(BE, 7, 2, "all")
put(BE, 7, 3, 1.0, "const", PCT1)
for i, e in enumerate(EMAILS):
    for j, k in enumerate(["point", "lo250", "hi250"]):
        put(BE, 7, 4 + 3 * i + j, f"=Margin*{P[(e, k)]}", fmt=USD3)
for n, (g, l) in enumerate(LEVELS):
    rr = 8 + n
    put(BE, rr, 1, GROUP_NAMES[g])
    put(BE, rr, 2, LEVEL_LABEL[l])
    put(BE, rr, 3, "=" + P[(g, l, "share")], fmt=PCT1)
    for i, e in enumerate(EMAILS):
        for j, k in enumerate(["point", "lo250", "hi250"]):
            put(BE, rr, 4 + 3 * i + j, f"=Margin*{P[(g, l, e, k)]}", fmt=USD3)
BE.freeze_panes = "C7"

# ---------- Grid: margin x cost ----------
widths(GR, [22, 10, 10, 10, 10, 10, 10, 10, 15, 15, 18])
put(GR, 1, 1, "Margin × cost grid: profit per 1,000 customers ($) from sending each e-mail to everyone", "title")
note(GR, 2, "Profit = 1,000 × (m × Δ − c) at the plan's fixed margins and costs; this sheet does not follow the Summary "
            "inputs. Green = rule 1 passes there (the script's mark). A positive profit alone is not a pass. The cap "
            "check is made at the base case only. " + CAVEAT, 11)
r = 4
mismatch_ranges = []
for i, e in enumerate(EMAILS):
    o = EMAILS[1 - i]
    put(GR, r, 1, f"{EM[e]} e-mail to everyone", "bold")
    put(GR, r, 3, f'=IF({P[(e, "dg")]},"not proven: rests on a few large orders","")')
    hr = r + 1
    heads(GR, hr, 1, ["Margin m \\ cost c"] + [""] * len(COSTS)
          + ["Point break-even m × Δ ($ per contact)", "Holm break-even c* ($ per contact)",
             "First listed cost where the verdict changes (exact limit: c*)"])
    for ci, c in enumerate(COSTS):
        put(GR, hr, 2 + ci, c, "const", COST).fill = FILLS["head"]
    mark0 = hr + len(MARGINS) + 2  # first row of the marks block
    for mi, m in enumerate(MARGINS):
        rr = hr + 1 + mi
        put(GR, rr, 1, m, "const", PCT1)
        for ci in range(len(COSTS)):
            cc = get_column_letter(2 + ci)
            put(GR, rr, 2 + ci, f"=1000*($A{rr}*{P[(e, 'point')]}-{cc}${hr})", fmt=USD0)
        put(GR, rr, 9, f"=$A{rr}*{P[(e, 'point')]}", fmt=USD3)
        put(GR, rr, 10, f"=$A{rr}*MAX({P[(e, 'lo125')]},MIN({P[(e, 'lo250')]},{P[(o, 'lo125')]}))", fmt=USD3)
        put(GR, rr, 11, "=" + P[(e, "changes", mi)], fmt=COST)
    put(GR, mark0 - 1, 1, "Rule-1 marks pasted from 02_effects.py", "bold")
    chk0 = mark0 + len(MARGINS) + 1
    put(GR, chk0 - 1, 1, "Live check: the rule-1 formula at this margin and cost gives the script's mark (TRUE = agrees)", "bold")
    for mi in range(len(MARGINS)):
        rr, mr, kr = hr + 1 + mi, mark0 + mi, chk0 + mi
        put(GR, mr, 1, f"=$A{rr}", fmt=PCT1)
        put(GR, kr, 1, f"=$A{rr}", fmt=PCT1)
        for ci in range(len(COSTS)):
            cc = get_column_letter(2 + ci)
            mk = P[(e, "mark", mi, ci)]
            put(GR, mr, 2 + ci, f'=IF({mk}="PASS","PASS","")')  # an empty linked cell would show 0
            put(GR, kr, 2 + ci, f'=AND(NOT({P[(e, "dg")]}),$A{rr}*{P[(e, "point")]}>{cc}${hr},{cc}${hr}<$J{rr})'
                                f'=({cc}{mr}="PASS")')
    first, last = hr + 1, hr + len(MARGINS)
    GR.conditional_formatting.add(f"B{first}:H{last}", FormulaRule(formula=[f'B{mark0}="PASS"'], fill=PASS_FILL))
    mismatch_ranges.append(f"B{chk0}:H{chk0 + len(MARGINS) - 1}")
    r = chk0 + len(MARGINS) + 1
put(GR, r, 1, "Disagreements between the live rule-1 formula and the script's marks (should be 0)", "bold")
put(GR, r, 9, "=" + "+".join(f"COUNTIF({x},FALSE)" for x in mismatch_ranges), fmt=INT)

# ---------- Totals ----------
widths(TO, [28, 14, 15, 11, 11, 11, 14, 14, 16, 14])
put(TO, 1, 1, "Totals by arm and by arm × customer-group level (no customer rows: the raw data is not redistributed)", "title")
heads(TO, 3, 1, ["Arm", "Customers", "Visitors", "Converters", "Total spend ($)", "Mean spend per customer",
                 "Visit rate", "Conversion rate", "Δ mean spend vs No E-Mail", "Check vs pasted Δ"])
tot = {t["segment"]: t for t in R["totals_by_arm"]}
for i, a in enumerate(ARMS):
    rr = 4 + i
    t = tot[a]
    put(TO, rr, 1, a)
    for j, k in enumerate(["customers", "visitors", "converters"]):
        put(TO, rr, 2 + j, t[k], "pasted", INT)
    put(TO, rr, 5, t["total_spend"], "pasted", "$#,##0.00")
    put(TO, rr, 6, f"=E{rr}/B{rr}", fmt=USD3)
    put(TO, rr, 7, f"=C{rr}/B{rr}", fmt=PCT2)
    put(TO, rr, 8, f"=D{rr}/B{rr}", fmt=PCT2)
    if i:
        e = EMAILS[i - 1]
        put(TO, rr, 9, f"=F{rr}-$F$4", fmt=USD3)
        put(TO, rr, 10, f'=IF(ABS(I{rr}-{P[(e, "point")]})<1E-9,"OK","MISMATCH")')
heads(TO, 8, 1, ["Group", "Level", "Arm", "Customers", "Visitors", "Converters", "Total spend ($)",
                 "Mean spend per customer", "Δ vs No E-Mail in this level", "Check vs pasted Δ"])
rr = 9
for g, l in LEVELS:
    rows_g = {t["segment"]: t for t in R["totals_by_arm_level"][g] if t[g] == l}
    no_row = rr
    for i, a in enumerate(ARMS):
        t = rows_g[a]
        put(TO, rr, 1, GROUP_NAMES[g])
        put(TO, rr, 2, LEVEL_LABEL[l])
        put(TO, rr, 3, a)
        for j, k in enumerate(["customers", "visitors", "converters"]):
            put(TO, rr, 4 + j, t[k], "pasted", INT)
        put(TO, rr, 7, t["total_spend"], "pasted", "$#,##0.00")
        put(TO, rr, 8, f"=G{rr}/D{rr}", fmt=USD3)
        if i:
            e = EMAILS[i - 1]
            put(TO, rr, 9, f"=H{rr}-$H${no_row}", fmt=USD3)
            put(TO, rr, 10, f'=IF(ABS(I{rr}-{P[(g, l, e, "point")]})<1E-9,"OK","MISMATCH")')
        rr += 1
put(TO, rr + 1, 1, "Mismatches (should be 0)", "bold")
put(TO, rr + 1, 4, f'=COUNTIF(J4:J{rr},"MISMATCH")', fmt=INT)
TO.freeze_panes = "A4"

# ---------- About ----------
about = [
    ("About this workbook", "title"),
    ("", None),
    ("What it is", "bold"),
    ("Break-even and profit for the Hillstrom e-mail test (Stage A), built by 03_workbook.py from outputs/results.json, "
     "which 02_effects.py writes. It follows ANALYSIS_PLAN.md section 8. If the workbook and the script disagree, the script wins.", None),
    ("Start on Summary: edit the yellow inputs (margin, cost per contact, V). Break-even, profit, opt-out break-even, "
     "policy gains and rule-1 verdicts update live; the headline verdict is the script's at the base case.", None),
    ("", None),
    ("Sources", "bold"),
    ("Data: Kevin Hillstrom, MineThatData E-Mail Analytics and Data Mining Challenge (2008), "
     "http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv", None),
    (f"Data SHA-256: {R['data_sha256']}", None),
    (f"Analysis plan locked at commit {R['plan_commit']}, before any outcome was compared between arms (arm sizes and "
     "balance were checked first). The commit times are the author's own (self-attested).", None),
    ("Repository (plan, memo, scripts): https://github.com/Paarth01/campaign-incrementality. Live dashboard: https://paarth01.github.io/campaign-incrementality/dashboard.html", None),
    ("", None),
    ("Colour legend", "bold"),
    ("Yellow fill, blue text: an input you may edit (Summary only).", "input"),
    ("Grey fill, blue text: a value pasted from 02_effects.py. Do not edit; rerun the scripts instead.", "pasted"),
    ("Blue text, no fill: a constant fixed by ANALYSIS_PLAN.md (grid margins and costs). Do not edit.", "const"),
    ("Black text: a formula.", "formula"),
    ("Green text: a link to a value on another sheet.", "link"),
    ("Green background: rule 1 passes (Grid) or the live verdict is PASS (Summary).", "pass"),
    ("", None),
    ("Glossary", "bold"),
    ("Δ spend: mean spend per customer in the e-mail arm minus the no-e-mail arm, over 2 weeks, counting non-buyers as $0.", None),
    ("lo(k), hi(k): the k-th lowest and k-th highest of 10,000 resampled values of Δ (resampled within arm; within arm × "
     "level for level effects and T1/T2). lo(250) to hi(250) is the 95% interval; lo(125) is used by the Holm step.", None),
    ("Unadjusted: an interval with no correction for testing several things at once. It describes, it does not decide.", None),
    ("Holm: a correction because two e-mails are tested at once, so the chance of any false 'it pays' stays at 5%.", None),
    ("c*: the most a channel can cost per contact while profit is still proven (rule 1, with Holm).", None),
    ("Cap check: the test rerun with each customer's spend capped at $362.20 (the 95th percentile among buyers). An e-mail "
     "that fails it rests on a few large orders and is 'not proven'.", None),
    ("L: the lead e-mail. C: the comparator, sending L to everyone (or nothing if L's point profit is ≤ 0).", None),
    ("G: a targeted policy's spend gain per customer over C, before margin.", None),
    ("T1: each customer gets the e-mail for the category they bought before (fixed in advance). T2: a policy chosen on one "
     "random half of the data (half A) and measured on the other half (half B).", None),
    ("r*: the share of customers contacted in one send who would have to opt out to wipe out its profit, given V.", None),
    ("Rules 1-4: rule 1 blanket send; rule 2 targeted send; rule 3 not proven or do not send; rule 4 which e-mail. Rules "
     "and section numbers refer to ANALYSIS_PLAN.md in the repository (link above).", None),
    ("Stage B (ANALYSIS_PLAN.md: the same break-even logic on X5 RetailHero's randomised SMS campaign) is not in "
     "this repository.", None),
    ("Profit is linear in margin and cost, so the live values stay exact when the inputs are edited.", None),
    ("Capped-spend and Welch results appear only in the script output (results.json).", None),
    ("", None),
    ("Limitations", "bold"),
    ("A US retailer in 2008, one e-mail, a 2-week window: a method and a decision template, not figures to transfer. "
     "Dollars are not converted to rupees.", None),
    ("No profit data: spend is revenue. The margin and cost are assumptions until a company supplies its own.", None),
    ("Spend is top-coded at $499 (12 orders).", None),
    ("", None),
    ("Sheets", "bold"),
    ("Summary: inputs and live results.  Break-even: the memo's main table.  Grid: margin × cost profit and rule-1 marks.  "
     "Policies: T1 and T2.  Totals: by arm and arm × level.  From script: every pasted value.", None),
]
widths(AB, [130])
for i, (text, kind) in enumerate(about, start=1):
    c = put(AB, i, 1, text, "base" if kind in (None, "pass") else kind)
    if kind == "pass":
        c.fill = PASS_FILL
    c.alignment = Alignment(wrap_text=True, vertical="top")

align(S, "B16:C25", horizontal="right")
align(S, "B38:F39", horizontal="right")
align(S, "A31:A33", horizontal="left")
align(PO, "A5:M6", vertical="center")
align(PO, "B5:B6", vertical="center", wrap_text=True)
align(PO, "M5:M6", horizontal="right", vertical="center")
for row in GR.iter_rows(min_col=2, max_col=8):
    for c in row:
        if isinstance(c.value, str) and c.value.startswith("=") and ("PASS" in c.value):
            c.alignment = Alignment(horizontal="center")
for ws in wb.worksheets:
    ws.sheet_view.showGridLines = ws.title in ("From script", "Totals")
wb.calculation.fullCalcOnLoad = True
out = HERE / "campaign_breakeven.xlsx"
wb.save(out)
print(f"wrote {out.name}")
