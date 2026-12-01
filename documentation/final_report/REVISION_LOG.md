# Final Revision Log (V3): Response to the Second Review (24B-V2, 25.8/30)

## V19 review (last four corrections; report frozen)

1. **Units:** "1 lakh (L) = INR 100,000 (10^5); 1 crore (Cr) = INR 10,000,000 (10^7)". The PDF typesets the exponents as superscripts.
2. **Moderate shock:** the Results add "The mean therefore does not represent a typical replication: the positive average is driven by a few
   exceptionally costly outcomes under A."
3. **Verification (H6):** the Results add "Thus, identifying genuine hidden links did not necessarily yield a materially different or cheaper
   recovery plan."
4. **Table VI** text is enlarged from 8 pt to 8.5 pt. All results and verdicts are unchanged.
- **Space:** to fit, the spacing around floats was reduced to 8 pt, and two paragraph-ending lines were removed:
  - "full table with CIs in" became "CIs in";
  - "missed the strict criterion (H8)" became "failed its criterion (H8)".
- **Checks:** audit 156/156, independent check 14/14, 73/73 result checks, 35/35 tests, 6 pages, no overfull boxes.

## V18 review (final correction list; report frozen)

1. **"Deployed system"** is now "implemented decision-support prototype".
2. **Table VII, mild shock:** "Base network: C costs 0.82 L more than A in every replication; mean saving $\le$0 in all 15 settings of the
   7-assumption sensitivity analysis". This was checked against `experiments/robustness/sensitivity.csv`: the sensitivity analysis has 15
   settings (7 assumptions x 2 levels + base), not 7.
3. **Table VII, moderate shock:** the 96 % figure was re-derived from the 24 study-1 networks using per-network mean cost.
   - In 23 of 24 networks, A or B has the lowest mean cost, ties counted. Strictly lower holds in 22 of 24; one network has C exactly tied.
   - B vs. A: B is cheaper in 9, identical in 11 (the rule never triggers) and dearer by at most 0.03 % in 4.
   - B is presented as a conservative option, not shown universally better than A.
   - All of these numbers are generated macros and are audited.
4. **Two studies:** Methods state that studies 1 and 2 use separate network sets and are reported separately, never pooled. "48 new
   networks" now reads "two separate sets of 24 new networks".
5. **Reproducibility:** the paragraph now says that studies 1–2 are re-simulated separately (`multiworld.py`), not in CI.
6. **Terminology:**
   - Observed = visible supplier map (C-obs); predicted = model output; verified = predicted and then confirmed (C-ver); true graph =
     C-oracle.
   - The recommendations now say "observed links".
7. **Layout:** float-to-text spacing is reduced from the IEEEtran default to 10 pt so the added text fits in six pages. No font size was
   changed. Figures could not be enlarged further within six pages.
- **Checks:** audit 156/156 (seven new checks), independent check 14/14, 73/73 result checks, 35/35 tests, 6 pages, no overfull boxes.

## V17 review

1. **Terminology:** the abstract and Discussion now say "observed (verified) links" and the Table VI H5 row says "observed links", matching
   C-obs elsewhere.
2. **R50 vs R100:** Methods state the criterion was pre-registered for R50 only; R100 had none and is reported for comparison. The Results
   sentence and Table VI say the same.
3. **Moderate shock:** the "Moderate" label in Results is bold so that the mean-versus-median finding stands out. Its text is unchanged.
4. **Real-world savings:** the statements in the abstract and Threats to validity are kept unchanged.
- **Checks:** audit 149/149, independent check 14/14, 73/73 result checks, 35/35 tests, 6 pages, no overfull boxes.

## V16 review

1. **Abstract attribution corrected.**
   - The 88 % (cheaper) and 92 % (lower tail cost) results are now attributed to the 24-network confirmation study.
   - The 88 % / 96 % figures for predicted links raising cost are attributed to the two 24-network studies respectively.
   - The wording keeps "known (observed) links" rather than "verified links": C-obs uses the observed graph, while verification is a
     separate arm (C-ver).
2. **Table VII moderate row** now says the statistics are per-network mean cost in study 1. "A or B cheapest" (96 %) and the pairwise "C beat
   A in 2 of 24" are presented as two separate statistics.
3. **Verification.**
   - Table IV's nine policy rows were recomputed from the raw replications (mean, median, share, Wilcoxon with Holm); all match.
   - The 83 % alternate under-prediction figure is now in the audit, which now has 149 checks.
   - Independent check 14/14; 73/73 result checks; 35/35 tests.
   - Already verified in earlier rounds: 223 positives / 7.4 % prevalence, R50 and R100 (8 % / 21 %), H5–H11 values and effect sizes, the
     Table I marks and all 19 references.
- **Space:** Fig. 4 is printed 3 % narrower to keep six pages.

## Last check (V14 review)

1. **The two 8 % figures** are different measures that coincide: each is 2 of the 24 networks.
   - R50 met its criterion in 2 of 24 networks.
   - Under moderate shocks, C was cheaper than A in 2 of 24 networks.
   - Table VII now states its figure exactly: "Study 1: A or B cheapest in 96 % of networks; C beat A in 2 of 24". Both numbers are audited.
2. **R100** is described as an alternative listed in the pre-registration without a criterion of its own, checked against R50's test. It is
   not presented as an independently pre-registered hypothesis.
3. **Figures** cannot be enlarged further without exceeding six pages; they keep the earlier enlarged text.
4. **Checks:** audit 148/148, independent check 14/14, 73/73 result checks, 35/35 tests.

## Final wording corrections (V13 review)

1. **R100 criterion.** R100 is defined (optimise only at a 100 % reported loss, otherwise do nothing), and the Methods state that the same
   criterion was applied identically to R50 and R100 (pre-registered as the test for R50).
2. **Notation.** "C-ver$k$" is replaced by C-ver100 and C-ver500 throughout, matching the figures and tables.
3. **Paired tail.** The text states that the 25 replications are selected by A's outcome and that 24 of them are also among C's 25 worst.
4. **Table VI note.** It now defines the R50/R100/H8 effect: the % by which the rule's expected cost over the equal severity mix exceeds the
   cheapest policy in that network.
5. **Figures.** Restoring Figs. 1–2 to their earlier larger widths pushes the report to 7 pages. They keep the 30 % larger text from the
   readability round, and Fig. 4 was enlarged further.
- **Checks:** audit 146/146, independent check 14/14, 73/73 result checks, 35/35 tests.

## R100 and paired-tail correction (four-point review)

1. **R100 results reported.** R100 was evaluated: it is a pre-registered alternative rule in study 1, and the R50 criterion compares
   against it.
   - Under the same test, R100 met the criterion in 21 % of networks (R50: 8 %).
   - It was the best policy in 17 % of networks, with a median excess over the best of 15.9 % [IQR 8.5, 34.6].
   - The text now says neither rule is recommended, and Table VI has an R100 row and an excess-over-best effect for R50.
2. **Paired tail comparison (moderate shock).**
   - On A's 25 worst replications, A loses a mean 436 L and C 87 L *on the same replications*; C is cheaper in all 25, and 24 of the 25
     are also C's worst.
   - These 25 replications carry the whole mean saving (104 %); over the other 475 replications the mean saving is −0.8 L.
3. **Table I.** The partial "recovery optimisation" marks for Ivanov et al. (a conceptual risk-analytics framework) and Baryannis et al. (a
   review) were removed. No cited paper is marked for pre-registration.
4. **H7 CI and IQR re-checked** in the audit:
   - The IQR printed in Table VI is recomputed from the 24 per-network values.
   - The 95 % CI of the median is re-bootstrapped with a different seed (4,000 resamples) and agrees with the reported 32–70 %.
- **Checks:** audit 146/146; independent check 14/14 (now including R100); 73/73 result checks; 35/35 tests.
- **Space:** Figs. 1–2 are printed slightly smaller (their text was enlarged earlier); the decision-guide cells are tightened.

## Final corrections (five-point review)

1. **H7 statistics labelled.**
   - The text gives the 95 % CI of the median (32–70 %) and says the IQR is in Table VI.
   - Table VI gives the median [IQR] (37.4 [29.8, 81.3]).
   - These are two statistics of the same distribution, not conflicting results.
2. **Moderate worst case defined.** The figures are the mean impact over each policy's own worst 5 % of replications (25 of 500): A 436 L,
   C 87 L. The −0.8 L mean excludes A's worst 25 replications.
3. **Table I rebuilt with one paper per row** and a short description of what each paper does. Marks were re-checked against each paper's
   stated aims (abstract and indexing records):
   - Wasi et al. is a GNN benchmark for sales and production tasks, so its risk-prediction mark is now partial.
   - Taghizadeh et al. assesses resilience by simulation, so its policy-evaluation mark was removed and its cascade mark kept.
   - Baryannis et al. is a review of AI for risk management, so it is marked for risk prediction, with partial recovery.
4. **Figure 4.** Text 15 % larger again, printed 9 % wider, and panel titles shortened so they no longer collide.
5. **Independent verification.**
   - `ml/experiments/independent_check.py` recomputes R50 and H5–H10 from raw simulation rows, without the table, macro or audit code,
     and finds all 13 values in the PDF text.
   - Doing so exposed a reporting gap: the R50 criterion compares against the best of A, B, C, R50 **and R100**, but R100 had been dropped
     from the Methods text. It is restored; with R100 the independent result is 8 %, as reported.
   - All 19 references were checked against publisher, index or repository records (RePEc/IDEAS, DOAJ, arXiv, Mendeley Data, university
     repositories); authors, venue, volume, pages and DOIs match.
   - 73/73 result checks, 138/138 audit checks and 35/35 tests pass.

## Interpretation round (response to the ten-point review; no new experiment, no result changed)

New numbers come from `ml/experiments/effect_sizes.py`, computed from committed replication rows, and each is re-checked in the audit.

1. **Moderate shock (base network).**
   - Mean saving +16.7 L vs median −11.8 L is now explained: outcomes are right-skewed, C is cheaper than A in only 17 % of replications
     (cheapest policy: A 82 %, C 10 %), and in A's worst 5 % of replications A loses 436 L against 87 L for C.
   - Without those replications the mean saving is −0.8 L.
   - Conclusion stated: for moderate shocks C is insurance, not a consistent saving.
2. **Multi-world statistics.**
   - Per-network median, IQR and bootstrap 95 % CI of the median for the key comparisons, in a new Effect column of Table VI and in the
     text.
   - Mechanism for H7 with evidence: C cuts unmet demand by a median 7.4k units versus C-obs but costs 37 % more.
   - Why verification did not help (H6): the plan rarely changes (median 0.0 %), the gain is unrelated to the number of confirmed links
     (ρ = 0.09), and in study 1 even perfect link knowledge added only 0.04 Cr.
   - H6 is labelled as pre-registered for the top 500 only; the top 100 is marked as a secondary result.
3. **Real network.**
   - Practical meaning of ROC-AUC 0.65 and of its CI lower bound 0.54.
   - A hedged explanation of why links do not sharpen 7-day forecasts.
   - Explicit statement that this shows link recovery, not business value.
4. **Literature.** A "Gaps" paragraph states what each closest study leaves open, beside the restored comparison matrix.
5. **Limitations and future work.** Five specific directions.
6. **Model selection.** Keeping XGBoost is stated as a research-integrity choice, not a performance claim.
7. **Table VI.** Effect sizes added, the H6 row split, and a note that pass/fail applies per hypothesis while "partly" applies per research
   question.
8. **Managerial use.** When to use the risk model, link prediction and the MILP, with a validation caveat.
9. **Audit (138 checks).**
   - Covers the moderate-shock and per-network numbers, prevalence = 223 / 3,000, definitions of C-obs / C-oracle / C-ver, every
     citation and reference entry, and every cross-reference.
   - It caught a double-rounding error (C's worst-5 % loss is 87 L, not 88 L).
   - DOIs could not be re-resolved from this environment (doi.org and Crossref are blocked); they were checked against publisher records
     in an earlier round.
- **Space:**
  - The architecture figure moved to the repository; the system is described in one sentence.
  - The one-factor sensitivity table moved to the repository (superseded by the joint draws); its ranges remain in the text.

## Combined final version (strongest parts of V6 and V7; no new experiments, no result changed)

- **Related-work matrix restored (Table I)** in compact form, with a new PR column (pre-registered test on new networks). This is the
  dimension that distinguishes this work. The related-work prose was shortened so the table carries the comparison.
- **Kept from V7:** the abstract that leads with the confirmed findings, the plain-language "In words" explanations, the defined MILP
  symbols, the larger figure text and the full-width table of pre-registered tests with its "What it means" column.
- **Table IV (statistics):**
  - Set in footnotesize.
  - One p-value column (bootstrap p for model rows, Holm-adjusted Wilcoxon p for policy rows).
  - Consistent decimals.
- **Space recovered without losing results:**
  - The research questions are worded more tightly.
  - The conclusion points to the verdicts in Table II.
  - Two figure captions are shorter.
- **`run_all.sh`** now also re-runs the analyses of the three pre-registered studies, so the sentence "run_all.sh rebuilds every table and
  figure" is literally true.

## Readability round (response to an independent review; no new experiments, no result changed)

- **Figures:**
  - All figure text is 30 % larger. Figures were drawn 7.16 in wide and printed at 61–76 %, so labels printed at about 4–5 pt; main
    labels now print at about 6–7 pt.
  - Crowding fixed: architecture boxes widened, short E1 legends (LR / DT / RF / XGB), shorter titles and axis labels in Fig. 3.
- **Tables:**
  - Sensitivity, audit and decision-guide tables are now set in footnotesize.
  - The pre-registered-tests table is full width, with a "What it means" column that states the practical consequence of each verdict.
  - The related-work check-mark matrix was folded into the prose to make room.
- **Mathematics:**
  - Every symbol in the MILP is now defined (reliability $r_j$ and shortfall $\delta_m$ were undefined).
  - The share constraint now matches the code ($0.6\,\delta_m/\max(r_j,0.5)$).
  - Each model has a one-sentence "In words" explanation.
- **Abstract:** rewritten to lead with the confirmed findings and the recommendation. The simulated base-network ₹ figure is no longer the
  headline.
- **Results prose:**
  - Study 1–2 text shortened; the table carries the numbers.
  - A one-line mechanism explains why predicted links raise cost (at AP ≈ 0.2 most predicted links are false, so the MILP over-orders).

## Final polish (no new experiments)

1. **88 % vs 96 % resolved.** Both numbers measure the same comparison: the MILP with predicted links (C) against the same MILP on
   known links only (C-obs). 88 % is study 1 and 96 % is study 2. The abstract and results now name the comparison and the study each
   time. The separate 88 % in H5 (C-obs vs no intervention) is labelled as a different comparison.
2. **Equations checked in the rendered PDF.**
   - The indicator in Eq. (1) rendered as a wrong glyph; it now uses a bold 1.
   - The exposure formula and decision rule broke across lines; they are now displayed Eqs. (2)–(3).
   - Date ranges use "to" instead of "..".
   - Every negative number in the prose and in Tables V–VI now uses a true minus sign.
3. **Statistics table (Table IV) rewritten for readability.**
   - Consistent decimals, true minus signs and full severity labels.
   - The sign convention is stated in the caption.
   - The column is renamed "2nd cheaper", and values that round to zero print as 0.00.
4. **Simulated vs real evidence made explicit.**
   - The abstract ends by stating that all costs are simulated.
   - A "Two kinds of evidence" paragraph opens the Results.
   - Every result heading says "simulated" or "real data".
   - Table VII labels each study "Sim 1", "Sim 2" or "Real".
5. **Verified at the submission commit:** 138/138 audit, 73/73 checks and 35/35 tests pass locally. A fresh anonymous clone of the public
   repository is checked after the push.

## Earlier addition: pre-registered real-network study (study 3)

- **Why:** the remaining technical-quality weakness was that no network-level claim had been tested on real data.
- **Design:** pre-registered in `documentation/robustness/PREREGISTRATION_REAL.md` (commit ef7f316, together with the analysis code, before
  any run). On the real SupplyGraph FMCG network, catalogue links (same product group, 179 pairs) are treated as observed and the 224
  shared-plant pairs outside the catalogue as hidden upstream links.
- **Results:**

  | Hypothesis | Result | Verdict |
  |---|---|---|
  | **H9** hidden links recovered from production co-movement | ROC-AUC 0.65 [0.54, 0.78]; 88% precision in top 50 vs 37% base rate | **confirmed** |
  | **H10** neighbours' shortfall improves 7-day forecast | PR-AUC gain −0.005 [−0.013, +0.010]; p = 0.55 vs rewired graphs | not supported |
  | **H11** predicted links recover that gain | no gain to recover | not supported |

- **Paper:** RQ5 added; three rows added to Table VII; short methods and results subsections; abstract, threats and conclusion updated.
  The paper is still 6 pages.
- **Reproducibility:** CI re-runs study 3 and compares it with the committed summary. The audit now has 118 checks: H9 is recomputed
  from the raw files, and a check confirms the pre-registration predates the results.

## Earlier addition: pre-registered confirmation study (study 2)

- **Design.** 24 brand-new networks (seeds 2001–2024, new joint draw, seed 2027). Pre-registered in
  `documentation/robustness/PREREGISTRATION_CONFIRMATION.md` (commit 141dd62, before running).
- **New arm.** Verify-then-optimise: check the top-100/500 predicted links and keep only real ones.
- **Results** (Table VII, Fig. 5):

  | Hypothesis | Result | Verdict |
  |---|---|---|
  | **H5** C-obs beats no intervention under severe shocks | cheaper in 88%, lower CVaR95 in 92% | **confirmed** |
  | **H7** Unverified predicted links hurt | costlier in 96% | **replicated** |
  | **H6** Verification adds value | 50% / 38% (top 500 / top 100) | **not supported** |
  | **H8** Severity rules meet the strict criterion | R-obs 54%, R-ver 62% | **not supported** |

  R-obs was still the most frequent best policy (42%), 0.7% above the best in the median network, with 23% lower tail cost than doing
  nothing.
- **Paper changes.**
  - The study-1 exploratory claim is replaced by the confirmed H5.
  - The recommendation is corrected: link prediction maps hidden exposure; it is not an optimiser input.
  - New "all pre-registered tests" table.
  - Fig. 5 now combines both studies.
  - The study-1 detail table and the ablation table were folded into the text to stay at 6 pages.
- **Audit.** Extended to **108** numbers. It includes the 43,200 confirmation rows and checks that pre-registration 2 predates its
  results.


Final PDF: `Supply_Chain_Black_Box_IEEE.pdf` (6 pages including references, IEEE two-column). It compiles with no errors, no overfull
boxes and no undefined references, and all pages were inspected visually.

## Response to each priority action

| Review item | What was done | Evidence |
|---|---|---|
| **1.** Table VIII heading used "C−A saving" against an A−C convention; reconcile ranges with every row | • Column renamed to "A−C saving" for both severe (Cr) and mild (L); caption defines the sign (positive = C cheaper).<br>• The text now enumerates every row: 2.58–4.35 Cr across the 11 cost/capacity/visibility/base rows; 4.20/3.47 Cr for alternate-failure ×0.5/×2 (different random stream); 0.21/7.74 Cr for 30/90-day outages.<br>• Mild column: −0.81 to −0.83 L in 13 rows, 0.00 L at 30 days, −5.12 L at 90 days. | Table VI in the paper; `tables/sens.tex` |
| **2.** Test the frozen policy on independently generated networks with jointly varied economic/structural parameters; report expected cost and downside risk before recommending a severity rule | **New pre-registered study.**<br>• Design: 24 networks (seeds 1001–1024); joint Latin-hypercube draws of visibility, overhead, penalty, interruption, duration, spare capacity and alternate risk; frozen policy; 100 CRN replications; 72,000 simulations.<br>• Outcomes: expected cost and CVaR95.<br>• Decision criterion fixed in advance. | `documentation/robustness/PREREGISTRATION.md` (commit 220b84e, before any run); `ml/experiments/multiworld*.py`; `experiments/multiworld/` |
| **3.** Prediction-to-action audit (alternate-risk calibration, decision timing); keep the real-vs-simulated distinction | **New Table VIII.**<br>• Alternate-risk calibration in the base network and across 24 worlds.<br>• Decision timing: detection, order and delivery days vs the first shortage.<br>• Monthly rule D1 back-tested across 24 worlds.<br>• The real-vs-simulated distinction is kept throughout. | `experiments/prediction_action/`, `experiments/multiworld/summary.json` |
| Reproducibility: "documented routes, not independently executed"; link must open without sign-in | • Public GitHub Actions workflow re-runs the pipeline on GitHub-hosted machines at every push. It downloads and hash-checks DataCo, regenerates the synthetic data (byte-identical), re-trains E1 (identical metrics), and runs 73 checks, the 98-number audit and 35 tests.<br>• A fresh anonymous clone was tested: it found and fixed a real bug (tests failed in a fresh clone because a gitignored SQLite folder was missing).<br>• Exact version pins; README "Reproduce in 10 minutes" section.<br>• Repository confirmed public (HTTP 200 without credentials). | CI run [46260943827](https://github.com/SamarthKamat/AIML-PROJECT/actions/runs/46260943827) (14/14, 73/73, 87/87 at that commit, 35/35); `experiments/REPRODUCTION_CHECK.md` |
| Achievement: monthly mitigation rule shows no operational benefit | Back-tested across 24 worlds: cheaper than monitor-only in 54% of worlds, median −0.3%. Reported as no demonstrated benefit. | Table VIII |
| Technical quality: one network, one-factor sensitivity | Addressed by the 24-world joint-draw study. | Table VII, Fig. 5 |

## What the new study found (pre-registered outcomes, joint draws)

- **R50 not recommended.** The severity rule met its criterion in **8%** of worlds (target 80%).
- **Cost–risk trade-off.**
  - The rule-based policy B had the lowest expected cost over the severity mix in **67%** of worlds.
  - The optimisation policies had the lowest tail cost (CVaR95) most often (C: 71%).
- **Severe shocks:** C was cheaper than A in **46%** of worlds but had lower CVaR95 in **79%**.
- **Base-network attribution did not generalise.**
  - Predicted links raised severe-shock cost in **88%** of worlds (median ₹0.28 crore).
  - Perfect link knowledge still helped (median ₹0.04 crore).
- **Exploratory (labelled, not pre-registered).** The MILP using only observed links beat A in **92%** and B in **79%** of worlds for
  severe shocks, with lower CVaR95 than A in 92%.
- **Paper's recommendation, revised accordingly:** optimise for severe shocks on verified links; use link prediction to choose which
  suppliers to verify, not as optimiser input.

## Other changes

- **Paper restructured to fit 6 pages:**
  - RQ4c added to the research map.
  - New Table VII (multi-world), Table VIII (audit) and Fig. 5.
  - The link-prediction table and the wide nine-scenario table were folded into the text, with their numbers kept.
  - Related-work table condensed.
- **Figure 4** shows impact, unmet demand, minimum service and cheapest policy, with the requested caption.
- **Report-number audit** extended from 87 to **98** checks: multi-world numbers recomputed from 72,000 raw rows, and the
  pre-registration timing checked from git history.
- **README:** reproduction section, CI badge, data-access steps.
- **AI-use declaration** updated (still accurate; see `AI_USE_DECLARATION.md`, including the course-policy note).

## Not verifiable from this environment

- **Live Render site:** this environment's network blocks `onrender.com`.
- **Exploratory findings:** they need their own pre-registered confirmation.
- **Course AI-content limit:** the 20% limit in the template is not met on the git evidence. See `AI_USE_DECLARATION.md`.
