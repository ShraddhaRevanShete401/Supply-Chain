"""Independent audit of every headline number quoted in the IEEE report.

Each check recomputes the value from raw data, saved models or per-replication result files (not from the
paper's generated macros) and compares it with the value printed in the report. A second block checks that the
macros in documentation/final_report/tables/numbers.tex agree with the recomputed values.
Writes experiments/REPORT_NUMBER_AUDIT.md.   Run: python -m ml.experiments.audit_report_numbers
"""
from __future__ import annotations

import json
import re
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from ml.common.config import EXPDATA, EXPERIMENTS, MODELS, PROC, ROOT, SYN, TEST_START
from ml.common.tracking import ece

rows = []


def chk(claim, reported, computed, tol=0.0, fmt="{}"):
    ok = abs(float(reported) - float(computed)) <= tol + 1e-12
    rows.append((claim, fmt.format(reported), fmt.format(computed) if not isinstance(computed, str) else computed, ok))


def main():
    sup = pd.read_csv(SYN / "suppliers.csv")
    rel = pd.read_csv(SYN / "supplier_relationships.csv")
    dis = pd.read_csv(SYN / "disruptions.csv")
    chk("Suppliers", 500, len(sup))
    for t, n in [(1, 120), (2, 200), (3, 180)]:
        chk(f"Tier-{t} suppliers", n, int((sup.tier == t).sum()))
    chk("Supplier links (total)", 1500, len(rel))
    chk("Observed links", 461, int((rel.visibility == "observed").sum()))
    chk("Hidden links", 1039, int((rel.visibility != "observed").sum()))
    chk("Hidden-link share (%)", 69, 100 * (rel.visibility != "observed").mean(), tol=0.5, fmt="{:.1f}")
    chk("Graph nodes = suppliers + manufacturer", 501, len(set(rel.supplier_id) | set(rel.buyer_id) | set(sup.supplier_id)))
    chk("Disruptions 2024-2025", 1048, len(dis))
    chk("Qualifying disruptions", 782, int(dis.is_qualifying.sum()))

    snap = pd.read_csv(EXPDATA / "exp1_supplier_snapshots.csv", parse_dates=["snapshot_ts"])
    te = snap[snap.snapshot_ts >= TEST_START]
    y = te.disruption_next_30_days.values
    chk("E1 test supplier-months", 3000, len(te))
    chk("E1 test positives", 223, int(y.sum()))
    chk("E1 test prevalence (%)", 7.4, 100 * y.mean(), tol=0.05, fmt="{:.2f}")
    p = {}
    for name, f in [("LR", "exp1_logistic_regression"), ("XGB", "exp1_xgboost"), ("DT", "exp1_decision_tree")]:
        b = joblib.load(MODELS / f"{f}.joblib")
        raw = b["model"].predict_proba(te[b["features"]])[:, 1]
        p[name] = (raw, b["calibrator"].predict(raw))
    chk("LR ROC-AUC", 0.666, roc_auc_score(y, p["LR"][1]), tol=0.0005, fmt="{:.3f}")
    chk("LR PR-AUC", 0.150, average_precision_score(y, p["LR"][1]), tol=0.0005, fmt="{:.3f}")
    chk("XGBoost ROC-AUC", 0.626, roc_auc_score(y, p["XGB"][1]), tol=0.0005, fmt="{:.3f}")
    chk("XGBoost PR-AUC", 0.122, average_precision_score(y, p["XGB"][1]), tol=0.0005, fmt="{:.3f}")
    chk("XGBoost ECE raw", 0.020, ece(y, p["XGB"][0]), tol=0.0005, fmt="{:.4f}")
    chk("XGBoost ECE Platt", 0.010, ece(y, p["XGB"][1]), tol=0.0005, fmt="{:.4f}")
    chk("Decision tree ECE raw", 0.037, ece(y, p["DT"][0]), tol=0.0005, fmt="{:.4f}")
    chk("Decision tree ECE Platt", 0.011, ece(y, p["DT"][1]), tol=0.0005, fmt="{:.4f}")

    cand = pd.read_csv(EXPERIMENTS / "exp2a_link_prediction" / "candidate_links.csv")
    chk("A2 candidate pairs", 8863, len(cand))
    chk("A2 hidden links among candidates", 1039, int(cand.ground_truth_hidden_edge.sum()))
    chk("A2 base rate", 0.117, cand.ground_truth_hidden_edge.mean(), tol=0.0005, fmt="{:.3f}")
    a2 = json.loads((EXPERIMENTS / "exp2a_link_prediction" / "run.json").read_text())["A2_results"]["MLP"]
    chk("A2 MLP AP, 5-seed mean (run log)", 0.227, a2["ap"], tol=0.0005, fmt="{:.3f}")
    chk("A2 MLP P@100, 5-seed mean (run log)", 0.32, a2["P@100"], tol=0.005, fmt="{:.2f}")
    chk("A2 seed-0 list used downstream: AP (recomputed)", 0.220, average_precision_score(cand.ground_truth_hidden_edge, cand.score), tol=0.0005, fmt="{:.3f}")
    top = cand.sort_values("score", ascending=False)
    chk("A2 seed-0 list used downstream: P@100 (recomputed)", 0.29, top.ground_truth_hidden_edge.head(100).mean(), tol=0.005, fmt="{:.2f}")

    ex = json.loads((EXPERIMENTS / "exp1_supplier_disruption" / "run.json").read_text())["exposure_summary"]
    for t, v in [("2", 2.1), ("3", 10.8)]:
        chk(f"Tier-{t} exposure understatement (x)", v, ex["true_graph_mean_by_tier"][t] / ex["observed_graph_mean_by_tier"][t], tol=0.05, fmt="{:.2f}")

    reps = pd.read_csv(EXPERIMENTS / "exp4_5_scenarios" / "scenario_replications.csv")
    chk("Replications per scenario", 500, int(reps.groupby(["severity", "policy"]).size().min()))
    sv = reps[reps.severity == "Severe"].pivot(index="replication", columns="policy", values="financial_impact_inr")
    for pol, v in [("A: No intervention", 4.72), ("B: Rule-based", 3.98), ("C: Optimisation", 1.16)]:
        chk(f"Severe impact, {pol[0]} (INR crore)", v, sv[pol].mean() / 1e7, tol=0.005, fmt="{:.3f}")
    d = sv["A: No intervention"] - sv["C: Optimisation"]
    chk("Severe saving C over A (INR crore)", 3.56, d.mean() / 1e7, tol=0.005, fmt="{:.3f}")
    chk("Severe saving C over B (INR crore)", 2.82, (sv["B: Rule-based"] - sv["C: Optimisation"]).mean() / 1e7, tol=0.005, fmt="{:.3f}")
    chk("Severe reduction C vs A (%)", 75, 100 * (1 - sv["C: Optimisation"].mean() / sv["A: No intervention"].mean()), tol=0.5, fmt="{:.1f}")
    md = reps[reps.severity == "Moderate"].pivot(index="replication", columns="policy", values="financial_impact_inr")
    dm = md["A: No intervention"] - md["C: Optimisation"]
    chk("Moderate mean saving C over A (L)", 16.7, dm.mean() / 1e5, tol=0.05, fmt="{:.2f}")
    chk("Moderate median saving C over A (L)", -11.8, dm.median() / 1e5, tol=0.05, fmt="{:.2f}")
    mi = reps[reps.severity == "Mild"].pivot(index="replication", columns="policy", values="financial_impact_inr")
    dmi = mi["A: No intervention"] - mi["C: Optimisation"]
    chk("Mild extra cost of C over A (L)", 0.82, -dmi.mean() / 1e5, tol=0.005, fmt="{:.3f}")
    chk("Mild: C dearer in every replication (share)", 1.0, float((dmi < 0).mean()))

    ab = pd.read_csv(EXPERIMENTS / "robustness" / "ablation_replications.csv")
    s = ab[ab.severity == "Severe"].pivot(index="replication", columns="policy", values="financial_impact_inr")
    chk("Ablation severe C-obs (INR crore)", 3.64, s["C-obs: MILP, observed graph"].mean() / 1e7, tol=0.005, fmt="{:.3f}")
    chk("Ablation severe C-oracle (INR crore)", 1.21, s["C-oracle: MILP, true graph"].mean() / 1e7, tol=0.005, fmt="{:.3f}")
    chk("Ablation severe B-pred (INR crore)", 4.73, s["B-pred: rule, obs.+predicted"].mean() / 1e7, tol=0.005, fmt="{:.3f}")
    lv = (s["C-obs: MILP, observed graph"] - s["C-pred: MILP, obs.+predicted"]).mean() / 1e7
    chk("Ablation: value of predicted links (INR crore)", 2.48, lv, tol=0.005, fmt="{:.3f}")
    gain = (s["B-obs: rule, observed graph"] - s["C-pred: MILP, obs.+predicted"]).mean() / 1e7
    chk("Ablation: share of C-over-B gain from links (%)", 88, 100 * lv / gain, tol=0.5, fmt="{:.1f}")
    chk("Ablation: MILP alone, observed graph (INR crore)", 0.34, (s["B-obs: rule, observed graph"] - s["C-obs: MILP, observed graph"]).mean() / 1e7, tol=0.005, fmt="{:.3f}")

    # statistics.json and sensitivity: every printed CI / p in Tables IV, VII, VIII
    st = json.loads((EXPERIMENTS / "statistics.json").read_text())
    tex = {n: (ROOT / "documentation" / "final_report" / "tables" / f"{n}.tex").read_text() for n in ["stats", "ablation", "sens"]}
    pf = lambda q: "$<$0.001" if q < 0.001 else f"{q:.3f}"  # noqa: E731
    pol_lines = [ln for ln in tex["stats"].splitlines() if r" vs.\ " in ln]  # policy rows, same order as statistics.json
    for r, ln in zip(st["scenarios"], pol_lines):
        tok = f"{100 * r['share_second_cheaper']:.0f} & {pf(r['p_holm'])}" + "\\\\"
        ok_ = ln.rstrip().endswith(tok) and r["comparison"].split(" vs ")[0] in ln
        rows.append((f"Table IV share / Holm p {r['severity']} {r['comparison']}", tok, "present" if ok_ else "MISSING", ok_))
    rows.append(("Table IV has one row per policy comparison", str(len(st["scenarios"])), str(len(pol_lines)), len(pol_lines) == len(st["scenarios"])))
    sens = pd.read_csv(EXPERIMENTS / "robustness" / "sensitivity.csv")
    for _, r in sens[sens.severity == "Severe"].iterrows():
        tok = f"{r.save_C_over_A / 1e7:.2f}"
        rows.append((f"Sensitivity table severe saving '{r.setting}'", tok, "present" if tok in tex["sens"] else "MISSING", tok in tex["sens"]))
    for r in st["ablation"]:
        if r["first"].startswith("C-pred"):
            continue  # oracle contrast is reported in text (statistics.json), not printed in Table VII
        tok = f"{r['mean_saving'] / 1e5:+.1f}/{r['median'] / 1e5:+.1f}"
        rows.append((f"Table VII contrast {r['severity']} {r['first'][:6]}->{r['second'][:8]}", tok, "present" if tok in tex["ablation"] else "MISSING", tok in tex["ablation"]))

    # multi-world study: recompute quoted numbers directly from per-replication results
    mw = EXPERIMENTS / "multiworld"
    if (mw / "sims.csv.gz").exists():
        import subprocess
        sm = pd.read_csv(mw / "sims.csv.gz")
        chk("Multi-world: independent worlds", 24, sm.seed.nunique())
        chk("Multi-world: rows = 24 worlds x 2 econ x 3 sev x 5 arms x 100 reps", 72000, len(sm))
        j = sm[sm.econ == "joint"]
        g = j.groupby(["seed", "severity", "arm"]).impact.mean().unstack()
        wsv, wmd = g.xs("Severe", level="severity"), g.xs("Moderate", level="severity")
        wmi = g.xs("Mild", level="severity")
        chk("Multi-world: C cheaper than A, severe (%)", 46, 100 * (wsv["C"] < wsv["A"]).mean(), tol=0.5, fmt="{:.1f}")
        chk("Multi-world: C cheaper than A, moderate (%)", 8, 100 * (wmd["C"] < wmd["A"]).mean(), tol=0.5, fmt="{:.1f}")
        chk("Multi-world: predicted links raise severe cost (% of worlds)", 88, 100 * (wsv["C-obs"] - wsv["C"] <= 0).mean(), tol=0.5, fmt="{:.1f}")
        chk("Multi-world: C-obs cheaper than A, severe (%)", 92, 100 * (wsv["C-obs"] < wsv["A"]).mean(), tol=0.5, fmt="{:.1f}")
        chk("Multi-world: C-obs cheaper than B, severe (%)", 79, 100 * (wsv["C-obs"] < wsv["B"]).mean(), tol=0.5, fmt="{:.1f}")
        # pre-registered mixture criterion for R50, recomputed from scratch
        rules = {"A": "AAA", "B": "BBB", "C": "CCC", "R50": "ACC", "R100": "AAC"}
        mean, cv = {}, {}
        for pol, r in rules.items():
            vals = {}
            for seed, w in j.groupby("seed"):
                pooled = np.concatenate([w[(w.severity == sev) & (w.arm == a)].sort_values("rep").impact.values
                                         for sev, a in zip(["Mild", "Moderate", "Severe"], r)])
                vals[seed] = (pooled.mean(), np.sort(pooled)[int(np.floor(0.95 * len(pooled))):].mean())
            mean[pol] = pd.Series({k: v[0] for k, v in vals.items()})
            cv[pol] = pd.Series({k: v[1] for k, v in vals.items()})
        M, CV = pd.DataFrame(mean), pd.DataFrame(cv)
        crit = (M["R50"] <= 1.02 * M.min(axis=1)) & (CV["R50"] < CV["A"])
        chk("Multi-world: R50 meets pre-registered criterion (% of worlds)", 8, 100 * crit.mean(), tol=0.5, fmt="{:.1f}")
        chk("Multi-world: B lowest mixture expected cost (% of worlds)", 67, 100 * (M.idxmin(axis=1) == "B").mean(), tol=0.5, fmt="{:.1f}")
        chk("Multi-world: mild, C never cheaper than A (% of worlds C cheaper)", 0, 100 * (wmi["C"] < wmi["A"]).mean(), tol=0.5, fmt="{:.1f}")
        # pre-registration committed before any multi-world result
        def first_commit(path):
            out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", path], cwd=ROOT, capture_output=True, text=True).stdout.split()
            return int(out[-1]) if out else None
        tp, tr = first_commit("documentation/robustness/PREREGISTRATION.md"), first_commit("experiments/multiworld/sims.csv.gz")
        rows.append(("Pre-registration committed before multi-world results", "earlier", "earlier" if (tp and tr and tp < tr) else f"{tp} vs {tr}",
                     bool(tp and tr and tp < tr)))

    # confirmation study (pre-registration 2): recompute every quoted number from per-replication rows
    cfp = EXPERIMENTS / "confirmation" / "sims.csv.gz"
    if cfp.exists():
        import subprocess
        cf = pd.read_csv(cfp)
        chk("Confirmation: new worlds (seeds 2001-2024)", 24, cf[cf.seed.between(2001, 2024)].seed.nunique())
        chk("Confirmation: rows = 24 x 3 sev x 6 arms x 100 reps", 43200, len(cf))
        cg = cf[cf.severity == "Severe"].groupby(["seed", "arm"]).impact
        cm = cg.mean().unstack()
        cc = cg.apply(lambda x: float(np.sort(x.values)[95:].mean())).unstack()
        chk("H5: C-obs cheaper than A, severe (%)", 88, 100 * (cm["C-obs"] < cm["A"]).mean(), tol=0.5, fmt="{:.1f}")
        chk("H5: C-obs lower CVaR95 than A, severe (%)", 92, 100 * (cc["C-obs"] < cc["A"]).mean(), tol=0.5, fmt="{:.1f}")
        chk("H6: C-ver500 cheaper than C-obs (%)", 50, 100 * (cm["C-ver500"] < cm["C-obs"]).mean(), tol=0.5, fmt="{:.1f}")
        chk("H6: C-ver100 cheaper than C-obs (%)", 38, 100 * (cm["C-ver100"] < cm["C-obs"]).mean(), tol=0.5, fmt="{:.1f}")
        chk("H7: C costlier than C-obs (%)", 96, 100 * (cm["C"] > cm["C-obs"]).mean(), tol=0.5, fmt="{:.1f}")
        nv = cf[cf.severity == "Severe"].groupby(["seed", "arm"]).n_verified.max().unstack()
        chk("Confirmed links among top-100 candidates (median)", 37, nv["C-ver100"].median(), tol=0.5, fmt="{:.1f}")
        chk("Confirmed links among top-500 candidates (median)", 132, nv["C-ver500"].median(), tol=0.5, fmt="{:.1f}")
        tp2 = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", "documentation/robustness/PREREGISTRATION_CONFIRMATION.md"],
                             cwd=ROOT, capture_output=True, text=True).stdout.split()
        tr2 = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", "experiments/confirmation/sims.csv.gz"],
                             cwd=ROOT, capture_output=True, text=True).stdout.split()
        ok2 = bool(tp2 and tr2 and int(tp2[-1]) < int(tr2[-1]))
        rows.append(("Pre-registration 2 committed before confirmation results", "earlier", "earlier" if ok2 else "NOT earlier", ok2))

    # real-network study (pre-registration 3): H9 recomputed from the raw SupplyGraph files, H10/H11 from the saved summary
    rvp = EXPERIMENTS / "real_validation" / "summary.json"
    if rvp.exists():
        import subprocess
        from scipy.stats import spearmanr
        rv = json.loads(rvp.read_text())
        base = ROOT / "datasets" / "raw" / "supplygraph" / "Raw Dataset" / "Homogenoeus"
        nodes = pd.read_csv(base / "Nodes" / "NodesIndex.csv").drop_duplicates("Node").reset_index(drop=True)
        prod = pd.read_csv(base / "Temporal Data" / "Unit" / "Production .csv", index_col=0, parse_dates=True)
        prod = prod.loc[:, ~prod.columns.str.endswith(".1")].reindex(columns=nodes.Node).fillna(0.0).clip(lower=0)
        sgd = pd.read_csv(PROC / "supplygraph_nodes_daily.csv", parse_dates=["date"])
        dts = np.sort(sgd.date.unique())
        tr_end = sgd[sgd.date < dts[int(0.6 * len(dts))] - np.timedelta64(7, "D")].date.max()
        sge = pd.read_csv(PROC / "supplygraph_edges.csv")
        pr_ = {(min(a, b), max(a, b), r) for a, b, r in sge[["src", "dst", "relation"]].values}
        obs_ = {(a, b) for a, b, r in pr_ if r in ("same_group", "same_subgroup")}
        hid_ = {(a, b) for a, b, r in pr_ if r == "same_plant"} - obs_
        n_ = len(nodes)
        cand_ = [(i, j) for i in range(n_) for j in range(i + 1, n_) if (i, j) not in obs_]
        cc = np.nan_to_num(spearmanr(prod[prod.index <= tr_end].values).statistic, nan=0.0)
        sc_ = np.array([cc[i, j] for i, j in cand_])
        yy_ = np.array([c in hid_ for c in cand_], int)
        chk("Real network: observed (catalogue) pairs", 179, len(obs_))
        chk("Real network: hidden shared-plant pairs", 224, len(hid_))
        chk("H9 ROC-AUC (production correlation)", 0.65, roc_auc_score(yy_, sc_), tol=0.005, fmt="{:.3f}")
        chk("H9 precision at top 50 (%)", 88, 100 * yy_[np.argsort(-sc_)[:50]].mean(), tol=0.5, fmt="{:.0f}")
        chk("H9 base rate (%)", 37, 100 * yy_.mean(), tol=0.5, fmt="{:.1f}")
        chk("H9 CI lower bound", 0.54, rv["H9"]["scores"]["production_corr"]["ci95"][0], tol=0.005, fmt="{:.3f}")
        chk("H10 PR-AUC gain", -0.005, rv["H10"]["gain"], tol=0.0005, fmt="{:.4f}")
        chk("H10 permutation p", 0.55, rv["H10"]["permutation_p"], tol=0.005, fmt="{:.3f}")
        rows.append(("H10 and H11 reported as not supported", "not supported", "not supported" if not (rv["H10"]["passed"] or rv["H11"]["passed"]) else "passed",
                     not (rv["H10"]["passed"] or rv["H11"]["passed"])))
        tp3 = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", "documentation/robustness/PREREGISTRATION_REAL.md"],
                             cwd=ROOT, capture_output=True, text=True).stdout.split()
        tr3 = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", "experiments/real_validation/summary.json"],
                             cwd=ROOT, capture_output=True, text=True).stdout.split()
        ok3 = bool(tp3 and tr3 and int(tp3[-1]) < int(tr3[-1]))
        rows.append(("Pre-registration 3 committed before real-network results", "earlier", "earlier" if ok3 else "NOT earlier", ok3))

    # interpretation numbers added in the final version, recomputed independently from raw replication rows
    mac0 = dict(re.findall(r"^\\newcommand\{\\(\w+)\}\{(.*)\}$", (ROOT / "documentation" / "final_report" / "tables" / "numbers.tex").read_text(), re.M))
    num0 = lambda k: float(mac0[k].replace("\\ensuremath{-}", "-"))  # noqa: E731
    chk("E1 prevalence = positives / test rows (%)", num0("TestPrev"), 100 * y.mean(), tol=0.05, fmt="{:.2f}")
    rep = pd.read_csv(EXPERIMENTS / "exp4_5_scenarios" / "scenario_replications.csv")
    mm = rep[rep.severity == "Moderate"].pivot_table(index="replication", columns="policy", values="financial_impact_inr")
    ma, mc = mm["A: No intervention"], mm["C: Optimisation"]
    msav = (ma - mc) / 1e5
    k5 = int(round(0.05 * len(ma)))
    chk("Moderate: C cheaper than A (% of replications)", num0("ModCwin"), 100 * (msav > 0).mean(), tol=0.5, fmt="{:.1f}")
    chk("Moderate: A cheapest (%)", num0("ModCheapA"), 100 * (mm.idxmin(axis=1) == "A: No intervention").mean(), tol=0.5, fmt="{:.1f}")
    chk("Moderate: C cheapest (%)", num0("ModCheapC"), 100 * (mm.idxmin(axis=1) == "C: Optimisation").mean(), tol=0.5, fmt="{:.1f}")
    chk("Moderate: A worst-5% mean loss (L)", num0("ModTailA"), np.sort(ma)[-k5:].mean() / 1e5, tol=0.51, fmt="{:.1f}")
    chk("Moderate: C worst-5% mean loss (L)", num0("ModTailC"), np.sort(mc)[-k5:].mean() / 1e5, tol=0.51, fmt="{:.1f}")
    chk("Moderate: mean saving without A's worst 5% (L)", num0("ModTrim"), msav[ma < np.sort(ma)[-k5]].mean(), tol=0.05, fmt="{:.2f}")
    wA = ma.nlargest(k5).index
    chk("Moderate paired tail: A mean on A's worst 25 (L)", num0("ModPairA"), ma[wA].mean() / 1e5, tol=0.51, fmt="{:.1f}")
    chk("Moderate paired tail: C mean on the same 25 (L)", num0("ModPairC"), mc[wA].mean() / 1e5, tol=0.51, fmt="{:.1f}")
    chk("Moderate paired tail: overlap of A's and C's worst 25", num0("ModPairOverlap"), len(set(wA) & set(mc.nlargest(k5).index)))
    chk("Moderate: mean saving over the other 475 (L)", num0("ModOther"), msav.drop(wA).mean(), tol=0.05, fmt="{:.2f}")
    cs = pd.read_csv(EXPERIMENTS / "confirmation" / "sims.csv.gz")
    cs = cs[(cs.econ == "joint") & (cs.severity == "Severe")]
    ci_ = cs.groupby(["seed", "arm"]).impact.mean().unstack()
    cu_ = cs.groupby(["seed", "arm"]).unmet.mean().unstack()
    chk("Study 2: median C-obs saving vs A (%)", num0("EfCobsMed"), (100 * (ci_["A"] - ci_["C-obs"]) / ci_["A"]).median(), tol=0.05, fmt="{:.2f}")
    xc = (100 * (ci_["C"] - ci_["C-obs"]) / ci_["C-obs"]).values
    rng_ = np.random.default_rng(12345)  # different seed from effect_sizes.py: checks that the CI is stable, not copied
    bmed = [np.median(rng_.choice(xc, len(xc))) for _ in range(4000)]
    chk("Study 2: H7 95% CI of median, lower (%)", num0("EfExtraLo"), np.percentile(bmed, 2.5), tol=1.0, fmt="{:.1f}")
    chk("Study 2: H7 95% CI of median, upper (%)", num0("EfExtraHi"), np.percentile(bmed, 97.5), tol=1.5, fmt="{:.1f}")
    tok_iqr = f"{np.percentile(xc, 50):.1f} [{np.percentile(xc, 25):.1f}, {np.percentile(xc, 75):.1f}]"
    ptex = (ROOT / "documentation" / "final_report" / "tables" / "prereg.tex").read_text()
    rows.append(("Study 2: H7 median [IQR] printed in Table VI", tok_iqr, "present" if tok_iqr in ptex else "MISSING", tok_iqr in ptex))
    chk("Study 2: median extra cost C vs C-obs (%)", num0("EfExtraMed"), (100 * (ci_["C"] - ci_["C-obs"]) / ci_["C-obs"]).median(), tol=0.5, fmt="{:.1f}")
    chk("Study 2: median unmet reduction C vs C-obs (k units)", num0("EfUnmet"), -((cu_["C"] - cu_["C-obs"]) / 1e3).median(), tol=0.05, fmt="{:.2f}")
    chk("Study 2: IQR upper of C-ver500 saving (%)", num0("EfVerHi"), np.percentile(100 * (ci_["C-obs"] - ci_["C-ver500"]) / ci_["C-obs"], 75), tol=0.05, fmt="{:.2f}")
    wpt = pd.read_csv(EXPERIMENTS / "multiworld" / "world_policy_table.csv")
    wpt = wpt[(wpt.econ == "joint") & wpt.severity.isna()]
    Mw, Cw = wpt.pivot(index="seed", columns="policy", values="mean"), wpt.pivot(index="seed", columns="policy", values="cvar95")
    chk("Study 1: R100 meets the R50 criterion (%)", num0("RhundredCrit"), 100 * ((Mw["R100"] <= 1.02 * Mw.min(axis=1)) & (Cw["R100"] < Cw["A"])).mean(), tol=0.5, fmt="{:.1f}")
    aud_ = pd.read_csv(EXPERIMENTS / "multiworld" / "audit.csv")
    chk("Study 1: networks with alternates under-predicted (%)", num0("MwAltUnder"), 100 * (aud_.alt_mean_q < aud_.alt_prevalence).mean(), tol=0.5, fmt="{:.1f}")
    s1m_ = pd.read_csv(EXPERIMENTS / "multiworld" / "sims.csv.gz")
    s1m_ = s1m_[(s1m_.econ == "joint") & (s1m_.severity == "Moderate")].groupby(["seed", "arm"]).impact.mean().unstack()[["A", "B", "C"]]
    chk("Study 1 moderate: A or B cheapest (% of networks)", num0("MwModAB"), 100 * s1m_.idxmin(axis=1).isin(["A", "B"]).mean(), tol=0.5, fmt="{:.1f}")
    chk("Study 1 moderate: networks where C beat A (count)", num0("MwCmodWinN"), int((s1m_["C"] < s1m_["A"]).sum()))
    chk("Study 1 moderate: networks where A or B cheapest, ties counted (count)", num0("MwModABn"), int((s1m_[["A", "B"]].min(axis=1) <= s1m_["C"]).sum()))
    sens_ = pd.read_csv(EXPERIMENTS / "robustness" / "sensitivity.csv")
    chk("Sensitivity: settings with a positive mild saving of C over A (count)", 0, int((sens_[sens_.severity == "Mild"].save_C_over_A > 0).sum()))
    chk("Sensitivity: number of settings incl. base (guide table)", 15, int(sens_.setting.nunique()))
    chk("Study 1 moderate: networks where B cheaper than A (count)", num0("MwModBlt"), int((s1m_["B"] < s1m_["A"]).sum()))
    chk("Study 1 moderate: networks where B equals A (count)", num0("MwModBeq"), int((s1m_["B"] == s1m_["A"]).sum()))
    chk("Study 1 moderate: networks where B dearer than A (count)", num0("MwModBgt"), int((s1m_["B"] > s1m_["A"]).sum()))
    chk("Study 1 moderate: largest extra cost of B over A (%)", num0("MwModBgtMax"), (100 * (s1m_["B"] - s1m_["A"]) / s1m_["A"]).max(), tol=0.005, fmt="{:.2f}")
    s1_ = pd.read_csv(EXPERIMENTS / "multiworld" / "sims.csv.gz")
    s1_ = s1_[(s1_.econ == "joint") & (s1_.severity == "Severe")].groupby(["seed", "arm"]).impact.mean().unstack()
    chk("Study 1: median C-obs saving vs A (%)", num0("EfCobsSoneMed"), (100 * (s1_["A"] - s1_["C-obs"]) / s1_["A"]).median(), tol=0.05, fmt="{:.2f}")
    chk("Study 1: median extra cost C vs C-obs (%)", num0("EfExtraSone"), (100 * (s1_["C"] - s1_["C-obs"]) / s1_["C-obs"]).median(), tol=0.5, fmt="{:.1f}")
    # consistency of terms, citations and cross-references in the report source
    mt = (ROOT / "documentation" / "final_report" / "main.tex").read_text()
    for term, definition in [("C-obs", "C-obs (MILP, observed graph)"), ("C-oracle", "C-oracle (MILP, true graph)"), ("C-ver100/C-ver500", "C-ver100 and C-ver500 (the top 100 or 500")]:
        ok_t = definition in mt
        rows.append((f"Term {term} defined in Methods", "defined", "defined" if ok_t else "NOT defined", ok_t))
    cited = set(k.strip() for grp in re.findall(r"\\cite\{([^}]*)\}", mt) for k in grp.split(","))
    items = set(re.findall(r"\\bibitem\{([^}]*)\}", mt))
    rows.append(("Every citation has a reference entry", "0 missing", f"{len(cited - items)} missing", not (cited - items)))
    rows.append(("Every reference entry is cited", "0 uncited", f"{len(items - cited)} uncited", not (items - cited)))
    labels = set(re.findall(r"\\label\{([^}]*)\}", mt + "".join((ROOT / "documentation" / "final_report" / "tables" / f).read_text()
                                                           for f in ["exp1.tex", "stats.tex", "audit.tex", "prereg.tex", "guide.tex"])))
    refs = set(re.findall(r"\\ref\{([^}]*)\}", mt))
    rows.append(("Every \\ref points to a label", "0 dangling", f"{len(refs - labels)} dangling", not (refs - labels)))

    # macros vs recomputed (guards against stale numbers.tex)
    mac = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", (ROOT / "documentation" / "final_report" / "tables" / "numbers.tex").read_text()))
    for k, v in [("SevA", sv["A: No intervention"].mean() / 1e7), ("SevC", sv["C: Optimisation"].mean() / 1e7), ("SaveAC", d.mean() / 1e7),
                 ("AblLinkVal", lv), ("LrAUC", roc_auc_score(y, p["LR"][1])), ("XgbAUC", roc_auc_score(y, p["XGB"][1]))]:
        chk(f"Macro \\{k} matches recomputation", float(mac[k]), v, tol=0.0051, fmt="{:.3f}")

    ok = all(r[3] for r in rows)
    lines = ["# Report Number Audit", "", f"Generated by `python -m ml.experiments.audit_report_numbers`. **{sum(r[3] for r in rows)} / {len(rows)} checks passed.**",
             "", "Each value is recomputed from raw data, saved models or per-replication results, not from the paper's macros.", "",
             "| # | Claim | In report | Recomputed | Result |", "|---:|---|---|---|---|"]
    for i, (c, a, b, o) in enumerate(rows, 1):
        lines.append(f"| {i} | {c} | {a} | {b} | {'PASS' if o else '**FAIL**'} |")
    (EXPERIMENTS / "REPORT_NUMBER_AUDIT.md").write_text("\n".join(lines) + "\n")
    print(f"{sum(r[3] for r in rows)}/{len(rows)} report-number checks passed")
    for r in rows:
        if not r[3]:
            print("FAIL:", r)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
