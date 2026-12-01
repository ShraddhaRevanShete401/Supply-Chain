"""Effect sizes that the report quotes for interpretation (no new experiment; all from committed simulation rows).

* Base network, moderate shock: why the mean and median saving of C over A disagree (distribution of the 500 paired replications).
* Studies 1-2, severe shock: per-network distribution (median, IQR, bootstrap 95 % CI of the median over networks) of the key
  comparisons, plus the unmet-demand change that explains why unverified links raise cost.
* Study 2, severity mix: excess of R-obs / R-ver over the best policy (median, IQR).

Writes experiments/effect_sizes.json. Run: python -m ml.experiments.effect_sizes
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from ml.common.config import EXPERIMENTS

B, SEED = 2000, 7


def dist(v, rng):
    v = np.asarray(v, float)
    q = np.percentile(v, [25, 50, 75])
    med = [np.median(rng.choice(v, len(v))) for _ in range(B)]
    lo, hi = np.percentile(med, [2.5, 97.5])
    return dict(median=round(float(q[1]), 1), iqr=[round(float(q[0]), 1), round(float(q[2]), 1)],
                ci95_median=[round(float(lo), 1), round(float(hi), 1)], share_positive=round(float(np.mean(v > 0)), 3), n=int(len(v)))


def severe_table(path):
    d = pd.read_csv(path)
    d = d[(d.econ == "joint") & (d.severity == "Severe")]
    if "n_verified" not in d:
        d = d.assign(n_verified=0)
    g = d.groupby(["seed", "arm"]).agg(impact=("impact", "mean"), unmet=("unmet", "mean"), n_verified=("n_verified", "max")).unstack()
    return g["impact"], g["unmet"], g["n_verified"]


def main():
    rng = np.random.default_rng(SEED)
    out = {}
    # base network, moderate shock
    r = pd.read_csv(EXPERIMENTS / "exp4_5_scenarios" / "scenario_replications.csv")
    m = r[r.severity == "Moderate"].pivot_table(index="replication", columns="policy", values="financial_impact_inr")
    a, c = m["A: No intervention"], m["C: Optimisation"]
    sav = (a - c) / 1e5
    tail = int(round(0.05 * len(a)))
    out["moderate_base"] = dict(
        mean_saving_lakh=round(float(sav.mean()), 1), median_saving_lakh=round(float(sav.median()), 1),
        C_cheaper_than_A_share=round(float((sav > 0).mean()), 3),
        cheapest_share={k.split(":")[0]: round(float(v), 3) for k, v in m.idxmin(axis=1).value_counts(normalize=True).items()},
        worst5pct_mean_lakh={"A": round(float(np.sort(a)[-tail:].mean() / 1e5), 3), "C": round(float(np.sort(c)[-tail:].mean() / 1e5), 3)},
        mean_saving_without_A_worst5pct_lakh=round(float(sav[a < np.sort(a)[-tail]].mean()), 1),
        n_replications=int(len(a)))
    # paired tail: the same replications (A's worst 5 %) for both policies
    worst = a.nlargest(tail).index
    out["moderate_base"]["paired_A_worst5pct"] = dict(
        A_mean_lakh=round(float(a[worst].mean() / 1e5), 3), C_mean_same_reps_lakh=round(float(c[worst].mean() / 1e5), 3),
        C_cheaper_share=round(float((c[worst] < a[worst]).mean()), 3),
        overlap_with_C_worst=int(len(set(worst) & set(c.nlargest(tail).index))),
        share_of_total_saving=round(float((a[worst] - c[worst]).sum() / (a - c).sum()), 2),
        mean_saving_other_reps_lakh=round(float(sav.drop(worst).mean()), 2), n_other=int(len(sav) - tail))
    # studies 1-2, severe shock, per network
    for name, path in [("study1", EXPERIMENTS / "multiworld" / "sims.csv.gz"), ("study2", EXPERIMENTS / "confirmation" / "sims.csv.gz")]:
        imp, un, nv = severe_table(path)
        s = dict(cobs_vs_A_saving_pct=dist(100 * (imp["A"] - imp["C-obs"]) / imp["A"], rng),
                 C_vs_A_saving_pct=dist(100 * (imp["A"] - imp["C"]) / imp["A"], rng),
                 C_vs_cobs_extra_cost_pct=dist(100 * (imp["C"] - imp["C-obs"]) / imp["C-obs"], rng),
                 C_minus_cobs_unmet_k=dist((un["C"] - un["C-obs"]) / 1e3, rng))
        if "C-ver500" in imp:
            v5 = 100 * (imp["C-obs"] - imp["C-ver500"]) / imp["C-obs"]
            s["ver500_vs_cobs_saving_pct"] = dist(v5, rng)
            s["ver100_vs_cobs_saving_pct"] = dist(100 * (imp["C-obs"] - imp["C-ver100"]) / imp["C-obs"], rng)
            rho = spearmanr(nv["C-ver500"], v5)
            s["ver500_saving_vs_confirmed_links_spearman"] = dict(rho=round(float(rho.statistic), 2), p=round(float(rho.pvalue), 2))
        out[name] = s
    # study 1, moderate shock: which of A, B, C is cheapest per network
    s1m = pd.read_csv(EXPERIMENTS / "multiworld" / "sims.csv.gz")
    s1m = s1m[(s1m.econ == "joint") & (s1m.severity == "Moderate")].groupby(["seed", "arm"]).impact.mean().unstack()[["A", "B", "C"]]
    out["study1_moderate"] = dict(A_or_B_cheapest_share=round(float(s1m.idxmin(axis=1).isin(["A", "B"]).mean()), 3),
                                  C_cheaper_than_A_share=round(float((s1m["C"] < s1m["A"]).mean()), 3),
                                  C_cheaper_than_A_n=int((s1m["C"] < s1m["A"]).sum()), n_networks=int(len(s1m)),
                                  A_or_B_strictly_cheapest_n=int((s1m[["A", "B"]].min(axis=1) < s1m["C"]).sum()),
                                  B_cheaper_than_A_n=int((s1m["B"] < s1m["A"]).sum()), B_equal_A_n=int((s1m["B"] == s1m["A"]).sum()),
                                  B_dearer_than_A_n=int((s1m["B"] > s1m["A"]).sum()),
                                  B_max_extra_over_A_pct=round(float((100 * (s1m["B"] - s1m["A"]) / s1m["A"]).max()), 2))
    # study 1, severity mix: pre-registered rules R50 (criterion) and R100 (alternative)
    t = pd.read_csv(EXPERIMENTS / "multiworld" / "world_policy_table.csv")
    t = t[(t.econ == "joint") & t.severity.isna()]
    M1, C1 = t.pivot(index="seed", columns="policy", values="mean"), t.pivot(index="seed", columns="policy", values="cvar95")
    b1 = M1.min(axis=1)
    out["study1_rules"] = {p: dict(criterion_share=round(float(((M1[p] <= 1.02 * b1) & (C1[p] < C1["A"])).mean()), 3),
                                   best_share=round(float((M1.idxmin(axis=1) == p).mean()), 3),
                                   lower_cvar_than_A_share=round(float((C1[p] < C1["A"]).mean()), 3),
                                   excess_pct=dist(100 * (M1[p] / b1 - 1), rng)) for p in ["R50", "R100"]}
    M = pd.read_csv(EXPERIMENTS / "confirmation" / "mixture_mean.csv", index_col=0)
    best = M.min(axis=1)
    out["study2_mixture_excess_pct"] = {p: dist(100 * (M[p] / best - 1), rng) for p in ["R-obs", "R-ver"]}
    (EXPERIMENTS / "effect_sizes.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
