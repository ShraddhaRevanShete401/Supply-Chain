"""Independent cross-check of the pre-registered results printed in the final PDF.

Recomputes R50 and H5-H10 directly from the raw simulation rows and study summaries, without importing the table, macro or
audit code, then searches the text of submission/Supply_Chain_Black_Box_IEEE.pdf for each value. Needs `pdftotext` (poppler).
Run: python -m ml.experiments.independent_check
"""
from __future__ import annotations

import json
import subprocess
import sys

import numpy as np
import pandas as pd

from ml.common.config import EXPERIMENTS, ROOT

SEV = ["Mild", "Moderate", "Severe"]


def cvar(x, a=0.95):
    x = np.sort(np.asarray(x))
    return x[int(np.floor(a * len(x))):].mean()


def mixture(d, rules):
    M, C = {}, {}
    for pol, arms in rules.items():
        mv, cv = {}, {}
        for seed, w in d.groupby("seed"):
            pooled = np.concatenate([w[(w.severity == s) & (w.arm == a)].sort_values("rep").impact.values for s, a in zip(SEV, arms)])
            mv[seed], cv[seed] = pooled.mean(), cvar(pooled)
        M[pol], C[pol] = pd.Series(mv), pd.Series(cv)
    return pd.DataFrame(M), pd.DataFrame(C)


def main():
    pdf = ROOT / "submission" / "Supply_Chain_Black_Box_IEEE.pdf"
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout.replace("−", "-")
    rows = []
    s1 = pd.read_csv(EXPERIMENTS / "multiworld" / "sims.csv.gz")
    s1 = s1[s1.econ == "joint"]
    M1, C1 = mixture(s1, {"A": "AAA", "B": "BBB", "C": "CCC", "R50": "ACC", "R100": "AAC"})
    r50 = round(100 * ((M1["R50"] <= 1.02 * M1.min(axis=1)) & (C1["R50"] < C1["A"])).mean())
    rows.append(("R50 criterion (% of networks; best of A, B, C, R50, R100)", r50, f"{r50}%"))
    r100 = round(100 * ((M1["R100"] <= 1.02 * M1.min(axis=1)) & (C1["R100"] < C1["A"])).mean())
    rows.append(("R100 under the same test (%)", r100, f"{r100}%"))
    sv1 = s1[s1.severity == "Severe"].groupby(["seed", "arm"]).impact.mean().unstack()
    rows.append(("Study 1: C costlier than C-obs (%)", round(100 * (sv1["C"] > sv1["C-obs"]).mean()), f"{round(100 * (sv1['C'] > sv1['C-obs']).mean())}%"))
    s2 = pd.read_csv(EXPERIMENTS / "confirmation" / "sims.csv.gz")
    s2 = s2[s2.econ == "joint"]
    sv = s2[s2.severity == "Severe"].groupby(["seed", "arm"]).impact.mean().unstack()
    svc = s2[s2.severity == "Severe"].groupby(["seed", "arm"]).impact.apply(cvar).unstack()
    a, b = round(100 * (sv["C-obs"] < sv["A"]).mean()), round(100 * (svc["C-obs"] < svc["A"]).mean())
    rows.append(("H5 cheaper / lower CVaR (%)", (a, b), f"{a}% / {b}%"))
    for lab, arm in [("H6 top-500", "C-ver500"), ("top-100 (secondary)", "C-ver100")]:
        v = round(100 * (sv[arm] < sv["C-obs"]).mean())
        rows.append((f"{lab} beats C-obs (%)", v, f"{v}%"))
    v = round(100 * (sv["C"] > sv["C-obs"]).mean())
    rows.append(("H7 C costlier than C-obs (%)", v, f"{v}%"))
    M2, C2 = mixture(s2, {"A": "AAA", "B": "BBB", "C": "CCC", "R-obs": ("A", "B", "C-obs"), "R-ver": ("A", "B", "C-ver500")})
    for pol in ["R-obs", "R-ver"]:
        v = round(100 * ((M2[pol] <= 1.02 * M2.min(axis=1)) & (C2[pol] < C2["A"])).mean())
        rows.append((f"H8 {pol} criterion (%)", v, f"{v}%"))
    q = lambda x: [round(float(np.percentile(x, p)), 1) for p in (50, 25, 75)]  # noqa: E731
    m, lo, hi = q(100 * (sv["A"] - sv["C-obs"]) / sv["A"])
    rows.append(("H5 effect median [IQR]", (m, lo, hi), f"+{m} [{lo}, {hi}]"))
    m, lo, hi = q(100 * (sv["C"] - sv["C-obs"]) / sv["C-obs"])
    rows.append(("H7 effect median [IQR]", (m, lo, hi), f"+{m} [{lo}, {hi}]"))
    m, lo, hi = q(100 * (sv["C-obs"] - sv["C-ver500"]) / sv["C-obs"])
    rows.append(("H6 effect median [IQR]", (m, lo, hi), f"{m} [{lo}, {hi}]"))
    rv = json.loads((EXPERIMENTS / "real_validation" / "summary.json").read_text())
    p9 = rv["H9"]["scores"]["production_corr"]
    rows.append(("H9 ROC-AUC [CI]", p9["roc_auc"], f"{p9['roc_auc']:.2f} [{p9['ci95'][0]:.2f}, {p9['ci95'][1]:.2f}]"))
    rows.append(("H10 PR-AUC gain", rv["H10"]["gain"], f"{rv['H10']['gain']:.3f}"))
    ok = True
    for name, val, needle in rows:
        hit = needle in txt
        ok &= hit
        print(("OK  " if hit else "MISS"), name, "=", val)
    print(f"{sum(n in txt for _, _, n in rows)}/{len(rows)} values found in the PDF")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
