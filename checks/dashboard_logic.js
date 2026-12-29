// Checks the decision logic inside dashboard.html against outputs/results.json (the script's numbers).
// Usage (from the repository folder; needs Node.js):  node checks/dashboard_logic.js
// It runs the page's own code, cut out between its section markers, so it tests what the browser runs.
const fs = require("fs");
const path = require("path");
const root = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(root, "dashboard.html"), "utf8");
const R = JSON.parse(fs.readFileSync(path.join(root, "outputs", "results.json"), "utf8"));
const dataTxt = html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const main = html.match(/<script>\r?\n([\s\S]*?)<\/script>/)[1];
const cut = (a, b) => main.slice(main.indexOf(a), main.indexOf(b));
const F = new Function("dataTxt", "const D = JSON.parse(dataTxt);\n" + cut('const E = ["Mens"', "const NS =")
  + cut("const MINUS", "const $ =") + cut("const other", "const S =") + cut("// ---------- formatting", "// ---------- small DOM")
  + "\nreturn { D, usd, profit, rule1, rStar, holdoutSize, holdout, testPerArm, policyGain };")(dataTxt);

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
  });
  ok(close(F.rule1(e, m, 0).cstar, row.c_star), `c* ${e} m=${mk}`);
  ok(close(F.rule1(e, m, 0).be, row.point_breakeven), `break-even ${e} m=${mk}`);
}));
// opt-out break-even r* at V = 10, 25, 50
E.forEach((e) => Object.entries(R.optout_breakeven[e]).forEach(([vk, vals]) => {
  const got = F.rStar(e, 0.3, 0, +vk.slice(2));
  ["point", "lo250", "hi250"].forEach((k, i) => ok(close(got[i], vals[k]), `r* ${e} ${vk} ${k}`));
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
// no "-$0" at any slider position
let negZero = 0;
for (let mi = 5; mi <= 60; mi++) for (let ci = 0; ci <= 100; ci++) E.forEach((e) => ["point", "lo250", "hi250"].forEach((k) => {
  if (F.usd(F.profit(R.spend[e][k], mi / 100, ci / 200)) === "\u2212$0") negZero++;
}));
ok(negZero === 0, `"-$0" shown at ${negZero} slider positions`);

console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
