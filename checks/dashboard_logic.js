// Checks the decision logic inside dashboard.html against outputs/results.json (the script's numbers).
// Usage (from the repository folder; needs Node.js):  node checks/dashboard_logic.js
// It runs the page's own code, cut out between its section markers, so it tests what the browser runs.
const fs = require("fs");
const path = require("path");
const root = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(root, "dashboard.html"), "utf8");
const R = JSON.parse(fs.readFileSync(path.join(root, "outputs", "results.json"), "utf8"));
const dataTxt = html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const main = html.match(/<script id="data" type="application\/json">[\s\S]*?<\/script>\s*<script>\r?\n([\s\S]*?)<\/script>/)[1];  // the main script follows the data block
const cut = (a, b) => main.slice(main.indexOf(a), main.indexOf(b));
const F = new Function("dataTxt", "const D = JSON.parse(dataTxt);\n" + cut('const E = ["Mens"', "const NS =")
  + cut("const MINUS", "const $ =") + cut("const other", "const S =") + cut("// ---------- formatting", "// ---------- small DOM")
  + "\nreturn { D, usd, profit, rule1, stateOf, rStar, holdoutSize, holdout, testPerArm, policyGain, costPerContact, shareOfAttributed, vsCost };")(dataTxt);

let n = 0, bad = 0;
const ok = (cond, msg) => { n++; if (!cond) { bad++; console.log("FAIL", msg); } };
const close = (a, b) => Math.abs(a - b) <= 1e-9;
const E = ["Mens", "Womens"];

// the page's data block is the script's
E.forEach((e) => ["point", "lo125", "lo250", "hi250"].forEach((k) => ok(F.D.spend[e][k] === R.spend[e][k], `data ${e}.${k}`)));
// rule 1 at all 70 grid points, c*, the point break-even and profit, as 02_effects.py computed them
E.forEach((e) => Object.entries(R.grid[e]).filter(([m]) => /^\d/.test(m)).forEach(([mk, row]) => {
  const m = +mk;
  row.cells.forEach((c) => {
    ok(F.rule1(e, m, c.cost).pass === c.passes, `rule 1 ${e} m=${mk} c=${c.cost}`);
    ok(close(F.profit(R.spend[e].point, m, c.cost), c.profit_per_1000), `profit ${e} m=${mk} c=${c.cost}`);
    ok(F.stateOf(e, m, c.cost) === (c.passes ? "proven" : c.profit_per_1000 > 0 ? "unproven" : "loss"), `state ${e} m=${mk} c=${c.cost}`);
  });
  ok(close(F.rule1(e, m, 0).cstar, row.c_star), `c* ${e} m=${mk}`);
  ok(close(F.rule1(e, m, 0).be, row.point_breakeven), `break-even ${e} m=${mk}`);
}));
// opt-out break-even r* at V = 10, 25, 50
E.forEach((e) => Object.entries(R.optout_breakeven[e]).forEach(([vk, vals]) => {
  const got = F.rStar(e, 0.3, 0, +vk.slice(2));
  ["point", "lo250", "hi250"].forEach((k, i) => ok(vals[k] === "none" ? got[i] === "none" : close(got[i], vals[k]), `r* ${e} ${vk} ${k}`));
}));
// targeted-policy gains at 30% and every listed cost
["T1", "T2"].forEach((t, i) => (R[t].other_costs || []).forEach((oc) => {
  ["G_point", "G_lo250", "G_hi250"].forEach((k, j) =>
    ok(close(F.policyGain(F.D.policies[i], k, 0.3, oc.cost), oc[["gain_point", "lo250", "hi250"][j]]), `gain ${t} c=${oc.cost} ${k}`));
}));
// holdout and follow-up sizes (ANALYSIS_PLAN.md section 6 and 4b)
const free = F.holdoutSize(0.3, 0);
ok(close(free.n, R.holdout.n), "free-channel holdout n");
ok(F.holdout(4 * free.n - 1, free.n) === null && F.holdout(4 * free.n + 1, free.n) !== null, "base must be at least 4n");
const h = F.holdout(200000, free.n);
ok(close(h.held, free.n * h.mailed / (h.mailed - free.n)), "finite-base holdout = n * n_c / (n_c - n)");
ok(close(F.testPerArm(R.holdout.d), R.holdout.followup_n_per_arm), "follow-up test size per arm");
ok(Math.abs(F.holdoutSize(0.3, 0.15).n - 7100) < 50, "plan's paid-channel example: $0.15 at 30% gives about 7,100");
// opt-outs as a cost per contact (section 6: r × V) feed the paid-channel holdout line
const k4 = F.costPerContact(0, 4, 25);
ok(close(k4, 0.10), "4 opt-outs per 1,000 at V = $25 cost 10 cents per contact");
ok(F.costPerContact(0.05, null, 25) === 0.05 && F.costPerContact(0.05, 4, null) === 0.05, "no opt-out cost unless both r and V are set");
ok(Math.abs(F.holdout(200000, F.holdoutSize(0.3, k4).n).held - 17500) < 100, "holdout at 4 opt-outs per 1,000, V = $25, base 200,000 is about 17,500");
// incremental share of attributed revenue = lift / (1 + lift), so its interval maps from the relative-lift interval
const sh = F.shareOfAttributed(F.D.relativeLift.Mens), A = F.D.attribution;
ok(Math.abs(sh.point - A.incremental.point / A.attributed) < 1e-3, "share point = incremental / attributed");
ok(sh.lo > A.incremental.lo250 / A.attributed && sh.hi < A.incremental.hi250 / A.attributed, "share interval narrower than the fixed-denominator one");
const rl = F.D.relativeLift.Mens;
ok(close(sh.lo, rl.lo250 / (1 + rl.lo250)) && close(sh.hi, rl.hi250 / (1 + rl.hi250)) && sh.lo <= sh.point && sh.point <= sh.hi, "share = lift / (1 + lift) at each end");
// the descriptive status against a cost: clears, straddles or below (it never decides)
ok(F.vsCost(0.2, 0.3, 0.1) === "clears" && F.vsCost(0.01, 0.05, 0.1) === "below" && F.vsCost(0.05, 0.2, 0.1) === "straddles", "descriptive status vs cost");
// no "-$0" at any slider position
let negZero = 0;
for (let mi = 5; mi <= 60; mi++) for (let ci = 0; ci <= 100; ci++) E.forEach((e) => ["point", "lo250", "hi250"].forEach((k) => {
  if (F.usd(F.profit(R.spend[e][k], mi / 100, ci / 200)) === "\u2212$0") negZero++;
}));
ok(negZero === 0, `"-$0" shown at ${negZero} slider positions`);

console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
