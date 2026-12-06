# DECISIONS.md

**Purpose:** Append-only project decision log. Every gate outcome, every resolution of an OPEN_QUESTIONS.md item, every deviation from plan, and every "surprising result" investigation gets an entry here — this file is the reproducibility appendix and the project's memory (per CLAUDE.md §6, §11).
**Convention:** Newest entries at the bottom. Entries are never deleted; corrections are new entries referencing the one being corrected. Each entry: date, ID (if resolving an OPEN_QUESTIONS.md item), decision, one-paragraph rationale, who decided.

---

## PENDING — Must resolve before Phase 0 begins

Per IMPLEMENTATION_PLAYBOOK.md, these four are cheap to decide now and expensive to retrofit later. Nothing in Phase 0 should start until this section is empty.

*(All four resolved — see RESOLVED section below. This gate is now clear.)*

## DEFERRED — Resolved empirically during Phase 0, or at a later named checkpoint

These don't block the start of Phase 0 but must be resolved before the module/phase noted, per OPEN_QUESTIONS.md's blocking summary.

- **Q-DATA-01** (group identifier availability) — resolved by the Phase 0 audit (E1); blocks conformal/grouped.py.
- **Q-DATA-03** (feature leakage dictionary) — resolved during Phase 0 (E2); blocks features.py.
- **Q-STAT-01, Q-STAT-02, Q-CONF-02, Q-DATA-02** — resolved as outputs of Gate 1 (E4/E5).
- **Q-COMP-01** (hardware inventory) — resolved before Phase 2 planning.
- **Q-PUB-01, Q-PUB-02** — resolved before the Phase 3 arXiv preprint.
- **Q-REPO-02, Q-REPO-03** — resolved before first public repository push.

## RESOLVED

<!--
### YYYY-MM-DD — [Q-ID or topic]
**Decision:** [what was decided]
**Rationale:** [why, one paragraph — do not reference any result this decision could affect]
**Decided by:** Sidh [/ with guide / at Gate N]
**Supersedes:** [none, or reference to prior entry]
-->

### 2026-08-01 — Q-METH-01: Prediction target definition
**Decision:** Regress raw log-risk, including floor/sentinel values, as the primary target. No censoring/two-part model at this stage.
**Rationale:** Matches every prior paper on this dataset, which is required for E5 baseline validation (our metric implementation is only trusted once it reproduces published challenge scores). Revisit only if the Phase 0 audit (E1) shows floor mass is large enough to distort near-threshold interval semantics — that check happens regardless, per E1's specified deliverables.
**Decided by:** Sidh.
**Supersedes:** none.

### 2026-08-01 — Q-METH-02: Prediction cutoff / lead-time rules
**Decision:** Replicate the original challenge's cutoff rules exactly as primary; custom cutoffs may be added later as a secondary, clearly labeled analysis, never as a substitute for the primary replication.
**Rationale:** Direct prerequisite for E5's baseline validation and the standard defense against REVIEWER_CHECKLIST EV1 ("why these thresholds?") — the answer is "these are the challenge's own definitions, and we prove we implemented them correctly by matching published scores."
**Decided by:** Sidh.
**Supersedes:** none.

### 2026-08-01 — Q-METH-03: Interval sidedness
**Decision:** Support both one-sided (upper bound) and two-sided intervals from the start of the conformal module's design. Two-sided is the default descriptive/coverage-table presentation (comparability with the CQR/conformal literature); one-sided upper bounds feed the decision-cost evaluation (E15), since underestimating risk is the operationally dangerous error.
**Rationale:** Dropping either mode weakens a different part of the paper — two-sided for comparability (REVIEWER_CHECKLIST M4), one-sided for the operational decision story (X4). Cost is low since the conformal API was already designed to accommodate both (SOFTWARE_ARCHITECTURE.md Appendix B).
**Decided by:** Sidh.
**Supersedes:** none.

### 2026-08-01 — Q-SEL-02: Evaluation split(s) used
**Decision:** Use both a self-made, randomly sampled exchangeable split (E9) AND the official biased test set (E10, E11), with pre-declared, distinct roles: the self-split validates that the conformal implementation is correct where its assumptions hold; the official test set demonstrates the selection-bias problem and the weighted correction.
**Rationale:** This is the single highest-leverage decision of the four for defensibility. Without E9, any coverage failure observed on the official test set (E10) is indistinguishable from an implementation bug rather than evidence of selection bias — this is REVIEWER_CHECKLIST's X2, flagged as one of the sharpest available attacks on the paper's headline contribution. Both splits were already budgeted as separate experiments in EXPERIMENT_PLAN.md, so this adds no new scope, only the explicit commitment to run and report both.
**Decided by:** Sidh.
**Supersedes:** none.

---

### 2026-09-15 — Phase 3 Design Review: Q-CONF-01 (calibration unit)

**Decision (part i — exchangeability unit):** One nonconformity score per event, with calibration performed separately for each prediction horizon. Scores from the same event at different horizons are NEVER pooled into a single calibration set.

**Decision (part ii — calibration population):** Calibration draws from the full eligible training pool, NOT a high-risk-only subset. This is recorded explicitly so that the n_cal collapse scenario flagged in the Phase 1 (E4) report — where restricting calibration to the high-risk stratum would reduce n_cal from ~2,600 to ~73 and make the calibration variance term non-negligible — is documented as deliberately avoided, not merely unencountered.

**Rationale:** Our multi-horizon structure is not classical multi-horizon forecasting (where each horizon targets a different future value); both horizons target the same quantity — the event's final risk — from different information sets. It is therefore structurally a clustered/hierarchical problem (multiple correlated views of one unit), not a streaming time-series problem. Two independent literatures converge on the same answer for this structure: (a) the hierarchical conformal literature identifies "subsampling once" (one score per unit) as the construction with exact finite-sample validity, holding without requiring intra-unit exchangeability, and explicitly warns that naive pooling of correlated within-unit scores breaks the uniform-rank property and produces systematic under- or over-coverage; (b) in genuine online multi-horizon forecasting, multi-step Conformal PID calibrates separately per horizon as its baseline valid design, with cross-horizon information sharing offered only as an efficiency improvement, never as a validity requirement. The acknowledged cost of subsampling-once — discarded data and higher variance — is accepted, and is precisely why part (ii) preserves the full calibration pool rather than shrinking it further.

**Explicitly NOT adopted, with reasons:** (1) Full Conformal PID online-control machinery — built for streaming non-stationary forecasting; this is a static historical benchmark, so it is the wrong tool. (2) Bonferroni or joint multi-horizon coverage corrections — inapplicable, because this project reports per-horizon coverage separately (E16) and never claims a joint simultaneous guarantee across horizons; correcting for a claim we do not make would be inappropriate. (3) Repeated subsampling / double conformal (quantile-of-quantiles) with mission as the clustering unit — legitimate and literature-grounded, but adopting it as the primary method would further reduce effective calibration size against the same precision constraint that already forced the Gate 1 PIVOT dropping E13. Logged instead as the specific method to use for the Q-STAT-03(c) cluster-robustness sensitivity check in E17.

**Decided by:** Sidh, at the Phase 3 design review.
**Supersedes:** none (first resolution of Q-CONF-01).

---

### 2026-09-15 — Phase 3 Design Review: Q-SEL-01 (weight construction)

**Decision:** Rule-derived deterministic weights are the PRIMARY method, constructed directly from the two selection criteria empirically confirmed in Phase 0 (the latest-CDM-within-1-day recency filter, and the measured high-risk enrichment ratio). Classifier-estimated propensity weights are implemented as a SECONDARY robustness comparison only, following the standard construction ŵ(x) = p̂(x)/(1 − p̂(x)) where p̂ is a probabilistic classifier (logistic regression and/or random forest) trained to discriminate calibration-pool events from official-test events on safe covariates.

**Agreement between the two specifications is quantified by the maximum multiplicative divergence** γ̂ = sup_x max{ ŵ(x)/w(x), w(x)/ŵ(x) }, treating the rule-derived weight as the oracle. γ̂ → 1 indicates the estimated weight is well specified and corroborates the rule-derived construction; large γ̂ indicates classifier misspecification or overfitting. Both the γ̂ value and a side-by-side coverage comparison under each weight specification are reported.

**Manuscript language requirement (binding):** the exact finite-sample coverage claim is entitled to be made ONLY for the rule-derived weights. Results under classifier-estimated weights must be explicitly labeled as carrying a weaker, non-exact guarantee. The two must never be presented as interchangeable or reported under a single blanket validity claim.

**Rationale:** The known-versus-estimated distinction is not a technicality but a difference in guarantee class. With an exactly known likelihood ratio, weighted conformal prediction attains exact finite-sample marginal coverage for any n, with no parametric or asymptotic assumptions. Once the ratio must be estimated, that exactness is lost: coverage degrades in proportion to weight-estimation error (bounded by the L1 error of ŵ against w*), and parts of the literature relax the criterion to asymptotic/PAC validity precisely because finite-sample guarantees are unavailable in that regime. This project's selection mechanism was documented by the dataset's creators and independently confirmed empirically in Phase 0 (2.49× high-risk enrichment; 100% vs. 71.9% on the recency axis), placing it in the strongest available regime. There is direct precedent for treating a known selection mechanism this way: in settings where the analyst knows the test input distribution in closed form, the literature states this "absolves the need for density estimation" and permits computing the weights exactly, without density-ratio estimation error. The oracle-versus-classifier comparison adopted here as the robustness check is itself the validation procedure used in the foundational weighted-conformal paper.

**Decided by:** Sidh, at the Phase 3 design review.
**Supersedes:** none (first resolution of Q-SEL-01).

---

### 2026-09-15 — Phase 3 Design Review: Q-SEL-03 (weight diagnostics, clipping, and positivity)

**Decision (A — mandatory diagnostics).** Every weighted result in E11 (and E12's weighted variant) reports, without exception:
1. Raw calibration size n AND effective sample size n̂ = (Σ wᵢ)² / Σ wᵢ², side by side.
2. Pareto k̂ tail-shape diagnostic, fitted to the upper tail of the weight distribution, interpreted on the standard bands: k̂ < 0.5 stable (finite variance); 0.5 ≤ k̂ < 0.7 usable but flagged; k̂ > 0.7 unreliable, clipping required; k̂ > 1 weight mean does not exist, importance weighting invalid.
3. Weight distribution summary (five-number summary) plus a weight histogram/density figure.
4. Absolute Standardized Mean Difference (ASMD), post-weighting, computed specifically on the two covariates Phase 0 (E1) identified as divergent between splits — risk level and time-to-TCA of the latest CDM — with the conventional < 0.1 threshold indicating adequate post-weighting balance.

Reporting n̂ alongside n is required because the Gate 1 finding that precision is capped by test-set size rather than calibration size was established for UNWEIGHTED calibration; a skewed weight distribution could reduce effective calibration size enough to revive calibration-side precision as a binding constraint. This must be visible in the results, not discovered afterward.

**Decision (B — clipping, conditional).** Clipping is NOT applied prophylactically. It is triggered only when the Pareto k̂ diagnostic indicates instability (k̂ > 0.7). If triggered: clip at a pre-registered bound B, compute the induced clipping bias directly as Δ_B = 1 − mean(min(w, B)) over the calibration sample, and evaluate at an inflated target coverage level incorporating Δ̂_B, reporting the clipped fraction, B, and Δ̂_B alongside the result. If k̂ falls in the ambiguous 0.5–0.7 band, the maximum weight ratio Q_S = max wᵢ / Σ wᵢ is computed as a secondary tiebreaker (a value exceeding roughly 0.01 flags severe concentration).

**Explicitly NOT adopted:** the full CLISF/CWCP apparatus (clipped function class, structural risk minimization over B, Rademacher complexity penalty). That machinery exists to control damage from *learning* an unbounded density ratio via least-squares importance fitting. The primary weights here are not learned — they are a deterministic function of two documented, low-dimensional criteria — so there is no function class to bound and no estimator overfitting to guard against. Only the bias-correction *idea* (Δ_B and coverage inflation) is borrowed, which is arithmetic on already-known weights. Full CLISF remains a documented fallback if the secondary classifier-estimated weights prove unstable, and is noted as such in the limitations rather than built.

**Decision (C — positivity / low-support test events).** Test events are partitioned into a supported region (adequate calibration support) and an unsupported region (effectively zero weight support), using a pre-registered operational threshold fixed before results are inspected. The coverage guarantee is reported as holding on the supported region, and the manuscript must SAY SO explicitly rather than implying a whole-population claim. The unsupported subpopulation is reported with its count and characteristics (mission and risk-band composition), never silently dropped. Rationale: exclusion without disclosure silently redefines the target population — the causal-inference literature is explicit that trimming shifts the estimand to the trimmed subpopulation — so the scope narrowing must be stated in the claim itself. This mirrors the selective/rejection-CP construction of guaranteeing coverage on the supported domain while formally flagging the unsupported one.

**Decided by:** Sidh, at the Phase 3 design review.
**Supersedes:** none (first resolution of Q-SEL-03).

---

### 2026-09-15 — Phase 3 Design Review: Q-STAT-04 (multiple-comparison policy)

**Decision:** Hierarchical policy. Exactly ONE primary confirmatory contrast is formally tested: naive versus selection-bias-weighted marginal coverage on the official test set (the E10 vs. E11 comparison). Every other comparison — across nominal levels, across base learners, across methods (split conformal vs. CQR), across horizons — is reported descriptively with confidence intervals and is NOT subjected to formal hypothesis testing. This policy is fixed before Phase 3 results are inspected and is stated as such in the manuscript's methods section.

**Rationale:** The evaluation grid produces dozens of possible comparisons; without a declared primary, any "significant" finding is attackable as multiplicity-driven. Declaring a single confirmatory contrast, pre-registered, is the standard defense and matches how rigorous applied papers handle this. Should a secondary formal comparison later prove necessary (e.g., interval-width efficiency across methods), applying a Bonferroni correction to paired tests has direct precedent in the recent conformal-prediction evaluation literature — but this is a documented fallback, not part of the current plan.

**Decided by:** Sidh, at the Phase 3 design review.
**Supersedes:** none (first resolution of Q-STAT-04).

---

### 2026-09-15 — Phase 3 Design Review: Q-PUB-04 (pre-registration mechanism)

**Decision:** Two-track. (1) BLOCKING and satisfied now: pre-registration of primary endpoints, success margins, thresholds, and analysis choices via dated, git-timestamped entries in this file (`DECISIONS.md`), which is sufficient to unblock Phase 3 execution. (2) NON-BLOCKING, assigned to Sidh as a parallel task: public OSF pre-registration citing the relevant git commit SHA, to be completed before the Gate 2 arXiv preprint. Phase 3 execution does NOT wait on the OSF registration, and no Claude Code loop invocation may treat its absence as a blocker.

**Rationale:** The git-timestamped internal record is auditable and sufficient for the target venues. A public registration is a genuine differentiator against forking-paths criticism and unusual in this subfield, but it requires an external account and human action, so it must not gate automated execution. Note for the record: a literature check found no source connecting pre-registration practice specifically to conformal prediction — this decision rests on general scientific-practice grounding, not a CP-specific precedent, and the manuscript should not imply otherwise.

**Decided by:** Sidh, at the Phase 3 design review.
**Supersedes:** none (first resolution of Q-PUB-04).

---

### 2026-09-15 — Phase 3 blocking gate cleared

All five items flagged by the CLAUDE.md §13 loop as blocking Phase 3 (Q-CONF-01, Q-SEL-01, Q-SEL-03, Q-STAT-04, Q-PUB-04) are now RESOLVED above. E9–E11 may proceed. The batch boundary at E11 (Gate 2) remains in force: execution stops there for review regardless of outcome.

**Decided by:** Sidh.

---

### 2026-09-16 — GATE 2 DECISION: Contribution 1 (weighted conformal correction)

**Decision: GO**, scoped precisely as follows.

**What is confirmed and publication-ready:** Two-sided marginal coverage validity is restored by rule-derived weighted conformal prediction on the official (selection-biased) test set. This is the project's primary, pre-registered contrast (Q-STAT-04) and it passed cleanly:

- E9 (self-split, exchangeable, two-sided): coverage ≈ nominal for all four base learners (|gap| ≤ 1.1pp) — the conformal machinery is validated as correct where its assumptions hold, before it is asked to handle the harder case.
- E10 (naive, official biased test, two-sided): under-covers by 4.2–6.4pp across all four learners — the selection-bias problem, empirically demonstrated, not merely asserted from the challenge paper's documentation.
- E11 (rule-derived weighted correction, two-sided): restores coverage to within ~0.5pp of nominal for GBM, GRU, and MC-dropout; persistence lands at +2.6pp (conservative but valid).
- Primary formal test (McNemar, persistence, 90%, two-sided, pre-registered per Q-STAT-04): E10 0.858 → E11 0.926, p = 5.6e-45, 148 events flipped uncovered→covered, 0 the reverse.
- Weight diagnostics clean throughout: rule weights k̂ = −2.34 (stable), n̂ = 1530 of n = 2391 (no calibration-precision collapse — the Gate 1 concern did not materialize), zero clipping triggered, zero unsupported (positivity-violating) test events. Classifier (secondary) weights independently confirmed stable (k̂ = 0.17); γ̂ ≈ 1.04e6 reflects genuine substantive disagreement between the two weight specifications, not numerical instability in either, corroborating that the exact finite-sample claim rests on the rule-derived weights alone (per the Q-SEL-01 resolution).

> **[ANNOTATION 2026-10-01 — exact E9 figures]** "|gap| ≤ 1.1pp" above: the exact largest two-sided
> |gap| on the E9 self-split is **1.18 pp** (GBM at 80%, gap −1.1753 pp; `e9_machinery_validation`,
> F03). "≤ 1.1pp" understates it by 0.08 pp. No verdict changes: E9 is an exactness check and the
> 95% CP interval still contains nominal in that cell. (Found while annotating, recorded but not
> annotated in place: the one-sided "gaps ≤0.8pp" in the next paragraph is **0.82 pp** (GBM at 90%)
> per F03.) See the 2026-10-01 record-annotation entry, item 5.

**Manuscript scoping (binding):** the paper's exact-coverage claim for Contribution 1 is stated for TWO-SIDED intervals only. This was always the design of the pre-registered primary contrast; this entry makes it explicit given the one-sided finding below, so the two are never conflated in writing.

**Second, honest finding — not a blocker, a secondary result:** the weighted correction does NOT restore one-sided (upper-bound) coverage for GBM, GRU, or MC-dropout, despite the one-sided conformal code path being independently validated as correct under exchangeability (E9 one-sided: PASS for all three, gaps ≤0.8pp). This is therefore a real, shift-driven phenomenon, not an implementation bug, and is reported in the manuscript as a secondary finding: selection-bias-corrected weighted conformal prediction restores two-sided marginal validity but not one-sided upper-bound validity under this dataset's selection mechanism. Persistence's one-sided numbers are excluded from this finding and carry a separate, distinct caveat (below) — the two must not be reported together as if they share a cause.

> **[ANNOTATION 2026-10-02 — exact E9 one-sided figure]** "gaps ≤0.8pp" above: the exact largest
> one-sided |gap| on the E9 self-split (learned models) is **0.82 pp** (GBM at 90%: coverage
> 0.8918, gap −0.8180 pp; `e9e11_coverage`, `E9_selftest`, upper; F03). "≤0.8pp" understates it by
> 0.02 pp. No verdict changes: the 95% CP interval [0.8787, 0.9040] contains nominal, and all 9
> one-sided cells pass. This closes the item the 2026-10-01 annotation above recorded but did not
> annotate in place.

**Persistence one-sided caveat (distinct issue, diagnosed, not a shift effect):** persistence's one-sided coverage is degenerate under exchangeability itself (E9 one-sided: FAILS at 80%/90%, identical coverage 0.9376 at both). Root cause verified directly: 65.9% of persistence's signed nonconformity scores equal exactly zero (final risk equals the last pre-cutoff risk, typically both at the risk floor), producing a point mass that makes the 80th and 90th score percentiles coincide. This is a property of the persistence predictor's residual distribution, not of the conformal machinery or the selection-bias correction. No fix was applied (out of scope for Phase 3); a randomized/smoothed conformal quantile is the standard remedy if persistence one-sided intervals are needed later. Persistence's one-sided results are excluded from any coverage claim in the manuscript pending that fix, if pursued.

> **[ANNOTATION 2026-10-01 — one-sided finding, per level, under the final criterion]** The
> "second, honest finding" above states that weighting does NOT restore one-sided coverage for GBM,
> GRU and MC-dropout, without a per-level breakdown. Under the final H1 criterion (coverage ≥
> nominal, tested on the CI upper bound; 2026-09-21), applied per level to the committed
> `e15_bound_coverage_table` (all-supported population, n = 2,167, 3 seeds):
> - at **90% and 95%**, 6 of 6 cells are **not restored** — the statement above is correct there;
> - at **80%** the naive arm has **no deficit to restore**, and the rule-weighted arm's CI lies
>   **wholly below nominal**: GBM 0.8210 → 0.7590 (−6.20 pp; weighted 95% CP [0.7404, 0.7768]),
>   GRU 0.8210 → 0.7631 (−5.78 pp; [0.7446, 0.7809]), MC-dropout 0.8091 → 0.7623 (−4.68 pp;
>   [0.7438, 0.7801]). Weighting **creates** a one-sided deficit there. The verdicts are the same
>   under the table's bootstrap intervals.
>
> This is the same pattern as one-sided CQR (E17 close-out, item 2). The unified framing is recorded
> in the 2026-10-01 record-annotation entry, item 1. The Gate 2 decision itself is unaffected: its
> exact-coverage claim was always two-sided.

**Consequence flagged forward to Phase 5 (not resolved here):** E15's decision-cost evaluation was designed to consume the one-sided upper bound specifically, since underestimating risk is the operationally dangerous direction. Given the one-sided finding above, E15 must either (a) use the two-sided interval's upper edge in place of a dedicated one-sided bound, or (b) explicitly incorporate the one-sided under-coverage as a stated caveat on any decision-cost result that relies on it. This decision is deferred to the Phase 4/5 design review, not made now — logged here so it is not rediscovered late.

**Rationale for GO despite the one-sided gap:** the pre-registered primary contrast was always two-sided; it passed decisively, with validated machinery, clean diagnostics, and no leakage or bias-source ambiguity. The one-sided result is a genuine, interesting, non-obvious finding about the boundary of when selection-bias correction works — arguably a bonus result for the paper, provided it is framed as a discovered scope limitation rather than smoothed over. Holding Gate 2 open pending a full resolution of the one-sided asymmetry would block a clean, publishable, already-validated result over a question that belongs to Phase 5's decision-cost design, not to Contribution 1's core validity claim.

**Phase 4 (E14, label-noise sensitivity) may proceed.** E12 (CQR) and E13 (already skipped per Gate 1) may also proceed per the existing execution order.

**Decided by:** Sidh, at Gate 2.
**Supersedes:** none (first Gate 2 decision).

---

### 2026-09-16 — E12 (CQR) manuscript disposition + cross-experiment synthesis of the weighting correction

**Decision (E12 disposition):** CQR is reported in the manuscript as a **secondary result with two
separated claims**:
1. **Efficiency finding** — CQR produces ~4x narrower, adaptive intervals at equal nominal coverage
   versus split conformal (width tracks predicted risk; machinery validated via the exchangeable
   self-test diagnostic, which hits nominal at all levels).
2. **Coverage-validity caveat (honest)** — CQR, both naive and weighted, fails to achieve valid
   coverage on the official test set; weighting does not restore it and shows a small,
   directionally consistent (weighted <= naive at all three nominal levels) but **not
   formally-significance-tested** negative effect. Reported as a caveat, not a fixed method.

**No further engineering** is spent trying to fix weighted-CQR's coverage in Phase 3 or 4. It is
logged as an **open methodological question for the manuscript's discussion/limitations** section.

**Cross-experiment synthesis (scope of Contribution 1's claim).** Rule-derived weighting is now:
- **CONFIRMED to restore validity** for **two-sided split-conformal marginal coverage** (Gate 2, E11);
- **CONFIRMED NOT to restore validity** for two independently-tested variants —
  (i) **one-sided split-conformal upper bounds** (E11 diagnostic: shift-driven, machinery validated),
  and (ii) **CQR of either sidedness** (E12: shift-driven, machinery validated on self-test).

The manuscript's **Contribution 1 claim is scoped precisely to two-sided split-conformal marginal
coverage**. The one-sided and CQR results are reported as honest secondary findings about the
**boundary conditions** of the selection-bias correction — NOT folded into the primary claim.

**Rationale:** each of the three settings shares validated machinery (self-test/exchangeable
coverage ~ nominal), so the differences are real properties of the correction, not artifacts. A
tightly-scoped primary claim plus transparent boundary findings is more defensible against a hostile
reviewer than an over-broad claim.

**Decided by:** Sidh.
**Supersedes:** none (first E12 disposition; refines the Gate 2 scoping to add the CQR boundary case).

> **[ANNOTATION 2026-09-18 — scope correction]** Item (ii) above says weighting fails for "CQR of
> **either sidedness**". The E12 run (`run_e12`) computed **two-sided CQR only**; one-sided CQR was
> never computed or validated at E12. The supported claim is therefore for two-sided CQR. One-sided
> CQR is first built and validated in E15 (E15 pre-registration §5), and whatever it shows is
> recorded there, not back-filled here. No number changes.

> **[ANNOTATION 2026-10-01 — superseded wording]** Claim 2's "a small, directionally consistent …
> negative effect" is **superseded** by the E17 item-2 wording, confirmed by Sidh on 2026-09-21
> ("E17 item 2 confirmed", Part A): weighting lowers CQR coverage in **both** sidedness arms at
> **every** level (two-sided −1.62 / −0.60 / −1.37 pp; one-sided −5.55 / −1.43 / −2.06 pp at
> 80 / 90 / 95%); the one-sided decreases are larger at every level; and only one-sided CQR gains a
> deficit it did not have (at 80%). "Small" does not describe −5.55 pp. Synthesis item (i) above
> ("one-sided split-conformal upper bounds … NOT restore") is likewise refined by the per-level
> annotation on the Gate 2 entry: at 80% weighting creates a one-sided deficit. See the 2026-10-01
> record-annotation entry, items 1 and 3.

### 2026-09-16 — Q-LBL-02: covariance-rescaling grid semantics (label-noise, E14)
**Decision:** The **primary** covariance-rescaling grid uses a **single scalar factor applied to the
combined/total covariance** (option (a)), matching the grid already scoped in EXPERIMENT_PLAN.md E14
(≈0.8x–2.0x). A **debris(secondary)-object-only variant (option (c)) is an explicit stretch goal**,
not required for Gate 3.
**Rationale:** keeps E14 tractable within the remaining project timeline while still delivering the
primary sensitivity-curve result Contribution 2 needs; the per-object 2-D grid (option (b)) is not
pursued.
**Decided by:** Sidh.
**Supersedes:** none. **Note:** Q-LBL-02 was `Blocks implementation: No` and was not in the DEFERRED
list (only Q-LBL-01 was, bundled with Q-DATA-05); this entry resolves it for the record ahead of E14.

### 2026-09-16 — Q-LBL-03: rescaled labels used for evaluation only (label-noise, E14)
**Decision:** **Evaluation-only** (option (a)). Rescaled labels are used **solely to re-evaluate the
already-fit E9–E12 conformal machinery's coverage** under label noise; models are **never retrained**
on rescaled labels in this project.
**Rationale:** this directly answers Contribution 2's actual question — does known label noise
threaten an already-computed validity claim — at far lower cost than retraining, and avoids
conflating it with the broader question of how label noise affects *what models learn*, which is
logged as **explicit future work**, not in scope.
**Decided by:** Sidh.
**Supersedes:** none. **Note:** Q-LBL-03 was `Blocks implementation: No` and was not in the DEFERRED
list; resolved here for the record ahead of E14.

### 2026-09-16 — Assumption A4 / Q-LBL-01: PARTIAL HOLD → scoped M7; Q-DATA-05 resolved with it

**Status of this gap:** Assumption A4 was flagged at the Phase 0 checkpoint and its disposition was
explicitly reserved for Sidh; the E3 spike ran but no hold/partial/fail call was ever recorded. The
DEFERRED list's "resolved by the Phase 0 spike (E3)" was therefore inaccurate — the spike produced
*evidence*, not a *decision*. The §13 loop correctly halted at E14 on this. This entry closes it.

**DECISION (A4):** Assumption A4 (Pc recomputability from public CDM fields) is resolved as
**PARTIAL HOLD**.

**Evidence on record (from the E3 Phase 0 findings, not re-derived here):**
- **65.0%** of the stratified E3 sample fell within the pre-registered ±0.5 log10-risk tolerance
  (**56.8%** excluding floor-to-floor comparisons) — **below** the pre-registered 80% bar, **above**
  the 50% floor that would constitute an outright fail. This is squarely the pre-registration's
  named "partial hold" band.
- The Pc computation engine itself was **independently validated**: toy-geometry tests agree to
  ~1e-3, and the reported `miss_distance` is reproduced at Pearson **r ≈ 1.0**. The partial hold is
  therefore about *input-field fidelity under anonymisation*, not about a broken implementation.
- Required fields are **essentially complete**: 0.0068% of training CDMs are missing any required
  field.
- Agreement is **strongly stratum-dependent**, and critically is **best in the operationally
  relevant high-risk band** (median |Δ| ≈ 0.06 in the (−6, 0] risk stratum) and **worst in the
  deep-safe tail** — the opposite of the pattern that would make this finding disqualifying.

**DECISION (Q-LBL-01):** resolved as **option (b), SCOPED M7**. Contribution 2's label-noise
sensitivity analysis (E14) is conducted on the **complete-covariance-field subset**, with **primary
analytical focus on the operationally relevant risk stratum** where Pc recomputation is empirically
most reliable.

**Rationale:** this is not a retreat from full-dataset generality — it is a scope match to where the
evidence actually supports the claim. The stratum-dependence itself becomes a **reported finding**
(label-noise sensitivity is characterizable specifically in the regime that matters for
collision-avoidance decisions), not merely a limitation. Scoping the claim to where the label
reconstruction is demonstrably faithful is the same discipline applied at Gate 2, where
Contribution 1's exact-coverage claim was scoped to two-sided split-conformal marginal coverage
rather than asserted broadly.

**DECISION (E3 pre-registered tolerance):** **CONFIRMED as-is, unrevised** (±0.5 log10-risk
per-CDM criterion; 80% sample-level bar). It correctly and honestly discriminated a real partial-hold
result. There is **no basis to loosen it now that its output is known** — doing so would be exactly
the forking-paths problem pre-registration exists to prevent (CLAUDE.md §3: never adjust a procedure
after seeing its result, and never justify a change by reference to the result it would change).
The PROPOSED pre-registration entry dated 2026-08-01 is annotated as confirmed by this entry.

**DECISION (Q-DATA-05, missing-field policy):** resolved **concurrently and consistently**: the
**M7-eligible complete-field subset defines the labelnoise scope directly**. No imputation, no
fabrication, no smoothing over missingness (CLAUDE.md §10) — events lacking required covariance
fields are out of E14's scope by construction, and the 0.0068% missingness rate means this excludes
almost nothing.

**BINDING REQUIREMENT ON E14:** E14 **must** include an explicit **representativeness check**
comparing the M7-eligible subset's label/risk distribution against the **full official test set**,
reported as a **named table and figure**, not merely asserted in prose. A scope restriction that is
not quantified is an undisclosed change of estimand (the same reasoning already recorded for the
positivity partition in Q-SEL-03(C)).

**Decided by:** Sidh.
**Supersedes:** none (first resolution of A4/Q-LBL-01/Q-DATA-05). Removes the
`Q-DATA-05 / Q-LBL-01` line from the DEFERRED section.

---

### 2026-09-18 — GATE 3 DECISION: Contribution 2 (label-noise sensitivity) + Venue Tier

**Decision: GO on Contribution 2. Venue tier: Q2, confirmed as the firm target — *Advances in Space Research* primary, *Journal of Space Safety Engineering* secondary (its operational/decision-cost framing fits E15 well). This is a locked decision, not contingent on Phase 5 results, made explicitly to prevent E15 from being shaped toward a "Q1-worthy" narrative rather than executed and reported honestly.**

**What is confirmed and strengthens Contribution 2:**
- Assumption A4's stratum-dependent structure (best agreement in the operationally relevant (−6,0] risk band, worst in the deep-safe tail) replicated closely at 20× the original sample size (E3: n=100; E14: n=2,167), confirming this is a real, stable property of the recomputation approach rather than small-sample noise.
- The scoped-M7 restriction bites only through the risk-focus stratum and (for the anchored arm) label censoring — NOT through field availability, since all 2,167 official-test events proved M7-eligible (0% missingness). The pre-registered representativeness check therefore passes trivially (KS p = 1.0) and does not fire the fallback.
- A genuine implementation flaw (the anchored label arm producing a mathematically impossible median label, log10 Pc > 1) was caught and fixed BEFORE any coverage number was computed, via a dated amendment to the pre-registration — the fix is on record as made without reference to any result it could change.
- The narrow-interval methods (E11/GBM, E12/CQR) show a clean, monotone degradation in coverage as covariance miscalibration increases (Spearman ρ = −1.00 across the grid) — a real, physically sensible dose-response finding.

**Binding manuscript scoping — the flat primary curve (persistence, 0.9667 at all seven grid points):** this MUST be reported with its diagnosed cause, not as evidence of noise-robustness. The induced high-risk label shift at the grid's extremes (≤1.9 log-units at p95) is small relative to persistence's 90% interval width (43.4 log-units). The correct claim is "coverage is insensitive to this label-noise range because the interval is wide enough to absorb it," not "the method is robust to label noise." These are different claims and must not be conflated in writing.

**New finding, logged and flagged forward to Phase 5 (not resolved here) — high-risk-conditional coverage:** at nominal 90%, conditional coverage on TRUE high-risk events is markedly poor for the narrow/informative methods (GBM ≈ 0.47, CQR ≈ 0.20–0.27) despite good marginal coverage, while persistence's wide, uninformative intervals achieve conditional coverage ≈ 0.96. This is not a Contribution 1 failure (conformal guarantees are marginal by construction, and group/conditional claims were already dropped at Gate 1 for power reasons) but it is a real, citable, uncomfortable finding: the only method with good coverage on the events that matter most operationally is the one whose intervals are too wide to usefully inform a decision. Bootstrap confidence intervals must be computed and reported for these three conditional-coverage figures (currently point estimates only) before they are treated as final.

**Consequence for E15 (binding requirement, not optional):** the decision-cost evaluation must report high-risk-conditional performance as a primary analytical lens, not an afterthought, given what E14 surfaced. E15's design should be reviewed against this requirement before execution, not retrofitted after.

**Rationale for locking Q2 now:** the paper's actual strength is methodological honesty across multiple validated boundary conditions (where selection-bias correction works, and precisely where and why it doesn't), which is exactly what a rigorous Q2 aerospace/space-safety venue values. Framing the venue tier as open and contingent on Phase 5 would create pressure — even unconsciously — to shape E15's design or reporting toward a more Q1-flattering outcome. Locking the target now protects the project's demonstrated discipline (pre-registration before results, no tuning after seeing numbers, honest reporting of negatives) through to the end. This does not preclude a Q1 submission being considered once the complete manuscript exists and can be judged as a finished whole — that is an end-of-project decision, not a Phase 5 design constraint.

**Decided by:** Sidh, at Gate 3.
**Supersedes:** none (first Gate 3 decision).

---

### 2026-09-18 — E15 design review (Gate 3 binding requirement): high-risk lens, one-sided bound, cost ratios, no second formal test

**Context:** Gate 3 made it binding that E15 report high-risk-conditional performance as a primary
lens, and that E15's design be reviewed before execution rather than retrofitted. The review found
four open points in the E15 spec: it had no high-risk lens; Gate 2 had deferred the choice of
interval bound; the cost ratios and "matched alert budget" were never defined; and it proposed
McNemar tests that Q-STAT-04 does not authorize. Resolved as follows.

**Decision 1 — reporting lens.** High-risk events (n = 150 on the official test set) are the
**PRIMARY** reporting lens for every E15 metric; whole-population figures are reported as
**secondary** context. **Missed high-risk events is the lead number.**

**Decision 2 — interval bound: option (b).** E15 uses the **one-sided upper bound directly**. Its
known under-coverage is stated **explicitly as a caveat on every E15 result**: per the E11
diagnostic, the one-sided machinery is validated under exchangeability (E9), but the rule-derived
weighting does not restore one-sided validity on the official test set. The two-sided interval's
upper edge is **NOT** substituted. This resolves the consequence the Gate 2 decision flagged forward
to the Phase 4/5 design review.

**Decision 3 — cost ratios and matched alert budget.** Pre-registered now, before any E15 number
exists: cost ratios (missed-high-risk-event cost : unnecessary-maneuver cost) of **{5:1, 10:1,
20:1}**. **"Matched alert budget"** is defined as: the total number of predicted-maneuver alerts is
held equal across compared methods at a given evaluation point, so methods are compared at **equal
operator burden, not equal threshold value**.

**Decision 4 — no second formal test.** E15 stays **descriptive with event-level bootstrap CIs
throughout**. Q-STAT-04's single confirmatory claim (Gate 2's naive-vs-weighted two-sided coverage
contrast) stands alone; E15's decision-cost analysis gets **no hypothesis test of its own**, and the
spec's McNemar line is withdrawn.

**Rationale:**
1. Follows directly from Gate 3's binding requirement and from E14's finding that good marginal
   coverage can coexist with poor coverage on the events that matter most operationally.
2. Keeps E15 on the operationally relevant object, since underestimating risk is the dangerous
   error, and carries that object's known limitation openly as a caveat instead of swapping in a
   bound with a cleaner coverage claim.
3. Fixes the cost regimes before results exist. Comparing at equal operator burden stops a method
   from looking better simply by alerting more often.
4. Preserves the multiplicity discipline the paper's primary claim rests on.

**Decided by:** Sidh, at the E15 design review following Gate 3.
**Supersedes:** resolves the E15 interval-bound choice deferred in the Gate 2 decision entry; amends
EXPERIMENT_PLAN.md E15 (updated to match in the following commit).

---

### 2026-09-19 — Expanded E15 design decisions: Q-METH-04 revised to {2-day, 3-day} on the official test set; fresh 3-day search; two-sided arms retained; grid built on the internal validation split

**Context:** The expanded threshold-analysis pre-registration (2026-09-18) left three points open:
§0 (lead times), §1 (two-sided arms) and §2 (the grid's source split). They are resolved below
**before any full-grid result exists**. The only threshold numbers produced so far come from smoke
runs, which pre-registration §9 declares not to be findings.

**Decision 1 — Q-METH-04, revised: horizons {2-day, 3-day}, both on the OFFICIAL TEST SET.**
Both horizons are evaluated on the official test set. This replaces any design with one horizon on
the official test set and the other on the self-test split.
- *Rationale:* the originally specified {2-day, 1-day} pair is infeasible. The official test set has
  **zero** CDMs between 1 and 2 days before TCA — a data-availability fact discovered during the
  E15 threshold-analysis smoke test, not a code defect. Keeping both horizons on the same
  evaluation population preserves the comparability of the lead-time effect, without confounding
  it with a different underlying event population.
- This is the **first recorded resolution of Q-METH-04**. It supersedes every reference to a
  {2-day, 1-day} pair, and to Q-METH-04 as pending, in this file (annotated in place) and in
  EXPERIMENT_PLAN.md (corrected there).

**Decision 2 — fresh 24-trial search for the 3-day horizon.** The 3-day horizon does **not** reuse
the 2-day horizon's cached hyperparameters. A fresh 24-trial search — E6 GBM, E7 GRU and E8
MC-dropout, with the equal Phase-2 budgets — runs on the 3-day feature cutoff.
- *Rationale:* reusing 2-day hyperparameters for a different cutoff would be an unjustified
  shortcut. Given confirmed schedule availability, the cost of a proper search (up to about 3.5 h
  on the established timing range) is accepted.

**Decision 3 — two-sided arms retained; grid built on the internal validation split; −6 always
included.**
- **Two-sided arms stay** in the threshold-based analysis alongside the one-sided arms, for every
  method where both are already validated.
- **The grid's structure** (its percentile boundaries) is chosen using the training pool's
  **internal validation split only**. The official test set is never used to select the grid, only
  to score against it once built. This preserves the project's standing single-use rule for the
  official test set.
- **The fixed operational threshold −6** is included in the grid regardless of where it falls
  percentile-wise.

**Decided by:** Sidh.
**Supersedes:**
- the expanded pre-registration's §0 (lead times blocked) and its §1 flag on the two-sided arms;
- §2's grid source (calibration split → internal validation split);
- the open status of Q-METH-04.

**Unchanged:** §4's split for selecting cost-minimizing thresholds (self-test) and every other
pre-registered choice.

---

## PRE-REGISTRATION (PROPOSED — awaiting Sidh's confirmation)

<!--
These entries are written BEFORE the experiment they govern is interpreted
(CLAUDE.md §3). They are proposals, not resolutions: Claude Code does not adopt
them unilaterally. Sidh confirms (or revises) each in a RESOLVED entry before the
dependent result is trusted.
-->

### 2026-08-01 — E3 Pc-agreement tolerance (Assumption A4 / Q-LBL-01) — PROPOSED, awaiting Sidh's confirmation
**Status:** PROPOSED. Written before the recompute-vs-reported comparison was run,
as required by CLAUDE.md §3/§10 (pre-registration; no picking a flattering
tolerance after seeing results). Encoded in `config/default.yaml` under
`pc_spike.tolerance` so the spike reads it rather than hardcoding.

**Proposed tolerance for "recomputed risk agrees with reported risk":**
- Per-CDM agreement criterion: `|log10(Pc_recomputed) − risk_reported| ≤ 0.5` log10 units.
- Sample-level success criterion: at least **80%** of the stratified sample of
  ~100 CDMs must satisfy the per-CDM criterion for A4 to be considered to *hold*.
  (A "partial hold" band — 50–80% within tolerance, or agreement concentrated in a
  characterizable subpopulation — is reported descriptively; the hold/partial/fail
  call itself is Sidh's, not Claude Code's.)

**Reasoning (written before seeing the comparison):**
1. *Why 0.5 log10 units.* The prediction target is base-10 log risk and the
   challenge's own high-risk band spans several log-units (threshold at −6, floor
   at −30). Half a log-unit is ~3.2× in linear Pc — tight enough that agreement at
   this level means the public fields reconstruct the risk's *order of magnitude*
   (which is what the label-noise/covariance-scaling analysis in E14 needs), yet
   loose enough to absorb the known, unavoidable spike-level approximations:
   anonymisation of the fields, summing each object's covariance without an
   inter-object frame rotation, and HBR taken as `(t_span+c_span)/2`.
2. *Why 80%.* The recomputation cannot be expected to hold where required fields
   are absent or where the reported risk sits at the −30 sentinel (an atom, not a
   computed value). Requiring a supermajority — rather than near-unanimity —
   pre-commits to a bar that tolerates a minority of these known failure modes
   while still being strong enough that clearing it is evidence A4 is usable.
3. *Why pre-register at all.* A4 is the project's #1 technical unknown (R2). Fixing
   the bar first is the only defence against unconsciously tuning it to whatever
   the data happens to deliver.

**Decided by:** PROPOSED by Claude Code; **to be confirmed or revised by Sidh at the Phase 0 checkpoint.**
**Supersedes:** none.

> **[ANNOTATION 2026-09-16 — CONFIRMED]** This tolerance was **confirmed as-is, unrevised** by the
> RESOLVED entry *"2026-09-16 — Assumption A4 / Q-LBL-01: PARTIAL HOLD → scoped M7"*. The observed
> outcome (65.0% within tolerance) landed in the pre-registered **partial-hold** band, and Sidh
> resolved A4 as a partial hold with Q-LBL-01 option (b) (scoped M7). The bar was **not** moved
> after seeing the result.

### 2026-08-01 — E5 baseline-agreement tolerance — PROPOSED, awaiting Sidh's confirmation
**Status:** PROPOSED. Written before our baseline scores were computed, per CLAUDE.md §3
(pre-registration). Encoded in `config/default.yaml` under `baseline_validation`.

**Published reference values** (extracted verbatim from Uriot et al., arXiv:2008.03069v2 —
Table 3, Table 4, and §4.4; the same content as the Astrodynamics 2022 version of record):
- LRP (Latest Risk Prediction / persistence) on the full test set: **L = 0.694, MSE_HR = 0.513, F2 = 0.739**
- LRP on the training set (Table 4): **L = 0.804, MSE_HR = 0.330, F2 = 0.411**
- CRP (Constant Risk Prediction, r̂ = −5) on the test set: **L = 2.5** (§4.4, 2 significant figures)

**Proposed agreement criterion:**
- Primary (LRP): `|ours − published| ≤ 0.001` on each of L, MSE_HR, F2 — i.e. agreement at the
  precision the paper reports. This is a deterministic recomputation on the identical data, so
  anything looser than the published rounding would be hiding a real discrepancy.
- Secondary "close but not exact" band: `≤ 0.01`. Landing here is reported as a **partial match
  requiring investigation**, not a pass.
- CRP: `|ours − published| ≤ 0.05` on L, since 2.5 is given to 2 significant figures only.
- The harness is considered validated only if the **primary** criterion is met on LRP test-set L.

**Reasoning (written before seeing our numbers):**
1. E5 is the credibility gate for every later number (IMPLEMENTATION_PLAYBOOK: "if they do not
   match, the metric implementation is wrong and nothing downstream is trustworthy"). A tolerance
   loose enough to absorb a genuine bug would defeat the entire purpose of the experiment.
2. Unlike E3 — where approximation error was expected and physical — E5 has no legitimate source
   of disagreement: same data, same deterministic formula. Exact agreement is the correct
   expectation, so the bar is set at the published precision.
3. Fixing the bar first is the only defence against relaxing it to whatever we happen to produce.

**Decided by:** PROPOSED by Claude Code; **to be confirmed or revised by Sidh at Gate 1.**
**Supersedes:** none.

### 2026-08-01 — E4 coverage-precision bar and group-merging rule (Q-STAT-01/02, Q-CONF-02) — PROPOSED, awaiting Sidh's confirmation
**Status:** PROPOSED. Written before the power simulation was run, per CLAUDE.md §3. Encoded in
`config/default.yaml` under `power`.

**Proposed pre-registered values:**
- **Nominal coverage level (Q-STAT-01):** **90%** as primary (α = 0.10). Reported alongside 80% and
  95% as secondary levels, per Q-STAT-01's recommended option (c) with 90% primary.
- **"Useful precision" bar (Q-STAT-02):** a coverage estimate is *useful* iff the **95% bootstrap CI
  half-width on empirical coverage is ≤ 5 percentage points**. Secondary, looser bar reported at
  **10 pp** for context.
- **Group-merging threshold (Q-CONF-02):** adopt option (b) — the floor is the smallest high-risk
  event count whose simulated 95% CI half-width meets the 5 pp bar. Groups below the resulting
  floor are flagged for merging into an "other" bucket rather than reported individually.

**Reasoning (written before seeing the simulation):**
1. *Why 5 pp.* The claims this project makes are of the form "nominal 90% intervals achieve
   ~90% coverage". A ±5 pp half-width is the coarsest precision at which 90% is still
   distinguishable from a materially miscalibrated 85% or 95%. Anything wider cannot support the
   claim, and anything much tighter is not attainable at this dataset's high-risk counts.
2. *Why the floor is derived, not fixed at 30.* Q-CONF-02 offers a fixed floor of 30 high-risk
   events (option (a)) or a power-derived floor (option (b)). A derived floor is self-documenting
   and defensible against "why 30?"; the fixed value is recorded in OPEN_QUESTIONS as the *likely
   numeric outcome* of the derivation, which is a prediction to be checked, not an input.
3. *Why pre-register.* The whole point of Gate 1 is to decide scope from precision. Choosing the
   precision bar after seeing which groups happen to clear it would make the gate meaningless.

**Explicitly not pre-registered here:** the GO/PIVOT/NO-GO call itself, and the final merge
threshold. E4 produces the table; Sidh decides.

**Decided by:** PROPOSED by Claude Code; **to be confirmed or revised by Sidh at Gate 1.**
**Supersedes:** none.

---

## Phase 0 Empirical Findings (E0–E3) — REPORTED, no decision taken

<!--
These are measurements, not decisions. They are recorded here because several
OPEN_QUESTIONS.md items were designated "resolved empirically during Phase 0"
(see the DEFERRED section above), and the reproducibility appendix needs the
finding and its provenance in one place. Every number below is regenerable via
`kc audit` and is written to reports/tables/*.csv by the notebooks.
Claude Code makes NO go/no-go, scope, or tolerance call in this entry.
-->

### 2026-08-01 — Phase 0 audit + Pc spike: measurements
**Reports:** `reports/00_data_audit.html` (E1+E2), `reports/00b_pc_spike.html` (E3).
**Provenance:** config hash recorded in each report's sidecar JSON; seed 42; raw store md5-verified
(`d19dc8875229f2f6893253c38adddc87`) and frozen read-only. Re-running `kc audit` reproduces the E3
comparison byte-for-byte (determinism verified by diff).

**Findings:**
1. **Published statistics (E1 H1): match exactly** — 13,154 train / 2,167 test events, 103 features.
2. **Challenge cutoff rules (Q-METH-02): reproduce on the data.** Test input CDMs all satisfy
   `time_to_tca >= 2` d (min 2.0002); all test events' final CDM lies within 1 d of TCA (max 0.977).
   Note: the release's own README documents the 103 columns but states *neither* rule, so both were
   verified against the data rather than asserted. Both config keys stay `[verify]` until E5.
3. **Selection bias (E1 H2): confirmed and quantified on both axes.** High-risk prevalence
   2.77% train vs 6.92% test (2.49× enrichment; bootstrap 95% CIs in `e1_high_risk_prevalence.csv`);
   71.9% of train events' final CDM falls within 1 d of TCA vs 100% of test. KS/Mann-Whitney p ≈ 0
   on both. Candidate manuscript Figure 1 is `e1b_time_to_tca_latest_cdm_train_vs_test`.
4. **Q-DATA-01 (mission identifier): USABLE** — answer (a). Complete integer `mission_id`, no
   missing values, 19 distinct missions, 18 present in both splits. Whether any single mission has
   enough high-risk *test* events for a group-conditional coverage claim is a power question for
   Gate 1 (E4), not answered here.
5. **Q-DATA-02 (floor mass): answer (b), "substantial but confined to low-risk events."**
   65.4% of event targets sit exactly at the −30 sentinel (63.5% train, 77.2% test). The mass is
   far above the "<5% negligible" case, but sits 24 log units below the −6 high-risk threshold.
   *This is the revisit condition named in the Q-METH-01 entry above — Sidh's call whether "large
   mass, far from threshold" triggers a target-definition revisit. Not decided here.*
6. **Q-DATA-05 (field availability half): fields are essentially complete.** Only 0.0068% of
   training CDMs lack any field the Foster computation requires, so an M7 subset would be nearly
   the whole dataset. The *policy* choice among Q-DATA-05's options (a)/(b)/(c) remains open.
7. **E2 feature dictionary:** 99 safe / 2 unsafe (`event_id`, `risk`) / 2 ambiguous
   (`max_risk_estimate`, `max_risk_scaling`), covering all 103 columns with a per-column rationale.
   Two ambiguous is within "a handful", so the blanket conservative-exclusion fallback was not
   triggered; the conservative option is recorded per-column instead.
8. **E3 / Assumption A4 — measurement against the PROPOSED tolerance (±0.5 log10, 80% bar):**
   - Engine validated first: reproduces its analytic toy geometries to ≤ ~1e-3 relative error, and
     reproduces the reported `miss_distance` from the state vectors (Pearson r ≈ 1.0), so the
     geometry half is independently confirmed.
   - 100/100 sampled CDMs computed without error or missing fields.
   - **65.0%** of the full stratified sample within tolerance (bootstrap 95% CI [0.560, 0.740]);
     **56.8%** excluding floor-to-floor matches (CI [0.457, 0.679]). Both are **below the
     pre-registered 80% bar and above 50%** — i.e. the pre-registration's *partial hold* band.
   - No systematic bias (Wilcoxon p = 0.91); the disagreement is dispersion, not offset.
     Pearson r = 0.92 (full), 0.80 (excl. floor).
   - **Agreement is strongly stratum-dependent — a characterisable subpopulation**, which is
     exactly the condition the pre-registration named for a partial hold. Median |Δ| by stratum:
     floor 0.000 (100% within tol), (−30,−15] 0.659 (40%), (−15,−10] 0.684 (45%),
     (−10,−6] 0.338 (65%), **(−6, 0] 0.060 (75%)**. Accuracy is best in the operationally
     relevant high-risk band and worst in the deep tail, where log-Pc is extremely sensitive to
     covariance detail. MAE is inflated by tail outliers (max |Δ| = 22.5 log units).
   - The spike-level approximations that could explain the tail were declared before the run in
     `pc_foster.py`: covariances summed without inter-object frame rotation, HBR = (t_span+c_span)/2,
     position block only.

**Explicitly NOT decided here (Sidh's, at the Phase 0 checkpoint):** whether A4 holds / partially
holds / fails; whether to confirm or revise the proposed tolerance; the resulting M7 scope; the
Q-DATA-05 policy; and whether finding 5 triggers the Q-METH-01 revisit.
**Reported by:** Claude Code (Phase 0 implementation).

---

## Phase 1 Empirical Findings (E4, E5) — REPORTED, no decision taken

<!--
Measurements, not decisions. Gate 1's GO/PIVOT/NO-GO call and the confirmation of
the pre-registered bars belong to Sidh. Every number is regenerable via
`kc baselines` and `kc power`.
-->

### 2026-08-01 — E5 baseline validation: the metric implementation reproduces the published scores
**Reports:** `reports/01b_baseline_validation.html`. **Provenance:** git SHA + config hash in the
sidecar JSON; seed 42. Re-running reproduces the table byte-for-byte.

**Finding: PASS on the pre-registered primary criterion — all 7 published quantities match.**

| baseline | split | quantity | published | ours | \|diff\| |
|---|---|---|---|---|---|
| LRP | official test | L | 0.694 | 0.693961 | 3.9e-05 |
| LRP | official test | MSE_HR | 0.513 | 0.512889 | 1.1e-04 |
| LRP | official test | F2 | 0.739 | 0.739075 | 7.5e-05 |
| CRP | official test | L | 2.5 | 2.504140 | 4.1e-03 |
| LRP | train (eligibility-filtered) | L | 0.804 | 0.803753 | 2.5e-04 |
| LRP | train (eligibility-filtered) | MSE_HR | 0.330 | 0.330213 | 2.1e-04 |
| LRP | train (eligibility-filtered) | F2 | 0.411 | 0.410839 | 1.6e-04 |

Three independent corroborations that do **not** involve the scoring code: the test split contains
exactly 150 high-risk / 2017 low-risk events (matching the paper's Figure 10(b) caption); the
eligibility-filtered training set retains exactly 66 high-risk events (matching §4.2's statement);
and both counts fall out of the paper's stated rules without anything being fitted to them.

**Anomaly, diagnosed and resolved (not tuned):** the *unfiltered* training split does not reproduce
Table 4 (we get L = 0.096 vs 0.804). Cause: the training split was never subjected to the §4.2
eligibility rules, so for 42.6% of training events `r_{-2}` *is* the target CDM and the baseline is
exact by construction, deflating MSE_HR. Applying the paper's own documented rules recovers the
published row to 4 d.p. This was one stated hypothesis tested once, corroborated by the independent
n_HR = 66 count — not a parameter search.

**Consequence — Q-METH-02 cutoff rules are now CONFIRMED.** The `[verify]` markers carried on
`cutoff.cutoff_days_before_tca` and `cutoff.test_recency_filter_days` through Phase 0 are lifted:
both values are stated verbatim in arXiv:2008.03069v2 §4.2 *and* confirmed by exact reproduction of
two independent published score rows. `cutoff.min_cdms_per_event: 2` was added from §4.2 i.

**Reported by:** Claude Code. **Tolerance confirmation remains Sidh's** (entry still PROPOSED).

### 2026-08-01 — E4 power analysis: the Gate 1 decision table
**Reports:** `reports/01_power_analysis.html`. Deterministic across re-runs (verified by diff).

**Findings against the pre-registered (PROPOSED) 5 pp bar at nominal 90%:**

| scope | n_HR | best CI half-width | meets 5 pp | meets 10 pp |
|---|---|---|---|---|
| Marginal (all high-risk test events) | 150 | **5.13 pp** | **NO (near miss)** | yes |
| Best single mission (mission 1) | 32 | 11.52 pp | no | no |
| All 18 shared missions | ≤32 | ≥11.52 pp | **0 of 18** | **0 of 18** |

- **Marginal is a near miss: 5.13 pp against a 5.00 pp bar.** At nominal 95% it *does* clear the bar
  (3.74 pp); at nominal 80% it does not (6.69 pp). EXPERIMENT_PLAN's E4 *minimum* bar is therefore
  NOT MET as pre-registered, but by 0.13 pp.
- **Precision is limited by the evaluation set, not the calibration set.** The test-set term
  (2.45 pp) dominates the calibration term (0.58–0.82 pp) at every fraction, so moving from 10% to
  30% calibration changes the half-width by <0.01 pp. Spending more data on calibration is not a
  lever here.
- **Derived merging floor (Q-CONF-02 option (b)): 200 high-risk events per group.** The entire test
  set contains only 150, so **no group — and not even the marginal set — reaches the floor at the
  5 pp bar.** EXPERIMENT_PLAN's E4 *stretch* bar (2–3 groups estimable) is NOT MET. For reference,
  Q-CONF-02 option (a) guessed a fixed floor of 30; the power curve puts it far higher.
- Three missions (20, 23, 24) have zero high-risk test events and are unscorable at any bar.

**Methodological finding — a real bug, found and fixed mid-experiment.** The first run reported a
merging floor of 5 high-risk events and identical group counts at the 5 pp and 10 pp bars. Both were
artifacts: a percentile bootstrap of a proportion has *exactly zero width* when every event is
covered, which at nominal 90% happens with probability 0.9^n — 59% at n = 5. The median bootstrap
half-width therefore collapses to 0 for small groups, making tiny missions look infinitely precise.
The **pre-registered bar was not changed**; the estimator was. Precision is now judged on the exact
Clopper–Pearson interval (non-degenerate at k = n), with the bootstrap and its degeneracy rate
reported alongside, per Q-STAT-03's option (c) which already recommended reporting both.
`tests/test_power.py` pins the failure mode so it cannot silently return.

**Carried forward:** if Phase 3's calibration unit (Q-CONF-01) is the high-risk stratum rather than
the full training pool, n_cal collapses from ~2,600 to ~73 and the calibration term stops being
negligible. Quantified in §4 of the report; flagged for the Phase 3 design review.

**Explicitly NOT decided here (Sidh's, at Gate 1):** the GO / PIVOT / NO-GO call; confirmation or
revision of the 5 pp bar and the 90% nominal level (Q-STAT-01/02); the final group-merging threshold
(Q-CONF-02); and whether a 0.13 pp marginal shortfall counts as meeting the minimum bar.
**Reported by:** Claude Code.

---

## Phase 2 Pre-registration (PROPOSED — awaiting Sidh's confirmation)

### 2026-08-01 — Q-COMP-01: compute inventory (factual record, not a judgement)
**Inventory measured on the development machine:** Windows 11, Intel 12-logical-core CPU,
15.7 GB RAM, **no CUDA GPU** (`torch.cuda.is_available() == False`; torch installed as
`2.13.0+cpu`, 8 compute threads).
**Consequence:** Phase 2 runs CPU-only. This is the R11 fallback contemplated in
`PROJECT_KNOWLEDGE.md` §14 ("dataset is small; tree-based models carry the paper if deep models are
cut") and is adequate here — the training pool is ~13k events and the sequence model is small.
Multi-seed budgets stay at the Q-STAT-05 (a) freeze already in config (3 seeds, 2,000 resamples);
no upgrade to (5, 5,000) is proposed, since the binding constraint at Gate 1 was the *evaluation*
set size, not compute.
**Decided by:** factual inventory recorded by Claude Code; **no judgement call is being made** — the
only decision this enables (whether to cut deep models) is not needed, since the sequence model
trains acceptably on CPU.

### 2026-08-01 — CONFLICT FLAGGED: `feature_dictionary.yaml`'s `risk` verdict vs. E6/E7 as specified
**Status:** PROPOSED. Written **before** any model was trained, per CLAUDE.md §3. This is a
documented conflict between two project artifacts, surfaced rather than silently resolved
(CLAUDE.md §6: "If code and a planning document diverge, that is a bug in one of them — flag the
conflict explicitly").

**The conflict.** `feature_dictionary.yaml` classifies the `risk` column **unsafe**, with the
rationale: *"Only strictly pre-cutoff observed risk values may be used, and only as the explicit
persistence baseline input (E5), **not as a generic feature**."* Read literally, no model in E6/E7
may use any historical risk value. But:
- `EXPERIMENT_PLAN.md` E6 specifies "last-k-CDM features" and hypothesises that the model
  *outperforms the persistence baseline*. Persistence **is** the last pre-cutoff risk value, so a
  model forbidden from seeing risk history is being asked to beat a baseline built from exactly the
  information it is denied. The hypothesis is untestable under the literal reading.
- Using strictly pre-cutoff risk is **not leakage**: those CDMs are, by the challenge's own §4.2
  cutoff rule, available to a forecaster at prediction time. E5 already scored persistence on the
  official test set on precisely this basis, and that pass reproduced the published figure exactly.
- Prior art does the same. Uriot et al. §5.1 report that 65% of teams "framed the learning problem
  as a static one, summarizing the information contained in the time series as an aggregation of
  attributes (e.g. using summary statistics, or simply the latest available CDM)".

**Proposed resolution (requires Sidh's confirmation):** treat the dictionary's carve-out as scoped
to *concurrent/final-CDM* risk, and permit **strictly pre-cutoff** risk history as a feature in
E6/E7. Concretely, the feature builder enforces:
1. the final-CDM risk (the target) can never enter — asserted in `tests/test_features.py`;
2. `event_id` never enters (dictionary: unsafe, and it would memorise events);
3. only CDMs satisfying `time_to_tca >= cutoff_days_before_tca` contribute anything;
4. the two **ambiguous** columns (`max_risk_estimate`, `max_risk_scaling`) are **EXCLUDED**, taking
   the dictionary's own stated conservative option. These are not re-litigated.

**Both variants are built and compared on the INTERNAL VALIDATION split only**, so the cost of the
strict reading is quantified without spending a second pass on the official test set. The single
final test-set pass per baseline uses the primary (pre-cutoff-risk-permitted) variant.

**If Sidh rejects this resolution**, the strict variant is already implemented and its validation
numbers are reported alongside; re-running the final pass under the strict feature set is a
one-command change (`features.risk_history: false` in config).
**Decided by:** PROPOSED by Claude Code; **to be confirmed or revised by Sidh.**
**Supersedes:** none — it interprets, and does not modify, `feature_dictionary.yaml`.

### 2026-08-01 — E6/E7 decision rule: a validation-selected promotion threshold — PROPOSED
**Status:** PROPOSED, awaiting Sidh. Written **before** the promoted variant was scored on the
official test set (the raw variant had been scored and is reported alongside).

**The problem, measured.** The regression target is dominated by the risk floor: **62.9%** of
training events sit at −30 and only **2.6%** are high-risk (≥ −6). An L2-trained regressor
therefore shrinks its predictions toward that mass — the plain LightGBM point model puts only
**1 of 2167** test predictions above −6, so TP ≈ 0, **F2 = 0**, and the challenge loss
`L = MSE_HR / F2` is **undefined (+inf)**. This is not a code defect: it is METRICS.md §1's
documented `F2 = 0` edge case firing on real data, and it is the same pathology the challenge
paper describes — *"the F2 score puts emphasis on ... promoting borderline low-risk events to
high-risk events, thus improving recall (at the cost of penalizing precision)"* (Uriot et al.
§5.3.1). The winning team's first three submitted steps were exactly such promotions
("raise to −5.95", "raise to −5.60", "raise to −5.00", Table 4).

**Proposed rule.** On top of the regressor, apply a promotion threshold `tau`:

    y_hat_final = max(y_hat, threshold + margin)   where y_hat >= tau
    y_hat_final = y_hat                            otherwise

`tau` is selected **on `val_inner` only**, by minimising the validation challenge loss over a
fixed grid; `margin` is a small positive constant so a promoted event lands just above −6. The
official test set is not consulted in the selection.

**Both variants are reported.** The raw L2 model (L = +inf, F2 = 0) and the promoted model appear
side by side in the E6/E7 tables. Reporting only the promoted one would hide the metric pathology;
reporting only the raw one would produce a strawman baseline that no challenge participant would
have submitted. The same rule and the same grid apply to E6, E7 and E8's point predictions, so the
three stay comparable.

**Why pre-register.** `tau` is a threshold, and CLAUDE.md §10 forbids choosing a threshold after
inspecting the results it will be judged against. Fixing the grid and the selection split in
advance, in config (`gbm.promotion_thresholds`), is what makes the later number admissible.
**Decided by:** PROPOSED by Claude Code; **to be confirmed or revised by Sidh.**

---

## Phase 2 Empirical Findings (E6, E7, E8) — REPORTED, no decision taken

<!--
Measurements only. Every number is regenerable via `kc baselines-phase2` and is
written to reports/tables/*.csv. Claude Code makes no scope or gate call here.
-->

### 2026-08-01 — E6/E7: both learned point predictors are MUCH WORSE than persistence
**Report:** `reports/02_baselines.html`. Deterministic; 3 seeds each; official test set read
exactly once per experiment, after all selection was made on `val_inner`.

| model | L (mean ± sd) | MSE_HR | F2 |
|---|---|---|---|
| E5 persistence (LRP) | **0.694** | **0.513** | **0.739** |
| E5 constant (CRP) | 2.504 | 0.679 | 0.271 |
| E6 GBM | 53.46 ± 17.60 | 1.751 | 0.035 |
| E7 GRU | 6.39 ± 0.82 | 1.748 | 0.276 |

**This triggers EXPERIMENT_PLAN.md E6's documented failure criterion** ("Model performs materially
worse than persistence ... triggers a feature/hyperparameter review first"). The review was
performed *before* reporting and is recorded here:
- 24-trial hyperparameter search per model on `val_inner` (equal budget, see the E8 entry);
- a target-parameterisation sweep (absolute vs residual-on-persistence) — **residual won on
  validation** (val L 1.631 vs 1.804) and was selected;
- a promotion-threshold sweep over tau, selected on validation (**tau = −7.5**, val L 1.631).

After all of that, E6's *validation* L is 1.631 but its *test* L is 53.5. The gap is not a bug in
the harness: E5's persistence baseline scores 0.694 on the identical pipeline and reproduces the
published figure exactly, so the metric and the test-set plumbing are known-good.

**Diagnosis (stated as a hypothesis, not a settled cause).** 63% of training targets sit at the −30
floor but only 2.6% of training events are high-risk, versus **6.9% in the official test set**
(E1's documented 2.49× enrichment). An MSE-trained residual model therefore learns a
predominantly *downward* correction to persistence, which is precisely wrong for the high-risk
events the metric scores. F2 collapses (E6 flags 3–6 of 150 true high-risk events) and MSE_HR
roughly triples. This is the selection bias the project exists to study, showing up in the
baselines rather than in the conformal layer.

**Not acted on.** No further tuning was performed after seeing the test numbers — doing so would be
exactly the post-hoc threshold-fitting CLAUDE.md §10 forbids. Whether E6/E7 should be rebuilt
around a persistence-anchored formulation is Sidh's call.

### 2026-08-01 — E8: the expected coverage deficiency is CONFIRMED
**Steelman is auditable, not asserted:** all three baselines received an identical 24-trial random
search on `val_inner`; only the objective differed, which is the point — E6/E7 were tuned for
validation MSE, E8 for **its own coverage error**, reaching 2.04 pp mean |empirical − nominal| on
validation before being audited on test.

Marginal coverage on the official test set (2,167 events; 3 MC-dropout seeds + a 5-member ensemble):

| nominal | empirical (mean) | gap | mean width (log10) | binomial p |
|---|---|---|---|---|
| 80% | 79.59% | −0.41 pp | 16.12 | 0.727 (n.s.) |
| 90% | 84.49% | **−5.51 pp** | 20.70 | ~1e−16 |
| 95% | 88.03% | **−6.97 pp** | 24.66 | ~1e−37 |

PIT uniformity is rejected decisively for every seed and for the deep ensemble
(KS ≈ 0.16–0.18, p ≈ 1e−48 to 1e−64).

**Verdict: the hypothesis holds.** The deficiency is *level-dependent* — MC-dropout is essentially
calibrated at 80% and degrades as the nominal level rises, i.e. its tails are too thin. It is also
simultaneously **very wide and under-covering** (~21 log-units at nominal 90%, on a target spanning
about 30 log units), which is the strongest form of the project's motivating claim: the intervals
are both operationally useless *and* not trustworthy. Reported honestly as level-dependent rather
than as a blanket failure.

**Explicitly NOT decided here:** whether E6/E7 are rebuilt around a persistence anchor; whether the
`features.risk_history` conflict (flagged above, still PROPOSED) is resolved as proposed; and any
Phase-3 scope consequence of E6/E7 underperforming. **Reported by:** Claude Code.

---

## Observations Log

*(Per CLAUDE.md §2: interesting things noticed outside current scope get logged here, not acted on.)*

### 2026-10-14 — INCIDENT: the D: project folder was found emptied; recovered from GitHub; cause unknown

**Status:** OBSERVATION, recorded by Claude Code per Sidh's 2026-10-14 instruction. **Only verified facts
are stated.** The cause is **unknown** and was not investigated beyond the read-only checks below.

**1. What was found (on 2026-10-14, system clock, before the 23:34 IST clone).**
- `D:\College\Sem 3\EDI 1` contains only `Project\data`, which is **empty**: 3 directory entries in
  total, 0 bytes.
- The repository, every source file, `data/raw` and the off-repo bundle folder
  `D:\College\Sem 3\EDI 1\repo-backups` are all gone.
- **Last-modified times of the remaining folders:**
  - `EDI 1`: 2026-10-10 05:39 IST;
  - `Project`: 2026-10-10 05:39 IST;
  - `data`: 2026-10-10 11:52 IST.

  These record the last change to each folder's contents, not necessarily the time of deletion.
- The Claude Code session scratchpad on C: was also found empty. It had held pre-run CSV snapshots, the
  downloaded NASA license PDFs, and copies of the two removed EXPERIMENT_PLAN revision drafts.
- A read-only search found **no moved copy**. It searched for `DECISIONS.md` and `*.bundle` (to depth 6)
  under D:\ and the user's Desktop, Documents, Downloads and OneDrive folders. The two `DECISIONS.md`
  files it found belong to unrelated projects.
- The Recycle Bin and File History were **not** checked.

**2. What survives on GitHub (`origin`, verified by `git ls-remote` and a fresh clone).**
- **Branches:**
  - `main` `640fda6`;
  - `phase2/e6-e8-baselines` `c94fe4c`;
  - `phase3/e12-cqr` `87a48bf`;
  - `phase4/e14-labelnoise` `f931aac`;
  - **`phase5/e15-decision-cost` `152cbb2`**, the last commit pushed before the loss.
- **Tags:** `gate1-power-analysis` → `1d364bc`, `gate2-weighted-conformal` → `7ccf97f`,
  `gate3-label-noise` → `ff6b972`.

**3. What was lost.**
- **Four commits, made locally and never pushed.** Their hashes and subjects are as recorded in the
  session transcript; their absence from `origin` is verified.
  - `c9132b9` "E18: state what RESTORED means wherever a learned-model cell is called restored";
  - `32ecbb2` "E18: record the manuscript manifest rebuilt on a clean tree at c9132b9";
  - `2379c27` "docs: annotate date provenance; git commit dates are authoritative";
  - `6ae60cf` "docs: align CLAUDE.md §10's license rule with PROJECT_KNOWLEDGE §10".
- **Two uncommitted items:** the Pc validation pre-registration entry and
  `config/experiments/pc_validation.yaml`.
- **Everything gitignored, by design never in git** (`.gitignore`):
  - `/data/raw/` and `/data/processed/`;
  - `/artifacts/`, which held the hyperparameter search caches and progress logs;
  - `/reports/*.html`, `/reports/figures/` and `/reports/tables/`. The tables were **every computed
    result table**, so no experiment's numbers exist on disk any more; only their committed provenance
    sidecars, captions and manifest remain;
  - `/reports/manuscript_figures/` and `/reports/manuscript_tables/`.
- **The local git bundles** in `D:\College\Sem 3\EDI 1\repo-backups`.

**4. What was recovered (2026-10-14).**
- A fresh clone of `origin` at `C:\EDI-1-restored`, with every branch tracked and all tags fetched; its
  `.git` was created at 23:34 IST.
- A verified all-refs bundle in `C:\EDI-1-backups`.
- Branch `recover/2026-10-14` from `152cbb2`, replaying the lost **documentation** only:
  - the Pc pre-registration and YAML are reconstructed (`8d322fd`);
  - this entry;
  - the date-provenance annotation;
  - the CLAUDE.md §10 wording;
  - the pending-implementation record.

  **The RESTORED wording (`c9132b9`/`32ecbb2`) is not re-applied.** It changes generated artifacts
  whose source tables no longer exist; it is recorded as pending instead.
- **Not recovered:**
  - every computed result, which needs a full pipeline re-run after `kc ingest` re-downloads and
    checksum-verifies the raw data;
  - the search caches.

**5. Consequence.** The project's numbers now exist only as values quoted in this log, the committed
captions and manifest, and `REVIEWER_CHECKLIST.md`. They cannot be re-derived until the pipeline is
re-run. Whether and when to run it is Sidh's decision.

**Recorded by:** Claude Code.


### 2026-09-21 — pandas' default CSV float parser is not round-trip exact; it caused two false "not bit-identical" findings

**The observation.** `write_table_atomic` writes every float with the full 17 significant digits
needed to round-trip. `pd.read_csv` with its default `float_precision=None` uses a fast parser
that can read such a value back as a double **one ULP away** from the one written. The loss
happens on **reading**, not writing. Every notebook in this project reads tables with the default
parser.

**Where it bit.**
- **E15 grid (2026-09-20).** The verification reported component (a) as reproducing "within
  1 ULP, not bit-for-bit" and attributed that to multithreaded reductions. Both parts were wrong:
  it reproduced exactly (corrected in place, 2026-09-21).
- **E17 re-render (2026-09-21).** A matrix cell appeared 1 ULP off the computing run. The same
  cause, traced this time. `load_e17` now reads with `float_precision="round_trip"`, and a
  regression test fails without it.

**Impact.** No reported number is affected: results are reported to at most 4 decimal places,
far above 1e-16. What it corrupts is any **bit-level** comparison of values that went through a
CSV, which is exactly the kind of determinism check CLAUDE.md §4 asks for. A check that reads
through the default parser can report non-determinism that is not there. This makes it a
reproducibility-verification hazard, not a results hazard.

**Status: logged, acted on only inside E17.** The project-wide fix is to use
`float_precision="round_trip"` wherever a table is read for an exactness check. It would touch
every notebook's reads, which is outside E17's scope; noted as a candidate for E18's
consolidation pass. Separately: the E15 error was a cause **stated without being tested**, and the
discipline point is to trace a discrepancy before naming its cause.

**Noticed by:** Claude Code, while tracing a 1-ULP matrix discrepancy in E17. **Flagged for:** Sidh.

### 2026-09-20 — SYNTHESIS: the Phase-2 train/test high-risk imbalance surfaces five times over, most recently in the instrument itself
*(updated 2026-09-21 with the fifth manifestation, per Sidh's decision of that date.)*

**The observation.** One property of the dataset — the train/test high-risk imbalance identified in
Phase 2 (high-risk prevalence is far higher in the official test set than in the training pool, by
the challenge organisers' deliberate construction) — has now produced five independently-measured
failures, in five different parts of the project:

1. **Point-prediction collapse (E6/E7, Phase 2).** Both learned models regress toward the low-risk
   mass and are much worse than persistence on the official test metric.
2. **Conditional-coverage collapse (E14, Phase 4).** Coverage conditional on the true high-risk
   stratum falls far below nominal (GBM ≈0.47, CQR ≈0.20–0.27 at nominal 90%) while marginal
   coverage holds; persistence ≈0.96.
3. **Ranking-quality collapse (E15, Phase 5).** At matched alert budgets the ranking score decides
   everything, and the learned models' ranking of high-risk events is poor enough that persistence
   is cheapest at every cost ratio.
4. **Instrument distortion (E15 expanded, 2026-09-19/20).** Because the learned point predictions
   sit below −6, a threshold grid built from them has no resolution where the conformal bounds
   live, and 62.3% of bound threshold selections pinned to the grid ceiling. Here the imbalance did
   not degrade a method — it degraded the *measuring device*, and was only visible because the
   pinning fraction was computed and reported.
5. **The fix is only partly available (E15 expanded, 2026-09-20/21).** Extending the grid with the
   bounds' own percentiles repaired the primary deployable read-out (bound pinning 62.7% → 26.9%)
   but pushed the rule-weighted read-out the other way, to 69.4%: its cost optimum sits at or
   beyond even the extended grid's maximum, where the median pinned arm alerts on 0.26% (2 d) and
   0.03% (3 d) of events and misses essentially every high-risk event. The imbalance does not just
   distort the instrument — it drives one reasonable selection criterion toward "never alert",
   which no amount of grid resolution can make informative.

**Why it is worth stating as one thing.** These read as five separate limitations scattered across
three contributions. They are five consequences of one dataset property, and the last two are the
sharpest version of the point: a selection-biased benchmark biases not only what is learned, but how
it can be evaluated — and, at the limit, whether a sensible decision criterion has any non-degenerate
operating point to choose at all. That unifies the project's three contributions under a single mechanism
instead of leaving each with its own caveat.

**Status: logged, not acted on beyond the grid fix.** Per CLAUDE.md §2 this is an observation, not a
new goal or contribution. It is flagged as a strong candidate for the **manuscript's discussion
section** as a unifying theme. Nothing about the pre-registered protocol changes because of it, and
whether it is used that way is Sidh's decision.

**Noticed by:** Claude Code, while diagnosing the grid ceiling. **Flagged for:** Sidh.

### 2026-09-10 — DEFERRED (do not run): the `risk_history=false` counterfactual ablation
**What it would test.** Whether removing pre-cutoff risk-history access from E6 — while E7 retains
equivalent information implicitly through the raw per-timestep CDM sequence — explains any part of
the observed E6-vs-E7 performance gap (E6 L = 53.46 ± 17.60 vs E7 L = 6.39 ± 0.82).

**Status: deliberately deferred. NOT run now, and NOT blocking Phase 3.** The 2026-09-01 amendment
audit already established that neither model was handicapped in the reported run (both had risk
history; E6 was additionally persistence-anchored via residual mode), so this ablation is not
needed to defend the Phase-2 conclusion. It would only quantify a counterfactual.

**Candidate timing.** As a supplementary ablation during **Phase 5 manuscript writing**, and only if
the paper's narrative ends up needing it (e.g. a reviewer asks whether the architecture comparison
was confounded by feature access).

**Standing instruction from Sidh:** do **not** execute this ablation as part of this or any future
CLAUDE.md §13 loop invocation unless explicitly instructed. A §13 loop must treat this entry as a
closed, non-eligible item — it is logged here precisely so the loop does not rediscover it and
schedule it on its own authority.
**Logged by:** Claude Code at Sidh's instruction.

### 2026-08-31 — Two Phase-2 runs overlapped; results were identical, but the write path is not atomic
Session teardown orphaned a Phase-2 run without killing it, so a relaunch executed concurrently
with it (run A: 16:52-19:04; run B: 19:02-19:40). Both wrote the same `reports/tables/*.csv`.

**No result was affected.** Every Phase-2 number was verified byte-identical between the two runs
(E6 per-seed L 71.09206335711703 / 35.89428553288039 / 53.40577127185363; E7 6.071024147441799 /
5.7761317468555475 / 7.326659950521958; E8 coverage 0.7959 / 0.8449 / 0.8803; all three search
budgets). That is the determinism guarantee working as intended, with the cached searches returning
the same selections.

**But the hazard was real.** `save_table` in the reporting notebooks writes with a plain
`df.to_csv`, not the temp -> fsync -> rename sequence SOFTWARE_ARCHITECTURE.md §6 mandates and that
`data.write_events_parquet` already implements. Two concurrent writers could have produced a torn
or mixed set of tables that still looked plausible. The committed provenance sidecar also briefly
carried run A's `executed_utc` while the artifacts on disk were run B's — corrected in a follow-up
commit.

**Not acted on beyond the provenance fix** (Phase 2 is closed): making `save_table` atomic, and
adding a lockfile or run-id guard so two runs cannot target the same output directory, is a small
reporting-layer change for Sidh to schedule. Logged, not implemented.


### 2026-08-01 — E3 tail behaviour suggests a frame-rotation refinement (not acted on)
The E3 disagreement concentrates in the deep-tail strata while the high-risk band agrees well. The
most likely single cause is the documented spike simplification of summing both objects' RTN
covariances without an inter-object frame rotation, which matters most when the two covariances are
large and differently oriented. If Sidh directs a refinement of the Pc engine, that is the first
thing to try. Logged, not implemented — E3 is a feasibility spike and the full `pc_foster` build is
governed by the Phase-4 scope decision (SOFTWARE_ARCHITECTURE.md Appendix A, step 6).

### 2026-08-01 — Repository is not yet under version control
The working tree is not a git repository, so the provenance stamps in both Phase-0 reports honestly
record `git_commit_sha: "UNAVAILABLE (working tree is not a git repository)"` rather than a
fabricated value. Invariant I4 and CLAUDE.md §5 (protected `main`, `phase{N}/{id}` branches, PR
workflow, gate tags) cannot be satisfied until `git init` plus the first commit happen. Flagged for
Sidh; not done unilaterally, since the initial commit and branch/remote layout are the owner's call.

---

## Phase 2 Amendment — risk_history conflict resolution (2026-09-01)

### 2026-09-01 — PRE-REGISTRATION (written BEFORE any re-run): risk_history audit outcome
**Status:** This entry is written and committed BEFORE Step 3 of the Phase-2 amendment executes any
re-run, per the amendment's Step 2 and CLAUDE.md §3. It records what the audit found and pre-commits
the discipline for anything that follows.

**Nature of the conflict (recap of the 2026-08-01 CONFLICT FLAGGED entry above).**
`feature_dictionary.yaml` marks `risk` unsafe with a carve-out: usable "only as the explicit
persistence baseline input (E5), not as a generic feature." The E6 spec ("last-k-CDM features",
hypothesis that the model beats persistence) needs pre-cutoff risk history to be a fair test. The
2026-08-01 entry proposed permitting strictly-pre-cutoff risk history (`features.risk_history:
true`) and ran Phase 2 under that permissive policy.

**Which model(s) are actually affected by the STRICT interpretation (Step 1 finding — VERIFIED by
reading the code, the committed config, the run provenance, and an empirical rebuild):**
- The reported Phase-2 numbers were produced with `risk_history: true` (permissive). Confirmed by
  `config/default.yaml`, by `reports/02_baselines_provenance.json` (`risk_history_enabled: true`),
  and by rebuilding the feature matrices.
- Under that policy BOTH models already had the pre-cutoff risk signal:
  * E6 tabular carried 6 risk-derived features (`risk_last/mean/min/max/std/delta`); `risk_last`
    is the persistence input r_last.
  * E6 additionally SELECTED residual mode, so its prediction is persistence-anchored:
    pred = model(y − r_last) + r_last.
  * E7 sequence carried raw per-timestep `risk` across up to 10 CDMs.
- Therefore the amendment's premise — "E6 denied the signal, E7 has it implicitly" — does NOT
  describe the reported run. NEITHER model was handicapped; the strict variant (`risk_history:
  false`) was never run. The reported E6 result (L=53.5) is not a feature-handicap artifact: E6 had
  the persistence anchor and still failed.

**Corrected feature policy being adopted (this RESOLVES the 2026-08-01 PROPOSED conflict).**
The permissive policy — strictly-pre-cutoff risk history permitted as a model feature, final-CDM
(target) risk never — is ADOPTED as the standing policy. It is already the policy the reported
numbers reflect, so no result changes. The dictionary's literal carve-out is read as scoped to the
concurrent/final-CDM value; `event_id` and the target remain hard-excluded and asserted.

**The one-re-run discipline (recorded per Step 2, binding on anything that follows):**
"Exactly one clean re-run is permitted per affected model, using the identical search protocol as
the original run (same 24-trial count, same objective, same val_inner split, no expanded search
budget). Whatever the outcome — better, worse, or unchanged — it will be reported as-is. No further
adjustment follows this single re-run."

**Consequence for Step 3.** Because zero models were run under the strict policy, there is no
handicapped result to correct: re-running under the (already-in-force) permissive policy would
reproduce the reported numbers bit-for-bit (determinism verified at the prior checkpoint). No
corrective re-run is therefore performed. Adopting the permissive policy is a no-op on the numbers
and is recorded as such — NOT re-run to manufacture a fresh figure. Measuring the counterfactual
STRICT variant (to quantify whether the hypothesised E6-vs-E7 asymmetry is real) is a distinct,
optional experiment left for Sidh to authorise; it is not "the correction" and is not run here.
**Decided by:** Sidh (amendment) for the policy adoption; Step-1 finding reported by Claude Code.
**Supersedes:** the PROPOSED status of the 2026-08-01 CONFLICT FLAGGED entry (now RESOLVED:
permissive adopted). The underlying analysis in that entry stands.

### 2026-09-01 — Phase 3 scope addition: persistence (E5 LRP) as a fourth conformal base learner
**Decision:** In Phase 3 (E9–E12), wrap the conformal machinery around FOUR candidate base learners
— GBM (E6), GRU (E7), MC-dropout (E8), and **persistence (the E5 LRP predictor)** — rather than
three.
**Rationale (independent of the amendment's Step 3–5 outcome, and logged as such):** E6's point
estimate is poorly determined — its own event-level bootstrap CI on L spans roughly two orders of
magnitude ([24.7, 220.3] on the median seed) and its across-seed L ranges 35.9–71.1. Contribution 1
is a coverage-VALIDITY demonstration, which does not need an accurate point predictor, only a
well-defined one; persistence is the most stable, best-understood predictor on this dataset (it
reproduces the published baseline exactly) and its predictions already exist from E5 at zero
additional cost. Hedging the core coverage demonstration against a single unreliable predictor
family is ordinary good experimental design. This decision would stand regardless of how the
risk_history audit landed; it is not a reaction to E6/E7's numbers.
**Decided by:** Sidh (amendment). **No implementation now** — recorded for Phase 3; E9 is not begun.
**Supersedes:** none (extends EXPERIMENT_PLAN.md E9–E12 candidate-learner set).


---

## Phase 3 Empirical Findings (E9, E10, E11) — REPORTED, no Gate 2 decision taken

<!--
Measurements only. The Gate 2 GO/PIVOT/NO-GO call is Sidh's. Every number is
regenerable via `kc conformal`; report reports/03_conformal.html. 3 seeds
(42/43/44), event-level bootstrap + Clopper-Pearson CIs, 3 nominal levels
{80,90,95}%, two-sided + one-sided-upper, four base learners.
-->

### 2026-09-11 — E9/E10/E11 conformal batch: Contribution 1 machinery, problem, and correction
**Report:** `reports/03_conformal.html`. Seed-42 numbers reproduce the earlier 1-seed smoke exactly
(persistence E11-rule = 0.9262 both times), confirming determinism.

**E9 (machinery validation, exchangeable self-split) — PASSES.** Coverage tracks nominal for every
learner at every level; largest |gap| ~1.1 pp (nominal 90%: persistence 0.898, GBM 0.908, GRU
0.903, MC-dropout 0.900). No implementation bug: the conformal core is correct where its
assumptions hold, so any official-test deviation is attributable to the shift, not to code.

**E10 (naive split conformal, official biased test) — under-covers, as hypothesised.** At nominal
90%: persistence 0.858 (−4.2 pp), GBM 0.836 (−6.4), GRU 0.859 (−4.1), MC-dropout 0.853 (−4.7).
The self-split-vs-official gap is the selection-bias problem, quantified (figure
`e10_problem_selfsplit_vs_official`).

> **[ANNOTATION 2026-10-01 — exact E9 figure]** "largest |gap| ~1.1 pp" in the E9 paragraph above
> is **1.18 pp** exactly (GBM, two-sided, 80%: gap −1.1753 pp; `e9_machinery_validation`, F03), as
> the E9 report itself prints. See the 2026-10-01 record-annotation entry, item 5.

**E11 (weighted conformal, rule-derived primary) — restores coverage.** At nominal 90%: persistence
0.926 (+2.6 pp), GBM 0.896 (−0.4), GRU 0.903 (+0.3), MC-dropout 0.896 (−0.4). Gap closed vs E10:
4.4–6.8 pp. Headline figure `e11_headline_naive_vs_weighted` (naive below the diagonal, weighted on
it). Interval widths widen (the expected cost of weighting; e.g. GBM 18.8→23.6 log-units at 90%).

**Pre-registered primary contrast (Q-STAT-04), persistence, nominal 90%, two-sided, supported
region:** E10 0.858 → E11 0.926; McNemar exact two-sided p = 5.6e-45 (148 events moved
uncovered→covered, 0 the other way). The single formally-tested comparison; everything else
descriptive with CIs.

**Weight diagnostics (Q-SEL-03) — clean for the primary construction.** Rule-derived weights:
Pareto k̂ = −2.34 ("stable"), n = 2391, n̂ = 1530 (so weighting did NOT revive the calibration-side
precision constraint Gate 1 flagged — n̂ stayed well above the danger zone), 1673/2391 positive
(718 zeroed by the hard recency filter, consistent with E1's 71.9% train recency). No clipping
triggered (k̂ < 0.7). Positivity: all 2167 official-test events supported, 0 unsupported.

**Anomalies flagged honestly:**
1. **γ̂ = 1.04e6** — the rule-vs-classifier weight divergence is enormous. This is the Q-SEL-01
   diagnostic working: the classifier assigns near-zero weight to some calibration events the rule
   keeps (and vice versa), so the two constructions disagree violently in the tail. It corroborates
   resting the EXACT finite-sample claim on the rule-derived weights only (as pre-registered); the
   classifier weights (k̂ = 0.17, discriminator AUC 0.72) are a robustness check, not
   interchangeable. Worth Sidh's eye at Gate 2.
2. **Persistence E11 over-covers** (+2.6 pp at 90%, +3.2 pp at 95% → 0.982). Valid but conservative;
   persistence intervals are much wider (43.4 vs GBM 23.6 log-units at 90%) because persistence
   residuals are large. Over-coverage is not a validity failure, but the width cost is real and the
   "operationally useful, not vacuous" success criterion should be weighed per learner.
3. The result is strong but NOT suspicious-good in the leakage sense: E9 independently validates the
   machinery, weights use only observable pre-cutoff covariates (never test labels), and restored
   coverage is the pre-registered hypothesis. Checked per CLAUDE.md §3/§10.

**Implementation deviation (recorded):** Pareto k̂ is the GPD shape parameter via scipy's MLE fit,
not the Zhang-Stephens PSIS estimator the Q-SEL-03 resolution names; same shape parameter, same
0.5/0.7/1.0 bands, vetted estimator chosen over a hand-rolled one for a correctness-critical
quantity.

**Explicitly NOT decided here (Sidh's, at Gate 2):** the GO/PIVOT/NO-GO call; whether Contribution 1
is "validated"; confirmation that persistence is the right base learner for THE primary contrast;
whether persistence's over-coverage / width tradeoff is acceptable; and anything in E12/E13 or later
— execution stops at this batch boundary (CLAUDE.md §13.4).
**Reported by:** Claude Code.


---

## Phase 3 Empirical Findings (E12 — CQR) — REPORTED, no decision taken

<!--
Measurement only; regenerable via `kc conformal --only cqr`. Report:
reports/03b_cqr.html. 3 seeds (42/43/44), nominal {80,90,95}%, two-sided,
event-level bootstrap + Clopper-Pearson CIs. E13 SKIPPED (Gate 1 PIVOT), so the
E12-E13 batch reduced to E12 alone; execution stops before E14 (Gate 3).
-->

### 2026-09-16 — E12 CQR: large efficiency gain, but a genuine coverage negative (failure criterion met)
**Report:** `reports/03b_cqr.html`. CQR runs on the GBM quantile heads (the E6 quantile capability;
point-only learners are out of E12 scope). Q-CONF-03 resolved (b) for CQR: score in-house (reuses
the tested conformal quantile), not MAPIE/crepes, since the weighted arm must combine it with the
in-house likelihood-ratio weights.

**Efficiency — the clear win.** CQR intervals are ~0.24x the width of weighted split conformal at
equal nominal (~4x narrower): median width at 90% is 5.5 (CQR) vs 23.6 (split); ratios 0.26/0.23/0.24
at 80/90/95%. CQR is adaptive — width tracks the predicted risk level (corr ~0.96), whereas split
conformal is constant-width.

**Coverage — a genuine negative, reported exactly as observed (CLAUDE.md §3, §9; not tuned).**
- CQR machinery VALIDATED on the exchangeable self-split (the E9 analog): 0.797/0.896/0.949 at
  80/90/95%, CP CI contains nominal at every level. So the GBM quantile heads are sound and the CQR
  code path is correct.
- On the official (biased) test set CQR UNDER-COVERS: naive 0.774/0.865/0.922, weighted
  0.757/0.859/0.908 at 80/90/95%. The Clopper-Pearson CI EXCLUDES nominal at every level, naive and
  weighted. This meets E12's documented failure criterion ("CQR fails to achieve valid coverage even
  after weighting").
- Weighting does NOT restore CQR coverage (weighted <= naive at every level), whereas the SAME rule
  weights DID restore split conformal on the identical events (E11 ref: 0.896 at 90%, valid). The
  selection-bias correction is effective for the absolute-residual (split) score but not for the CQR
  score on this dataset.

**Diagnostic reading (for Sidh, not a decision made here).** E12's failure criterion attributes
invalid coverage to "quantile-head miscalibration in E6." The self-test arm REFUTES that cause: the
heads and machinery hit nominal under exchangeability. The official-test under-coverage is therefore
shift-driven, and the effective issue is the weight-vs-CQR-score interaction — the likelihood-ratio
weighting that corrects the split score does not correct the CQR score here. So the "revisit" the
failure criterion calls for should target that interaction (or the CQR-score/weight construction),
not the E6 quantile heads.

**Explicitly NOT decided here:** whether CQR enters the manuscript as an efficiency result with a
stated coverage caveat, or is held pending a weighting fix; and anything in E14/Phase 4. Per §9 the
failure was reported exactly, not retried for a better number; per §13 execution stops at the
E12-E13 batch boundary (E13 SKIPPED). **Reported by:** Claude Code.


---

## Phase 4 Pre-registration (PROPOSED — written BEFORE E14 executes)

### 2026-09-16 — PRE-REGISTRATION: E14 label-noise sensitivity protocol

**Status:** PROPOSED. Written and committed **before** any E14 code reads the official test set,
per CLAUDE.md §3 (no procedure may be adjusted after seeing its result) and §9. It instantiates
every choice E14 needs that `EXPERIMENT_PLAN.md` leaves open, so none of them can later be accused
of being selected to flatter the curve. Claude Code proposes; Sidh confirms or revises at Gate 3.

**Binding scope (from the 2026-09-16 A4 / Q-LBL-01 resolution): SCOPED M7.** Complete-field subset;
primary interpretive focus on the operationally relevant risk stratum; representativeness check
mandatory.

**1. Label source and M7 eligibility.** The label of an official-test event is the reported risk of
its **target-defining CDM** (the `true_risk` row in `test_data_private.csv`, per the Q-METH-01
target definition already implemented in `data.py`). E14 regenerates exactly that quantity. An
event is **M7-eligible** iff that target CDM carries all 20 fields in
`labelnoise.pc_foster.REQUIRED_FIELDS` as finite values. No imputation (CLAUDE.md §10); ineligible
events are excluded by construction and counted.

**2. Covariance-scaling semantics (makes Q-LBL-02(a) unambiguous).** The scalar `s` multiplies the
**combined position covariance** `C = C_target + C_chaser → s·C`, i.e. the *variance* scale;
each sigma therefore scales by `sqrt(s)`. Stated explicitly so "2.0x" cannot be read two ways.
Because the B-plane projection is linear, scaling the 3x3 before projection and scaling the 2x2
after are identical — no ambiguity there either.

**3. Grid.** `s in {0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0}` — evenly spaced across the ≈0.8x–2.0x range
EXPERIMENT_PLAN E14 names, including the `s = 1.0` anchor. Declared in `config/default.yaml` under
`labelnoise.scaling_grid`; not a literal in code.

**4. Two label definitions, both reported; neither presented as "the truth".**
- **(P) Direct** (the spec's own wording — "labels regenerated ... via E3's validated Pc
  computation"): `y_s = max(log10 Pc_s, -30)`.
- **(A) Anchored / differential**: `y_s^anch = max(y_reported + [log10 Pc_s − log10 Pc_1.0], -30)`,
  using unfloored log-Pc for the delta.
Arm (A) is declared **now, in advance, and specifically because A4 is only a PARTIAL HOLD**: the
level of curve (P) at `s = 1.0` confounds the rescaling effect with E3's recomputation discrepancy,
whereas (A) isolates the perturbation that covariance rescaling alone induces. Declaring both
before seeing either forecloses picking whichever curve looks better afterwards.

**5. What is held fixed (Q-LBL-03, evaluation-only).** Models are never retrained, and conformal
**calibration stays on the original reported labels**. Only official-test labels are regenerated.
**Stated limitation:** a genuinely global covariance miscalibration would perturb calibration
scores too; holding calibration fixed answers the deployment-relevant question ("an already-
calibrated system meets differently-calibrated truth"), not the global one. The both-sides variant
is logged as future work, deliberately out of scope, not overlooked.

**6. Methods re-evaluated** (two-sided throughout, matching Gate 2's scoping of the coverage claim):
`E10_naive_official` (split conformal, unweighted), **`E11_weighted_rule` (PRIMARY)**, and
`E12_cqr_weighted_rule` (secondary). Base learners: **persistence** — the learner carrying the
pre-registered Q-STAT-04 primary contrast — and **GBM** (also the only learner with quantile heads,
so the only one CQR can use). **GRU and MC-dropout are excluded for runtime**, declared here in
advance rather than chosen once results exist. Nominal levels {0.80, 0.90, 0.95}, primary 0.90;
seeds 42/43/44.

**7. Analysis populations, fixed in advance.** (i) **All M7-eligible supported** official-test
events. (ii) **PRIMARY interpretive focus** — the **high-risk stratum**, defined by the **ORIGINAL
reported label > −6**, so the event set is *identical at every grid point* and the curve compares
like with like. Defining the stratum by the rescaled label instead would let the population drift
with `s` and is rejected here, before results.

**8. Representativeness check (binding, per the A4 resolution).** M7-eligible subset vs. the FULL
official test set: n, high-risk prevalence, floor mass, quantiles of `target_log_risk`, and a
two-sample KS test. Named outputs: table `e14_m7_representativeness`, figure
`e14_m7_representativeness`.

**9. Trend analysis — DESCRIPTIVE, not confirmatory.** OLS slope of coverage on `s` with CI, plus
Spearman rho for monotonicity. **Conflict flagged rather than silently resolved:** EXPERIMENT_PLAN
E14 lists a "trend test", while the Q-STAT-04 resolution spends the project's *single* formal
confirmatory contrast on E10-vs-E11 and requires every other comparison to be descriptive. E14
therefore **computes exactly the quantities the spec names and reports them with CIs, labelled
exploratory** — no p-value from E14 is presented as a confirmatory test. Sidh may revise this at
Gate 3.

**10. Confidence intervals.** Event-level bootstrap (`bootstrap.n_resamples`) plus Clopper-Pearson
at **every** grid point, method, level and population — the same machinery E9–E12 used.

**11. The spec's failure criterion, instantiated BEFORE seeing results.** E14 fails if the M7
subset is "too small or unrepresentative to support any claim". Concretely, declared now:
- **Too small** if `n_eligible < 0.80 × n_official_test`, **or** fewer than **100** M7-eligible
  high-risk events remain (below ~100 the Clopper-Pearson half-width at 90% coverage exceeds the
  Gate-1 `useful_half_width_pp = 5.0` bar, so the focus stratum could not support a claim).
- **Unrepresentative** if the KS test rejects at α = 0.05 **AND** high-risk prevalence differs from
  the full test set by more than **1.5 pp** absolute. Both are required deliberately: KS alone
  rejects on trivially small differences at n ≈ 2,000, which would be a meaningless failure.
If either fires, Claude Code **reports the failure and surfaces** Q-LBL-01's pre-agreed fallback
(option (c), the reduced/abstract version) — it does **not** switch to the fallback on its own
authority (CLAUDE.md §9, §10).

**12. Determinism.** The Pc integrator is deterministic (fixed polar grid, resolution declared in
`labelnoise.integration`); the only randomness is the seeded bootstrap. Same config + seeds ⇒ same
numbers.

**Decided by:** PROPOSED by Claude Code; **to be confirmed or revised by Sidh at Gate 3.**
**Supersedes:** none.

### 2026-09-16 — AMENDMENT to the E14 pre-registration: the anchored arm is undefined at the censoring sentinel

**Status:** PROPOSED amendment, written **after the label regeneration ran but BEFORE any coverage
number was computed**. It is justified entirely by a physical-validity violation visible in the
labels themselves, with **no reference to any coverage result** — the test CLAUDE.md §3 sets for a
mid-experiment procedure change. Nothing here was chosen to move a curve, because no curve existed.

**What went wrong.** Arm (A) as originally specified was
`y_s = max(y_reported + [log10 Pc_s − log10 Pc_1], −30)`. Applied to the real target CDMs, its
median label reached **+348 at s = 2.0** — i.e. `log10 Pc > 0`, a probability above 1. The cause is a
category error, not a bug: for the ~78% of official-test events whose **reported label sits at the
−30 sentinel**, that label is *censored* ("at most 1e-30") and carries no magnitude, while the
recomputation for the same event can sit thousands of log-units lower. Differencing an uncensored
recomputation and adding it to a censored label is not an operation on comparable quantities.

**Amendment (two parts).**
1. **Arm (A) is DEFINED ONLY WHERE `y_reported > −30`** (uncensored reported label), in addition to
   the finite-anchor condition already declared. Censored events are flagged undefined and dropped
   from the anchored population **uniformly across all scales**, never patched (CLAUDE.md §10).
   Note this leaves the **PRIMARY focus stratum fully intact**: every high-risk event
   (reported label > −6) is uncensored by construction, so the primary curve loses nothing.
2. **Arm (A) is clipped from above at 0** (`Pc ≤ 1`), for the same reason — a label above 0 is not a
   large value, it is an impossible one.
Arm (P), the direct arm, is **unchanged**: it floors at −30 exactly as the reported-label convention
does, and never exceeds 0 because the integrator returns `log10 Pc ≤ 0`.

**Related implementation fix, same reasoning.** `pc_on_disk` underflows to exactly `0.0` for deep-tail
conjunctions (Pc below ~1e-308), which silently destroys the magnitude arm (A) must difference. A
log-space integral `log10_pc_on_disk` (log-sum-exp stabilisation, identical quadrature) was added and
is used **only** for the new unfloored quantity; `pc_on_disk` and E3's `log10_pc` expression are left
byte-identical, so **no E3 number changes**. Validated against the first-order point-mass form in the
underflow regime (`tests/test_labelnoise_rescale.py`).

**Decided by:** PROPOSED by Claude Code; **to be confirmed or revised by Sidh at Gate 3.**
**Supersedes:** amends §4 of the 2026-09-16 E14 pre-registration entry above; that entry stands
otherwise unchanged.


---

## Phase 4 Empirical Findings (E14) — REPORTED, no Gate 3 decision taken

<!--
Measurements only. The Gate 3 venue-tier call is Sidh's. Every number is
regenerable via `kc labelnoise`; report reports/04_labelnoise.html. 3 seeds
(42/43/44), nominal {80,90,95}%, two-sided, event-level bootstrap +
Clopper-Pearson CIs, scaling grid {0.8 … 2.0}, two label arms, two populations.
-->

### 2026-09-16 — E14 label-noise sensitivity: Contribution 1's claim is robust, but for a reason that is itself a limitation

**Report:** `reports/04_labelnoise.html`. Protocol exactly as pre-registered above (plus the one
dated amendment); nothing was tuned after a coverage number was seen.

**Determinism / integrity checks, done first.** (i) Adding the `labelnoise` config block changed the
config hash and invalidated the E6 GBM search cache, so the 24-trial search re-ran: it reproduced the
cached `best_params` **and** `best_objective_value` **bit-for-bit** (23.801101479171347). (ii) E14's
direct arm at `s = 1.0` reproduces the E9–E11 record to within recomputation error — E11 weighted at
90%: **persistence 0.9239 vs 0.926 recorded, GBM 0.8920 vs 0.896 recorded** — confirming E14 is
re-evaluating the same machinery. (iii) The private file's labels were checked against the events
table before any label was regenerated (max |Δ| ≤ 1e-9).

**1. The scoped-M7 restriction turns out not to bite on field availability.** **2,167 / 2,167**
official-test events are M7-eligible — the target-defining CDMs have **0% missingness**. The
subset therefore *is* the full test set, and the representativeness check is exact by construction
(KS statistic 0.0, p = 1.0; high-risk prevalence gap 0.000 pp). **The pre-registered failure
criterion is NOT met.** Scoped M7 bites only through the high-risk **focus stratum** (n = 150) and,
for the anchored arm, through label censoring: only **494** events carry an uncensored reported
label, the other 1,673 sitting at the −30 sentinel. The focus stratum is unaffected by that — every
high-risk event is uncensored by construction.

**2. A4's stratum pattern is confirmed on 2,167 events, not 100.** Agreement at `s = 1.0`,
recomputed vs reported, within the pre-registered ±0.5 tolerance: **89.8% overall — but that is
carried by floor-to-floor matches** (99.1% of the 1,673 floored events). By non-floor band:
(−30,−15] **25.0%**, (−15,−10] **58.0%**, (−10,−6] **63.3%**, **(−6,0] 79.3%**. This independently
reproduces the E3 100-CDM finding (75% in the high-risk band) at 20× the sample size and
corroborates the reasoning behind the PARTIAL HOLD decision: recomputation is most faithful exactly
where operations care, worst in the deep-safe tail.

**3. PRIMARY CURVE — flat, and the flatness is explained, not hand-waved.** E11 weighted conformal
on persistence, nominal 90%, high-risk focus stratum (n = 150): coverage is **0.9667 at every one of
the seven grid points, in both label arms** — slope exactly 0.00, range 0.00 pp. Per CLAUDE.md §3 a
result this clean was treated as suspect and diagnosed rather than reported: the label shift that
0.8×–2.0× rescaling actually induces in the high-risk stratum is **tiny** (median |Δ| ≤ 0.12
log-units; 95th percentile ≤ 1.9), while persistence's 90% interval is **43.4 log-units wide**. The
perturbation is one to two orders of magnitude smaller than the interval, so no coverage flip is
arithmetically possible. **The insensitivity is real and correctly computed, but it is partly a
property of very wide intervals rather than evidence of an intrinsically noise-proof method.**
Reporting it without that caveat would be misleading.

**4. Where intervals are narrower, degradation IS measurable and monotone — the hypothesised
pattern.** Whole M7 set (direct arm, n = 2,167, nominal 90%), coverage at s = 0.8 → 2.0:
- `E11_weighted_rule` / GBM: **0.8965 → 0.8597**, slope **−0.031** per unit s (95% CI
  [−0.034, −0.028]), Spearman ρ = **−1.00** (perfectly monotone).
- `E12_cqr_weighted_rule` / GBM: **0.8696 → 0.8043**, slope **−0.056** (CI [−0.066, −0.046]), ρ = −1.00.
- `E10_naive_official` / GBM: **0.8369 → 0.7933**, slope −0.037, ρ = −1.00.
- `E11_weighted_rule` / persistence: **0.9197 → 0.9368** — a slight *increase*, ρ = +1.00.
All descriptive with CIs, no confirmatory test (Q-STAT-04). The anchored arm on the 494 uncensored
events is far steeper for the learned models (E11/GBM **0.7335 → 0.5189**), which is expected: that
population excludes the floor mass, so the same rescaling moves labels that are free to move.

**5. ANOMALY, flagged prominently — high-risk CONDITIONAL coverage is very low for the learned
models.** At `s = 1.0`, nominal 90%, high-risk stratum: `E11_weighted_rule`/GBM ≈ **0.47**,
`E12_cqr_weighted_rule`/GBM ≈ **0.20–0.27**, `E10_naive_official`/GBM ≈ **0.27–0.28**; persistence
≈ **0.96**. Read carefully before alarm: this is **conditional coverage on a subgroup**, which
conformal prediction never promises — the Gate 2 claim is explicitly **marginal**, and Gate 1
already PIVOTed away from group-conditional claims (E13 skipped) on power grounds. So this is
**not** a new failure of Contribution 1. It is, however, the first time this project has looked at
high-risk conditional coverage, it is a number any reviewer will ask about, and the operational
reading is uncomfortable: the learned models' intervals miss the true risk for roughly half the
high-risk events they are supposed to protect. Surfaced for Sidh; **not** acted on, and no method
was retried to improve it (CLAUDE.md §9).

> **[ANNOTATION 2026-09-15 — bootstrap CIs added, per the Gate 3 requirement]** The three figures
> above were point estimates only; Gate 3 required event-level bootstrap CIs before treating them as
> final. They are now reported in `reports/04_labelnoise.html` §10 and
> `reports/tables/e14_conditional_coverage_anomaly_ci.csv` (+ figure
> `e14_conditional_coverage_anomaly_ci`). High-risk stratum, n = 150, s = 1.0, nominal 90%,
> 3 seeds, 2,000 resamples, seed-averaged percentile-bootstrap bounds (same convention as E9–E14):
> - `E11_weighted_rule` / GBM: **0.467 [0.387, 0.544]** (anchored); **0.500 [0.420, 0.580]** (direct)
> - `E12_cqr_weighted_rule` / GBM: **0.200 [0.138, 0.262]** (anchored); **0.269 [0.200, 0.340]** (direct)
> - `E11_weighted_rule` / persistence: **0.967 [0.933, 0.993]** (both arms)
>
> No new computation: `coverage_with_ci` had already produced these bounds in `e14_coverage.csv`;
> the addendum only surfaces them. A re-render reproduced every previously recorded E14 coverage
> value exactly. Descriptive only — conditional coverage is not tested against nominal (Q-STAT-04;
> conformal's guarantee is marginal). The GBM and CQR bootstrap intervals exclude nominal 90% by a
> wide margin, and both lie entirely below persistence's interval.

**6. Seed behaviour is sane.** Persistence is seed-invariant (sd = 0.000, expected — it fits
nothing). GBM sd across 3 seeds is 0.001–0.003 for split conformal and ~0.027 for CQR, so the CQR
arm carries visibly more seed variance than the split arms.

**Explicitly NOT decided here (Sidh's, at Gate 3):** the venue-tier call; whether Contribution 2 is
established; how to frame a flat primary curve whose flatness is partly interval-width-driven;
whether the high-risk conditional-coverage anomaly (finding 5) warrants any scope or framing change;
and whether to confirm or revise the E14 pre-registration and its amendment. Execution stops at the
Gate 3 boundary — no Phase 5 (E15–E18) work was started (CLAUDE.md §13.4, §13.7).
**Reported by:** Claude Code.


---

## Phase 5 Pre-registration (PROPOSED — written BEFORE E15 executes)

### 2026-09-18 — PRE-REGISTRATION: E15 decision-cost protocol (turning the E15 design review into a protocol)

**Status:** PROPOSED by Claude Code. Written before any E15 code read the official test set. It
turns Sidh's four E15 decisions (RESOLVED, 2026-09-18) into an executable protocol. Where those
decisions leave a choice open, the choice is made here, before results, and flagged (§3, §4).

**§1 Methods.** Decision scores on the official test set, 3 seeds (42/43/44):

| method | learners | decision score |
|---|---|---|
| `point` | persistence, GBM, GRU, MC-dropout (MC mean) | uncalibrated point prediction |
| `E10_naive_upper` | same four | one-sided split-conformal upper bound (signed residual score) |
| `E11_weighted_rule_upper` | same four | rule-weighted one-sided upper bound (the Gate 2 weights) |
| `E12_cqr_weighted_rule_upper` | GBM | rule-weighted one-sided CQR bound on the level-ℓ quantile head (§5) |
| `E8_bayes_upper` | MC-dropout | uncalibrated Gaussian predictive bound μ + Φ⁻¹(ℓ)·σ |

- Nominal ℓ ∈ {0.80, 0.90, 0.95}; primary 0.90.
- Hyperparameters come from the Phase-2 searches.
- Events outside the Q-SEL-03 supported region get a bound of +∞ (always alerted), and they are
  counted. E11 found none.

**§2 Matched alert budget (D3).**
- The K highest-scoring events are alerted.
- Events tied at the boundary share the remaining alerts equally (the expected value under uniform
  random tie-breaking). This is deterministic, and no method gains from an arbitrary tie order.
- **Primary evaluation point:** K = round(p_test × N), the prevalence-matched budget. At this
  burden a perfect ranking misses nothing and raises no false alarm. p_test is the same test
  high-risk prevalence the rule weights already use.
- **Secondary evaluation points:** K = 5%, 10% and 20% of N.
- The tradeoff figure sweeps every K from 1 to N.

**§3 The high-risk lens (D1) in practice — flagged for Sidh.** High-risk means true final risk ≥
−6 (the challenge definition; n = 150).
- **High-risk block (primary).** Missed high-risk events (the lead number), miss rate, recall, and
  the bound's realised one-sided coverage on high-risk events. These are computed on the high-risk
  events.
- **Whole-population block (secondary).** Unnecessary maneuvers, false-positive rate, precision, F2
  and cost all count non-high-risk events by definition, so they **cannot** be computed on the 150
  high-risk events alone.
- Every table puts the high-risk block first.

**§4 Two identities, stated before results — flagged for Sidh.**

(i) *Rank invariance.* Alerts depend on a score only through its order.
- The split and weighted one-sided bounds are pred + Q with one shared Q (the rule weights use one
  representative test weight).
- One-sided CQR is q_hi(x) + Q.
- So at every matched budget, `E10_naive_upper` and `E11_weighted_rule_upper` raise **the same
  alerts as their own learner's `point`**. `E12_cqr_weighted_rule_upper` raises the same alerts as
  the GBM upper quantile head.
- Only three things can change which events are alerted: the choice of learner, CQR's quantile
  head, and MC-dropout's per-event σ.
- **Consequence:** under D3, split/weighted conformal cannot beat its own point prediction, by
  construction. For those methods the E15 failure criterion is met by construction.
- The runner reports the largest alert difference against the matching point score. It is expected
  to be exactly 0, except where float rounding in pred + Q creates a new tie. Any non-zero value is
  reported, not hidden.

(ii) *Cost at a matched budget.* C_r = r·FN + FP = (r+1)·FN + K − n_HR.
- At a fixed K, ordering methods by cost is the same for 5:1, 10:1 and 20:1.
- That ordering is the same as ordering by missed high-risk events.
- The ratios scale cost differences but cannot reorder methods.

Together, (i) and (ii) mean the D2 caveat (one-sided under-coverage) cannot change any matched-budget
decision. The caveat bears on the bound's value, which is reported as realised coverage (§3). It
would also bear on a threshold rule (alert if the bound is ≥ −6), but D3 excludes that rule and E15
does not run it.

**§5 New construction — one-sided CQR.**
- E12 computed two-sided CQR only (see the annotation on the 2026-09-16 E12 disposition entry), so
  one-sided CQR is new here.
- It is implemented in `conformal/cqr.py` with analytic tests.
- It is validated on the exchangeable self-test split (the E9 analog) before its official-test
  numbers are read.
- If self-test coverage misses nominal (the Clopper–Pearson CI excludes it), that is reported and
  the CQR arm is marked unvalidated.

**§6 Uncertainty.**
- 2,000 event-level resamples per seed, using the same draws `coverage_with_ci` uses.
- Decisions stay fixed at their full-sample values; the events are resampled.
- 95% percentile intervals, averaged over seeds (project convention).
- Resamples where a metric is undefined are excluded and counted.
- **"Advantage"** in the success/failure criteria is read from a **paired** bootstrap interval of
  the difference in missed high-risk events. Each calibrated method is compared with (a) its own
  learner's point prediction and (b) `E8_bayes_upper`, at the primary budget and level.
- That interval is descriptive: no p-values, no significance language (D4).

**§7 Caveat text.** Every E15 table and figure carries: *"One-sided upper bounds under-cover on the
official test set (E11 diagnostic: the one-sided machinery is validated under exchangeability, but
rule-derived weighting does not restore one-sided validity); persistence's one-sided bound is
additionally degenerate (a 65.9% zero-atom in its signed scores, Gate 2)."*

**§8 Runtime and integrity.**
- Adding the `decision_cost` config block changes the config hash, so all three searches (GBM, GRU,
  MC-dropout) re-run.
- The searches are seeded; their `best_params` must match the existing caches (E6 `30b803eb…`;
  E7/E8 `eb89df79…`).
- A mismatch is reported, not silently accepted.

**Decided by:** PROPOSED by Claude Code; to be confirmed or revised by Sidh at the E15 checkpoint.
**Supersedes:** none.

### 2026-09-18 — PRE-REGISTRATION: expanded threshold-based decision analysis (E15 expansion, absorbs E16)

**Status:** PROPOSED by Claude Code, written before any threshold-analysis code exists. Sidh's
instruction: expand Phase 5 properly, given confirmed schedule slack and no shortcuts. This
**supersedes the earlier narrower single-threshold addendum and the separate E16 design**. The
matched-budget E15 results above stand unchanged; this adds the threshold-based view that D3
excluded from the matched-budget comparison. Nothing past a smoke test runs until Sidh has seen and
approved the runtime estimate.

**§0 BLOCKED — the lead-time set (flagged; not decided here).**
- **Q-METH-04 has no resolution in this file.** `OPEN_QUESTIONS.md` *recommends* option (b),
  horizons {2d, 1d}, and says it "must be fixed before Phase 3 evaluation runs". E16's spec defers
  to "Q-METH-04's resolved horizon set" without naming one. There is therefore no recorded
  {2d, 1d} specification to reuse.
- **A 1-day horizon cannot be built on the official test set.** All 24,484 official-test input CDMs
  are at least 2 days before TCA: **0** fall in [1, 2) days and 0 below 1 day (measured on
  `data/processed/events.parquet`; consistent with Phase 0 finding 2). A 1-day prediction would see
  exactly the inputs the 2-day one sees. The training pool does contain them: 24,681 CDMs in
  [1, 2) days across 9,231 events, so 1-day horizons exist only there.
- **Options for Sidh:**
  1. 2d on the official test set, plus 1d on the exchangeable self-split only — disclosed, not
     comparable to official-test numbers, and the selection-bias correction has nothing to correct
     there;
  2. longer horizons on the official test set, e.g. {2d, 3d} or {2d, 3d, 5d} (test CDMs reach
     about 7 d), each needing recut features, refit learners and per-horizon calibration (Q-CONF-01);
  3. a single 2d horizon, with the lead-time analysis dropped and disclosed;
  4. (1) combined with (2).
- Until this is resolved, everything below is written for a generic horizon set H, and the smoke
  test runs H = {2d} only.

> **[RESOLVED 2026-09-19 — Sidh]** Q-METH-04 is revised to horizons **{2-day, 3-day}, both on the
> official test set** (option 2 above, with the pair {2d, 3d}). The {2d, 1d} pair is infeasible, as
> recorded above, and no longer describes the design. See the RESOLVED entry "Expanded E15 design
> decisions" (2026-09-19).

**§1 Methods (decision scores).**
- **All four learners** (persistence, GBM, GRU, MC-dropout):
  - `point`;
  - split conformal (E10 naive): one-sided upper bound, and two-sided upper edge;
  - weighted conformal (E11 rule): one-sided upper bound, and two-sided upper edge.
- **GBM only:** rule-weighted CQR, one-sided upper bound (validated at E15 §5) and two-sided upper
  edge (validated at E12).
- **MC-dropout only:** the E8 Bayesian bound, one-sided and two-sided upper edge.
- **Exclusion with disclosure:** persistence's one-sided bounds (E10/E11 upper) are excluded,
  because of the degenerate 65.9% zero-atom in its signed scores (Gate 2). The exclusion is listed
  in every table, with its reason. Persistence's point prediction and two-sided arms are included.
- **Two-sided arms and D2 — flagged for Sidh.** D2 forbids *substituting* the two-sided upper edge
  for the one-sided bound. Here the two-sided arms are separately labelled methods reported
  *alongside* the one-sided ones, never in their place. If D2 is meant to exclude two-sided upper
  edges from decision analysis altogether, these arms are dropped.

> **[RESOLVED 2026-09-19 — Sidh]** Two-sided arms are **retained** alongside the one-sided arms,
> for every method where both are already validated.
- Nominal levels {0.80, 0.90, 0.95}, primary 0.90; seeds 42/43/44; hyperparameters from the Phase-2
  searches.

**§2 Decision rule and threshold grid.**
- Rule: alert on an event iff its score ≥ t.
- **Grid T:** the 5th, 10th, …, 95th percentiles (19 values) of the point predictions of all four
  learners, pooled over all seeds, on the **calibration split**. The grid is fixed without reading
  official-test inputs or labels. Duplicates are removed (the −30 floor atom makes several low
  percentiles coincide) and the number removed is reported.
- The fixed operational threshold **−6** is added regardless of where it falls.
- One grid per horizon, applied unchanged to every method's score. A bound therefore alerts on a
  different set than its point prediction at the same t — that is the effect under study.
- **Operating curves:** each method's full missed-vs-unnecessary locus is swept over every distinct
  threshold (with no ties this equals the budget sweep of E15), with markers at each t ∈ T. The
  same t is linked between a point prediction and its bounds, so the shift is visible across the
  whole range, not at one point.

> **[REVISED 2026-09-19 — Sidh]** The grid's percentile boundaries are computed on the training
> pool's **internal validation split** (`val_inner`), not the calibration split. The official test
> set is never used to select the grid, and −6 is always included. Everything else in §2 stands.

**§3 Metrics, per horizon, level, method, learner and threshold.**
- **PRIMARY — high-risk events (D1):** missed high-risk events (the lead number), miss rate, recall,
  high-risk events alerted.
- **SECONDARY — whole population:** alerts issued, unnecessary maneuvers, false-positive rate,
  precision, F2, cost at 5:1 / 10:1 / 20:1.
- **Uncertainty:** 2,000 event-level resamples per seed (the same draws as `coverage_with_ci`),
  decisions fixed, seed-averaged bounds.
- Paired bootstrap differences, bound minus point, in missed high-risk events and in unnecessary
  maneuvers at each t. Descriptive only (D4).

**§4 Cost-minimizing thresholds, per ratio, per method against its own point prediction, per horizon.**
Choosing the cost-minimizing threshold *on the official test set* would be tuning on it
(CLAUDE.md §3). Hence four read-outs:
- **Primary (deployable).** The cost minimizer over T is selected on the **self-test split**
  (exchangeable, labelled, disjoint from calibration and official test), separately for the point
  prediction and for each bound. It is then **evaluated on the official test set** with bootstrap
  CIs. Disclosed caveat: self-test has the training high-risk prevalence (2.77% vs 6.92% on test),
  so the selected operating points carry the documented shift. That is the realistic deployment
  condition.
- **Secondary (deployable, shift-aware).** The same selection, with each self-test event's cost
  weighted by the rule-derived likelihood-ratio weights (the Gate 2 weights), so selection targets
  the test distribution.
- **Oracle (not deployable).** The in-sample cost minimizer over T on the official test set.
  Labelled "oracle" everywhere and never presented as achievable.
- **Unrestricted oracle.** The in-sample minimum over *all* thresholds, reported to separate
  calibration effects from grid discretisation.
- **Reported for each:** optimal t, cost, missed, unnecessary and alerts; the threshold shift
  (bound − point) and cost change (bound − point), the latter with a paired bootstrap CI.

**§5 Pre-registered predictions (written before any threshold result).**
- **P1 (Sidh's prediction, verbatim in substance).** Calibration changes alert sets under the
  threshold rule, unlike the matched-budget policy, with the size of the divergence from the
  point-based curve tracking each method's interval half-width.
- **P1 made precise by Corollary 4 of Proposition 1**, so it cannot be read two ways afterwards:
  - **P1a — operating point at a fixed threshold.** For the translation class (split/weighted
    conformal), alerts(bound, t) = alerts(point, t − Q) exactly. The change in alert set at a fixed
    t grows with Q: the one-sided quantile, or the two-sided half-width. Expected to hold exactly;
    verified numerically per method.
  - **P1b — the operating locus.** For the translation class, the missed-vs-unnecessary locus over
    all thresholds is **identical** to the point prediction's; it does **not** diverge, whatever Q
    is. Only CQR and the E8 bound can trace a different locus. So "divergence tracking half-width"
    is predicted for the operating point at a fixed t (P1a), **not** for the locus (P1b).
  - **P1c — cost optima.** For the translation class, the unrestricted-oracle optimal cost equals
    the point prediction's exactly, with the optimal threshold shifted by Q. Grid-restricted and
    self-test-selected optima can differ from the point prediction's only through grid
    discretisation and the selection-split/test mismatch.
- **Descriptive association.** Spearman correlation, across method × learner × level, between Q and
  the fixed-t alert-set change. No test (D4).

**§6 Per-horizon handling (applies once §0 is resolved).** For each horizon h:
- features are recut at cutoff h, and learners refit with the E6–E8 hyperparameters (re-searching
  per horizon is an option, flagged, at about 45 min per horizon);
- calibration is done separately per horizon (Q-CONF-01);
- bounds are recomputed, CQR is self-test validated, and the positivity partition is recomputed
  per horizon.

> **[RESOLVED 2026-09-19 — Sidh]** No hyperparameter reuse across horizons: the 3-day horizon gets a
> **fresh 24-trial search** (E6/E7/E8, equal budgets). The 2-day search also re-runs, because the
> config hash changes; being seeded, it must reproduce the earlier 2-day caches, and that is checked.

**§7 Caveats carried.** The E15 one-sided caveat; the persistence one-sided exclusion; and a
threshold-rule note that bounds and point predictions share one grid defined in point space.

**§8 Execution discipline.**
1. A smoke run (1 seed, reduced grid) validates the pipeline end to end.
2. A runtime estimate is reported to Sidh.
3. After approval, the full run goes to the background with a progress log, a monitor, and
   30-minute checkpoints.

**§9 Protocol details, fixed before the smoke run.**
- **Tie rule.** Among thresholds with equal minimal cost, the highest one (fewest alerts) is chosen.
- **Shift-aware selection weights (§4 secondary).** The rule-derived weights are evaluated on the
  self-test events with the same construction and prevalences as the Gate 2 calibration weights.
  Events failing the recency filter get weight 0, exactly as in calibration.
- **Unrestricted oracle.** The candidate thresholds are every distinct finite score value (alerting
  at or above it), plus +∞ (no alerts).
- **P1a check.** For each bound, Q = median(bound − point) over supported events. P1a holds when the
  counts of `bound ≥ t` equal the counts of `point ≥ t − Q` at every t ∈ T. Float rounding can move
  an event sitting exactly on a boundary, so any non-zero difference is reported, not hidden.
- **P1b check.** The largest absolute difference between the budget-sweep loci of bound and point
  (missed high-risk events at every K).
- **The smoke run and the official test set.** The smoke run (1 seed, reduced percentile grid) reads
  the official test set only to validate the pipeline end to end and to time it. Its decision
  numbers are **not** interpreted, **not** recorded as findings, and **not** used to change any
  choice here. The full run re-scores the test set once.
- **Search cache.** Adding the `threshold_analysis` config block changes the config hash, so the
  smoke run re-runs the three searches once (about 45 min); the full run then reuses them.

**Decided by:** PROPOSED by Claude Code under Sidh's instruction; to be confirmed or revised by Sidh
(including §0, the §1 two-sided arms, and §4's selection split) before the full run.
**Supersedes:** the earlier narrower single-threshold addendum; EXPERIMENT_PLAN.md E16 as a
separate experiment (merged into E15).

### 2026-09-19 — AMENDMENT to the expanded threshold pre-registration: implementing the {2-day, 3-day} resolution

**Status:** PROPOSED by Claude Code. Written after Sidh's 2026-09-19 decisions and **before any
full-grid result exists**. It records what implementing those decisions requires; item 1 is a
consequence of Decision 1's own rationale and is flagged for Sidh.

**1. Event populations — flagged.**
- At the 3-day cutoff, **122 of the 2,167 official-test events** have no input CDM at least 3 days
  before TCA, so they cannot be predicted. 12 of them are high-risk.
- The 3-day set (2,045 events, 138 high-risk) is a strict subset of the 2-day set. Measured on the
  real data before any threshold result.
- Evaluating each horizon on its own set would confound the lead-time effect with a change of
  population — exactly what Decision 1's rationale rules out. Therefore:
  - **Primary lead-time comparison:** both horizons are scored on the **common set**, the 2,045
    official-test events predictable at both horizons.
  - **Also reported:** each horizon on its own full set. For 2-day that is all 2,167 events,
    matching E15; for 3-day it is identical to the common set. The 122 excluded events are
    disclosed with their high-risk count.
  - Calibration, weights, self-test threshold selection and the grid all stay per horizon, on that
    horizon's own training-pool splits. Only the official-test scoring population is harmonised.

**2. Per-horizon configuration.**
- Each horizon runs from a derived configuration. It is identical to the base except that
  `cutoff.cutoff_days_before_tca` equals the horizon and the horizon list is reduced to it.
- Features, splits, calibration and the search cache are therefore horizon-specific, and each
  horizon's searches get their own cache key.
- The search-integrity check compares a cache only with earlier caches for the same cutoff. Every
  cache written before horizon support existed is a 2-day cache.

**3. Grid source (Decision 3).** The grid uses the pooled point predictions of the four learners,
over all seeds, on each horizon's `val_inner`. `val_inner` is also the learners' early-stopping
split; here it only places the percentile boundaries and is never scored.

**4. Real-data smoke before the full run.** The horizon machinery is new code, so per standing
practice a real-data smoke run comes first: 1 seed, reduced grid, both horizons, numbers not
findings. Smoke and full run share one configuration, so the searches the smoke run performs are
cached and reused by the full run, with no double search cost.

**Decided by:** PROPOSED by Claude Code, implementing Sidh's 2026-09-19 decisions. Sidh may revise
item 1 before the full run's results are read.


### 2026-09-20 — PRE-REGISTRATION: extended threshold grid (point + bound percentiles), fixing the ceiling artifact

**Status:** PROPOSED by Claude Code, implementing Sidh's 2026-09-20 decision. Written **before any
number produced under the extended grid exists**, and before the code that builds it was run
(CLAUDE.md §3). It fixes the limitation flagged — not silently corrected — in §4 of the
2026-09-19 expanded-threshold findings entry.

**1. The diagnosed cause (measured, already on record).**
- The original grid is the 5th–95th percentiles of the pooled **point predictions** on the internal
  validation split, plus the fixed operational −6. Every one of those percentiles lies below −6, so
  the grid's maximum is exactly −6 at both horizons: 18 thresholds at 2 d (max −6, next −7.167),
  19 at 3 d (max −6, next −7.097).
- GBM and GRU point predictions sit systematically below −6 — the same train/test high-risk
  imbalance identified in Phase 2, where the learned models collapse toward the low-risk mass.
  Their conformal bounds sit **above** their own points by Q, frequently above −6 itself.
- Consequence, measured: the self-test-selected threshold lands on the grid maximum for **62.3% of
  bound selections** across the two deployable read-outs (62.7% / 62.0%), against 54.2% of point
  selections. The bound arms were being scored on a grid with **no resolution in the range they
  actually occupy**, so §4's "threshold shift vs point" largely measured the distance to the
  ceiling rather than Q. The direct point-vs-bound P1c contrast is unaffected: it optimises over
  every distinct score value, not over the grid.

> **[ANNOTATION 2026-10-01 — historical, not regenerable]** The 62.3% / 54.2% ceiling fractions
> above were computed by the original-grid E15 run at `c9f423f` (2026-09-19). The extended-grid run
> (`6e8debd`) overwrote `e15c_selection`, so **they cannot be regenerated from the current tables**;
> reproducing them requires re-running E15 at `c9f423f`. `05c_threshold_analysis.ipynb` §7b (added
> at `6e8debd`) prints them as hardcoded literals ("was 62.3% … was 54.2%"), so the rendered
> `05c_threshold_analysis.html` carries two historical numbers that no current table supports. The
> notebook and report are **not** changed by this annotation. See the 2026-10-01 record-annotation
> entry, item 6.

**2. The fix.** The threshold grid T, per horizon, becomes the sorted, deduplicated union of:
- **(a)** percentiles of the pooled **point-prediction** distribution — the original design,
  unchanged: four learners × all seeds, on `val_inner`;
- **(b)** percentiles of the pooled distribution of **every validated bound's values**, across all
  methods and both sidednesses, at the same percentile list, on `val_inner`;
- **(c)** the fixed operational threshold **−6**.

All percentiles are computed on the training pool's **internal validation split only**. The
official test set is never used to select the grid — it is only scored on the grid once built.
This is the standing rule of Sidh's 2026-09-19 Decision 3, unchanged.

**3. Why this targets the diagnosed mechanism directly.** The artifact is a resolution failure, not
a selection failure: the grid had no candidate thresholds where the bounds live, so bound selection
had nowhere to go but the ceiling. Pooling the bounds' own values into the percentile computation
puts grid points exactly where the bounds are dense, at the same percentile resolution the point
predictions already got. Nothing else about the procedure changes. **This was decided before seeing
what it would do to any reported number**; §5 below records, in advance, what it must and must not
move.

**4. Scope of the re-run — what is and is not redone.**
- **Not redone:** every hyperparameter search. All searches are cached, keyed by the per-horizon
  config hash, and the extended grid does not change that hash's search inputs. The run records
  `searches_cached_at_start` per horizon in its metadata and provenance; that record is checked
  after the run, and a cache miss (a search actually executing) is reported as an anomaly, not
  absorbed silently.
- **Redone:** grid construction and the whole analysis-over-grid stage, for both horizons, both
  populations, all three seeds, all nominal levels.
- **Honest statement of cost:** the pipeline holds **no prediction cache** — `base_predictions` and
  the quantile heads refit on every invocation. They are pure seeded functions of (config, seed,
  code version), so they reproduce the completed run's predictions exactly; they cost roughly
  57 minutes of the run's ~61. Nothing upstream is *re-decided*, but it is re-*computed*.
  Verification that it reproduced: component (a) of the extended grid must be **bit-identical** to
  the original grid's percentile thresholds. If it is not, the run is a loud failure and stops.
  *(ANNOTATION 2026-09-20, after the run: this wording was too strong. Component (a) came back
  within 1 ULP (3.55e-15 absolute, 1.9e-16 relative), not bit-for-bit, because the learned fits
  use multithreaded reductions whose summation order is not bitwise reproducible. CLAUDE.md §4's
  standard is "byte-identical **or** numerically-identical-within-tolerance"; this meets the
  latter. Recorded as a deviation in the findings entry of the same date, not waved through.)*
  *(CORRECTION 2026-09-21: the annotation above is WRONG, and so was its stated cause. Component
  (a) reproduced **bit-for-bit**. The apparent 1-ULP gap was produced by the verification script,
  which read the grid table back with pandas' default fast float parser; that parser can return a
  double one ULP away from the 17-digit value written. Re-read with `float_precision="round_trip"`,
  both horizons' component (a) is exactly equal to the original grid. The "multithreaded
  reductions" explanation was never tested — an unverified guess recorded as fact. The
  pre-registration's "bit-identical" wording was correct and was met. Found during E17, when the
  same parser artifact reappeared and was traced. See the Observations Log, 2026-09-21.)*
- **Implementation consequence:** the GBM quantile heads must also predict on `val_inner` (they
  previously predicted calibration / self-test / official-test only), so that component (b) can be
  computed on the same split as (a). Adding a split changes no existing split's values.
- Bound values that are `+inf` outside the Q-SEL-03 supported region are excluded from the
  percentile computation; so are persistence's one-sided bounds, which are excluded from the
  analysis itself (degenerate quantile, Gate 2) and are therefore not "validated bounds".

**5. Stated in advance — what the fix must and must not change.** These are falsifiable checks, not
expectations to be reinterpreted afterwards:
- **Must be unchanged (exactly):** every quantity read at the fixed operational threshold −6 — the
  §4 primary high-risk table, the §5 secondary table, the lead-time comparison — because −6 is in
  both grids and those tables are read at a fixed threshold, not at a selected one.
- **Must remain exactly 0:** P1a, P1b and P1c. P1c is grid-independent by construction; P1a and
  P1b are computed over T and must hold on any grid. A non-zero value is a defect, not a finding.
- **Expected to change:** the four threshold-selection read-outs, the ceiling-pinned fraction, the
  grid-restricted oracle, and the density of the operating curves. Whether the corrected read-outs
  alter the lead-time or persistence-dominance story is **the open question this re-run answers**;
  no direction is predicted here.
- **Unchanged by construction:** populations (common 2,045 / horizon-full), arms and exclusions,
  cost ratios, nominal levels, the highest-threshold tie rule, 2,000-resample event-level
  bootstrap, the selection split, and the standing caveat that one-sided bounds under-cover.

**6. Cross-experiment synthesis.** This is the fourth independent manifestation of the Phase-2
train/test high-risk imbalance — this time distorting the evaluation instrument itself. Logged in
full in the Observations Log (2026-09-20) and flagged there as a manuscript discussion-section
candidate.

**Decided by:** Sidh (2026-09-20), recorded by Claude Code before execution.


---

## Phase 5 Empirical Findings (E15) — REPORTED, no decision taken

<!--
Measurements only. Every number is regenerable via `kc decision`; report
reports/05_decision_cost.html; tables reports/tables/e15_*.csv. 3 seeds
(42/43/44), 2,000 event-level resamples, seed-averaged values and bounds.
-->

### 2026-09-18 — E15 decision cost: conformal calibration changes no matched-budget decision; the ranking score decides, and persistence ranks best

**Report:** `reports/05_decision_cost.html`, run at commit `94ed187`, 3,839 s. The protocol is
exactly as pre-registered above; nothing was tuned after a decision number was seen.

**Every stated caveat applies:** one-sided upper bounds under-cover on the official test set (E11
diagnostic: machinery validated under exchangeability, but rule-derived weighting does not restore
one-sided validity), and persistence's one-sided bound is additionally degenerate (a 65.9%
zero-atom, Gate 2). Finding 5 quantifies this.

**Integrity checks, all passed.**
- **Searches.** The config-hash change re-ran the GBM, GRU and MC-dropout searches. All three
  reproduced every earlier cache bit-for-bit, `best_params` and objective alike (§8).
- **Alert identity (§4(i)).** At every level and budget, the largest alert difference between each
  E10/E11 bound and its own point prediction, and between one-sided CQR and its GBM quantile head,
  is **exactly 0**.
- **One-sided CQR (§5).** It is validated on the exchangeable self-split, with the CP interval
  containing nominal at every level: 0.788 at 80%, 0.893 at 90%, 0.943 at 95%.
- **Cost ordering (§4(ii)).** Method ordering is identical across missed high-risk events and all
  three cost ratios.
- **Positivity.** All 2,167 test events are supported.

**1. PRIMARY — missed high-risk events.** Prevalence-matched budget K = 150 (n_HR = 150), nominal
90%, mean [95% CI]:
- persistence (point, and its E10/E11 bounds): **50.0 [36.7, 63.7]**, miss rate 33.3%
- GBM one-sided CQR bound (rule-weighted): **71.3 [55.3, 88.0]**, 47.6%
- GRU (point, and its bounds): 101.0 [82.3, 120.7], 67.3%
- MC-dropout E8 Bayesian bound: 101.3 [83.0, 120.7]; MC-dropout point and its bounds: 101.7 [83.0, 121.0]
- GBM (point, and its E10/E11 bounds): **113.0 [92.7, 133.3]**, 75.3%

The ordering is the same at every other pre-registered budget. Missed high-risk events at
5% / 10% / 20% of N:

| method | K = 108 | K = 217 | K = 433 |
|---|---|---|---|
| persistence | 80.0 | 26.0 | 13.0 |
| CQR | 83.7 | 49.3 | 15.0 |
| GBM | 119.7 | 95.0 | 41.3 |

**2. SECONDARY — whole population, same budget.** At K = n_HR, unnecessary maneuvers equal missed
high-risk events by arithmetic (FP = K − TP = FN), so the unnecessary counts repeat finding 1, and F2
equals recall.
- Persistence: FPR 2.48%, F2 0.667, cost 300 / 550 / 1,050 at 5:1 / 10:1 / 20:1.
- CQR: FPR 3.54%, F2 0.524.
- GBM: FPR 5.60%, F2 0.247.
- The cost ratios scale these differences but never reorder methods (§4(ii), confirmed).

**3. Paired differences in missed high-risk events** (primary budget and level; positive = misses
more; descriptive):
- **E10 and E11 bounds vs their own point prediction: +0.0 [+0.0, +0.0] for all four learners**, by
  construction (§4(i)). Split or weighted conformal calibration changed **no** alert.
- **E12 one-sided CQR vs GBM point: −41.7 [−56.0, −27.3].** Because CQR raises exactly the alerts of
  its 0.90 quantile head, this advantage comes from the quantile-regression ranking, not from the
  conformal step.
- CQR vs the E8 Bayesian bound: −30.0 [−43.7, −17.7].
- Persistence bounds vs E8: −51.3 [−69.7, −33.7]. GBM bounds vs E8: +11.7 [+1.7, +22.3]. GRU and
  MC-dropout bounds vs E8: intervals include 0.
- The E8 Bayesian bound vs MC-dropout's own point prediction differs by under one event (101.3 vs
  101.7).

**4. What the pre-registered identities turned into.** Under the matched-budget definition (D3),
every decision difference in E15 comes from the **ranking score**. Conformal calibration adds a
constant and changes nothing. The best-ranking score is the **uncalibrated persistence point
prediction**, which misses fewer high-risk events than every calibrated bound at every budget. The
only bound that beats its own learner's point prediction is CQR, through its quantile head, and it
still misses more than persistence.

**5. The D2 caveat, quantified — realised one-sided coverage at nominal 90%.**

| bound | whole population | high-risk events only |
|---|---|---|
| E8 Bayesian | 0.882 | 0.264 |
| GBM E11 | 0.854 | 0.107 |
| GBM CQR | 0.849 | 0.131 |
| GRU E11 | 0.870 | 0.244 |
| MC-dropout E11 | 0.866 | 0.191 |
| persistence (E10/E11, degenerate) | 0.897 | 0.407 |

- Across the whole population the learned-model bounds range 0.849–0.882. Persistence's degenerate
  bound is 0.897.
- **On true high-risk events the one-sided bounds sit below the true risk for 59–92% of them** —
  underestimating risk exactly where it is dangerous. This is the one-sided counterpart of the E14
  two-sided conditional-coverage anomaly, and it is sharper.

**Mechanical reading of the spec criteria — not a judgement.**
- For split and weighted conformal, "no reduction in missed high-risk events at matched budgets at
  any cost ratio" holds exactly, by construction.
- For one-sided CQR, there is a reduction against its own learner (GBM) and against E8, but not
  against the best point prediction (persistence).

**Explicitly NOT decided here (Sidh's):**
- whether the E15 failure or success criterion is met;
- whether pre-registration §3 (which metrics form the high-risk block) and §4 (the identities) are
  confirmed;
- whether the matched-budget comparison should be complemented by a threshold-based view, where
  calibration would matter (D3 excludes one; E15 did not run it);
- how finding 4 and finding 5 are framed;
- anything in E16–E18.

Execution stopped at this checkpoint.
**Reported by:** Claude Code.

> **[EXTENDED 2026-09-18]** The formal grounding for finding 4 and the complete method
> classification are in the next entry, "EXTENSION of the E15 matched-budget finding". This entry
> is unchanged.

### 2026-09-18 — EXTENSION of the E15 matched-budget finding: rank invariance (Proposition 1), complete method classification, empirical confirmation

**Extends, does not replace,** the E15 findings entry directly above; that finding stands as
recorded. This entry adds the formal result behind it and the complete classification it lacked.
**Report:** `reports/05b_rank_invariance.html`, run at `ab4c5d1` (1,084 s, 3 seeds). The learners
were refit with the cached hyperparameters — no search, no model selection. The official test set
was scored only.

**Setting.** Events i = 1…n carry scores s_i, and s₍K₎ is the K-th largest. The matched-budget rule
(D3) alerts a_i(K; s) = 1 if s_i > s₍K₎; (K − #{j : s_j > s₍K₎}) / #{j : s_j = s₍K₎} if s_i = s₍K₎;
and 0 otherwise.

**Proposition 1 (rank invariance).** For scores s and s′ on the same events, **a(K; s′) = a(K; s)
for every K ∈ {0,…,n} if and only if s and s′ are order-isomorphic**: for all i, j, s_i < s_j ⇔
s′_i < s′_j, and s_i = s_j ⇔ s′_i = s′_j. In particular, s′ = g(s) with g strictly increasing gives
identical alerts at every budget.

**Proof.**
- **(⇐)** Order isomorphism preserves the descending order and the tie classes. The K-th largest
  s′ therefore sits in the tie class matching the K-th largest s, so {s′ > s′₍K₎} = {s > s₍K₎} and
  {s′ = s′₍K₎} = {s = s₍K₎}, hence a(K; s′) = a(K; s). A strictly increasing g is injective and
  order-preserving, which is order isomorphism.
- **(⇒)** Define u_i = min{K : a_i(K) > 0} and v_i = min{K : a_i(K) = 1}. Under the rule,
  u_i = #{j : s_j > s_i} + 1 and v_i = #{j : s_j ≥ s_i}. Then s_i = s_j ⇔ (u_i, v_i) = (u_j, v_j),
  and s_i < s_j ⇔ v_j ≤ u_i − 1. So the alert family determines the weak order up to isomorphism.
  Identical alerts at every K give identical (u, v), hence isomorphic orders. ∎

**Remark (strictness matters).** A weakly increasing g can merge two scores into a tie and change
the fractional alerts (three-event example in `tests/test_rank_invariance.py`).

**Corollaries.**
1. **Split and weighted conformal bounds are translations of the point prediction.** p(x) + Q and
   p(x) + Q_w use one shared Q, both for the one-sided upper bound (signed score) and for the
   two-sided upper edge (absolute score). They are therefore rank-identical to the point
   prediction.
   - For weighted conformal this rests on the implementation's single representative test weight.
     A per-event w(x) would void it.
   - Unsupported (+∞) events would also void it; there are none.
2. **CQR is a translation of its quantile head.** The one-sided bound is q₁₋α(x) + Q; the two-sided
   upper edge is max(q_α/2, q₁₋α/2)(x) + Q. Each is rank-identical to its head, which is a separately
   fitted pinball-loss model with no structural relation to p(x).
3. **The Bayesian bound μ + zσ(x)** is rank-identical to μ only if σ is constant or order-preserving
   in μ. Otherwise any agreement is empirical.
4. **Threshold rule.** alerts(g(p), t) = alerts(p, g⁻¹(t)). A translation keeps the operating locus
   and shifts only the operating point at a fixed t, by Q. This is the basis of P1a/P1b/P1c in the
   expanded pre-registration.

**Classification and empirical confirmation.** 20 method × learner × sidedness combinations, each
checked at 3 nominal levels × 3 seeds:

| structural class | arms | prediction | observed |
|---|---|---|---|
| translation of the point prediction | E10 split and E11 weighted; one-sided upper bound and two-sided upper edge; all 4 learners (16 arms) | rank-identical to own point prediction | **16/16 confirmed.** 0 order violations, 0 tie violations, Kendall τ = 1.000, offset spread ≤ 7.1e-15 (float), alert difference **exactly 0** at every budget |
| translation of the quantile head | GBM CQR: one-sided (head q_ℓ) and two-sided upper edge (repaired q_{1−α/2}) | rank-identical to its head, not to the GBM point | **2/2 confirmed.** Order-isomorphic to its head in every level and seed; not to the point (≈1,100 order violations, τ ≥ 0.65). Alert overlap with the point at K = 150 as low as 0.41 (one-sided) and 0.27 (two-sided) |
| event-specific dispersion | E8 Bayesian: one-sided and two-sided upper edge | no structural relation | **Not rank-identical** (≈1,000 order violations among 2,166 adjacent pairs, τ ≥ 0.965), yet alert overlap with the MC mean ≥ 0.98 at every budget |

Structural predictions contradicted: **0 of 20**.

**Why E8 matched its point prediction (~101.5 missed) — an empirical fact, not a structural one.**
- **Its dispersion is not monotone in μ.** Spearman(μ, σ) = −0.87: σ falls as μ rises.
- **Yet it barely reorders events.** σ hardly varies relative to μ. The constant aleatoric term is
  80% of mean predictive variance (σ_ale ≈ 5.6; total σ spans only ≈5.7–6.8), so z·σ ranges over
  ≈1.4 log-units while μ spans ≈30.5.
- **Only near-ties swap.** Events whose μ differ by less than about 1.4 can swap. That reorders
  many adjacent pairs but moves ≤2% of alerts at any budget. Missed high-risk events at K = 150:
  101.3 for the bound vs 101.7 for the mean.
- **Not guaranteed.** A different aleatoric/epistemic balance would not guarantee this agreement.

**Reproduction.** The recomputed missed high-risk events match all 168 rows of the E15 table
(largest |difference| 1.4e-14).

**Observation, flagged — not an E15 finding.** The two-sided CQR upper edge misses 49.7 high-risk
events at K = 150, versus 71.3 for the one-sided CQR bound and 50.0 for persistence. D2 excluded
two-sided upper edges from E15's decision comparison, so this is recorded only as a by-product of
the classification. It bears on the open §1 question in the expanded pre-registration (whether
two-sided arms enter decision analysis). No conclusion is drawn here.

**Explicitly NOT decided here (Sidh's):** the use of Proposition 1 in the manuscript; anything in
the expanded threshold analysis.
**Reported by:** Claude Code.

### 2026-09-19 — Expanded E15 threshold analysis over lead times (E16 merged): P1 holds exactly; calibration moves operating points; persistence stays cheapest; the grid ceiling censors the deployable read-out

**Report:** `reports/05c_threshold_analysis.html`, run at `c9f423f`. It took 3,648 s (61 min) with no
system sleep, no unexpected search and no stage over its flag limit.
- **Setup:** 3 seeds; nominal {80, 90, 95}%; horizons {2 d, 3 d}, both on the official test set.
- **Protocol:** exactly as pre-registered — the 2026-09-18 pre-registration, Sidh's 2026-09-19
  decisions, and the 2026-09-19 amendment.
- A real-data smoke run covering both horizons (not findings) preceded it. That smoke run was paused
  by a 2 h 36 min laptop sleep, which the Windows System log confirms; seeded results are unaffected.
- All numbers are **measurement only**. Every E15 caveat applies, including one-sided under-coverage
  and the persistence one-sided exclusion.

**Integrity, all passed.**
- **Searches.** The fresh 2-day searches reproduce all 10 earlier 2-day caches bit-for-bit. The
  fresh 3-day searches have no earlier cache at that cutoff, as expected.
- **Populations as pre-registered.** 2-day full set: 2,167 events (150 high-risk). Common set:
  2,045 (138); 122 excluded, 12 of them high-risk. The 3-day full set equals the common set.
- **Tables.** 4,884 decision rows, as expected, with 0 NaN or infinite values. Every count identity,
  rate bound, CI bracket and threshold monotonicity check holds.
- **Grids,** from `val_inner` with −6 added: 2-day, 18 thresholds (2 duplicates removed) from −30.96
  to −6.00; 3-day, 19 thresholds (1 removed) from −30.22 to −6.00.

**1. Prediction P1, as made precise before the run: holds exactly.** Across both horizons, both
populations and all levels (168 translation-class rows):
- **P1a:** 0 count difference between `bound ≥ t` and `point ≥ t − Q`;
- **P1b:** 0 operating-locus difference;
- **P1c:** 0 unrestricted-optimal-cost difference.

The fixed-threshold alert-set change tracks Q: Spearman ρ = 0.951 over the 84 translation-class
arms in the common population (descriptive). Calibration **does** change alert sets under the
threshold rule, by exactly a Q-shift along an unchanged operating locus.

**2. At the operational threshold −6, nominal 90%, common population.** Values are mean over 3 seeds,
with 95% CIs.
- **Learned-model point predictions almost never alert.** Both horizons: GBM 1.3 alerts, missing
  137.3 of 138 high-risk events. GRU: 10.7 / 6.0 alerts, missing 133.0 / 136.3. MC-dropout: 2.0 / 6.3
  alerts, missing 138.0 / 137.3.
- **Persistence point** (2 d / 3 d): missed 30.0 [19.7, 41.0] / 28.0 [18.0, 38.7], unnecessary maneuvers
  58 / 112.
- **The bounds are what make the learned models alert at −6.** 2-day GBM, missed / unnecessary:
  - split one-sided 123.3 / 30.7; weighted one-sided 122.3 / 35.3;
  - split two-sided 93.3 / 143.7; weighted two-sided 62.0 [48.0, 77.7] / 217.3;
  - CQR one-sided 91.7 / 20.0; **CQR two-sided 45.7 [33.0, 59.0] / 44.3**.
- **Persistence two-sided bounds** alert on 839–1,250 events: missed 4–8, unnecessary 706–1,120.

**3. Lead time: 2-day → 3-day, same 2,045 events, at −6.**
- Persistence point: missed 30.0 → 28.0, but unnecessary 58 → 112 (alerts 166 → 222).
- CQR two-sided (GBM): missed **45.7 → 109.7**. CQR one-sided: 91.7 → 114.0.
- Conformal arms on the learned models: unnecessary maneuvers generally rise at 3 d (e.g. GBM
  weighted two-sided 217 → 254), with missed roughly unchanged (62.0 → 67.0).
- **Best achievable cost** (unrestricted oracle; point predictions; 5:1 / 10:1 / 20:1; not
  deployable):
  - persistence: 178 / 283 / 409 at 2 d, and 246 / 361 / 572 at 3 d;
  - learned models: at least 476 / 560 / 660 at 2 d, and at least 558 / 706 / 831 at 3 d.
  Persistence is cheapest at both horizons, and every cost is higher at 3 days.

**4. Cost-minimizing thresholds — FLAGGED: the grid ceiling censors the deployable read-out.**
- **Why:** both grids top out at exactly **−6**. Every point-prediction percentile on `val_inner`
  lies below −6, and bounds sit above their points by Q.
- **How often:** the threshold selected on the self-test split lands **on the grid maximum for 63%
  of bound selections**, against 29% of point selections. The rule-weighted variant: 62% of bound
  selections and 79% of point selections. The grid-restricted test oracle: 13%. 14% of unrestricted
  bound optima lie above −6.
- **Consequence:** the deployable "threshold shift vs point" largely measures the distance from the
  point's choice to the ceiling, not Q. For example, every 2-day GBM bound selects −6 against the
  point's −8.562, a shift of +2.562 for all of them. This is a consequence of the pre-registered
  design (grid built from point predictions and applied to bounds), not a code defect, and nothing
  was changed after the fact. **P1c remains the clean calibration comparison.**
- **Read with that caveat — the deployable cost change vs own point prediction** (10:1, 90%, common,
  paired CIs):
  - Learned-model bounds **lower** cost against their own point prediction. 2-day GBM: CQR two-sided
    −829 [−1014, −647], weighted two-sided −493 [−660, −337]. 3-day GBM: CQR one-sided −359
    [−496, −233]. Some 3-day one-sided intervals include 0 (e.g. GBM weighted one-sided −10
    [−45, +21]).
  - Persistence two-sided bounds **raise** cost: +398 [+283, +502] at 2 d, +764 [+655, +859] at 3 d.
  - **Lowest deployable cost** at 10:1: persistence point, 358 [255, 472] at 2 d and 392 [292, 500]
    at 3 d. Best learned arm: GBM CQR two-sided, 501 [373, 633] at 2 d; GBM weighted two-sided,
    924 [771, 1086] at 3 d.

**Explicitly NOT decided here (Sidh's):**
- whether P1 counts as confirmed;
- how to handle the grid-ceiling censoring of §4 — for example reading P1c only, or a grid extension
  that would need a new pre-registration;
  *(ANNOTATION 2026-09-20: RESOLVED by Sidh — the grid extension, pre-registered that day before any
  new number existed. §4's selection read-outs above are superseded by the extended-grid re-run; every
  quantity read at the fixed threshold −6 in §1–§3 stands.)*
- the framing of the lead-time effect and of persistence's dominance;
- whether the two-sided CQR result enters the manuscript;
- anything in E17–E18.

Execution stops at this checkpoint.
**Reported by:** Claude Code.


### 2026-09-20 — Extended-grid re-run: the instrument is fixed for the primary read-out, the ceiling moved for the rule-weighted one, and every conclusion at −6 is unchanged

**Status:** REPORTED by Claude Code. Measurement only, under the 2026-09-20 pre-registration,
written before any of these numbers existed. Run: `kc decision --only threshold`, git
`6e8debd`, config hash `00d1cb2d…`, 3 seeds, 2,000 event-level resamples, 3,404.6 s, no sleep.
Report `reports/05c_threshold_analysis.html`; tables `reports/tables/e15c_*.csv`.

**0. The pre-registered checks, answered.**
- **Component (a) reproduced — to round-off, NOT bit-for-bit.** The pre-registration said the
  point-prediction percentiles must come back *bit-identical*; they came back within **1 ULP**
  (max |difference| 3.55e-15, max relative 1.9e-16, at both horizons). The claim was too strong:
  the learned fits use multithreaded reductions, whose summation order is not bitwise
  reproducible. This meets CLAUDE.md §4's determinism standard ("byte-identical **or**
  numerically-identical-within-tolerance") but not the wording of the pre-registration, and is
  recorded as a deviation rather than passed over. Every original threshold is present in the
  extended grid at that tolerance, and −6.0 is present exactly.
  *(CORRECTION 2026-09-21: this bullet is WRONG, and so was its stated cause. Component
  (a) reproduced **bit-for-bit**. The apparent 1-ULP gap was produced by the verification script,
  which read the grid table back with pandas' default fast float parser; that parser can return a
  double one ULP away from the 17-digit value written. Re-read with `float_precision="round_trip"`,
  both horizons' component (a) is exactly equal to the original grid. The "multithreaded
  reductions" explanation was never tested — an unverified guess recorded as fact. The
  pre-registration's "bit-identical" wording was correct and was met. Found during E17, when the
  same parser artifact reappeared and was traced. See the Observations Log, 2026-09-21.)*
- **Everything read at the fixed threshold −6 is unchanged** — matching the 2026-09-19 entry
  digit for digit: 2-day GBM point 137.3 missed of 138 with 1.3 alerts; 2-day GBM two-sided CQR
  45.7 [33.0, 59.0] missed with 44.3 unnecessary; 3-day the same arm 109.7; persistence point
  30.0 [19.7, 41.0] at 2 d and 28.0 [18.0, 38.7] at 3 d, unnecessary 58 → 112; GBM weighted
  two-sided 62.0 → 67.0 missed, 217.3 → 254.0 unnecessary. §1–§3 of that entry therefore stand
  in full.
- **P1a = P1b = P1c = 0 exactly**, across 168 translation-class rows, on the new grid. (The
  offset spread is 7.1e-15, the same round-off as above.)
- **No search ran.** All 13 integrity rows compare cached searches at the same cutoff with
  `best_params_equal` and `objective_equal` True; the run took 3,405 s against a single 24-trial
  search's ~3.5 h.
- **Populations unchanged:** common 2,045 events, 138 high-risk, at both horizons.
- **Integrity:** 9,900 decision rows (4,884 × 75/37 thresholds, exactly as the grid growth
  predicts), 0 NaN, 0 inf, alert counts consistent everywhere.

**1. The grid.**

| | 2-day | 3-day |
|---|---|---|
| thresholds | 37 (was 18) | 38 (was 19) |
| range | [−30.957, **+2.866**] (was [−30.957, −6.000]) | [−30.221, **+6.882**] (was [−30.221, −6.000]) |
| contributed by bound percentiles only | 19 | 19 |
| above −6 | 3 (was 0) | 4 (was 0) |

The grid now has resolution above −6, but **sparsely**: the pooled bounds' 5th–95th percentile
range still lies mostly below −6, so only 3–4 grid points sit above it.

**2. Ceiling pinning — fixed for the primary read-out, worse for the rule-weighted one.**

| read-out | arm | now | was |
|---|---|---|---|
| `selected_on_self_test` | bound | **26.9%** | 62.7% |
| `selected_on_self_test` | point | **0.0%** | 29% |
| `selected_on_self_test_rule_weighted` | bound | **69.4%** | 62.0% |
| `selected_on_self_test_rule_weighted` | point | **66.7%** | 79% |
| `oracle_on_official_test_grid` | bound | 10.2% | 13% |
| `unrestricted_oracle_on_official_test` | any | 0.0% | 0% (grid-independent) |

- The **primary deployable read-out is repaired**: bound pinning fell from 62.7% to 26.9% and
  point pinning to zero.
- The **rule-weighted variant is not**. Its optimum wants a threshold *above* the extended grid's
  maximum, so the censoring moved from −6 up to the new ceiling rather than disappearing. Bound
  selections now land above −6 in 70.1% of 2-day and 83.3% of 3-day cases, with median selected
  threshold −0.960 (2 d) and +6.882 (3 d — the grid maximum itself). **This is a real residual
  limitation, not a fixed one**, and it is disclosed rather than corrected post hoc.

**3. The quantity the ceiling was destroying now measures something.** "Threshold shift vs point",
deployable, 10:1: originally *every* 2-day GBM bound reported exactly +2.562 — one
ceiling-determined value. Now the shifts are dispersed: 14 distinct values spanning
[+1.930, +13.356] at 2 d (median +7.103) and 15 spanning [+4.552, +13.841] at 3 d (median
+9.570). The GBM bounds alone span +1.93 to +11.25 at 2 d. The instrument now reflects Q.

**4. What did NOT change in the substantive story.**
- **Best achievable cost (unrestricted oracle, point arms, 5:1/10:1/20:1) is identical** to the
  2026-09-19 entry, as P1c requires: persistence 178/283/409 at 2 d and 246/361/572 at 3 d;
  learned models at least 476/560/660 at 2 d and at least 558/706/831 at 3 d.
- **Persistence still dominates.** It is the cheapest arm at both horizons, every cost ratio, on
  both the deployable and the unrestricted-oracle read-outs (the sole variation: at 2 d, 20:1 the
  cheapest deployable arm is persistence's *two-sided split-conformal bound*, 611, rather than its
  point prediction).
- **Every cost is still higher at 3 days.**
- **Lowest deployable cost at 10:1 is unchanged**: persistence point, 358 [255, 472] at 2 d and
  392 [292, 500] at 3 d — both select −6, which was in both grids.

**5. What DID change.**
- **The best learned arm at 3 days changed identity**: previously GBM weighted two-sided,
  924 [771, 1086]; now **GBM CQR one-sided, 938 [763, 1120]** at t = −6.731. At 2 days it is
  unchanged (GBM CQR two-sided, 501 [373, 633], t = −6.000).
- **Deployable cost change vs own point prediction** shifts slightly where the point arm's own
  selection un-pinned: 2-day GBM CQR two-sided −834 [−1020, −652] (was −829 [−1014, −647]);
  2-day GBM CQR one-sided −528 [−681, −382]. The 3-day GBM CQR one-sided figure is unchanged at
  −359 [−496, −233].
- Persistence's two-sided bounds now select the grid maximum and buy very low misses at extreme
  burden (2 d: 7.0 missed for 471 unnecessary; 3 d: 11.0 for 719) — behaviour the old grid could
  not express.

**6. Known defect in the rendered artifacts.** The caveat sentence stamped on this run's tables
and figures still reads "compared on ONE grid defined in point-prediction space", which the
extension made untrue. The string was corrected in code after the run; **the currently rendered
`05c_threshold_analysis.html` and both figures carry the stale wording**. No number is affected —
only that sentence. Re-rendering costs a full re-run (~57 min of refitting) and was not done
unilaterally.

**Explicitly NOT decided here (Sidh's):**
- whether the residual rule-weighted censoring (69.4%) warrants a further grid extension, and if
  so under what new pre-registration — noting that a grid reaching high enough for that read-out
  approaches "never alert";
- whether the 3-day best-learned-arm change alters any intended manuscript claim;
- whether to spend a re-run correcting the stale caveat on the rendered artifacts;
- the framing of the lead-time effect and of persistence's dominance;
- anything in E17–E18.

Execution stops at this checkpoint.
**Reported by:** Claude Code.


### 2026-09-21 — Grid-extension outcome accepted: the asymmetric fix stands, residual censoring is a finding, the caveat fix rides along

**Status:** RESOLVED by Sidh (2026-09-21), recorded by Claude Code. Closes the four items left open
by the 2026-09-20 extended-grid findings entry. No new run, no new experiment, no change to any
number.

**1. The residual rule-weighted censoring is a FINDING, not a defect to be engineered away.**
The extended grid repaired the primary deployable read-out (bound pinning 62.7% → 26.9%) but the
rule-weighted variant rose to 69.4%. **Decision: no further grid extension.** This is recorded as
an honest result about that selection criterion, not as an instrument fault.

What the data supports, stated precisely:
- Of the 108 rule-weighted bound-selection rows (common population, nominal 90%), **69.4% select
  the grid maximum** (+2.866 at 2 d, +6.882 at 3 d).
- At that pinned threshold the **median** pinned arm issues **5.3 alerts of 2,045 events (0.26%)**
  at 2 d and **0.7 of 2,045 (0.03%)** at 3 d, missing **137 of 138** and **138 of 138** high-risk
  events respectively. For the majority of pinned arms, this criterion's cost-minimizing threshold
  therefore sits at or beyond the point where the rule effectively **stops alerting at all**.
- **The exact optimum is not located and is not claimed.** It lies at or beyond the extended grid's
  maximum; where beyond, if anywhere, this grid cannot say. The statement on record is a direction
  and a bound, not a value.
- **The behaviour is not uniform across arms.** Persistence's two-sided bounds are the exception:
  at the same pinned threshold they still alert 602–771 times at 2 d and 846–992 at 3 d, because
  their conformal quantile is large enough that many bounds exceed even +6.882. (This is not a
  positivity artifact — `n_unsupported` is 0 at both horizons, so no arm is forced to alert by the
  Q-SEL-03 `+inf` convention.)

**Rationale.** Extending the grid until this criterion's optimum falls strictly inside it would mean
extending toward "never alert", at which point the grid would be chasing a degenerate optimum rather
than measuring a decision rule. The informative result is that the rule-weighted criterion *wants*
that corner on this population — which is itself a statement about how poorly the bounds rank
high-risk events — not that the grid is too short.

**2. The 3-day best-learned-arm identity change is a second-order detail.**
At the original grid the cheapest deployable learned arm at 3 days was GBM weighted two-sided,
924 [771, 1086]; at the extended grid it is GBM CQR one-sided, 938 [763, 1120] (t = −6.731). Their
intervals overlap almost entirely. **Decision: logged as a narrow factual note, reported as such in
the manuscript, and not opened as its own investigation.** It does not touch the headline claim —
persistence remains the cheapest arm at both horizons, at every cost ratio, on both the deployable
and unrestricted-oracle read-outs — and the 2-day best learned arm is unchanged.

**3. The stale caveat string is display-only and its fix rides along.**
The sentence "compared on ONE grid defined in point-prediction space" became untrue when the grid
was extended. It is stamped on the tables and figures rendered by the 2026-09-20 run. **Confirmed:
it affects no computed quantity — it is presentation text only.** It was corrected in code in
`cd01ffe`. **Decision: no dedicated re-render.** The correction propagates into the rendered
artifacts at the next re-render this project performs for its own reasons. Until then the rendered
`reports/05c_threshold_analysis.html` and both `e15c_operating_curves_h*d` figures carry the stale
wording, and that is known and accepted rather than overlooked.

**4. Cross-experiment synthesis extended to a fifth manifestation.**
The whole grid-ceiling episode — diagnosis, pre-registered fix, and the partial, asymmetric outcome —
is logged as the **fifth** manifestation of the Phase-2 train/test high-risk imbalance, joining
point-prediction collapse (E6/E7), conditional-coverage collapse (E14), matched-budget ranking
collapse (E15), and the original grid-instrument distortion. Recorded in full in the Observations
Log entry of 2026-09-20, updated on this date. **Flagged explicitly as strong material for the
manuscript's discussion section.**

**Explicitly still NOT decided:** the framing of the lead-time effect and of persistence's
dominance; whether the two-sided CQR result enters the manuscript; anything in E17–E18, which remain
unstarted and unscoped.

**Decided by:** Sidh (2026-09-21), recorded by Claude Code.


### 2026-09-21 — E17 H1 scoped to persistence / GBM / GRU; MC-dropout (E8) excluded, disclosed

**Status:** RESOLVED by Sidh (2026-09-21), recorded by Claude Code **before E17 is re-launched and
before any E17 number exists**. Surfaced by the §13 loop when the first E17 launch blocked.

**1. What surfaced.** E17's first launch stalled for ~30 minutes on "seed 42: fitting base
learners". Process evidence (PID alive, 0.99 cores busy) showed it was computing, not hung: the
base configuration's MC-dropout search cache
(`e8_mcdropout_00d1cb2ddd3bf10c_seed42.json`) **does not exist**, so `base_predictions` had begun
a full 24-trial hyperparameter search (~3.5 h). The run was stopped rather than allowed to
complete. The pre-launch check that should have caught this verified the two **horizon-derived**
configs E15 used (`02b75edb…`, `347d68f9…`), not the **base** config (`00d1cb2d…`) E17 runs on.
That was a checking error, recorded here rather than quietly fixed.

**2. Why the missing cache is not merely a cost problem.** E8's published results were produced
under an **older config hash**; the configuration has since gained the `decision_cost` and
`threshold_analysis` blocks, which changes the hash. Re-searching under the current hash would
select MC-dropout hyperparameters **that E8 never used**, so E17's "E8 Bayesian" arm would be a
different fitted model from the one E8 reported. Every cross-reference between E17's robustness
result and E8's own findings would then be comparing two different models while appearing to
compare one. The 3.5 hours is the visible cost; the silent loss of like-for-like comparison is
the real one.

> **[ANNOTATION 2026-10-01 — item 2's rationale was unsupported]** Item 2's claim that a search
> under the current hash "would select MC-dropout hyperparameters that E8 never used" was asserted
> by Claude Code without evidence, and the project's own record contradicts it for this very arm:
> the 2026-09-18 E15 findings entry records that a config-hash change re-ran the GBM, GRU **and
> MC-dropout** searches and "all three reproduced every earlier cache bit-for-bit, `best_params`
> and objective alike". The defensible fact is only that **no MC-dropout cache exists under the base
> hash `00d1cb2d…`**, so including the arm would have required a fresh ~3.5 h search, which was not
> run. The exclusion decision (item 3) is Sidh's and is not changed by this annotation; the same
> unsupported sentence remains in `robustness_runner.H1_EXCLUSION_REASON`,
> `e17_h1_excluded_learners.csv` and the E17 report §2a. See the 2026-10-01 record-annotation entry,
> item 2.

**3. Decision.** H1's robustness checks — the mission-level cluster bootstrap (Q-STAT-03c), the
clipping-cap confirmation (Q-SEL-03) and the multiple-comparison policy check (Q-STAT-04) — are
scoped to **persistence, GBM and GRU only**. **MC-dropout / E8 is excluded from E17's H1.**

**4. This is a disclosed scope boundary, not a silent gap.** The exclusion and this reason must be
stated explicitly in the E17 report itself, not only here. A reader of the robustness supplement
must be able to see that the Bayesian arm was not checked, and why, without consulting this log.

**5. What is unaffected.**
- **H2** (one-sided CQR coverage backfill) needs the GBM quantile heads only — no E8 dependency.
- **H3** (five-manifestation shared-mechanism test) uses the GBM point residual — no E8 dependency.
- **Nothing already published changes.** E8's own results stand exactly as reported; this decision
  governs only which arms E17's robustness checks cover.
- The Gate-2 headline contrast, the project's only formally tested result, is **persistence**,
  which has no hyperparameters and requires no search at all. It is inside the retained scope.

**6. Verification required before re-launch.** The cached hyperparameters for every **included**
learner must be verified against the current config hash explicitly — the check that was skipped
for E8 — and the verification reported in the E17 checkpoint. "Included learner" means GBM
(`e6_gbm`) and GRU (`e7_sequence`); persistence has no search to verify, which is itself to be
stated rather than glossed.

**7. Implementation consequence.** Reporting only three learners is not sufficient: the shared
`base_predictions` fits all four regardless of what is reported, so it would still trigger the E8
search. The included-learner set must be pushed down into the fitting call so the E8 search is
never reached. Anything less would re-run the search and merely hide it from the output.

**Decided by:** Sidh (2026-09-21), recorded by Claude Code before execution.


### 2026-09-21 — CORRECTION: E17's coverage-restoration criterion is the one-sided guarantee (coverage ≥ nominal), not CI-containment

**Status:** RESOLVED by Sidh (2026-09-21), recorded by Claude Code **before the E17 report is
rendered**. A specification correction, made after the E17 computation had run.

**1. The bug.** E17's implementation labelled a cell "restored" when the rule-weighted arm's
confidence interval **contained** the nominal level and the naive arm's did not. That was a
**specification bug, not a legitimate alternative reading.** Conformal prediction's guarantee is
**coverage ≥ 1 − α — a one-sided bound.** An arm that over-covers is conservative and *satisfies*
the guarantee; only under-coverage violates it. CI-containment treats an interval lying entirely
above nominal as a failure, which the guarantee never does. A conservative result must never be
marked a restoration failure.

**2. The corrected criterion, stated operationally.** A cell is **RESTORED** when:
- the **naive** arm's CI upper bound lies **below** nominal — under-coverage is statistically
  established; **and**
- the **rule-weighted** arm's CI upper bound lies **at or above** nominal — under-coverage can no
  longer be established.

If the naive arm's CI upper bound is already at or above nominal, the cell is **"no deficit to
restore"**, which is a different statement and is never reported as a success.

The test is made on the CI's upper bound, not the point estimate, deliberately. Both bootstrap
schemes share one point estimate, so a point-estimate criterion would make H1's
iid-versus-cluster comparison vacuous: it would agree 9/9 by construction and test nothing.

**3. What changed and what did not.** **No result computation changed.** The coverage estimates
and CI bounds were computed once, by the 2026-09-21 E17 run (2,873.2 s), and are reused unchanged.
Only the rule for which pre-existing quantity defines "restored" changed. The E17 report is
rendered from those already-computed tables; the analysis is not re-run.

**4. The Gate-2 headline under each criterion.** Persistence, two-sided, nominal 90%:
naive 0.8579; rule-weighted **0.9262**.

| scheme | naive CI | weighted CI | CI-containment (original) | coverage ≥ nominal (corrected) |
|---|---|---|---|---|
| iid | [0.8426, 0.8736] | [0.9151, 0.9372] | not restored | **RESTORED** |
| cluster | [0.8332, 0.8776] | [0.9087, 0.9397] | not restored | **RESTORED** |

- The original implementation reported the headline as **failing**, under both schemes, purely
  because the weighted arm over-covers.
- Under the corrected criterion, H1's cluster-bootstrap robustness check for the Gate-2 headline
  **PASSES**. The verdict is the same under both resampling schemes.
- This is **strong restoration, not a width artifact.** The weighted CI lies entirely above
  nominal under both schemes (lower bounds 0.9151 and 0.9087), and the naive CI entirely below it.

**5. Scheme agreement across all nine learner × level cells** (persistence, GBM and GRU at 80, 90
and 95%, two-sided). Both criteria are applied and compared:
- **Corrected criterion: 8/9 agree.** The only disagreement is GBM at 80%.
- **Original CI-containment criterion: 6/9 agree.** It disagrees at GBM 80%, GRU 95% and
  persistence 80%.

**6. The remaining disagreement is a genuine fragility, reported as-is.** At **GBM, two-sided,
80%**, the verdict depends on the bootstrap scheme:

| scheme | naive CI upper | weighted coverage | weighted CI | verdict |
|---|---|---|---|---|
| iid | 0.7387 | 0.7828 | [0.7657, **0.7997**] | not restored |
| cluster | 0.7556 | 0.7828 | [0.7520, **0.8092**] | RESTORED |

**It is not rounded into either column.** Its mechanism needs stating, because it bears on how the
8/9 figure should be read:
- The weighted **point estimate, 0.7828, is below nominal under both schemes**.
- The cluster verdict flips to RESTORED only because its **wider** interval can no longer reject
  under-coverage — not because coverage improved.
- Under a criterion of the form "under-coverage cannot be established", a less precise interval
  makes RESTORED easier to reach. The cluster bootstrap is wider in 34 of 36 arms, so it leans
  toward RESTORED under this criterion.

The 8/9 agreement is therefore evidence that the conclusions do not *reverse* under clustering. It
is not evidence that every cell is strongly restored. The headline (item 4) is strong; GBM at 80%
is not.

**7. Reporting.** Both criteria appear in the manuscript-facing E17 output, side by side:
- the **corrected criterion is primary**;
- the **original CI-containment criterion is a labelled secondary comparison**, kept because it
  shows concretely why the distinction matters — the headline passes or fails depending on it.

**8. The H2 coverage-restoration matrix is unaffected.** Its four verdicts are identical under both
criteria, because every weighted arm there that fails still under-covers:
- split conformal two-sided: RESTORED (weighted CI upper 0.908 ≥ 0.90);
- split one-sided: not restored (0.869);
- CQR two-sided: not restored (0.874);
- CQR one-sided: not restored (0.863).

**H3 does not use the criterion at all.**

**9. Post-hoc discipline.** Two facts are recorded so a reader can weigh them.
- **Timing — disclosed, not hidden.** The correction was made **only after seeing** that the two
  criteria disagreed on the headline result. Before that, the containment criterion had been
  implemented without anyone noticing it contradicted the guarantee.
- **Justification — independent of the answer.** The criterion is fixed by the mathematical
  definition of the conformal guarantee, coverage ≥ 1 − α. That definition dictates this criterion
  whichever answer it produces, so the choice cannot have been reverse-engineered from the result.
  CLAUDE.md §3's prohibition on adjusting a procedure after seeing its result is upheld: this
  corrects a procedure that did not compute the quantity it was specified to compute.
- **Supporting check, from the data.** The correction changed **6 verdicts**. **All 6 are arms
  whose weighted coverage exceeds nominal** — exactly the class the containment bug mishandles:
  GRU 95% cluster; persistence 80% iid; persistence 90% iid and cluster; persistence 95% iid and
  cluster. **No under-covering arm's verdict changed.** A correction chosen for its answer would
  have no reason to respect that boundary; a correction of this specific bug must.

**Decided by:** Sidh (2026-09-21), recorded by Claude Code before rendering.


### 2026-09-21 — E17 robustness, consistency & gap-closure: the Gate-2 headline is robust; weighting restores 1 of 4 cells; H3 is circular and falls back to the honest null

**Status:** REPORTED by Claude Code. Measurement only, under the revised E17 specification, the
2026-09-21 H1 scope decision and the 2026-09-21 criterion correction.
- **Computation:** one run, launched 13:04 at `f53d27a`, 2,873.2 s total, 3 seeds (42/43/44),
  2,000 event-level resamples. Seed fits took 966.2 / 876.3 / 941.1 s. H1 took 28.0 s, H2 2.4 s,
  H3 1.3 s.
- **Report:** `reports/06_robustness.html` rendered with `kc robustness --from-tables` at
  `33440cd` plus the H3 disclosure. It **recomputes nothing**: it re-derives verdicts from the
  computed tables.
- **Tables:** `reports/tables/e17_*.csv`.

**0. Integrity.**
- **No search ran.** The GBM and GRU caches were verified against the **full** config hash, not
  the filename prefix — both match `00d1cb2d…`, cutoff 2.0, seed 42, 24 trials, selected on
  `val_inner`. Persistence has no search. Seed 42's learners fitted in 5 min 10 s, with no `.tmp`
  cache write at any point.
- **The re-render changed no computed table.** All 7 computed tables are byte-identical (SHA-256)
  to the computing run's output.
- **The H2 matrix is bit-identical** to the computing run in every cell.
- **The render is clean:** zero error outputs.

**1. H1 scope.** H1 covers persistence, GBM and GRU. **MC-dropout / E8 is excluded** (2026-09-21
decision), and the report states the exclusion and its reason in its own §2a.

**2. H1 (i) — clustering assumption.** A mission-level cluster bootstrap over **18 missions** and
2,167 supported events; the largest mission holds 16.1% of events.
- The cluster CI is wider than the iid CI in **34 of 36 arms**; median width ratio **1.49**,
  range [0.77, 2.71].
- **Gate-2 headline (persistence, two-sided, 90%): RESTORED under both schemes.** Naive 0.8579,
  weighted 0.9262.
  - iid: naive [0.8426, 0.8736], weighted [0.9151, 0.9372].
  - cluster: naive [0.8332, 0.8776], weighted [0.9087, 0.9397].
  - **The weighted CI lies wholly above nominal under both schemes**, and the naive CI wholly below
    it. **H1's failure criterion — a headline conclusion reversing — is not met.**
- **Scheme agreement:** primary criterion **8/9** learner × level cells; secondary
  (CI-containment) criterion 6/9.
- **Fragility, reported as-is — GBM, two-sided, 80%:**
  - iid: weighted CI [0.7657, 0.7997] → not restored;
  - cluster: weighted CI [0.7520, 0.8092] → RESTORED.
  - The weighted point estimate, **0.7828, is below nominal under both schemes.** The verdict
    changes only because the cluster interval is wider and can no longer reject under-coverage.
- **What 8/9 means.** Because the cluster bootstrap is the wider scheme, it leans toward RESTORED
  under this criterion. So 8/9 shows conclusions do not *reverse* under clustering. It does not
  show every cell is strongly restored: the headline is strong, GBM at 80% is not.
- **The criterion correction changed 6 of 18 verdicts.** All 6 are over-covering arms, and all
  moved toward RESTORED. No under-covering arm changed.

**3. H1 (ii) — clipping cap.** Clipping **never triggers**, at k̂ triggers 0.7, 0.5 or 0.3. The
induced bias is zero. This confirms, rather than sweeps: k̂ never approached any trigger.

**4. H1 (iii) — multiple comparison.** Every committed table was swept for p-values: the family
has **exactly one member**, E11's McNemar p = 5.61e-45. **Holm is therefore the identity** and the
contrast is still rejected. The check confirms Q-STAT-04's policy was *adhered to*.

**5. H2 — the completed matrix** (GBM, nominal 90%; both criteria agree in all four cells):

| | two-sided | one-sided |
|---|---|---|
| **split conformal** | 0.836 → 0.896 **RESTORED** | 0.850 → 0.854 not restored |
| **CQR** | 0.865 → 0.859 not restored | **0.863 → 0.849 not restored** (new) |

- **Rule-weighting restores coverage in 1 of 4 cells:** two-sided split conformal only. **H2's
  hypothesis is confirmed.** The new cell is unambiguous: its weighted CI [0.833, 0.863] lies
  wholly below 0.90.
- **The machinery is valid; the failure is the shift.** On the exchangeable self-test split,
  one-sided CQR covers at every level, and each CI contains nominal:
  - 80%: 0.7881 [0.7712, 0.8043];
  - 90%: 0.8925 [0.8794, 0.9047];
  - 95%: 0.9433 [0.9333, 0.9523].
  So the official-test shortfall is attributable to selection bias, not to a miscalibrated
  quantile head.
- **Weighting moves one-sided CQR coverage *down* at every level:** 0.8159 → 0.7603 at 80%,
  0.8629 → 0.8486 at 90%, 0.9085 → 0.8879 at 95%. At 80% the naive arm had **no deficit** (CI
  [0.7989, 0.8320]); weighting **creates** one (CI [0.7418, 0.7782], wholly below). This matches
  the two-sided CQR cell, where weighting also lowers coverage.

**6. H3 — CIRCULAR by construction; the honest-null fallback applies.**
- **What was measured.** The candidate diagnostic is the per-event GBM residual d = y − ŷ.
  |point-biserial r| across M1–M3 runs 0.102 to 0.699, and pairwise overlap lifts 5.04× to 7.77×.
- **Why those numbers are not evidence.** Every event-level membership is **defined from d
  itself**:
  - **M1** is `d ≥ 90th percentile of d`, a threshold on d;
  - **M3** is `high-risk and ŷ < −6`, so every member has d > 0 by definition (its high-risk share
    is exactly 1.000);
  - **M2** is "uncovered by ŷ ± Q", i.e. |d| > Q.
- **The consequence.** The associations are consequences of these definitions, not evidence of a
  shared mechanism. As built, the test **cannot distinguish a shared mechanism from a shared
  definition**. M4 and M5 are instrument-level and have no per-event membership at all.
- **The outcome.** Per E17's failure criterion, this is reported as **"related in effect, not
  shown to reduce to one per-event mechanism"** — not as a unification. The report's §6 states
  the construction caveat before the numbers and repeats it in the summary.
- **Where the flaw originates.** The specification's own example diagnostic ("per-event prediction
  residual") is the one that produces the circularity, so the flaw is in H3's framing as much as
  in its implementation. It was caught at write-up, not by a test.

**7. Incidents in this batch, in order.**
1. The first launch began an unplanned E8 search, stopped at 30 min: the pre-launch check verified
   the wrong config hashes.
2. The notebook aborted with `StopIteration`: a duplicated p-value-column lookup.
3. The restoration criterion was mis-specified as CI-containment; corrected 2026-09-21.
4. H3's circularity was found at write-up.

Each is recorded where it happened. Items 3 and 4 were caught by reading results with suspicion,
not by tests.

**8. The deferred caveat-string fix is not propagated by E17.** E17 renders only
`06_robustness.html`, not `05c_threshold_analysis`, so this phase performs no natural re-render of
the stale artifacts. The code fix (`cd01ffe`) stands; propagation falls to E18's regeneration.

**Explicitly NOT decided here (Sidh's):**
- whether H3 should be redesigned around a diagnostic not used to define membership, or closed as
  the honest null;
- whether the completed matrix, and weighting's *adverse* effect on CQR, change any manuscript
  claim;
- how GBM at 80% is presented;
- anything in E18.

Execution stops at the E17 batch boundary.
**Reported by:** Claude Code.


### 2026-09-21 — E17 CLOSED: H3 honest null, one-sided CQR adverse effect confirmed, GBM@80% framing fixed, H1 criterion final

**Status:** RESOLVED by Sidh (2026-09-21), recorded by Claude Code. Closes the four items left open
by the 2026-09-21 E17 findings entry. No run, no new number.

**1. H3 is CLOSED as the honest null. No redesign.**
- The manuscript states the five-manifestation pattern (Phases 2–5) as a **qualitative,
  independently evidenced narrative**. Each manifestation was measured by a different experiment
  with its own method. The pattern is **explicitly not reduced to one shared quantitative per-event
  mechanism.**
- **Why the attempt failed: it was circular by construction.** The candidate diagnostic, the GBM
  residual d = y − ŷ, was definitionally bound to the memberships it was meant to predict:
  - **M1** is a threshold on d itself. Its association (r = 0.699) is tautological.
  - **Every M3 member has d > 0 by construction.** The high-risk condition gives y ≥ −6 and the
    membership condition gives ŷ < −6. So its association (r = 0.529) is a sign constraint, not a
    finding.
  - **M2** is defined by the per-seed magnitude |y − ŷ| exceeding Q. Its weak association with
    signed d (r = 0.102) is uninformative, not contrary evidence.

  So two of the three associations are definitional artifacts, and the third measures the wrong
  functional of the same residual.
- **Precision on "determined".** Signed d fully determines only M1. It constrains M3's sign
  without determining M3 membership, which also needs y and ŷ separately. The 2026-09-21 findings
  entry's "every event-level membership is defined from d itself" is tightened accordingly.
- **Disclosure rule.** The circularity is disclosed. The correlation and lift figures are **never**
  reported at face value as evidence of shared mechanism.

**2. Weighting's adverse effect on one-sided CQR coverage is CONFIRMED as a manuscript-bound
finding.**

The finding, stated specifically:
- Rule-derived weighting **does not merely fail to restore** one-sided CQR coverage. It **actively
  lowers** it at every nominal level:
  - 80%: 0.8159 → 0.7603 (−5.55 pp);
  - 90%: 0.8629 → 0.8486 (−1.43 pp);
  - 95%: 0.9085 → 0.8879 (−2.06 pp).
- **It creates a new deficit at 80%.** The naive arm had none there (CI [0.7989, 0.8320], upper
  bound at or above nominal). The weighted arm's CI [0.7418, 0.7782] lies wholly below nominal.
- **Robust to seed.** Weighting lowers coverage in **9 of 9** (level, seed) cells.
- **Structural, not sampling noise.** Both arms share one quantile head and differ only in the
  calibration quantile Q, and coverage is monotone in Q. Lower coverage in every cell therefore
  implies a lower weighted quantile in every cell. This is a logical consequence of the
  construction; *why* the rule weights pull Q down is not claimed.

**Correction to the framing as given.** The decision as dictated contrasted this with a "no
effect" characterisation of two-sided CQR. **The record does not support that contrast.**
- Weighting lowers **two-sided** CQR coverage at every level as well:
  - 80%: 0.7736 → 0.7574 (−1.62 pp);
  - 90%: 0.8653 → 0.8593 (−0.60 pp);
  - 95%: 0.9220 → 0.9083 (−1.37 pp).
- E12's own entry already recorded "weighted <= naive at every level".

The distinction that does hold, and is recorded in its place:
- **the one-sided decreases are larger at every level;** and
- **only in one-sided CQR does weighting create a deficit where the naive arm had none.** At 80%,
  two-sided naive already under-covers (CI upper bound 0.7910 < 0.80), so there weighting deepens
  an existing deficit rather than creating one.

The one-sided finding is therefore sharper in degree and in kind than the two-sided one — but not
"adverse versus no effect". **This contrast is recorded as the data show, pending Sidh's
confirmation of the corrected wording.**

**3. GBM @ 80%: the cluster-bootstrap flip is framed as a wider interval failing to reject
under-coverage.**
- **Not "coverage improved".** The weighted point estimate, **0.7828, is below nominal under both
  bootstrap schemes.**
- The cluster verdict reads RESTORED only because the cluster interval is wider:
  - cluster: weighted CI upper bound 0.8092;
  - iid: weighted CI upper bound 0.7997.
- The manuscript **preserves this distinction.** It must not collapse the cell to a pass/fail
  verdict.

**4. The corrected H1 restoration criterion is FINAL.**
- The criterion is coverage ≥ nominal, tested on the CI upper bound. It stands.
- **Gate 2's headline is confirmed robust to the clustering assumption:** persistence, two-sided,
  90% is RESTORED under both the iid and the mission-level cluster bootstrap, with the weighted CI
  wholly above nominal under both.

**E17 is closed.**

**Decided by:** Sidh (2026-09-21), recorded by Claude Code. Item 2's two-sided contrast is recorded
as corrected against the data, and awaits Sidh's confirmation.


### 2026-09-21 — E17 item 2 confirmed; METHODOLOGICAL NOTE: validity under shift vs exactness on exchangeable data

**Status:** RESOLVED by Sidh (2026-09-21), recorded by Claude Code.
- **Part A** confirms the corrected wording of E17 item 2.
- **Part B** is a **standing methodological note**, written for future work to consult before
  writing any check that turns a coverage estimate into a verdict. It records the pre-E18 audit in
  full.

---

**Part A — E17 item 2: the corrected wording is CONFIRMED as the manuscript-bound framing.**

1. **Weighting lowers CQR coverage in both arms, at every level.**
   - Two-sided: −1.62 / −0.60 / −1.37 pp at 80 / 90 / 95%.
   - One-sided: −5.55 / −1.43 / −2.06 pp.
2. **One-sided CQR is hurt more, at every level.**
3. **Only one-sided CQR gains a deficit it did not have.** At 80% its naive CI [0.7989, 0.8320]
   shows no deficit, and its weighted CI [0.7418, 0.7782] lies wholly below nominal. Two-sided
   naive already under-covers there, so weighting deepens an existing deficit.
4. **The shared-quantile-head implication is stated; no untested cause is asserted.** Both arms
   share one quantile head and differ only in the calibration quantile Q, and coverage is monotone
   in Q. So lower coverage in a cell implies a lower weighted quantile in that cell. The effect
   holds in 9/9 (level, seed) cells. Why the rule weights lower Q is not claimed.

---

**Part B — METHODOLOGICAL NOTE: which form a coverage check must take.**

**B1. The distinction.** A check that turns a coverage estimate into a verdict answers one of two
different questions. They need different mathematical forms.

| question | where it arises | what theory guarantees | correct form of the check |
|---|---|---|---|
| **Validity under shift** — does the method meet its guarantee? | official (selection-biased) test set | coverage **≥ 1 − α** — a **one-sided** bound | CI **upper bound ≥ nominal**: under-coverage not established. Over-coverage passes. |
| **Exactness on exchangeable data** — is the implementation right? | exchangeable self-split, unweighted | coverage ∈ **[1 − α, 1 − α + 1/(n+1)]** — a **two-sided** band | CI **contains nominal**. A deviation *either* way indicates a defect. |

**Sources for the two guarantees.**
- **The one-sided bound** (a lower bound on coverage) is the finite-sample guarantee of split
  conformal (Vovk, Gammerman & Shafer 2005; Lei et al. 2018). It carries over to weighted conformal
  under covariate shift (Tibshirani, Barber, Candès & Ramdas 2019).
- **The upper edge of the band** requires exchangeability and almost-surely distinct (continuous)
  scores. It is stated for split conformal in Lei et al. 2018 and for CQR in Romano, Patterson &
  Candès 2019.
- **Citation precision.** The papers are cited without theorem numbers, matching the project's own
  code; numbers that could not be verified are not stated.

**The upper edge is negligible here.** With n = 2,391 calibration events it is 1/(n+1) = 0.042 pp,
below the resolution of any CI in this project. "CI contains nominal" is therefore the exact band
test up to that slack.

**Three consequences that are easy to get wrong:**
1. **An interval's sidedness is not its guarantee's sidedness.** A *two-sided* interval
   [ŷ − Q, ŷ + Q] still carries a *one-sided* coverage guarantee, coverage ≥ 1 − α. Validity
   checks are one-sided **for two-sided intervals too.**
2. **Containment is the right tool for exactness, not for validity.** Applied to a validity
   question, it marks a conservative, over-covering method as a failure. The guarantee never does.
3. **The two forms can disagree only on the lower side.** Both compare the CI's upper bound with
   nominal in the same way, so they differ only when the CI lies wholly *above* nominal. A knife-edge
   at the upper bound can never separate them.

**B2. The case that exposed the confusion (E17 H1, 2026-09-21).**
- **The error.** H1 defined "restored" by CI containment. That is the exactness form applied to a
  validity question.
- **Its effect.** It reported the Gate-2 headline as failing. Persistence, two-sided, 90% is
  0.8579 → 0.9262; the weighted CI [0.9151, 0.9372] lies wholly above nominal, so the containment
  form rejected it purely because the method is conservative.
- **The correction.** The one-sided form restores the headline under both bootstrap schemes. It
  changed 6 of 18 verdicts, all of them over-covering arms, and no under-covering arm.

**B3. The pre-E18 audit (read-only, 2026-09-21).** Every verdict-producing comparison in `src/` and
in the notebooks was inventoried and classified.

| check | location | question asked | form used | correct? | why |
|---|---|---|---|---|---|
| E17 H1 `restoration_verdict` | `robustness.py` | validity under shift | one-sided (since the correction) | ✓ | the case in B2, now fixed |
| E17 H2 matrix verdicts | `robustness_runner.py` | validity under shift | one-sided, same function | ✓ | shares H1's definition |
| E9 self-split "largest \|gap\|" | `03_conformal.ipynb` cell 8 | exactness | two-sided (abs) | ✓ | exchangeable, unweighted: the band applies |
| E12 self-test `ok`, `self_valid` | `03b_cqr.ipynb` cells 5, 13 | exactness | containment | ✓ | exchangeable, unweighted CQR: the band holds for CQR (Romano et al. 2019) |
| E15 `CQR_VALIDATED` | `05_decision_cost.ipynb` cell 7 | exactness | containment | ✓ | exchangeable, unweighted one-sided CQR; continuous scores, so the band applies |
| **E12 official-test `valid=`** | **`03b_cqr.ipynb` cells 7, 13** | **validity under shift** | **containment** | **✗ wrong form** | **the latent finding — see B4** |
| E9 / E10 / E11 / Gate 2 | `03_conformal.ipynb` cell 17 | — | no programmatic verdict | ✓ | signed gaps keep direction; the GO was a human reading |
| Gate 2 McNemar | `03_conformal.ipynb` cell 15 | change in coverage | two-sided exact binomial | ✓ | conservative for a directional claim; direction (148 vs 0) recorded separately |
| E8 `well_calibrated` | `02_baselines.ipynb` cell 23 | calibration of a Bayesian predictive | two-sided (±2 pp, PIT KS) | ✓ | MC-dropout carries no conformal guarantee; calibration is symmetric. All gaps are negative, so the verdict is the same under either form. |
| E14 representativeness | `labelnoise_runner.py` | does the M7 subset resemble the full set? | two-sided (\|Δprevalence\|, KS) | ✓ | representativeness is symmetric |
| E14 coverage | `labelnoise_runner.py`, `04_labelnoise.ipynb` | — | no coverage verdict | ✓ | signed gaps and trend slopes only |
| E3 Pc agreement | `00b_pc_spike.ipynb` cell 11 | reproduction | two-sided (±0.5 log10) | ✓ | reproduction error in either direction is error |
| E5 baseline match | `01b_baseline_validation.ipynb` cell 10 | reproduction | two-sided tolerance | ✓ | as above |
| E4 `meets(bar_pp)` | `power.py` | precision | CI half-width ≤ bar | ✓ | a magnitude; no direction |
| E15 P1a/b/c, rank classes | `threshold_runner.py`, `05b_rank_invariance.ipynb` | structural identity | equality / tolerance | ✓ | identities are symmetric |
| E1 recency rules | `00_data_audit.ipynb` cell 8 | data facts | equality / inequality | ✓ | no coverage guarantee involved |

**B4. The one latent finding.** `03b_cqr.ipynb` cells 7 and 13 label the E12 **official-test**
arms `valid=` by CI containment. That is the B2 error class. The arms concerned are naive CQR,
weighted CQR and the E11 split-conformal reference.
- **It is inert.** **0 of 9** official-test E12 verdicts differ under the correct one-sided form,
  at 80, 90 and 95%.
- **Why.** No official-test E12 arm has a CI wholly above nominal, and that is the only case
  (B1, consequence 3) in which the forms can disagree.
- **The rendered E12 report is correct in value.** Every printed `valid=` label is right. Only its
  code has the wrong form.
- **One apparent anomaly is not a discrepancy.** The E11 reference at 80% displays as
  [0.7648, 0.8000] yet reads "containment False". Its exact upper bound is 0.79999968 < 0.80, so
  both forms agree.
- **Fix:** 2026-09-21, commit `2355f8e`; see the entry directly below.

**B5. Rule for future checks.** Before turning a coverage estimate into a verdict, name the
question.
- **Validity under shift** → **one-sided**: CI upper bound ≥ nominal.
- **Exactness on exchangeable, unweighted data** → **two-sided**: CI contains nominal.
- **Calibration of a non-conformal predictive** → **two-sided**.
- **Reproduction or agreement** → **two-sided tolerance**.

Name the question in the code, not only in the prose. A check whose question is implicit is how
the B2 error went unnoticed until a result looked wrong.

**Decided by:** Sidh (2026-09-21), recorded by Claude Code.


### 2026-09-21 — E12 latent validity-form bug FIXED (`2355f8e`); E17 CLOSED

**Status:** DONE by Claude Code per Sidh's 2026-09-21 instruction. Closes the latent finding in
the methodological note above (B4). **No reported number or verdict changed.**

**1. The fix.** `03b_cqr.ipynb` cells 7 and 13 labelled E12's **official-test** arms `valid=` by
CI containment. That is the wrong form for a validity question.
- **Official-test arms** now answer **validity under shift**, one-sided:
  `robustness.meets_coverage_guarantee`, which checks CI upper bound ≥ nominal.
- **The self-test arm** keeps **exactness on exchangeable data**, two-sided:
  `robustness.consistent_with_exact_coverage`, which checks that the CI contains nominal. This was
  already correct and is unchanged in form.
- Both come from `conformal_runner.e12_coverage_checks`, which tags every label with its question
  and its form — B5's rule, applied in code. No inline containment test remains in the notebook.

**2. Reuse.** `restoration_verdict` answers a *two-arm* question (naive versus weighted); E12's
label is a *single-arm* one. Reusing it directly would have been misuse. Instead:
- the single-arm primitives it rests on were extracted;
- `restoration_verdict` and E12 now both call them.

So "valid" and "exact" each have exactly one definition in the project. The refactor preserves
behaviour: every E17 verdict re-derives identically from the committed tables.

**3. Verified against the committed E12 table** (read-only, at 80, 90 and 95%):
- **0 of 9** official-test labels changed;
- **0 of 3** self-test labels changed;
- the published 90% labels are reproduced exactly: naive invalid, weighted invalid, split valid,
  self-test exact.

This matches the audit.

**4. Regression test.** The test is built on the one case where the two forms differ, a CI lying
wholly above nominal. **It fails with the bug reintroduced and passes with the fix.** Under the
bug, only that test fails; the published-labels test still passes. That is the inertness made
concrete: the real data never over-covers, so only the synthetic case can catch this bug. A
companion test pins that the self-test arm stays two-sided.

**5. Re-render: NOT done — it is not cheap, and is left to Sidh.**
- `03b_cqr.ipynb` **recomputes E12** (`run_e12`, 3 seeds, GBM quantile heads and point model);
  it has no from-tables path. Its cells also need per-event width and adaptivity data that are not
  all persisted.
- **Estimated cost: ~20–35 min**, from the quantile-head fits measured this week and allowing for
  the established ~2× machine-speed variance. No search would run: the `e6_gbm` cache exists
  under the current hash.
- **It would re-run a published experiment under a newer config hash.** E12 ran under `eb89df79…`
  on 2026-09-11; a re-render would run under `00d1cb2d…`, overwriting the E12 tables that E17's H2
  matrix reads.
- **Reproduction is likely but unverified.** The GBM best parameters and objective are identical
  across the two hashes, and E15 showed the fits reproduce bit-for-bit. A re-run should still be
  checked against a pre-run snapshot, not assumed.
- **What it would change in the artifact: no value.** Only the wording of two printed headers
  would change, to name the one-sided and two-sided forms. Every `valid=` value in the current
  `03b_cqr.html` is already correct.

**6. E17 is closed.** H1, H2 and H3 are recorded; the four decisions and item 2's wording are
confirmed; the audit is logged as a standing note; the latent finding is fixed. Two stale rendered
artifacts remain, **both correct in every value**, and both are candidates for E18's regeneration:
- the E15 `05c` caveat sentence;
- the E12 `03b_cqr` header wording.

**Recorded by:** Claude Code.


### 2026-09-22 — E18 (final manuscript consolidation): deferred fixes verified, artifact set built, checklist revised, audit findings reported

**Status:** REPORTED by Claude Code, under the revised E18 specification (merged `bbbd8c7`). Parts A–D
executed in full. **No decision is taken here.** Part D's findings are reported, not fixed.

---

**Part A — the two deferred display fixes, both verified before anything was reused.**

**A.1 — E15's stale grid caveat (`e5501f2`).** No from-tables path existed, so one was built:
`threshold_runner.load_threshold_analysis` loads the 10 computed `e15c_*` tables exactly
(`float_precision="round_trip"`), checks them against the config (horizons, levels, populations,
extended grid) and refuses the original pre-extension grid; `kc decision --only threshold
--from-tables` re-renders displays only. Verified:
- all **10 computed tables byte-identical** before and after (SHA-256);
- the 8 derived display tables that changed differ **only** in the caveat — restoring the old caveat
  text into the new files reproduces each pre-render SHA-256 **exactly**;
- the stale sentence is absent from every non-smoke table and from the rendered report.
Recompute cost: zero. The `e15c_smoke_*` tables still carry the old caveat; they are a smoke run whose
numbers are explicitly not findings, and are not manuscript-bound.

**A.2 — E12's stale header, with snapshot verification first (`993f44a`).** `03b_cqr.ipynb` recomputes
E12, so it was re-run (~21 min) under config `00d1cb2d` where E12 originally ran under `eb89df79` at
`5422ccd`. **Before any number from the re-run was reused**, it was checked against a pre-run snapshot:
- `e12_coverage`, `e12_coverage_all`, `e12_cqr_selftest`, `e12_width_efficiency`, `e12_widths`:
  **byte-identical** (SHA-256) and **0 differing cells** under exact round-trip parsing;
- PNG figures byte-identical; PDFs identical apart from `/CreationDate`;
- the report's text differs only in the provenance stamp, the committed code, the new
  `e12_adaptivity` save (`dfb48a9`), and the two corrected header wordings.
E12 therefore reproduces bit-for-bit across a config-hash change, which is also the strongest
determinism evidence the project has (RP3).

---

**Part B — the manuscript artifact set (`e9ffc4e`, manifest `018465d`).**

`kc manuscript` builds **13 figures and 1 table** from the experiments' committed tables (plus the
frozen processed events, for E1's two histograms only), writing `reports/manuscript_figures/`,
`reports/manuscript_tables/`, `reports/manuscript_captions.md` and `reports/manuscript_manifest.json`.
Properties that are enforced in code rather than asserted:

- **Captions are generated from the data, and checked before they are written.** Every directional
  claim a caption makes passes a `_require` check against the source tables first, so a caption cannot
  state what the data does not show. Seven caption claims were tightened during review after reading
  them against the tables (e.g. "the rule-weighted version does not under-cover" → "its under-coverage
  is not established"; the E14 width caveat restated through table-backed widths; the E8 marginal-vs-
  conditional sentence corrected, because rule-weighted CQR fails the marginal guarantee too).
- **One definition per criterion.** All verdicts come from `robustness.meets_coverage_guarantee`,
  `consistent_with_exact_coverage` and `restoration_verdict`, so the manuscript cannot state a
  criterion differently from the experiment that computed it. E17's matrix verdicts are re-derived at
  build time and must match the committed table.
- **Exact reads.** Every table is read with `float_precision="round_trip"`.
- **The circular H3 statistics cannot be reached.** `Builder.table` refuses any `e17_h3_*` table; the
  five-manifestation table (T13) is qualitative, and a test asserts the prefix appears exactly once in
  the module (the guard itself).
- **Traceability or failure.** The build fails loud on any artifact without an experiment, a source
  table, an output file or a caption, and on any experiment whose computing commit cannot be
  established. E1 predates the repository, so its commit is traced to the initial commit `5a309ac` by
  checking at build time that that commit's `config/default.yaml` hashes to E1's recorded config hash;
  E17's from-tables sidecar names only its render (`33440cd`), so the computing commit is taken from
  this log (`f53d27a`) and every E17 table's SHA-256 is checked against that sidecar.
- **Determinism.** A test builds the whole set twice and requires byte-identical output, figures
  included; figure metadata carries no timestamps.
- **Two derivations are disclosed**, in the manifest and in the captions: Clopper–Pearson intervals for
  E8 (which recorded coverage and n but no interval; every implied k verified integral), and E1's
  histograms, drawn from the processed events after checking they reproduce E1's recorded counts.
- **One artifact is not regenerable and says so:** F02b carries the E8 run's calibration-audit figure
  verbatim, because E8's per-event predictive distributions were never persisted; rebuilding it needs
  an MC-dropout refit, which under the current hash requires a fresh 24-trial search.

Per the E18 spec: the completed 2×2 restoration matrix under the final criterion (F11), the
validity-vs-exactness explanatory figure (F12), and the five-manifestation narrative as a
**qualitative** table (T13) are all built; **no statistic of any kind was computed across the five
manifestations**, and no H3 table was read.

---

**Part C — `REVIEWER_CHECKLIST.md` substantively revised (`8870ae4`).**

Revised after reading the Phase 2–5 entries of this log in full. M5, EV2, EV3, M4 and X4 were rewritten
around the evidence that now exists; M1 was confirmed and **re-framed as a weaker position than
drafted** (the two weight specifications disagree by γ̂ ≈ 1.04e6, so the planned "agreement proves
completeness" defense is unavailable and is no longer made); a new item **M8** was added for the
question the completed matrix invites ("your correction works in 1 of 4 cells, and sometimes makes
coverage worse"). Stale references were corrected throughout: E13 removed from EV3/T2/X1 (dropped at
Gate 1), X3 no longer cites E16 or claims coverage validity across lead times, M1 no longer attributes
weight-specification robustness to E17, and figure items now name the built artifacts. Two drafted
defenses were found to be rhetorical and are now marked **[OPEN]** rather than left standing: the
`kc reproduce-all` one-command path (does not exist) and cross-validation of the Pc engine against an
independent reference implementation (never performed).

**Triage re-ranked:** M8 and EV3 enter the top five on new evidence; S1 and N1 leave it (the power
analysis ran before modeling and is reported as ±5.13 pp, the only underpowered analysis was dropped
rather than reported weakly, and the venue tier is locked at Q2 with a boundary condition now reported);
M5 stays at #1 because the margin turned out far larger than "barely"; M1 rises on increased risk; M3
falls to #5. The re-ranking is an analysis offered for review, not a decision.

---

**Part D — final consistency audit (read-only).**

Swept this log, `EXPERIMENT_PLAN.md`, `README.md` and the Part B artifact set for any number or
characterization predating the final H1 criterion correction (2026-09-21) or the item-2 CQR correction.

**The manuscript-bound artifact set is clean.** No stale number reached it: every figure and table is
re-derived from the current committed tables under the final criterion, containment appears only in F12
where it is the subject, and no E13/E16 reference survives. The audit's stop condition was therefore not
triggered. The findings below are in the record, the governing documents or the code — **none is fixed
here.**

1. **Pre-correction characterization of the CQR weighting effect (not annotated).** The 2026-09-16 E12
   disposition entry describes "a small, directionally consistent … negative effect". The confirmed
   2026-09-21 wording is sharper: weighting lowers coverage in **both** arms at **every** level
   (two-sided −1.62/−0.60/−1.37 pp; one-sided −5.55/−1.43/−2.06 pp), the one-sided decreases are larger
   at every level, and only one-sided CQR gains a deficit it did not have. "Small" does not describe
   −5.55 pp.
2. **The one-sided non-restoration statement has no per-level breakdown, and at 80% the final criterion
   says something different.** The Gate 2 entry, the 2026-09-16 cross-experiment synthesis and
   `README.md`'s Gate 2 line all state that weighting "does not restore" one-sided coverage for GBM,
   GRU and MC-dropout. Under the final criterion, applied per level: at 90% and 95% that is right
   (6 of 9 cells "not restored"); **at 80% the naive arm has no deficit to restore (its CI upper bound
   is at or above nominal) and the weighted arm's CI lies wholly below nominal** — GBM 0.821 → 0.759,
   GRU 0.821 → 0.763, MC-dropout 0.809 → 0.762. That is weighting *creating* a one-sided deficit, the
   same pattern confirmed for one-sided CQR in item 2 of the E17 close-out, and it is not recorded
   anywhere. Surfaced by building F05. The figure and its table state the per-level verdicts as the data
   give them; the record was not edited.
3. **Containment-form wording survives in the governing documents for a validity question.**
   `EXPERIMENT_PLAN.md` E11 states the hypothesis as restoring coverage "to statistically
   indistinguishable-from-nominal" and the success criterion as "statistically restored to nominal";
   `PROJECT_KNOWLEDGE.md` S1 sets "within ±[margin] of nominal". These are the two-sided exactness form
   applied to validity under shift — the exact bug class corrected on 2026-09-21. Read literally, the
   project's own primary result (persistence, +2.6 pp over-coverage) would count as a failure. Gate 2's
   GO already treated over-coverage as valid ("conservative but valid"), so the substance is consistent;
   only the wording was never revisited. E9's hypothesis uses the same phrasing and is **correct** there,
   because exactness on the exchangeable self-split is genuinely two-sided.
4. **An unsupported rationale, stated by Claude Code and carried into the record and the code.** The
   MC-dropout exclusion from E17 H1 is justified as: "running a fresh search would select hyperparameters
   E8 never used" (`robustness_runner.H1_EXCLUSION_REASON`; the 2026-09-21 H1 scope entry, item 2; the
   E17 report §2a). **This project's own evidence contradicts it for this very arm:** the 2026-09-18
   E15 entry records that a config-hash change re-ran the GBM, GRU **and MC-dropout** searches and "all
   three reproduced every earlier cache bit-for-bit", and E14 recorded the same for GBM
   (`best_objective_value` 23.801101479171347). The defensible fact is narrower and is what the
   manuscript artifact states: no MC-dropout cache exists under the current config hash, so including
   the arm would have required a fresh ~3.5 h search, which was not run. The exclusion decision itself
   is Sidh's and is unaffected; only its stated reason is wrong.
5. **A rounding imprecision that predates all of the above.** E9's own report prints the largest
   two-sided |gap| on the self-split as **1.18 pp**; this log records "~1.1 pp" and the Gate 2 entry
   "≤1.1pp". F03 prints 1.18 pp, from the table.
6. **Hardcoded historical numbers in a rendered report.** `05c_threshold_analysis.ipynb` §7b prints
   "was 62.3% / 54.2%" as literals (CLAUDE.md §10 forbids hardcoding a computed number into a report).
   They are no longer regenerable: the extended-grid run overwrote `e15c_selection`, so reproducing them
   requires re-running E15 at `c9f423f`. The same figure is therefore deliberately **not** printed in
   T13 row 4, which states only what the current tables support.
7. **Documented CLI surface does not match the implemented one.** `CLAUDE.md` §12 and
   `SOFTWARE_ARCHITECTURE.md` §2 name `kc train`, `kc evaluate` and `kc reproduce-all`; the implemented
   commands are `ingest, audit, baselines, power, baselines-phase2, conformal, labelnoise, decision,
   robustness, manuscript`. `README.md` already states that `kc reproduce-all` is not implemented; the
   two governing documents do not.

Also checked and **consistent, no action**: the 62.3% / 62.7% pair (pooled across the two deployable
read-outs vs the primary read-out alone); Gate 2's "+2.6pp (conservative but valid)"; the E17 findings
entry's 6/9 containment figure (explicitly labelled as the superseded criterion); the ceiling-pinning
fractions, which recompute from `e15c_selection` + `e15c_grid` to 26.9% / 69.4% / 10.2% / 0.0% exactly as
recorded.

---

**Explicitly NOT decided here (Sidh's):** whether and how to annotate the record for Part D items 1–7;
whether the 80% one-sided finding (item 2) changes any manuscript framing, and whether it belongs with
the CQR one-sided finding as one result or stays separate; whether the governing documents' coverage
wording (item 3) is revised to the final criterion; whether to implement `kc reproduce-all`, perform the
clean-machine reproduction, build the related-work comparison table, or cross-validate the Pc engine
(the four open vulnerabilities now listed in `REVIEWER_CHECKLIST.md`); the revised triage ranking; and
anything about manuscript drafting, which has not begun. Execution stops at the E18 boundary.

**Reported by:** Claude Code.


### 2026-10-01 — Record annotations for E18 Part D items 1–7; unified one-sided framing; two vulnerabilities recorded OPEN

**Status:** RESOLVED by Sidh (2026-10-01 instruction), recorded by Claude Code. **Append-only:** no
historical text was edited or deleted. Each item below is also annotated in place, beside the text
it qualifies, as a dated `[ANNOTATION 2026-10-01]` block. **No code, table, figure or report changed.**
Every number below is read from a committed table, named in place.

**1. One-sided split conformal at 80% — the same pattern as one-sided CQR; unified framing.**
Under the final criterion (coverage ≥ nominal, tested on the CI upper bound), at 80%, the naive
one-sided arm has **no deficit to restore**, and the rule-weighted arm's CI lies **wholly below
nominal** for every learned model (`e15_bound_coverage_table`, all-supported, n = 2,167, 3 seeds,
95% CP):

| learner | naive | weighted | change | verdict |
|---|---|---|---|---|
| GBM | 0.8210 [0.8041, 0.8369] | 0.7590 [0.7404, 0.7768] | −6.20 pp | no deficit to restore; weighted wholly below |
| GRU | 0.8210 [0.8041, 0.8369] | 0.7631 [0.7446, 0.7809] | −5.78 pp | no deficit to restore; weighted wholly below |
| MC-dropout | 0.8091 [0.7919, 0.8255] | 0.7623 [0.7438, 0.7801] | −4.68 pp | no deficit to restore; weighted wholly below |

The verdicts were re-derived with `robustness.restoration_verdict` and are identical under the
table's bootstrap intervals. This is the **same pattern** as one-sided CQR (E17 close-out, item 2;
`e17_h2_coverage`: naive 0.8159 [0.7989, 0.8320] → weighted 0.7603 [0.7418, 0.7782]).

**Unified manuscript framing (Sidh):** *for one-sided bounds, rule-weighting never restores
coverage, and at 80% it creates a deficit.* The record supports both halves. Across all 12 one-sided
cells on the official test set (split conformal: GBM, GRU and MC-dropout × 80/90/95%; CQR: GBM ×
80/90/95%), **0 are restored**. At 80%, **all 4** learner × method cells move from no deficit to a
weighted CI wholly below nominal. At 90% and 95% the naive arm already under-covers and the weighted
arm still does (8 of 8 cells). The framing describes non-restoration, not uniform harm: at 90–95%
the weighted point estimate is sometimes higher than the naive one (e.g. GBM 95%, +2.12 pp), but
never high enough for under-coverage to stop being established. Persistence stays excluded from
one-sided claims (degenerate zero-atom, Gate 2). Contribution 1's exact-coverage claim stays
two-sided and is unaffected.

**2. MC-dropout exclusion rationale: the stated reason was unsupported.** The claim that "a fresh
search would select hyperparameters E8 never used" (2026-09-21 H1 scope entry, item 2;
`robustness_runner.H1_EXCLUSION_REASON`; `e17_h1_excluded_learners.csv`; E17 report §2a) is
contradicted by the 2026-09-18 E15 findings entry. That entry records that a config-hash change
re-ran the GBM, GRU **and** MC-dropout searches, and all three reproduced their caches bit-for-bit,
`best_params` and objective alike. **The defensible fact is only that no MC-dropout cache exists
under the base hash `00d1cb2d…`.** The exclusion decision is unchanged by this entry; whether it
stands is the subject of the E8 inclusion check pre-registered below.

**3. Superseded CQR wording.** The 2026-09-16 E12 disposition's "a small, directionally consistent
… negative effect" is **superseded** by the E17 item-2 wording confirmed on 2026-09-21: weighting
lowers CQR coverage in both arms at every level, the one-sided decreases are larger at every level,
and only one-sided CQR gains a deficit it did not have.

**4. Containment-style criterion wording in the governing documents.** `EXPERIMENT_PLAN.md` E11
(hypothesis "statistically indistinguishable-from-nominal"; success criterion "statistically
restored to nominal") and `PROJECT_KNOWLEDGE.md` S1 ("within ±[margin] of nominal") carry a dated
amendment, appended beside the original text, pointing to the final criteria:
- **validity under shift** — coverage ≥ nominal, tested on the CI upper bound;
- **exactness on exchangeable data** — the two-sided band, tested by CI containment of nominal
  (2026-09-21 methodological note, Part B).
The original wording is retained. E9's hypothesis is not amended; it is an exactness check, where
the two-sided form is correct.

**5. E9 exact figure.** The largest two-sided |gap| on the E9 self-split is **1.18 pp** (GBM at
80%, −1.1753 pp; `e9_machinery_validation`, F03), not "~1.1 pp" (2026-09-11 batch entry) or "≤ 1.1pp"
(Gate 2 entry). Found while annotating, not separately instructed: the Gate 2 entry's one-sided "gaps
≤0.8pp" is **0.82 pp** (GBM at 90%) per F03. It is recorded here; its in-place annotation is
combined with the 1.18 pp one.

**6. Hardcoded historical percentages in the 05c report.** `05c_threshold_analysis.ipynb` §7b prints
"was 62.3% … was 54.2%" as literals (introduced at `6e8debd`). They are **historical values from
the original-grid run at `c9f423f`**. They are **not regenerable from the current tables**, because
the extended-grid run overwrote `e15c_selection`. The notebook and rendered report are not changed;
correcting them requires a notebook edit and re-render, which is not instructed.

**7. Two vulnerabilities recorded OPEN, with no code changes.**
- **OPEN — `kc reproduce-all` is documented but not implemented.** `CLAUDE.md` §12 and
  `SOFTWARE_ARCHITECTURE.md` §2 name it; `README.md` already states it is absent.
- **OPEN — the Pc engine has never been cross-validated against an independent implementation.** Its
  validation is against analytic geometries and the challenge's own reported risk values (E3, the
  ±0.5 log10 tolerance) only.
Both are listed [OPEN] in `REVIEWER_CHECKLIST.md`. Neither is acted on here.

**Decided by:** Sidh (2026-10-01), recorded by Claude Code.


### 2026-10-01 — PRE-REGISTRATION: E8 inclusion check (MC-dropout search under the base hash), written BEFORE the search runs

**Status:** PRE-REGISTERED per Sidh's 2026-10-01 instruction, committed **before** any search runs.
No MC-dropout cache exists under the base hash at the time of writing
(`artifacts/search_cache/e8_mcdropout_00d1cb2ddd3bf10c_seed42.json` is absent).

**(i) E8's original cached search (read-only record).**
- **Path:** `artifacts/search_cache/e8_mcdropout_eb89df79f00cd6e5_seed42.json` (git-ignored;
  SHA-256 `031bde6c8373acbe13514e5f18bfc3b4682bba67ed0d41f38cd48c14320d24f2`).
- **Config hash:** `eb89df79f00cd6e557691d084469b7be37056e7869690b0f83f8b91985e24be2`. This is the hash in
  `reports/02_baselines_provenance.json`, E8's published run (commit `83df997`, 2026-08-31).
- **Search:** 24 trials, 24 configs evaluated, selection split `val_inner`, seed 42; objective
  "mean |empirical − nominal| coverage error (ITS OWN metric)"; 875.8 s wall-clock.
- **best_params:** `{"hidden_size": 128, "num_layers": 1, "dropout": 0.2, "learning_rate": 0.01,
  "batch_size": 128, "cell": "gru"}`.
- **best_objective_value:** `0.02038586703858669`.
- **Context, also read-only.** Three later MC-dropout caches at the same 2-day cutoff — `7d6ccea5…`,
  `ce0f4e21…` and the E15 2-day horizon config `02b75edb…` — hold the identical `best_params` and
  `best_objective_value`. The 3-day cache (`347d68f9…`) differs, but it ran at a different cutoff
  and is not a comparison target. Recorded wall-clocks across all five caches are 310–1,051 s.
  That is well under the "~3.5 h" figure in the 2026-09-21 H1 scope entry; the discrepancy is noted,
  not resolved, and the run is monitored either way.

**(ii) Prediction.** A search under the base hash
`00d1cb2ddd3bf10c415095aebaf67dcb863eb2a5dc4dc930744dad51566b67f5` will reproduce (i) **exactly**:
`best_params` dict-equal and `best_objective_value` float-equal after JSON parsing. This is what the
three E15 re-searches (GBM, GRU, MC-dropout) did across a config-hash change.

**How it is run and compared — no new machinery.** The search is triggered through the same call
`base_predictions` makes:
`cached_search(cfg, "e8_mcdropout", cfg.seed, lambda: search_mc_dropout(cfg, _seq_view(data), seed=cfg.seed))`,
on `prepare_conformal_data(cfg, load_events(cfg))` under the base config. The driver is a thin
script in the session scratchpad that only calls these library functions and writes nothing but the
cache file. The comparison is the project's existing `decision_runner.search_integrity(cfg)`, which
compares the new cache with every earlier cache at the same cutoff. **"Identical"** means
`best_params_equal` and `objective_equal` are both True against the `eb89df79…` reference.

**(iii) Decision rule — fixed now, applied mechanically.**
- **Identical →** E8 joins H1, and the exclusion note is retired, replaced by a statement of
  inclusion with this entry as its evidence. Then:
  1. SHA-256 snapshot of every current `e17_*` table.
  2. Extend `H1_LEARNERS` to persistence, gbm, gru and mc_dropout, and re-run E17 (`kc robustness`).
  3. Before any new row is trusted, verify that every persistence/gbm/gru row in every H1 table is
     identical to the snapshot under round-trip parsing (`float_precision="round_trip"`, 0 differing
     cells). **Expected and pre-registered:** adding a learner cannot change those rows. The Holm
     family is the single committed E11 McNemar p-value, the clipping check depends only on the
     weights, and each cluster-bootstrap row is reseeded independently. The H2 and H3 tables do not
     use MC-dropout and are expected **byte-identical**. Any difference stops the procedure and is
     reported, not explained away.
  4. Re-render, re-run `kc manuscript`, and list every artifact that changed and why. Expected: none
     beyond exclusion notes. Update any caption or note that mentions the exclusion.
- **Different →** report both parameter sets and objectives side by side. Keep the exclusion, with
  its **true** rationale: no cache existed under the base hash, and a search under it selected
  hyperparameters different from E8's. **No tuning, no second search, no E17 re-run.**

**Failure handling.** A crash or an unexplained stall is reported as observed. Process state (PID,
CPU) is inspected before anything is concluded stuck, and the run is not retried with different
settings.

**Pre-registered by:** Claude Code, per Sidh's 2026-10-01 instruction.


### 2026-10-01 — E8 inclusion check RESULT: identical → MC-dropout joins E17 H1; existing rows verified unchanged

**Status:** REPORTED by Claude Code. The pre-registered decision rule (entry above, `145b10c`) was
applied mechanically. Nothing was tuned, and no second search ran.

**1. The search — prediction confirmed exactly.** It ran under base hash `00d1cb2d…` and took 941.6 s
(989.8 s with data assembly), with no failures. It wrote
`artifacts/search_cache/e8_mcdropout_00d1cb2ddd3bf10c_seed42.json` (SHA-256 `83c0a894…`):
- `best_params`: `{"hidden_size": 128, "num_layers": 1, "dropout": 0.2, "learning_rate": 0.01,
  "batch_size": 128, "cell": "gru"}`, identical to E8's;
- `best_objective_value`: `0.02038586703858669`, identical to E8's;
- `decision_runner.search_integrity`: `best_params_equal` and `objective_equal` both **True**
  against all four same-cutoff caches (`eb89df79…` — E8's original — `7d6ccea5…`, `ce0f4e21…`,
  `02b75edb…`).

**The "~3.5 h" estimate in the 2026-09-21 H1 scope entry is not supported.** The search took about
16 minutes, consistent with the 310–1,051 s recorded in every earlier MC-dropout cache.

**2. Decision applied: E8 joins H1** (`b1a2580`). `H1_LEARNERS` adds `mc_dropout`, and the
exclusion reason is retired (the constant is removed). `H1_SCOPE_NOTE` records both the
2026-09-21 exclusion and this inclusion. The derived `e17_h1_excluded_learners` table keeps its
name and now records MC-dropout with `included=True`. Tests that pinned the three-learner scope now
pin the four-learner scope equally strictly. The wrong-run guard now refuses the superseded
three-learner tables. The full suite passes.

**3. Snapshot, re-run, verification — in that order.**
- **Snapshot:** a SHA-256 snapshot of all 10 `e17_*` tables, the E17 figures, the 06 report and
  sidecar, and all 72 manuscript artifact files was taken before the re-run.
- **Re-run:** `kc robustness` at `b1a2580`, config `00d1cb2d…`, 2,290.0 s. No search ran (the
  cache existed). The previous three-learner run took 2,873.2 s; the shorter time despite an added
  learner is machine-speed variance.
- **Verification (pre-registered), PASSED before any new row was read:**
  - `e17_h1_clipping`, `e17_h1_multiple_comparison`, `e17_h2_coverage`, `e17_h2_per_seed`,
    `e17_h3_association`, `e17_h3_overlap` and `e17_coverage_restoration_matrix` are
    **byte-identical** (SHA-256), with 0 differing cells;
  - `e17_h1_cluster_bootstrap` (36 → 48 rows) and `e17_h1_gate2_verdict` (18 → 24 rows): every
    persistence/GBM/GRU row is identical, with **0 differing cells** under `float_precision="round_trip"`;
  - the verifier was negative-controlled first: it detects a single 1-ULP float change and a single
    string change.
- **Like-for-like check (not pre-registered, added as a guard).** All 12 MC-dropout E17 coverages
  (E10/E11 × one/two-sided × 3 levels) equal the published `e9e11_coverage` values to ≤ 1.11e-16.
  That residual is seed-averaging summation order, the same 1-ULP class already documented for the
  other learners. **This is the model E8 reported.**

**4. New rows — MC-dropout, two-sided, final criterion.** RESTORED at every level, under both
schemes:

| nominal | naive → weighted | iid: naive CI upper; weighted CI | cluster: naive CI upper; weighted CI |
|---|---|---|---|
| 80% | 0.7603 → 0.7979 | 0.7774; [0.7826, 0.8133] | 0.7849; [0.7722, 0.8191] |
| 90% | 0.8528 → 0.8963 | 0.8663; [0.8845, 0.9080] | 0.8705; [0.8819, 0.9092] |
| 95% | 0.9166 → 0.9479 | 0.9272; [0.9395, 0.9562] | 0.9253; [0.9412, 0.9537] |

- **Read precisely:** the weighted **point estimate is below nominal at all three levels** (−0.21,
  −0.37 and −0.21 pp). "RESTORED" here means under-coverage is no longer established, not that
  coverage reaches nominal. This is consistent with Gate 2's "within ~0.5pp of nominal".
- **Scheme agreement:** primary criterion 8/9 → **11/12** (GBM at 80% remains the only fragile
  cell); containment criterion 6/9 → 9/12.
- **Cluster vs iid width:** the cluster interval is wider in 34/36 → **44/48** arms. For MC-dropout's
  two-sided 95% arms it is narrower (width ratios 0.889 naive, 0.752 weighted).
- **The Gate-2 headline (persistence) is untouched.**

**5. Manuscript (`kc manuscript`, final build at `c69896f`, tree clean).** Of 72 files, **8
changed**, all because of this inclusion:
- **F04 PNG and PDF:** panel (b) gains MC-dropout.
- **`F04_gate2_headline_robustness.csv`/`.md`:** six MC-dropout rows added.
- **`F04_gate2_headline.md` and `F04_gate2_headline_primary_contrast.md`:** they embed the caption
  (their CSVs are byte-identical). The caption now reads "12 learner × level cells … agree in 11",
  and "MC-dropout was not refit … absent from (b)" is removed.
- **`manuscript_captions.md` and `manuscript_manifest.json`:** the above; F06/F11/F04 "Computed by:
  E17" changes from `f53d27a` to `b1a2580` (their F06/F11 figures and tables are byte-identical);
  and the F02b note no longer claims a fresh search would be needed (it is still NOT regenerable
  from tables).

This is more than "exclusion notes only", as expected: F04(b) now carries a fourth learner.

The first build **failed loud**: "E17: computing commit not established". The E18 builder handled
E17's sidecar only as a from-tables render. A recomputing run names its commit as
`rendered_git_sha`, which the builder now accepts explicitly, still failing if it is absent
(`4dfa7d3`). `README.md` and the `REVIEWER_CHECKLIST.md` clustering item were updated to the
new scope and counts.

**Explicitly NOT decided here (Sidh's):** whether the manuscript's text or the reviewer-checklist
triage should say more about MC-dropout's restoration than F04 now shows; whether F02b should be
rebuilt now that the refit no longer needs a search; anything about manuscript drafting.

**Reported by:** Claude Code.


### 2026-10-02 — Housekeeping: retroactive gate tags; merged scratch plan files removed; E9 one-sided figure annotated

**Status:** DONE by Claude Code per Sidh's 2026-10-02 instruction. No result, table or code changed.

1. **Retroactive annotated tags** (CLAUDE.md §5 called for gate tags, and none existed). Each tag points
   at the commit that **adds** its gate decision to this log, identified from `git log` and checked by
   the commit's own diff:
   - `gate1-power-analysis` → `1d364bc` ("docs: record Gate 1 outcome …"; adds the 2026-08-01 GATE 1 entry);
   - `gate2-weighted-conformal` → `7ccf97f` ("docs: record Gate 2 decision …"; adds both 2026-09-16 Gate 2
     entries);
   - `gate3-label-noise` → `ff6b972` ("docs: record Gate 3 decision …"; adds both 2026-09-18 Gate 3 entries).

   Tag message: "retroactive tag created 2026-10-02 at the commit recording the Gate N decision".
   **Discrepancy noted, not resolved:** the Gate 2 and Gate 3 commits are timestamped 2026-09-11 and
   2026-09-15 — earlier than their entries' headings (2026-09-16, 2026-09-18). The tags mark the commits
   that record the decisions; they make no claim about the decision dates.
2. **Untracked scratch files removed:** `EXPERIMENT_PLAN_E16_E17_E18_revision.md` and
   `EXPERIMENT_PLAN_E18_revision.md` (drafts, never committed). Before deletion, their content was
   checked against `EXPERIMENT_PLAN.md`:
   - every item of the E18 revision is present verbatim, apart from its "DRAFT FOR REVIEW" preamble;
   - the E16/E17 revision's E15–E17 content is merged, and its Execution Order rows are present in
     their later-updated form;
   - its own E18 section was superseded by the E18 revision, which is merged.

   Copies are kept outside the repository (session scratchpad).
3. **E9 one-sided "≤0.8pp" annotated in place** with the exact 0.82 pp (Gate 2 entry).

**Recorded by:** Claude Code.


### 2026-10-14 — PRE-REGISTRATION (reconstructed): Pc engine independent validation (REVIEWER_CHECKLIST RP4)

**Reconstructed on 2026-10-14 from a draft lost with the D: project folder before it was ever committed.
No validation code exists and no comparison has run. Wording may differ from the lost draft; the
substantive terms are below.**

**Status:** PRE-REGISTRATION, not yet run. Committed together with
`config/experiments/pc_validation.yaml`, which holds every numeric value. Sources of the terms:
- **Sidh's Step B specification**, the brief that followed the 2026-10-02 checkpoint;
- **Claude Code's lost draft.** Every draft-only term is marked **[to be re-confirmed by Sidh]**:
  it was never reviewed by Sidh before the loss, or it rests on an input check made on data that is now
  lost.
- The CARA/MATLAB reference is skipped (Sidh).
- **Measurement only:** no recommendation follows, and no convention is adopted.

**Inputs only.** Each method reads a CDM's relative state, its two covariances and its spans. No model
output, prediction or interval is involved.

**1. Sample (seed 42).** The strata are E3's pre-specified edges (`pc_spike.risk_strata_edges`
= [−30, −15, −10, −6, 0]).
- **Primary set: the official-test target-defining CDMs** (the rows E14 recomputed):
  - **all 150** events in (−6, 0];
  - **30 each** in floor, (−30, −15], (−15, −10] and (−10, −6];
  - 270 CDMs in total.
- **Population sizes.** The E14 findings entry (introduced in commit `7c9c50d`) records floor 1,673 and (−6, 0] 150 of 2,167
  events, which leaves 344 across the three middle bands. The per-band split (108 / 138 / 98) was read
  from a table now lost [to be re-confirmed by Sidh].
- **Draw procedure:** `numpy.random.default_rng(42)`, without replacement, strata in the order above,
  uids sorted first [to be re-confirmed by Sidh].
- **Second set: E3's existing 100 training-pool CDMs** (Sidh's spec).
  - Matched to the raw training data on `(event_uid, time_to_tca)`. In the session that wrote the lost draft, all 100 matched
    uniquely, with `risk` equal to E3's recorded value, but that check ran on data now lost
    [to be re-confirmed by Sidh; re-check on re-ingested data].
  - Reported separately, not pooled [to be re-confirmed by Sidh].

**2. Methods.** None shares the engine's code (`labelnoise/pc_foster.py`).
- **Shared independent input assembly** [to be re-confirmed by Sidh]:
  - RTN covariances from sigmas and correlations;
  - HBR under convention C0;
  - its own encounter-plane basis (relative velocity, then miss direction, then cross product);
  - closed-form 2×2 principal axes instead of `eigh`.

  It implements the **same conventions** as the engine. The checks therefore validate the
  integration and the code, **not the conventions** (§6 and outcome (a)).
- **M1, deterministic 1D reduction.** The inner direction is integrated analytically (error-function
  difference via `log_ndtr`). The outer direction uses x = HBR·sin t and adaptive Gauss–Kronrod, in
  log space with the peak factored out. Valid at every depth. Its tolerances are in the YAML
  [to be re-confirmed by Sidh].
- **M3, uniform-in-disk Monte Carlo** of the 2D density, in log space. The sample size, the escalation
  rule and per-event seeds (42 + sample index) are in the YAML [to be re-confirmed by Sidh].
- **M2, plain Monte Carlo** on the encounter plane (Sidh's spec):
  - a per-event sample cap;
  - counted only where the relative standard error is ≤ 10%, otherwise "not informative" (reported, not
    counted);
  - judged within 3 standard errors.

  The chunking, the cap value, stopping at about 100 hits, and treating an event as "not informative"
  without sampling when 100/Pc_M1 exceeds the cap are all [to be re-confirmed by Sidh]. M2 cannot reach
  the deep tail.

**3. Order, each step reported before the next is read** (Sidh's spec).
1. **Engine self-convergence.** `recompute_pc_for_row` and `log10_pc_unfloored` are run at the
   configured grid of 200 × 360 and at 2× (400 × 720). For each stratum, e_s is the 95th percentile of
   |Δlog10|.
2. **M1 vs M3 gate.** The median |Δlog10| must be ≤ 0.005, else **outcome b′**.
3. **Engine vs independent.**

**4. Tolerance and agreement** (Sidh's spec).
- **Per stratum:** τ_s = max(0.01, 3·e_s) log10.
- **"Agree"** means all three hold:
  - ≥ 95% of the stratum's events lie within τ_s;
  - no event lies beyond 0.1;
  - the median |Δ| is ≤ 0.005.
- **Every** out-of-tolerance event is listed.
- **The floor stratum is judged on unfloored values.**
- **The existing ±0.5 engine-vs-reported tolerance is unchanged.**
- Requiring the engine to agree with **both** M1 and M3, and listing and excluding engine evaluation
  errors, are [to be re-confirmed by Sidh].

**5. Decision table.** Classified per stratum; a mixed outcome is reported stratum by stratum.
- The outcomes and their meanings are Sidh's spec.
- Sidh asked that the RP4/M3 consequences be stated; their wording is Claude's draft
  [to be re-confirmed by Sidh].

| outcome | condition | what it means | REVIEWER_CHECKLIST RP4 | REVIEWER_CHECKLIST M3 |
|---|---|---|---|---|
| **(a)** | M1 ≈ M3, the engine agrees with them, and both disagree with reported values | **Consistent with a label-production difference *or* a shared input-assembly error; the checks cannot separate these.** | [OPEN] narrows: "the integration is cross-validated against two independent methods (a third where informative); the shared input conventions are not." | The defense stands; the limitation gains "the disagreement is not in the numerical integration". |
| **(b)** | M1 ≈ M3, the engine disagrees | **Possible engine bug.** E14's conclusions are suspended: all of them if (−6, 0] is affected, otherwise the deep-tail anchored arm only. **Gate 3 reopens; Sidh decides.** | Becomes a disclosed, unresolved engine defect. | The quantified defense (E3 65.0%, E14 79.3%, F07) is withdrawn in the affected strata until resolved. |
| **(b′)** | M1 and M3 disagree | **Inconclusive.** Fix the checks; nothing changes. | Unchanged. | Unchanged. |

**6. Convention sensitivity** (Sidh's spec). Propose and fix a finite list from the CDM documentation
before running, report all, adopt none; a change of more than 10 pp in overall within-0.5 agreement is a
finding for Sidh. **The list itself is Claude's draft [to be re-confirmed by Sidh]:**
- **C0, baseline:** HBR = (t_span + c_span)/2, both covariances summed in one RTN frame.
- **C1:** `x_span` read as a radius, so HBR = t_span + c_span.
- **C3a / C3b:** the chaser covariance is rotated into the target's RTN frame about R by the crossing
  angle.
  - Circular-orbit approximation from `t_j2k_sma`.
  - The relative velocity is taken as chaser − target (C3a) or target − chaser (C3b).
  - The premise that each object's covariance is in its own RTN frame (the CCSDS CDM convention) is
    **not verified** against this dataset.
- **C4a / C4b, documented anchor:** Pc(k·C) vs `max_risk_estimate`, with k = `max_risk_scaling` as a
  variance factor (C4a) or a sigma factor (C4b). Rows with k ≤ 0 are excluded. This bears on E14's
  covariance-scale semantics.
- **C2, dropped:** the 2 m chaser minimum was found already applied in the data (`c_span` ≥ 2.0
  everywhere), but that check ran on data now lost [to be re-confirmed by Sidh; re-check on
  re-ingested data].

All are run with the engine by changing its inputs only. Within-0.5 agreement is reported per set and
per stratum, against `risk` (C0, C1, C3a, C3b) or against `max_risk_estimate` (C4a, C4b).

**7. Mechanics** [to be re-confirmed by Sidh].
- The independent methods get unit tests against analytic isotropic cases first.
- One `kc` subcommand writes `reports/tables/pcv_*.csv` and a provenance sidecar (commit, base config
  hash, this YAML's SHA-256, seeds, timings).
- **No existing pipeline code changes**, and the base config hash is unchanged.
- **Prerequisite:** the lost `data/raw` must be re-ingested, and E3's `e3_full_comparison` table
  regenerated, before any of this can run.

**Reconstructed by:** Claude Code, per Sidh's 2026-10-14 instruction.


### 2026-10-14 — Date provenance: git commit dates are authoritative; 35 of 67 dated headings differ from their commit dates

**Status:** ANNOTATION by Claude Code, per Sidh's 2026-10-14 instruction. It replays an annotation lost with
the D: folder (see the 2026-10-14 incident entry in the Observations Log), **recomputed from the clone**.
**No heading is edited.**

**Rule.** Where a heading's date and the git commit that introduced it disagree, **the git commit date is
authoritative**. Some headings were dated in drafts written without access to a clock.

**Method.** For each `### YYYY-MM-DD — ` heading, the introducing commit is the first commit whose
`DECISIONS.md` contains the heading's date and its first ~30 title characters (`git log -S`, author date,
IST). Matching on the full current title instead would date a retitled heading by its retitle. Computed
on branch `recover/2026-10-14` at `19ad5a4`.

**Result.** Of 67 dated headings:
- **32** match their commit date (including this branch's two entries dated 2026-10-14);
- **26** are dated **after** the commit that introduced them, by 2–5 days;
- **9** are dated **before** it.

Headings dated **after** their commit:

| heading date | introduced in | Δ days | entry |
|---|---|---|---|
| 2026-09-15 | `232a0de` 2026-09-10 23:26 | -5 | Phase 3 Design Review: Q-CONF-01 (calibration unit) |
| 2026-09-15 | `232a0de` 2026-09-10 23:26 | -5 | Phase 3 Design Review: Q-SEL-01 (weight construction) |
| 2026-09-15 | `232a0de` 2026-09-10 23:26 | -5 | Phase 3 Design Review: Q-SEL-03 (weight diagnostics, clipping, and positivity) |
| 2026-09-15 | `232a0de` 2026-09-10 23:26 | -5 | Phase 3 Design Review: Q-STAT-04 (multiple-comparison policy) |
| 2026-09-15 | `232a0de` 2026-09-10 23:26 | -5 | Phase 3 Design Review: Q-PUB-04 (pre-registration mechanism) |
| 2026-09-15 | `232a0de` 2026-09-10 23:26 | -5 | Phase 3 blocking gate cleared |
| 2026-09-16 | `7ccf97f` 2026-09-11 12:21 | -5 | GATE 2 DECISION: Contribution 1 (weighted conformal correction) |
| 2026-09-16 | `87a48bf` 2026-09-12 14:52 | -4 | E12 (CQR) manuscript disposition + cross-experiment synthesis of the weight… |
| 2026-09-16 | `87a48bf` 2026-09-12 14:52 | -4 | Q-LBL-02: covariance-rescaling grid semantics (label-noise, E14) |
| 2026-09-16 | `87a48bf` 2026-09-12 14:52 | -4 | Q-LBL-03: rescaled labels used for evaluation only (label-noise, E14) |
| 2026-09-16 | `2c21661` 2026-09-12 19:45 | -4 | Assumption A4 / Q-LBL-01: PARTIAL HOLD → scoped M7; Q-DATA-05 resolved with it |
| 2026-09-18 | `ff6b972` 2026-09-15 02:08 | -3 | GATE 3 DECISION: Contribution 2 (label-noise sensitivity) + Venue Tier |
| 2026-09-18 | `3c40917` 2026-09-15 15:47 | -3 | E15 design review (Gate 3 binding requirement): high-risk lens, one-sided b… |
| 2026-09-19 | `cc67cf8` 2026-09-17 11:15 | -2 | Expanded E15 design decisions: Q-METH-04 revised to {2-day, 3-day} on the o… |
| 2026-09-16 | `3bc9c20` 2026-09-11 13:13 | -5 | E12 CQR: large efficiency gain, but a genuine coverage negative (failure cr… |
| 2026-09-16 | `e636d34` 2026-09-12 20:08 | -4 | PRE-REGISTRATION: E14 label-noise sensitivity protocol |
| 2026-09-16 | `e636d34` 2026-09-12 20:08 | -4 | AMENDMENT to the E14 pre-registration: the anchored arm is undefined at the… |
| 2026-09-16 | `7c9c50d` 2026-09-12 20:56 | -4 | E14 label-noise sensitivity: Contribution 1's claim is robust, but for a re… |
| 2026-09-18 | `fc03e5c` 2026-09-15 16:07 | -3 | PRE-REGISTRATION: E15 decision-cost protocol (turning the E15 design review… |
| 2026-09-18 | `73b7abc` 2026-09-16 01:37 | -2 | PRE-REGISTRATION: expanded threshold-based decision analysis (E15 expansion… |
| 2026-09-19 | `d43b5fc` 2026-09-17 11:18 | -2 | AMENDMENT to the expanded threshold pre-registration: implementing the {2-d… |
| 2026-09-18 | `504dfbf` 2026-09-15 17:14 | -3 | E15 decision cost: conformal calibration changes no matched-budget decision… |
| 2026-09-18 | `b020061` 2026-09-16 01:42 | -2 | EXTENSION of the E15 matched-budget finding: rank invariance (Proposition 1… |
| 2026-09-19 | `21a9c9a` 2026-09-17 17:12 | -2 | Expanded E15 threshold analysis over lead times (E16 merged): P1 holds exac… |
| 2026-09-16 | `7ccf97f` 2026-09-11 12:21 | -5 | GATE 2 (E9–E11 review): GO, scoped to two-sided coverage |
| 2026-09-18 | `ff6b972` 2026-09-15 02:08 | -3 | GATE 3 (E11–E14 review): GO, venue tier Q2 confirmed as firm target |

Headings dated **before** their commit:

| heading date | introduced in | Δ days | entry |
|---|---|---|---|
| 2026-08-01 | `3048f19` 2026-08-02 02:58 | +1 | Q-COMP-01: compute inventory (factual record, not a judgement) |
| 2026-08-01 | `3048f19` 2026-08-02 02:58 | +1 | CONFLICT FLAGGED: `feature_dictionary.yaml`'s `risk` verdict vs. E6/E7 as s… |
| 2026-08-01 | `3048f19` 2026-08-02 02:58 | +1 | E6/E7 decision rule: a validation-selected promotion threshold — PROPOSED |
| 2026-08-01 | `08d03ca` 2026-08-31 19:09 | +30 | E6/E7: both learned point predictors are MUCH WORSE than persistence |
| 2026-08-01 | `08d03ca` 2026-08-31 19:09 | +30 | E8: the expected coverage deficiency is CONFIRMED |
| 2026-09-01 | `6f01910` 2026-09-02 03:37 | +1 | PRE-REGISTRATION (written BEFORE any re-run): risk_history audit outcome |
| 2026-09-01 | `6f01910` 2026-09-02 03:37 | +1 | Phase 3 scope addition: persistence (E5 LRP) as a fourth conformal base lea… |
| 2026-09-22 | `023f7f1` 2026-10-01 19:11 | +9 | E18 (final manuscript consolidation): deferred fixes verified, artifact set… |
| 2026-10-01 | `105cedd` 2026-10-02 00:27 | +1 | E8 inclusion check RESULT: identical → MC-dropout joins E17 H1; existing ro… |

Seven of the nine are 1-day gaps where the commit was made after midnight. Two are larger:
- the E6/E7 and E8 findings are headed 2026-08-01 but were first committed 2026-08-31 (+30 d);
- the E18 entry is headed 2026-09-22 but was first committed 2026-10-01 (+9 d).

**Pre-registration order is set by commit ancestry, not by heading dates.** Re-verified from the clone with
`git merge-base --is-ancestor`: each pre-registration commit below is an ancestor of, and earlier than,
its result commit.

| pre-registration | result | gap |
|---|---|---|
| E14 `e636d34` | `7c9c50d` | 48 min |
| E15 `fc03e5c` | `504dfbf` | 67 min |
| expanded E15 `73b7abc` | `21a9c9a` | about 40 h |
| its amendment `d43b5fc` | `21a9c9a` | about 6 h |
| extended grid `f2ef40e` | `6e8debd` | 11 min |
| E8 inclusion `145b10c` | `b1a2580` | 28 min |

**Recorded by:** Claude Code.


### 2026-10-14 — PENDING IMPLEMENTATION: the RESTORED wording, and the reproduce-all design decisions

**Status:** DECISIONS by Sidh, recorded by Claude Code on 2026-10-14 as **pending implementation**. **No
code is written by this entry.** Both items were decided in the brief that followed the 2026-10-02
checkpoint.
- Item (a) was implemented locally in commits `c9132b9` and `32ecbb2`, lost with the D: folder before
  being pushed (see the 2026-10-14 incident entry in the Observations Log).
- Item (b) was never recorded before the loss.

Every code fact cited below was verified in the clone at `1e475e5`.

---

**(a) The RESTORED wording: to be re-applied after the result tables are regenerated.**

*The decision (Sidh).*
- Wherever "restores" or "restored" describes a learned-model cell whose rule-weighted point estimate is
  below nominal, the text must say what the verdict means.
- **RESTORED means under-coverage is no longer established; it does not mean coverage reaches nominal.**
- Persistence is the only learner whose weighted interval lies wholly above nominal in the headline cells
  (two-sided, 90%).

*Where it applies.*
- **F04 caption.**
  - The first sentence says weighting removes naive split conformal's established two-sided
    under-coverage, instead of saying it "restores" coverage.
  - Panel (a) names persistence as the only learner wholly above nominal, and lists the learners whose
    weighted point estimate stays below nominal.
  - Panel (b) adds, per bootstrap scheme, the cells whose weighted interval is wholly at or above nominal
    and the cells whose point estimate is below nominal.
  - Every count and list is **computed from the verdict table at build time** and guarded by `_require`,
    including "persistence is the only learner wholly above nominal at the primary level".
- **F11 caption and figure label.**
  - The caption says "meets the restoration criterion in N of 4 cells" and qualifies the RESTORED cell
    when its weighted point estimate is below nominal.
  - The figure adds a muted label "weighted point estimate below nominal" to any such cell.
- **`REVIEWER_CHECKLIST.md`:** the N1 "strengthened since drafting" line (line 17) and the M8 "finding, stated
  plainly" line (line 127).
- **`README.md`:** the Gate 2 line and the E17 "restores 1 of the 4" line.
- **`DECISIONS.md`:** append-only annotations on the RESOLVED Gate 2 entry, the Gate 2 outcome line, the
  E17 findings entry and the E8-inclusion result entry.
  - Their numbers must be **read from the regenerated tables**, not copied from the lost commit.
- **F05 and F06 were checked and need no change:** F05 states non-restoration only, and F06 makes no
  restore claim.

*Allowed changes:* captions, figure label text, markdown tables that embed captions, and the manifest.

*Required check:* every CSV, including both verdict tables, SHA-256-identical before and after. Then
`kc manuscript` rebuilt on a clean tree, with the manifest committed.

*Why it is not re-applied now.* The captions are generated from `reports/tables/`, which was lost, so
they cannot be rebuilt or byte-checked. The wording is applied only once the tables exist again.

---

**(b) reproduce-all design decisions (Sidh).**
1. **Output hashing.** The manifest records the SHA-256 of **every output file** at a tagged release: all
   result tables and every manuscript figure and table, not only each artifact's source tables (which is
   all `reports/manuscript_manifest.json` records today).
2. **Canonical reference.** The reference is a **container run**. Windows results are compared with it
   under a tolerance that is **measured first, then decided by Sidh**.
3. **Measure before change.** Each of the following is run, diffed against the published outputs, and
   reported **before** any change is adopted:
   - torch thread pinning. `sequence.py:173` pins threads to 1 only around training;
   - the torch `warn_only` setting. `sequence.py:39` calls
     `torch.use_deterministic_algorithms(True, warn_only=True)`;
   - the `read_csv` parser change. 10 `pd.read_csv` calls in `src/kelvins_conformal` don't pass
     `float_precision="round_trip"`.
4. **Hardcoded literals** are replaced by computed or saved quantities during the full run. Known cases,
   verified in the clone:
   - the persistence 65.9% zero-atom, a constant in `decision_runner.py:71` and `threshold_runner.py:74`;
   - the original-grid 62.3% / 54.2% in `05c_threshold_analysis.ipynb` §7b, plus `decision.py:396` and
     two `manuscript.py` notes;
   - E3's 65.0% in `04_labelnoise.ipynb`;
   - E14's label-shift size, which was printed by the E14 run but never saved (`manuscript.py:937`).

   F02b also cannot be regenerated: E8's per-event predictive distributions were never saved
   (`manuscript.py:500`).
5. **HEAD-reproduction audit.** The first full run doubles as the reproduction audit for the stages whose
   reproduction at HEAD has never been checked: **E1, E3–E11, E14, E15 and E15b**.
6. **CI and Docker, as proposed.**
   - Pin Python **3.13.11** in CI and the Dockerfile: the result sidecars record 3.13.11, but CI installs
     3.11 (`ci.yaml:31`) and the Dockerfile uses `python:3.11-slim-bookworm` (`Dockerfile:5`).
   - Add `--extra models` to the Docker sync.
   - Remove the `|| uv sync` fallback from `Dockerfile:19`.
   - Set `OMP_NUM_THREADS`, `MKL_NUM_THREADS` and `OPENBLAS_NUM_THREADS` to 1 in the container.

**Consequence of the D: loss for item 3.** "The published outputs" no longer exist as files. Until the
first full run regenerates them, a measure-before-change diff can be checked only against values quoted
in this log, the committed captions and manifest, and `REVIEWER_CHECKLIST.md`. What reference that run
should be held to is Sidh's decision.

**Recorded by:** Claude Code.


### 2026-10-15 — AMENDMENT (pending Sidh's confirmation): the first reproduction audit is native Windows; the container run follows

**Status:** AMENDMENT to item (b)2 of the 2026-10-14 "PENDING IMPLEMENTATION" entry, recorded by Claude Code
per Sidh's 2026-10-15 instruction. **Pending Sidh's confirmation.** No code changes.

**The amended decision.**
- **Before:** "The canonical reference is a container run. Windows results are compared with it under a
  tolerance that is measured first, then decided by Sidh."
- **After:**
  1. **First audit, native Windows.** It runs with Python 3.13.11 and tests **byte identity** against
     every committed SHA-256.
  2. **Then the container run.** It is compared against the **regenerated Windows outputs** under a
     tolerance measured at that time.

**Why.**
- **Every committed byte-level reference was produced on Windows with Python 3.13.11.** That covers the
  manuscript manifest's `source_sha256`, the 05c sidecar, and E17's `4a35a92` sidecar.
  - All 13 committed provenance sidecars record `"python": "3.13.11"`.
  - The sidecars do not record the operating system. The only development machine in the record is
    Windows 11 (the Q-COMP-01 compute inventory).
- **The outputs those hashes describe were lost with the D: folder** (2026-10-14 incident entry). Nothing
  else is left to compare a container's outputs against.
- **A container run first could not tell two things apart:** a platform or toolchain difference, and a
  failure of the code to reproduce its own published bytes. A native Windows run on the same interpreter
  version is the only setting in which byte identity with the committed hashes is a fair test.
- **Once the Windows outputs are regenerated** and checked against those hashes, they become the
  reference the container run is measured against.

**Unchanged:** every other item of the 2026-10-14 reproduce-all record.

**Recorded by:** Claude Code. **Awaiting confirmation by:** Sidh.


### 2026-10-23 — E1–E3 regenerated natively: 3 of 3 committed hashes and 57 of 57 committed numbers reproduced

**Status:** REPORTED by Claude Code, per Sidh's 2026-10-23 instruction. This is the first stage of the
native-Windows reproduction audit (2026-10-15 amendment, pending confirmation). **No decision is taken
here.**

**Run.**
- `kc audit` (E1–E3) on 2026-10-23, at commit `2aaa0d7`, config `00d1cb2d…`.
- Python 3.13.11 (the system interpreter) on Windows 11, in a fresh clone at `E:\EDI-1\repo`, with an
  environment installed by `uv sync --locked` with the `models`, `notebooks` and `dev` extras.
- Raw data re-ingested by `kc ingest`. The zip's md5 `d19dc8875229f2f6893253c38adddc87` equals
  `config/default.yaml`.

**Per-stage wall-clock**, from timestamped CLI output (per-cell timings are not available, because the
CLI deletes the executed notebook):

| stage | duration |
|---|---|
| CLI and kernel startup | 35 s |
| `00_data_audit.ipynb` (E1 + E2, including building `events.parquet`) | 86 s |
| `00b_pc_spike.ipynb` (E3) | 35 s |
| total | 157 s |

Commit headroom never fell below 13.87 GB (limit 38.18 GB).

**Byte level — 3 of 3 reproduced.**
- Every committed SHA-256 covering E1–E3 is reproduced exactly: `e1_cutoff_rule_verification`,
  `e1_high_risk_prevalence` and `e1_two_sample_tests`, against the manuscript manifest's
  `source_sha256`, which hashes file bytes.
- No other E1–E3 output had a committed hash.
- The 20 regenerated tables, `events.parquet` and the `data/raw` files are now hashed in
  `reports/hashes/` (`c324d62`): 3 are "reproduced", every other entry is "first-recorded".

**Number level — 57 of 57 reproduced.** Every number in the Phase 0 findings entry (DECISIONS lines
586–626) and its restatements matches, compared at the precision it was written to:
- DECISIONS lines 285, 292, 295, 851, 1215, 1458, 1460 and 1729;
- the F01 caption (`reports/manuscript_captions.md` line 7).

The numbers cover event and feature counts, the cutoff rules, recency shares, high-risk prevalence and
enrichment, KS p-values, mission counts, floor mass, the E2 feature tally, field missingness, and every
E3 agreement, CI, test statistic and stratum figure.

**First recorded, not reproduced.** Two E3 quantities had no committed value:
- **MAE log10, full sample: 1.37655** (1.3765537488229966);
- **median |Δ|, full sample: 0.23074** (0.23074145341466945).

They are recorded here for the first time. A later run can reproduce them; this one could not.

**Other checks.**
- `events.parquet` holds **one row per CDM**: 187,118 = 162,634 train + 24,484 test, across 15,321
  events. That equals the CDM totals implied by `e1_cdms_per_event` (events × mean CDMs per event), a
  first-recorded table.
- The slow test `test_splits_leakage.py::test_real_train_test_events_are_disjoint` passes.
- The `data/raw` file md5s equal the values shown in this session from the `PROVENANCE.json` lost with
  the D: folder. That earlier record survives only in the session transcript; it was never committed.

**Sidecars: not committed.** `kc audit` rewrote the two tracked sidecars, and only three fields differ
in each:

| field | committed | regenerated |
|---|---|---|
| `git_commit_sha` | "UNAVAILABLE (working tree is not a git repository)" | `2aaa0d7…` |
| `config_hash` | `9c732558…` | `00d1cb2d…` |
| `executed_utc` | 2026-08-01 | 2026-10-23 |

The committed originals were restored. The regenerated copies are kept outside the repository, in
`E:\EDI-1\regenerated_sidecars\`, with SHA-256s.

**What this does not show.**
- **E4–E18 are untested.** No stage past E3 has been regenerated.
- **One machine and one OS.** The run is on the machine the D: project ran on (Windows 11), with the
  same interpreter version. Byte identity on any other machine or OS, including the container, is
  not shown.
- **E1–E3's original run predates git.** The comparison is against the committed hashes and numbers,
  not against the original files, which are lost.

**Reported by:** Claude Code.


### 2026-10-23 — E5 record mismatch: "42.6% of training events" (line 669) is not what the code measures, and cannot be reproduced

**Status:** FINDING, recorded by Claude Code from the native regeneration of E5 on 2026-10-23 (`266badf`,
config `00d1cb2d…`). Append-only: line 669 is not edited.

**The committed statement** (E5 findings entry, line 669, introduced in `4d9f38b`): "for 42.6% of
training events `r_{-2}` *is* the target CDM and the baseline is exact by construction".

**Where "42.6%" comes from.** It occurs exactly once in history: `git log --all -S"42.6%"` finds only
`4d9f38b`, which adds line 669. No notebook, `src/` file or plan document has ever contained it. The
committed notebooks store no outputs, so the original printed value is not recoverable.

**What the code prints.** `notebooks/01b_baseline_validation.ipynb` cell 12 is unchanged since
`4d9f38b`. Regenerated, it prints "training events where r_-2 IS the target CDM (zero error by
construction): 7,891 of 11,942 (66.1%)".
- **Numerator:** `np.isclose(r_minus_2, y_true)`, i.e. events whose latest pre-cutoff risk **value**
  equals the target risk value.
- **Denominator:** 11,942, the training events with an admissible pre-cutoff CDM (13,154 minus 1,212
  with none; `baselines.build_baseline_frame`).
- **The label overstates the measure.** Of the 7,891, **5,124 are both at the −30 floor** (two
  different CDMs with the same sentinel value). Only 2,767 are equal and not both at the floor.

**Candidate definitions, computed read-only. None gives 42.6%:**

| definition | share |
|---|---|
| value equality, ÷ 11,942 (the code's measure) | 66.08% |
| the same 7,891, ÷ 13,154 | 59.99% |
| identity — the final CDM itself lies at or beyond the 2-day cutoff, so the pre-cutoff CDM *is* the target CDM — ÷ 11,942 | 25.54% |
| identity, ÷ 13,154 | 23.19% |

**Conclusion:** the committed 42.6% and the regenerated 66.1% do not measure the same thing on any
reading found, and 42.6% cannot be reproduced. The E5 entry's qualitative point stands as recomputed:
LRP is exact by construction for a large share of unfiltered training events, which deflates MSE_HR.
Unfiltered L = 0.0964 (committed 0.096) reproduces. The specific percentage does not.

**Touches a Gate 1 decision input? No.** Gate 1's E5 inputs are the seven published quantities and
their tolerance, all reproduced. Line 669 is a diagnostic of the unfiltered-train anomaly, not an input.

**Reported by:** Claude Code.


### 2026-10-23 — E4 record mismatch: "calibration term (0.58–0.82 pp) at every fraction" (line 696)

**Status:** FINDING, recorded by Claude Code from the native regeneration of E4 on 2026-10-23
(`266badf`, config `00d1cb2d…`). Append-only.

**The terms, as `power.py` defines them.**
- **calibration term** = `beta_sd_pp`, the SD (pp) of Beta(n_cal + 1 − ℓ, ℓ) with ℓ = ⌊α(n_cal + 1)⌋:
  the spread of conditional coverage across calibration draws;
- **test-set term** = 100·√(p(1−p)/n_test).

Both are **standard deviations**. The reported precision is a different quantity: the **median
Clopper–Pearson half-width** of k/150, where k is the simulated number of covered high-risk events.

**Regenerated calibration terms (pp)**, from `e4_marginal_precision`:

| nominal | 10% (n_cal 1,315) | 20% (2,631) | 30% (3,946) |
|---|---|---|---|
| 80% | 1.102 | 0.779 | 0.636 |
| 90% | 0.825 | 0.584 | **0.477** |
| 95% | 0.597 | 0.424 | 0.347 |

- **"0.58–0.82" matches only the 90% values at the 10% and 20% fractions.** The 30% value, 0.477, lies
  outside it.
- No nominal level has all three fractions inside 0.58–0.82. **"At every fraction" is not reproduced.**
  The table is deterministic: two runs on this machine are byte-identical.

**Why the half-width barely moves, reconciled.**
- The calibration term adds **in quadrature** with the test-set term (2.449 pp at 90%):
  - √(0.825² + 2.449²) = 2.585 pp;
  - √(0.477² + 2.449²) = 2.496 pp;
  - a 0.09 pp change in total spread; the simulated "sd of estimate" moves 2.578 → 2.500.
- The median CP half-width does not include that spread at all. The median simulated k is 135
  (90.00%) at every fraction, so the median half-width is exactly CP(135, 150) = 5.1255 pp at all three.
  For reference, k = 134 gives 5.2613 and k = 136 gives 4.9834.
- So the E4 conclusion "<0.01 pp" (in fact 0) holds, and a falling calibration term is consistent with
  it.

**Touches a Gate 1 decision input? No.** Gate 1 rests on the marginal half-width (5.13 pp at
n_HR = 150) and the merge threshold (200 > 150), both reproduced. The calibration-term range is
supporting text for "precision is limited by the evaluation set". That statement still holds, with the
range corrected to 0.48–0.82 pp at 90%.

**Reported by:** Claude Code.


### 2026-10-23 — Gate 1 wording: the "0.001 criterion" does not cover CRP

**Status:** FINDING (wording), recorded by Claude Code. Append-only: the Gate 1 entry is not edited.

**The record.**
- **The Gate 1 entry** ("2026-08-01 — GATE 1 (E1–E5 review)", paragraph "E5 agreement tolerance
  RESOLVED") reads: "The 0.001
  absolute-difference criterion is confirmed as adequate — all 7 published quantities matched well
  within it."
- **The E5 pre-registration** (lines 514 and 519) sets ≤ 0.001 for the six LRP quantities and
  **≤ 0.05 for CRP L**, "since 2.5 is given to 2 significant figures only".
- **CRP L differs by 0.0041** (2.504140 vs 2.5; committed at line 657, and reproduced natively on
  2026-10-23). That is within its own 0.05 tolerance but not within 0.001. Six of the seven quantities
  are within 0.001.

**Reading.** Every quantity met the tolerance pre-registered for it, so the substance of the
resolution holds. The sentence's premise, that all seven were within 0.001, is imprecise for CRP.

**Touches a Gate 1 decision input? Yes.** It is the factual basis the Gate 1 entry gives for resolving
the E5 tolerance. Under the pre-registered per-quantity tolerances the outcome is unchanged. Whether
the Gate 1 entry needs an annotation is Sidh's call.

**Reported by:** Claude Code.


### 2026-10-23 — Provenance: E4/E5 ran under a sixth config hash, `59c7bedf…`, committed in `4d9f38b`

**Status:** FINDING (provenance), recorded by Claude Code. Append-only.

**The committed sidecars.** `reports/01_power_analysis_provenance.json` and
`reports/01b_baseline_validation_provenance.json` record:
- `git_commit_sha` = `5a309ac`;
- `config_hash` = `59c7bedf6a284b2097c07583fca1044aac5b9a9d508c35fd5fb3d77667728f86`;
- executed 2026-08-01 at 06:17 UTC (11:47 IST).

**Locating the config.** Hashing every historical `config/default.yaml` with `compute_config_hash`
gives:
- `59c7bedf…` is exactly the config committed in **`4d9f38b`** (11:53 IST, about 6 minutes after the
  runs);
- `5a309ac`'s own config hashes to `9c732558…`, which is E1/E3's.

So E4/E5 ran on an uncommitted working tree whose config was later committed in `4d9f38b`, while the
sidecar records HEAD as `5a309ac`. Earlier lists of historical config hashes named five
(`9c732558`, `eb89df79`, `30b803eb`, `7d6ccea5`, `00d1cb2d`), taken from the manuscript manifest, which
does not cover E4/E5. **`59c7bedf` is a sixth.**

**Touches a Gate 1 decision input? Yes — its provenance, not its values.** The E4/E5 reports are Gate 1's
evidence. The values Gate 1 rests on reproduce natively under `00d1cb2d`. The commit-level provenance
of those original runs is limited, though: their code and config entered git only after the run, in the
same commit as their results.

**Reported by:** Claude Code.


### 2026-10-23 — E4–E5 regenerated natively: deterministic on this machine; 60 of 62 committed numbers reproduced; no committed hashes existed

**Status:** REPORTED by Claude Code, per Sidh's 2026-10-23 instruction. This is the second stage of the
native-Windows reproduction audit (2026-10-15 amendment, pending confirmation). **No decision is taken
here.**

**Runs.** `kc power` (E4) and `kc baselines` (E5) ran on 2026-10-23, at `266badf` with config
`00d1cb2d…`, on Python 3.13.11 and Windows 11, in `E:\EDI-1\repo`. Wall-clock:

| command | run 1 | run 2 |
|---|---|---|
| `kc power` (E4) | 4 min 8 s (13 s startup + 3 min 55 s notebook) | 2 min 3 s |
| `kc baselines` (E5) | 13 s (4 s startup + 8 s notebook) | 20 s |

Commit headroom never fell below 12.42 GB (limit 38.18 GB).

**Byte level.** No earlier committed hash covers any E4 or E5 output: the manuscript manifest has no
E4/E5 entries, and the sidecars carry no table hashes. The 14 regenerated tables are recorded as
`first-recorded` in `reports/hashes/E4-E5.sha256.csv`.

**Determinism.** Each command ran twice, with run 1's outputs copied aside before run 2. Of 22 output
files, **16 are byte-identical**: all 14 tables and both PNG figures. The six differences are run
metadata only: `executed_utc` in the two sidecars; `/CreationDate` in the two PDFs; and in the two HTML
reports, `executed_utc`, the kernel's temp path in a warning, and one printed output split into two
output blocks.

**This shows determinism on this machine. It does not show reproduction of the original 2026-08-01
runs**, whose outputs were lost and were never hashed.

**Number level — 60 of 62 committed numbers reproduced**, compared against the E4 findings entry
(lines 681–723), the E5 findings entry (646–680), the E5 pre-registration (503–533) and the Gate 1
entry. The marginal precision, the per-mission table, the merge threshold, the bootstrap degeneracy and
all seven published E5 quantities with their stated tolerances reproduce. The two mismatches, the Gate 1
"0.001" wording and the `59c7bedf` provenance are each recorded in the four 2026-10-23 entries directly
above.

**Sidecars: not committed.** In each, only `git_commit_sha` (`5a309ac` → `266badf`), `config_hash`
(`59c7bedf…` → `00d1cb2d…`) and `executed_utc` differ. The originals were restored. The regenerated
copies are kept outside the repository, in `E:\EDI-1\regenerated_sidecars\`.

**Reported by:** Claude Code.


### 2026-10-24 — Pc pre-registration checklist items 1, 3 and 12 confirmed as facts on re-ingested data

**Status:** RECORDED by Claude Code, per Sidh's 2026-10-24 instruction. These are facts checked on inputs
only: no Pc engine run, no independent method, no validation code. They concern three
"[to be re-confirmed by Sidh]" items in the reconstructed Pc validation pre-registration (2026-10-14).
**That entry is not edited**, and the other ten items stay open.

Checked on 2026-10-23 against the data re-ingested by `kc ingest` (file hashes in
`reports/hashes/data_raw.sha256.csv`):
1. **Item 1 — per-band population split: CONFIRMED.**
   - Stratifying the 2,167 official-test target-defining CDMs (`data.official_test_target_cdms`) by
     reported log10 risk with E3's edges (`pc_spike.risk_strata_edges` = [−30, −15, −10, −6, 0]) gives:
     floor 1,673; (−30, −15] **108**; (−15, −10] **138**; (−10, −6] **98**; (−6, 0] 150.
   - The drafted split 108 / 138 / 98 holds, and the total matches.
2. **Item 3 — E3 row matching: CONFIRMED, on today's regenerated comparison table.**
   - All 100 rows of `reports/tables/e3_full_comparison.csv` are training-pool CDMs.
   - Each matches exactly one raw training row on `(event_uid, time_to_tca)`.
   - The stored `reported` value equals the raw `risk` exactly in 100 of 100.
   - **The table used is the one regenerated on 2026-10-23** (SHA-256 `4a2863cd…`, recorded as
     first-recorded in `reports/hashes/E1-E3.sha256.csv`), not the lost original. The regenerated E3
     reproduced every committed E3 number (2026-10-23 E1–E3 entry).
3. **Item 12 — `c_span` ≥ 2.0, the reason C2 was dropped: CONFIRMED.**
   - It holds for all 2,167 official-test target CDMs and all 162,634 training-pool CDMs.
   - The minimum is 2.0 in both, and no value is missing.

**Recorded by:** Claude Code.


### 2026-10-24 — Observation: E4's "half-width changes by <0.01 pp across calibration fractions" is a discrete-median artifact

**Status:** OBSERVATION by Claude Code. It is derived from the regenerated E4 numbers (2026-10-23, `266badf`,
config `00d1cb2d…`). **It is not a Gate 1 amendment.** It adds one point to the 2026-10-23 calibration-term
entry (`c4b5819`) without repeating its table.

**The point.**
- E4 reports precision as the **median** Clopper–Pearson half-width of k/150, where k is an integer.
- The `c4b5819` entry found the median simulated k is **135 at every calibration fraction**, so the
  median half-width is exactly CP(135, 150) = **5.1255 pp** at 10%, 20% and 30%.
- Because the median is a single integer outcome, this quantity **cannot respond to calibration size**
  unless the median k moves. The next values are CP(136, 150) = **4.9834 pp** (computed with
  `power.clopper_pearson_half_width_pp`) and CP(134, 150) = 5.2613 pp. The equality therefore says
  nothing about calibration size either way.

**Where the support actually lies.** The support for "precision is limited by the evaluation set, not the
calibration set" (E4 entry, lines 695–698) is the **quadrature calculation**, not the half-width
equality:
- √(cal² + test²) moves only from 2.585 to 2.496 pp as the calibration term falls from 0.825 to
  0.477 pp at nominal 90%;
- the test-set term, 2.449 pp, dominates throughout.

The `c4b5819` entry's sentence "the E4 conclusion '<0.01 pp' (in fact 0) holds" is accurate as
arithmetic, but it is not independent evidence for that conclusion.

**Recorded by:** Claude Code.


### 2026-10-24 — Observation: at exactly nominal coverage the half-width is 5.13 pp at any calibration size; near nominal, the 5 pp bar is met only above it

**Status:** OBSERVATION by Claude Code. It is derived from the regenerated E4 numbers. **It is not a Gate 1
amendment**: Gate 1 accepted 5.13 pp as sufficient and reports it as ±5.13 pp.

**The observation.**
- With n_HR = 150, an observed coverage of exactly nominal (90%, k = 135) gives a Clopper–Pearson
  half-width of **5.1255 pp**. That is a property of k and n alone, so it holds at every calibration
  size; the regenerated E4 shows it at all three fractions.
- Over all k from 0 to 150, the half-width is at most 5 pp only for **k ≥ 136** (CP(136, 150) =
  4.9834 pp; an observed coverage of **at least 90.67%, above nominal**) or for **k ≤ 14** (coverage
  ≤ 9.33%, the mirror case, irrelevant to a nominal-90% interval).
- **So at n_HR = 150, for any coverage near the nominal 90%, the pre-registered 5 pp bar could be met
  only if the observed coverage exceeded nominal.** No calibration size changes this.

**What this bears on.** It sharpens why Gate 1 found a 0.13 pp shortfall. The bar was not reachable at
nominal coverage with 150 high-risk events, whatever the calibration size. No decision follows from this
entry.

**Recorded by:** Claude Code.


### 2026-10-24 — Engine input-assembly approximation and the CDM standard

**Status:** FACTS ONLY, recorded by Claude Code per Sidh's 2026-10-24 instruction. Nothing is re-run. **E3's
and E14's conclusions stand as recorded.** No engine run, independent method or validation code was involved.

**1. What the engine does** (`src/kelvins_conformal/labelnoise/pc_foster.py`).
- **Docstring, lines 19–20:** "Each object's covariance is taken in a common RTN frame and summed directly
  (no inter-object frame rotation). This is the standard first-order treatment."
- **Lines 266–273:** `cov_t` and `cov_c` are each built as a 3×3 matrix by `position_covariance_rtn`
  (lines 49–66, "3x3 RTN position covariance from sigmas + position-position correlations").
- **Line 276:** `cov = (cov_t + cov_c) * float(covariance_scale)` — summed with no rotation between
  objects.
- **Lines 259–264:** the relative state is taken unchanged from `relative_position_{r,t,n}` and
  `relative_velocity_{r,t,n}`.
- **Line 278:** `hbr = 0.5 * (t_span + c_span)`.
- **Lines 280–282:** projection onto the plane perpendicular to the relative velocity.
- **E3 and E14 use this same assembly:**
  - E3: `00b_pc_spike.ipynb`, cell 11, `pf.recompute_pc_for_row(d, floor_sentinel=floor)`;
  - E14: `labelnoise/rescale.py`, lines 117–120, `recompute_pc_for_row(row, ..., covariance_scale=s)`.

**2. What the CDM standard specifies** (CCSDS 508.0-B-1, Blue Book, June 2013, including Technical
Corrigendum 2 of October 2021; read 2026-10-24).
- **§2.2, p. 2-1:** "Object1/Object2 covariances at TCA with respect to an object centered reference
  frame;" and "the relative position/velocity of Object2 with respect to an Object1 centered reference
  frame;"
- **p. 3-4:** "NOTE – Table 3-3 and table 3-4 will be used to define both Object1 and Object2 …"
- **Table 3-4, p. 3-9:** "Covariance Matrix in the RTN Coordinate Frame (see annex E for definition)".
- **Table 3-2, p. 3-3:** "The R component of Object2's position relative to Object1's position in the
  Radial, Transverse, and Normal (RTN) coordinate frame."
- **Annex E (informative), §E1, p. E-1** defines RTN as an "Object-centered coordinate system". It states
  the relative state "with components expressed in the Object1-centered RTN coordinate frame".
- **No sentence** in the text explicitly says that Object2's covariance is centred on Object2.

**3. What the dataset's sources say about frames — nothing.** Searched for frame, RTN, coordinate, ECI,
Object1 and CCSDS:
- **Dataset documentation** (`data/raw/raw_data/raw_data_2015-2019.txt`):
  - lines 29–30: "target refers to the ESA satellites while chaser refers to the space debris/object we
    want to avoid";
  - lines 44–49 and 60–80: components named radial, transverse (along-track) and normal (cross-track);
  - no frame and no Object1/Object2 mapping.
- **Kelvins paper** (arXiv:2008.03069v2):
  - §2, p. 3: the CDMs "are ascii files issued and distributed by the US-based Combined Space Operations
    Center (CSpOC)";
  - §3, p. 4: anonymisation transformed "position/velocity values in relative values … state with
    respect to the target";
  - no frame statement.
- **Zenodo record 10.5281/zenodo.4463683 description** (fetched 2026-10-24; the first request returned
  HTTP 403 "unusual traffic", and one retry succeeded): describes the dataset as CDMs "received by ESA
  from 2015 to 2019 … anonymised for distribution". **No frame statement and no Object1 mapping.**
- **Kelvins pages** (kelvins.esa.int/collision-avoidance-challenge/ and its data page, fetched
  2026-10-24): repeat the column documentation, including "target refers to the ESA satellites …". **No
  frame statement.**
- **kesslerlib/kessler** (FDL Europe 2020, a third-party library; README, `docs/*.rst`, `docs/index.md`
  and documentation notebooks, fetched 2026-10-24): **no frame statement.**
  - Its converter `kessler/data.py` (latest change `b80359304f`, 2025-04-24) maps `t_*` to
    `OBJECT1_C*` and `c_*` to `OBJECT2_C*`, and copies `relative_*` into CCSDS `RELATIVE_*` unchanged.
  - **This is kessler's own assumption in code, not documentation of the dataset. It does not verify
    either point.**

**4. Status.**
- **Whether the dataset's covariances and relative state follow the CCSDS conventions is unverified.**
  So is whether "target" is CCSDS Object1. None of the sources above settles either.
- If the dataset does follow the standard, line 276 adds two matrices expressed in different object-
  centred frames. **The effect of that on E3's agreement and on E14 is unmeasured.**

**5. How E3 and E14 depend on the engine**, quoted from the code.
- **E3's within-0.5 statistic** compares the engine's **absolute** floored log10 Pc with the reported
  `risk` (`00b_pc_spike.ipynb`, cell 11, lines 21–23):
  `comp["delta"] = comp["recomputed"] - comp["reported"]`, `comp["abs_delta"] = comp["delta"].abs()`,
  `comp["within_tol"] = comp["abs_delta"] <= TOL`.
  E14's `agreement_at_anchor` (`rescale.py`, lines 163–175) makes the same comparison at s = 1 over the
  eligible set.
- **E14's direct arm**, `"y_direct": np.maximum(unfloored, floor_sentinel)` (`rescale.py`, line 155),
  depends on the engine's **absolute** log10 Pc at scale s.
- **E14's anchored arm**, `y_anchored = np.where(anchored_defined, np.clip(y_reported + delta,
  floor_sentinel, 0.0), np.nan)` with `delta = unfloored - anchor` (lines 145–150), depends on the engine
  only through the **change** between scale s and s = 1. It is defined only where
  `np.isfinite(anchor) & (y_reported > floor_sentinel)` (line 140).
  - Both ends of that change are computed from the same assembled covariance and geometry. So the
    differencing cancels an offset common to both, but it does not by construction cancel an assembly
    effect that changes how log10 Pc responds to scaling.
  - That is a property of the formula, not a measured effect.

**Recorded by:** Claude Code.


### 2026-10-24 — PRE-REGISTRATION CONFIRMED (Sidh): Pc engine independent validation — checklist resolved, convention section replaced

**Status:** CONFIRMED by Sidh on 2026-10-24, recorded by Claude Code.
- **Committed before any validation code exists.**
- The reconstructed pre-registration (2026-10-14) is **not edited**. This entry resolves its
  "[to be re-confirmed by Sidh]" markers as set out below.
- `config/experiments/pc_validation.yaml`, which holds every numeric value, is updated in the same
  commit.
- No comparison has run, and none may run on any real event, real CDM or E3's sample until it is
  separately authorised.

**Checklist resolution** (numbering as in the 2026-10-23 checkpoint):

| # | term | resolution |
|---|---|---|
| 1 | per-band population split | **confirmed as fact** (2026-10-24 entry): 108 / 138 / 98 |
| 2 | draw procedure | **as drafted**: `default_rng(42)`, without replacement, strata in the listed order, uids sorted first |
| 3 | E3 row matching | **confirmed as fact**: 100 of 100 match on `(event_uid, time_to_tca)` with `reported == risk`, on the regenerated comparison table |
| 4 | E3 set reported separately | **as drafted**: a second set, not pooled |
| 5 | shared independent input assembly | **as drafted** |
| 6 | M1 tolerances | **as drafted** (`epsrel` 1e-10, `limit` 500), **plus**: non-convergence (quad `ier != 0`) is an **event-level failure** and is **never loosened afterwards** |
| 7 | M3 settings | **amended**: target relative SE **0.5%**. 1e6 samples, rerun once at 1e7 if missed. An event still above 0.5% at 1e7 is **"not informative"** for M3 |
| 8 | M2 settings | **as drafted**: chunks of 1e7, cap 1e8, stop at about 100 hits, a priori "not informative" if 100/Pc_M1 exceeds the cap; counted at relative SE ≤ 10%, judged within 3 SE |
| 9 | agreement rules | **amended**: engine evaluation errors **count as disagreements**; agreement **requires both M1 and M3** |
| 10 | RP4/M3 consequence wording | **deferred until after the result** |
| 11 | convention list | **replaced** by the convention section copied in full below, with C1 as a labelled negative control: exempt from the E3/E14 flag rule, governed by the insensitivity rule, with its per-stratum median change reported against +0.602 and **no pass/fail threshold** |
| 12 | C2 dropped | **confirmed as fact**: `c_span` ≥ 2.0 everywhere |
| 13 | mechanics | **as drafted**: unit tests on analytic cases first; one `kc` subcommand writing `pcv_*` tables; no change to the existing engine or pipeline |

**OPEN — not decided, and blocking classification only.** Item 9 requires agreement with **both** M1 and
M3. The checklist does not say how an event enters a stratum's agreement fractions when it has **no
valid independent value**: an M1 non-convergence (item 6), or an M3 "not informative" (item 7).
- `config/experiments/pc_validation.yaml` carries `missing_independent_value_policy: null`.
- The runner **refuses to classify** while it is null.
- Sidh decides this before any comparison is read. Nothing else depends on it.

**Implementation constants fixed now**, before any code or run, and recorded in the YAML:
- **M1 peak-search grid:** 2,001 points in t, used only to locate the peak that is factored out in log
  space and passed to quad as a breakpoint;
- **M3 draw chunk:** 1e6. It fixes the draw order from the per-event generator seeded 42 + sample index;
- **μ = 398600.4418 km³/s²** (WGS-84 GM), used only for C3's circular-orbit speed.

**Convention section (item 11), replacing §6 of the 2026-10-14 entry.** Copied in full from
`E:/EDI-1/scratch/proposed_convention_section.md` as confirmed. Its headings are demoted so they are not
read as log entries.

#### Convention sensitivity (§6) — as confirmed by Sidh on 2026-10-24

Drafted 2026-10-24 by Claude Code and confirmed by Sidh on 2026-10-24, with C1 set as a labelled negative
control. This section replaces §6 of the reconstructed pre-registration (2026-10-14). That entry is not
edited; this replacement is recorded in a new, dated, append-only entry, committed before any validation
code exists.

##### Disclosure

- **Where the conventions come from:** the CCSDS Conjunction Data Message standard (CCSDS 508.0-B-1,
  including Technical Corrigendum 2, October 2021), the dataset's own column documentation
  (`data/raw/raw_data/raw_data_2015-2019.txt`), and the Kelvins paper (Uriot et al., arXiv:2008.03069v2).
- **The outcome was known when the list was drafted.** E3's 65.0% within ±0.5 log10 (56.8% excluding
  floor-to-floor) was already known when C1, C3a/b and C4a/b were first drafted (2026-10-03 by that
  session's clock; that draft was lost before it was committed, so no git record of the date exists),
  and when this amendment was drafted. The list therefore cannot be called blind to the outcome it might move.
  What limits that exposure: each convention is justified only by the sources quoted below, all of them
  are run and reported, and none is adopted.

##### Sources (quoted from primary text, 2026-10-24)

| tag | source | text |
|---|---|---|
| S1 | CCSDS 508.0-B-1, §2.2, p. 2-1 | "Object1/Object2 covariances at TCA with respect to an object centered reference frame;" |
| S2 | CCSDS 508.0-B-1, §2.2, p. 2-1 | "the relative position/velocity of Object2 with respect to an Object1 centered reference frame;" |
| S3 | CCSDS 508.0-B-1, Table 3-2, p. 3-3 | "The R component of Object2's position relative to Object1's position in the Radial, Transverse, and Normal (RTN) coordinate frame. (See annex E for definition.)" (T, N and the velocity components are worded the same way) |
| S4 | CCSDS 508.0-B-1, p. 3-4 | "NOTE – Table 3-3 and table 3-4 will be used to define both Object1 and Object2 depending on the value of the keyword OBJECT which is specified in table 3-3." |
| S5 | CCSDS 508.0-B-1, Table 3-4, p. 3-9 | "Covariance Matrix in the RTN Coordinate Frame (see annex E for definition)" |
| S6 | CCSDS 508.0-B-1, Annex E (informative), §E1, p. E-1 | "RELATIVE_POSITION/RELATIVE_VELOCITY: Object2's position/velocity relative to Object1's position/velocity, calculated by taking the difference of the position and velocity vectors relative to the frame in which they are defined, with components expressed in the Object1-centered RTN coordinate frame at the time of closest approach." |
| S7 | CCSDS 508.0-B-1, Annex E, §E1, p. E-1 | "RTN Coordinate Frame: Object-centered coordinate system. The Object1-centered RTN coordinate frame: R (Radial) is the unit vector in the radial direction pointed outward from the center of the central body, T (Transverse) is the unit vector perpendicular to the R vector in the direction of the spacecraft velocity, and N (Normal) is the unit vector normal to the satellite's inertial orbit plane (in the direction of the satellite's angular momentum) that completes the right-hand coordinate frame (see figure E-1)." |
| D29–30 | dataset documentation, lines 29–30 | "Here, target refers to the ESA satellites while chaser refers to the space debris/object we want to avoid. … we replace t and c with the placeholder x." |
| D40–41 | dataset documentation, lines 40–41 | "max_risk_estimate: maximum collision probability obtained by scaling combined covariance" / "max_risk_scaling: scaling factor used to compute maximum collision probability" |
| D44–49 | dataset documentation, lines 44–49 | "relative_position_r: relative position between chaser & target: radial [m]" (likewise t, n, and relative_velocity_*) |
| D60–80 | dataset documentation, lines 60–80 | "x_sigma_r: covariance; radial position standard deviation (sigma) [m]"; "x_ct_r: covariance; correlation of transverse (along-track) position vs radial position" |
| D88 | dataset documentation, line 88 | "x_j2k_sma: semi-major axis [km]" |
| D90 | dataset documentation, line 90 | "x_span: size used by the collision risk computation algorithm (minimum 2 m diameter assumed for the chaser) [m]" |
| K3 | Kelvins paper, §3, p. 4 | "This involved transforming absolute time stamps and position/velocity values in relative values, respectively, in terms of time to TCA and state with respect to the target." |
| K3b | Kelvins paper, §3, p. 4 | "the maximum collision probability obtained by scaling combined target-chaser covariance" |
| Z | Zenodo record 10.5281/zenodo.4463683, description (fetched 2026-10-24; the first request returned HTTP 403 "unusual traffic", one retry succeeded) | "The dataset is a collection of Conjunction Data Messages (CDMs) received by ESA from 2015 to 2019. The CDMs have been anonymised for distribution." No frame statement and no Object1 mapping. |
| KP | kelvins.esa.int/collision-avoidance-challenge/ and its data page (fetched 2026-10-24) | Repeats the column documentation, including "Here, target refers to the ESA satellites while chaser refers to the space debris/object we want to avoid." No frame statement. |
| KK | kesslerlib/kessler README, `docs/*.rst`, `docs/index.md` and documentation notebooks (FDL Europe 2020, third-party; fetched 2026-10-24) | No frame statement. `docs/notebooks/basics.ipynb`: "we built a specific converter that takes care of the conversion from the Kelvins format to standard CDM format." |
| KC | kesslerlib/kessler `kessler/data.py`, `kelvins_to_event_dataset` (third-party **code**, latest change `b80359304f`, 2025-04-24) | `cdm['RELATIVE_POSITION_R'] = kelvins_cdm['relative_position_r']` (and T, N, and velocity components, copied unchanged); `cdm['OBJECT1_CR_R'] = kelvins_cdm['t_sigma_r']**2.`; `cdm['OBJECT2_CR_R'] = kelvins_cdm['c_sigma_r']**2.` This is kessler's own mapping assumption, not documentation of the dataset. |

None of the dataset documentation, the Kelvins paper, the Zenodo description, the Kelvins pages or the
kessler documentation names any reference frame or maps target or chaser to Object1/Object2. A search for
"frame", "RTN", "coordinate", "ECI", "Object1" and "CCSDS" finds nothing relevant. Only kessler's converter
code (KC) assumes a mapping: target to OBJECT1, and relative vectors carried over unchanged.

##### The conventions

All conventions run through the **engine** (`labelnoise/pc_foster.py`), changing its inputs only. C0
stays the engine baseline. Agreement is the fraction within ±0.5 log10 of `risk` (C0, C1, C3a, C3b) or
of `max_risk_estimate` (C4a, C4b), reported per set (official-test sample; E3's 100) and per stratum.

###### C0 — engine baseline (unchanged)
- **Source:** `pc_foster.py` lines 19–22 and 266–282; D90; D44–49; D60–80.
- **Premises:**
  1. Both objects' covariances and the relative vectors are in **one common frame**, and are summed
     directly (`cov = (cov_t + cov_c) * s`, line 276).
     - **Not verified, and contrary to the CCSDS convention:** S1/S4/S5 give each object's covariance in
       an object-centered RTN frame. If the Kelvins fields follow CCSDS, C0 omits the rotation between the
       target and chaser frames. This is the documented first-order approximation (lines 19–20).
  2. `x_span` is a diameter, so HBR = (t_span + c_span)/2.
     - **Partly supported:** D90 calls the chaser's 2 m floor a "diameter".
     - **Not verified for the target.**
- **Computation:** none new. This is the E3/E14 code path.
- **What its result changes:** nothing; it is the reference row.

###### C1 — NEGATIVE CONTROL: `x_span` read as a radius (HBR doubled)
- **Role:** a labelled **negative control**. It tests whether the within-0.5 agreement metric responds to a
  known, deliberate change in an input. It is **not** a candidate correction to the engine.
- **Source:** D90 ("size").
- **Premise:** "size" means radius, so HBR = t_span + c_span.
  - **Not verified, and weakly contradicted for the chaser** by D90's "minimum 2 m diameter". The target's
    "size" is unqualified.
- **Computation:** the engine with both spans doubled, which doubles HBR.
- **Stated expectation — to be checked by the run, not assumed:**
  - when the hard-body radius is small compared with the projected covariance, Pc ≈ (density at the
    origin) × πHBR²;
  - so doubling HBR multiplies Pc by about 4 and changes log10 Pc by about **+0.6** (log10 4 ≈ 0.602);
  - where HBR is not small compared with the covariance, or the miss is many sigmas out, the change can
    differ from 0.6.
  - The run reports the per-event distribution of log10 Pc(C1) − log10 Pc(C0), per stratum, and states
    how far it departs from 0.6.
- **What its result would change:** only what we know about the metric's sensitivity to HBR (see the
  decision rule, where C1 is exempt from the E3/E14 flag rule). No engine change and no E3/E14 change
  follow from it.

###### C3a / C3b — rotate the chaser covariance into the target's RTN frame
- **Source:** S1, S4, S5, S6, S7; D29–30; D44–49; D88; K3.
- **Premises:**
  1. **Each object's covariance is in its own object-centered RTN frame.**
     - **Verified from primary text** that CCSDS gives covariances "with respect to an object centered
       reference frame" (S1), "in the RTN Coordinate Frame" (S5), with one table per object (S4).
     - **Not verified:** CCSDS has no single sentence saying Object2's covariance is centred on Object2.
       S7 defines "Object-centered" RTN and gives only the Object1-centered example.
  2. **The Kelvins fields keep the CCSDS conventions after anonymisation.**
     - **Not verified.** K3 says positions and velocities became a "state with respect to the target",
       and is silent on covariance frames. Z, KP and KK are silent too.
  3. **The target is CCSDS Object1.**
     - **Not verified.** The Kelvins paper calls the target the "primary satellite" but never maps it to
       Object1. Z, KP and KK give no mapping.
     - kessler's converter (KC) **assumes** target = OBJECT1 and copies the relative vectors unchanged.
       That is a third party's coding choice, not evidence about the dataset.
  4. **Direction of the relative vectors.**
     - CCSDS gives Object2 relative to Object1 (S6). If the target is Object1, that is chaser − target,
       i.e. C3a.
     - D44–49 says only "between chaser & target", so C3b (target − chaser) is kept as the alternative.
     - **Not verified for this dataset.**
  5. **The rotation is approximated** with a circular orbit: target speed √(μ/a_t) along T, from D88
     (`t_j2k_sma`). This is an approximation, not a premise to verify.
- **Computation:**
  - estimate the crossing angle about R from the relative velocity and the circular speed;
  - rotate the chaser's 3×3 position covariance by that angle;
  - write it back as sigmas and correlations;
  - run the engine.
- **What its result would change:** whether the omitted frame rotation accounts for part of the
  recomputed-vs-reported disagreement, especially in the deep-tail strata.

###### C4a / C4b — the documented max-risk anchor
- **Source:** D40–41; K3b.
- **Premises:**
  1. `max_risk_estimate` = Pc(k·C) with k = `max_risk_scaling`, and C is the same combined covariance as
     the engine's.
     - **Verified as stated in D40–41 and K3b.**
     - **Not verified:** that ESA's combination equals the engine's direct sum.
  2. Whether k scales **variance** (C4a: covariance_scale = k) or **sigma** (C4b: covariance_scale = k²).
     - **Not stated anywhere. Not verified.**
- **Computation:** the engine with `covariance_scale` = k or k². Compared against `max_risk_estimate`.
  Rows with k ≤ 0 are excluded and counted.
- **What its result would change:**
  - which scaling semantics reproduce an ESA-computed quantity, which bears on E14's covariance-scale
    semantics (Q-LBL-02 resolved (a), variance scale);
  - an anchor for the combined-covariance assembly that does not depend on `risk`.

###### C2 — dropped
The 2 m chaser minimum is already applied in the data. `c_span` ≥ 2.0 holds in all 2,167 official-test
target CDMs and all 162,634 training CDMs (confirmed 2026-10-24).

##### Decision rule (fixed before running)

- Report every convention's within-0.5 agreement per set and per stratum, next to C0. **Adopt none.**
- **If any convention other than C1 changes overall within-0.5 agreement, in either set, by more than 10 percentage
  points relative to C0:**
  - report it as a **finding**;
  - **flag E3's partial-hold disposition** (Assumption A4: 65.0% against an 80% bar) for Sidh's review;
  - **flag E14** for Sidh's review, since its labels come from the same engine and the same C0 input
    assembly (`rescale.py:117–120`).
- **C1 (negative control) is EXEMPT from the E3/E14 flag rule above** (Sidh, 2026-10-24). It is governed
  only by these two rules:
  - **Insensitivity rule:** if C1 changes overall within-0.5 agreement, in either set, by **less than
    10 percentage points** relative to C0, report that **the within-0.5 metric is insensitive to HBR**:
    a doubling of the hard-body radius does not move it materially. A change of 10 pp or more is
    reported as measured, with no flag.
  - **Expectation report:** report the per-stratum **median** of log10 Pc(C1) − log10 Pc(C0) against the
    stated expectation of **+0.602** (log10 4), **with no pass/fail threshold**.
  - In neither case is the HBR reading changed.
- **C4a vs C4b** are reported side by side against `max_risk_estimate`. If they differ by more than
  10 pp, that is a finding on scaling semantics, flagged against E14's Q-LBL-02 resolution for Sidh's
  review.
- No convention result changes any engine code, any E3/E14 number, or any gate decision without a
  separate, recorded decision by Sidh.

**Confirmed by:** Sidh (2026-10-24). **Recorded by:** Claude Code.


### 2026-10-25 — Pc validation: YAML syntax defect and its fix; "accept 13" clarified; missing-value policy and seed streams set; the three implementation constants

**Status:** RECORDED by Claude Code on 2026-10-25 at Sidh's instruction. Insertion only; no earlier entry is edited.
- The 2026-10-14 reconstruction and the 2026-10-24 confirmation (`d181408`) stand as written, except as stated in (c).
- No validation step has run on any real event, real CDM or E3's sample. No `pcv_*` table exists.

#### (a) YAML syntax defect, 8d322fd to 002d783
- **Defect.** In `config/experiments/pc_validation.yaml`, the keys `dropped:` and `material_change_pp:` were indented as members of the `conventions:` list, which is invalid YAML.
  - The file failed to parse at both commits that carried it: `8d322fd` (reconstruction, parse error at line 73) and `d181408` (confirmation, parse error at line 105).
  - No code read the file before `002d783`, so no result depended on it.
- **Fix in `002d783`** (branch `pc-validation`): the two keys were lifted to top level and renamed `conventions_dropped:` and `conventions_material_change_pp:`. Two comment lines record the fix. The runner reads the new names.
- **Verified**, by comparing the committed blobs of `d181408` and `002d783` line by line, byte for byte:
  - blob SHA-256: `d181408` `cff62633969105dbee01e9e2b800dc2d5b77161dd38db25d3995372e009d77a1` (6,236 bytes); `002d783` `6c96025912c8fe69317b88f7423c88f46a79fc52b0cea4271a9f675a9e647c89` (6,464 bytes);
  - 106 of 108 lines unchanged and in order, including both moved C2 lines (`    - id: C2` and its `reason:` line), which are byte-identical;
  - **the two key lines are not byte-identical:** their key name and indentation changed. Every byte after each key is identical, so the value `10.0`, its alignment and its comment are unchanged, and `dropped:` still carries no inline value;
  - the only other added lines are the two comment lines;
  - **no value changed.**

#### (b) "accept 13" clarified (Sidh, 2026-10-25)
- Sidh's 2026-10-24 brief opened with "accept 13". The `d181408` entry read that as accepting **item 13** (the mechanics) as drafted.
- **Sidh's clarification: "accept 13" meant all 13 recommendations in the 2026-10-24 table.**
- Read against that table (the 13-row checklist resolution table in the 2026-10-24 confirmation entry), the clarification **changes no row.** Each row already records the resolution in the same brief, including:
  - the amendments to items 6, 7 and 9;
  - the replacement of item 11;
  - the deferral of item 10.

#### (c) Missing-value policy and seed streams (Sidh, 2026-10-25), set before any real-data run
Committed as `f71cf0d` on `pc-validation`, YAML only. The YAML's SHA-256 in git's canonical LF form (the committed blob) is `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`.
- **`agreement.missing_independent_value_policy: exclude`**, replacing the OPEN `null`.
  - An event with no valid M1 value (non-convergence) or no valid M3 value ("not informative") is excluded from that method's agreement fractions.
  - **Engine evaluation errors still count as disagreements.**
  - Excluded events are **listed per stratum** (`list_excluded_events_per_stratum: true`).
  - A stratum is classed **"not informative"** if more than 10% of its events lack an M1 or an M3 value (`not_informative_if_frac_missing_above: 0.10`).
- **Seed streams.** Each event's seed is `seed + seed_offset + sample index`.
  - M2 gets its own stream: `m2.seed_offset: 1000000`, which exceeds any sample index, so no M2 seed equals any M3 seed.
  - `m3.seed_offset: 0` restates M3's existing rule (42 + sample index).
- This closes the OPEN item in the 2026-10-24 confirmation entry. **Neither decision was taken after seeing any validation result.** No step had run on real data, and none has since.

#### (d) The three implementation constants fixed in d181408
- **μ = 398600.4418 km³/s²** (Earth's GM, WGS-84/EGM96 value).
  - Used only for C3a/C3b's circular-orbit target speed, √(μ/a_t).
  - **Reason:** it is the standard value for Earth-orbit work. The published alternatives differ from it by about 1e-8 relative, far below the error of the circular-orbit approximation itself, so the choice cannot move a result.
- **M1 peak-search grid: 2,001 points** (midpoints in t over (−π/2, π/2), spacing π/2001 ≈ 1.6e-3 rad).
  - Used only to locate the integrand's maximum. That maximum is factored out in log space and passed to quad as a breakpoint.
  - **Reason:** it does not set M1's accuracy, which comes from quad's `epsrel` 1e-10. It only has to land near the peak so that the scaled integrand neither overflows nor underflows. 2,001 evaluations per event is cheap.
  - A peak much narrower than the spacing could be missed. That would need a hard-body radius far larger than the covariance's scale, and none of the analytic tests reached it.
- **M3 draw chunk: 1e6.**
  - **Reason, memory:** a chunk holds about six float64 arrays of that length, roughly 50 MB at peak, well inside the commit limit whose exhaustion caused the earlier suite failures.
  - **Reason, structure:** it equals `n_samples`, so the base run is a single chunk.
  - **It is fixed, not free:** the chunk size decides how the generator's draws are split between the radius and angle variates, so changing it changes M3's numbers. Fixing it in advance makes M3 reproducible from (seed, n, chunk).

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-25).


### 2026-10-26 — ESA Space Debris Support reply on dataset frames

**Status:** RECORDED by Claude Code on 2026-10-26 at Sidh's instruction. Insertion only.
- The 2026-10-14 reconstruction, the 2026-10-24 confirmation and its convention section are **not edited**. The pre-registered conventions (C0, C1, C3a, C3b, C4a, C4b) all stay in the set, and none is adopted.
- No engine run, validation step or data read was made for this entry.

**The reply, verbatim:**

> Dear Siddharth, The target/chaser values do indeed correspond to Object1/2, which are otherwise defined as per the CCSDS standard, with covariances in RTN. As such the relative values are defined as (target - chaser). Best regards, [name withheld]

- **Sender:** "Space Debris Support", signed by an individual staff member. The signatory's first name is **withheld here** because this repository is public (Sidh's decision, 2026-10-26). The quote is otherwise verbatim. The unredacted text is held outside the repository.
- **Received:** 2026-10-26, about 14:29 IST.
- **In reply to** Sidh's question about the frames of the `t_*`, `c_*` and `relative_*` fields.
- **Status as a source:** a personal communication, not published documentation. **Permission to cite it has not yet been requested.**

**What it establishes**, as a statement from the dataset provider's support channel:
- the target/chaser values correspond to CCSDS Object1/Object2, which are "otherwise defined as per the CCSDS standard";
- the covariances are in RTN.

**What it does not establish:**
- whether each covariance is in its **own object-centred** RTN frame, or both are in a **common** frame;
- the **order** of Object1/2 against target/chaser. It says the values "correspond to Object1/2", not which object is which.

**Tension, recorded and not resolved:**
- CCSDS 508.0-B-1 (Annex E, §E1, p. E-1; source S6 in the 2026-10-24 convention section) defines RELATIVE_POSITION/RELATIVE_VELOCITY as "Object2's position/velocity relative to Object1's". **If target = Object1, that is chaser − target.**
- The reply states that "the relative values are defined as (target - chaser)".
- Both can hold only if target = Object2, or if the dataset's relative state departs from CCSDS. Which, if either, is the case is not settled here.

**Premise status for the convention section** (C3's premises in the 2026-10-24 confirmation entry; that section is not edited):

| Premise or reading | Status in the 2026-10-24 section | What the reply says | Status after the reply |
|---|---|---|---|
| P1: each covariance in its own object-centred RTN frame | not verified for the dataset (CCSDS has no sentence explicitly centring Object2's covariance on Object2) | "with covariances in RTN"; the centre is not stated | **not verified** |
| P2: the dataset follows the CCSDS conventions | not verified | "otherwise defined as per the CCSDS standard" | **asserted by the provider in a personal communication**; not in published documentation |
| P3: target = CCSDS Object1 | not verified | "The target/chaser values do indeed correspond to Object1/2" | **correspondence asserted; the order is not established** |
| C3a reading: relative = chaser − target | follows from CCSDS S6 if P3 holds | contradicted: "(target - chaser)" | **in tension**: CCSDS S6 with P3 against the reply |
| C3b reading: relative = target − chaser | kept as the alternative (D44–49 says only "between chaser & target") | stated: "(target - chaser)" | **supported by the reply**; in tension with CCSDS S6 if P3 holds |

**Consequences:** none adopted. No engine, E3, E14 or pre-registered rule changes.

**Release note:** this entry quotes a personal communication.
- The repository should stay private, or the sender be redacted, before any public release.
- **The repository was found to be public** on 2026-10-26, before this entry was pushed (github.com/Sidh10/EDI-1 shows the "Public" label). The signatory's name was therefore withheld from this entry (Sidh's decision).
- Permission to cite has not been requested.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-26).


### 2026-10-26 — PRE-REGISTRATION: input-only check of the relative-velocity sign against the chaser's own orbit

**Status:** PRE-REGISTERED by Claude Code on 2026-10-26 at Sidh's instruction, **before the check is written or run**. Insertion only.
- No script exists at the time of this commit.
- The check is descriptive. It **reports both signs, adopts nothing, and changes no pre-registered rule.** That includes the convention set C0–C4b, C3a and C3b, and the Pc validation YAML.
- It runs no `pc-validate` step and no Pc engine. It reads no risk, label or E3 value.

**Question.** Which sign s makes the implied chaser speed consistent with the chaser's own orbit?
- **s = +1:** chaser velocity = target velocity + v_rel, i.e. the relative vector is chaser − target. This is the C3a reading, and CCSDS S6 if target = Object1.
- **s = −1:** chaser velocity = target velocity − v_rel, i.e. the relative vector is target − chaser. This is the C3b reading, and the 2026-10-26 ESA reply.

**Data read**, with only these columns (pandas `usecols`):
- **Files:** `data/raw/kelvins_competition_data/train_data.zip` (`train_data.csv`; 162,634 CDMs per the E1 record) and `test_data.csv` (24,484 CDMs).
- **Not opened:** `test_data_private.csv`, the label file holding the 2,167 test target CDMs (Sidh's decision, 2026-10-26).
- **Columns:** `relative_velocity_r`, `relative_velocity_t`, `relative_velocity_n`, `t_j2k_sma`, `c_j2k_sma`, `t_j2k_ecc`. Nothing else.
- **Eccentricity fields that exist:** `t_j2k_ecc` and `c_j2k_ecc`, both documented as "x_ecc: eccentricity" (documentation line 86, no unit). Only `t_j2k_ecc` is read.
- **Units, from the raw documentation** (`data/raw/raw_data/raw_data_2015-2019.txt`):
  - `relative_velocity_*` in **m/s** (lines 47–49), converted to km/s by dividing by 1,000;
  - `x_j2k_sma` in **km** (line 88);
  - eccentricity dimensionless (line 86).

**Method**, per CDM:
- **Target velocity** in its own RTN frame: (0, v_t, 0), with v_t = √(μ / t_j2k_sma) and μ = 398600.4418 km³/s².
- **Implied chaser speed:** v_s = |(0, v_t, 0) + s · v_rel|, where v_rel = (relative_velocity_r, _t, _n) / 1000.
- **Expected chaser speed** from vis-viva at the target's radius: v_exp = √(μ · (2/r − 1/c_j2k_sma)), with r ≈ t_j2k_sma.
- **Relative speed error:** e_s = (v_s − v_exp) / v_exp.
- **Excluded and counted, per split:** rows with any non-finite value in a read column; rows with t_j2k_sma ≤ 0 or c_j2k_sma ≤ 0; rows with 2/r − 1/c_j2k_sma ≤ 0.

**Reported**, for each split (train, test) and for each subset (**all CDMs**; **t_j2k_ecc < 0.05**):
- per sign: n, the **median |e_s|**, the share with |e_s| ≤ 0.05, the share with |e_s| ≤ 0.10, and (descriptively) the median signed e_s;
- the **share of CDMs where the two signs differ by more than 10% of v_exp**, i.e. |v₊₁ − v₋₁| > 0.10 · v_exp.

Counts are per CDM, not per event. An event contributes all its CDMs.

**Wording rule for the results entry** (fixed now so the wording cannot follow the numbers):
- In a cell where **neither** sign has median |e_s| ≤ 0.10, the entry says "both signs fit badly".
- In a cell where **fewer than half** the CDMs have the two signs differing by more than 10% of v_exp, it says "the sign is not distinguishable in this cell".
- Otherwise it reports the numbers without characterising them.
- No recommendation is made.

**Approximations, stated in advance:**
- the target is near-circular, with its velocity along T at the circular speed;
- the target's radius is approximated by its semi-major axis, r ≈ a_t;
- the chaser is at the target's position, since the miss distance is far smaller than r;
- the relative velocity's components are taken as an inertial velocity difference expressed in the target's RTN axes.

**Eccentric targets add noise**, both through the target's radial velocity and through r ≠ a_t. The dataset includes Cluster-II, in a highly eccentric orbit (documentation line 4). The t_j2k_ecc < 0.05 subset is reported for that reason.

**What the check can and cannot bear on:**
- It bears on the **direction of the relative velocity** (the C3a/C3b sign) through the chaser's speed.
- It says nothing about the covariance frames (P1). It bears on which object is Object1 (P3) only through that sign.

**Before the run:**
- a synthetic test: two circular orbits with a known inclination and RAAN difference, the target's RTN frame built by definition, and the true relative velocity under each sign convention. The check must select the true sign in both;
- one mutation, a sign flip in the script, must make that test fail.

The script lives in `E:/EDI-1/scratch/`, not the repository. Its SHA-256 and the sample sizes go in the results entry.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-26).


### 2026-10-26 — RESULTS: input-only relative-velocity sign check (pre-registered in a591d1a)

**Status:** RECORDED by Claude Code on 2026-10-26 at Sidh's instruction. Insertion only. **Facts only: no recommendation, nothing adopted, no pre-registered rule changed.**
- The tension recorded in the 2026-10-26 ESA-reply entry stays recorded and is **not resolved here**.
- No `pc-validate` step or Pc engine was run, and no risk, label or E3 value was read.

**Provenance:**
- **Pre-registration:** commit `a591d1a`, pushed 2026-10-26 at about 17:20 IST, before the script existed.
- **Script:** `E:/EDI-1/scratch/frame_sign_check.py`, outside the repository. SHA-256 `21c6220591c8c25c0b242042fdc96bc0f372145f20bea9da78266b8bb2da523a`.
- **Results file:** `E:/EDI-1/scratch/frame_sign_results.json`, written 2026-10-26 17:21:38 IST. SHA-256 `9f30759151aec2657f5fe1941a4cd23243cc43e925ad28acbfd55c17568c5841`.
- **Read:** only `relative_velocity_r`, `relative_velocity_t`, `relative_velocity_n`, `t_j2k_sma`, `c_j2k_sma` and `t_j2k_ecc`, from `train_data.csv` (in `train_data.zip`) and `test_data.csv`. `test_data_private.csv` was not opened.

**Synthetic test, run before the real data** (it also runs automatically before every real run):
- **Setup:** 400 target/chaser pairs on circular target orbits with known inclination and RAAN, including four fixed pairs. Each chaser passes through the target's position, on a circular orbit or one with e = 0.05. The target's RTN frame is built by definition, and the true relative velocity is stored under each sign convention.
- **Result:** in all four runs the true sign gives median |e| ≈ 1.2e-16, the other sign about 1.09–1.10, and the true sign is selected.
- **Mutation:** flipping the sign applied to v_rel (`sv = s * v_rel` → `sv = -s * v_rel`) makes all four runs fail (exit code 1). The script was restored byte for byte, with the SHA-256 above.

**Sample sizes:**
- **train:** 162,634 CDMs read, 162,634 used.
- **test:** 24,484 read, 24,484 used.
- **Excluded:** none (0 non-finite, 0 non-positive semi-major axis, 0 non-positive vis-viva energy).
- **The t_j2k_ecc < 0.05 subset is identical to the full set** in both splits: every CDM read has t_j2k_ecc < 0.05. Its row of the table therefore adds no information.

**Results** (e_s = (implied chaser speed − vis-viva speed) / vis-viva speed):

| Split, subset | n | s | median abs e_s | share within 5% | share within 10% | median signed e_s | signs differ by more than 10% of v_exp |
|---|---|---|---|---|---|---|---|
| train, all | 162,634 | +1 (chaser − target) | 0.000860 | 1.000 | 1.000 | −0.000623 | 0.943 |
| train, all | 162,634 | −1 (target − chaser) | 1.489 | 0.038 | 0.057 | +1.489 | 0.943 |
| test, all | 24,484 | +1 (chaser − target) | 0.000962 | 1.000 | 1.000 | −0.000691 | 0.944 |
| test, all | 24,484 | −1 (target − chaser) | 1.557 | 0.037 | 0.056 | +1.557 | 0.944 |
| train / test, t_j2k_ecc < 0.05 | same as "all" | | | | | | |

"Share within 5%" for s = +1 is 1.000 exactly: every used CDM is within 5%.

**Pre-registered wording rule applied:** no cell meets either condition. In every cell s = +1 has median |e| ≤ 0.10, and in every cell more than half the CDMs (0.943 and 0.944) have signs differing by more than 10% of v_exp. So, by the rule, the numbers are reported **without characterisation**.

**Limitation of the method, identified after the run**, by working through the formula and shown on synthetic orbits only (no further real data was analysed):
- The check uses only speeds. Suppose the relative vector were instead **target − chaser, expressed in the chaser's RTN frame**. That is the CCSDS definition if target = Object2.
- In that case |(0, v, 0) + v_rel| reproduces the other object's speed **with s = +1 as well**, to the extent the two objects' speeds are equal.
- **On synthetic orbits through a common point,** that alternative passes the s = +1 test with median |e|:
  - 1.2e-16 when a_c = a_t;
  - 4.5e-3 when a_c − a_t = 50 km;
  - 3.2e-2 when a_c − a_t = 400 km.
- So this check, as pre-registered, **does not separate** "chaser − target in the target's RTN frame" from "target − chaser in the chaser's RTN frame" when the two orbits are similar in size.
- It does exclude, by a wide margin, "target − chaser in the target's RTN frame" (s = −1): median error 149% (train) and 156% (test).
- Separating the remaining two readings would need a further check, for example using c_j2k_sma − t_j2k_sma. Any such check would have to be pre-registered first. None has been run.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-26).


### 2026-10-26 — Relative-vector sign: two readings the sign check cannot separate; Pc invariance under reversal; the evidence on each side

**Status:** RECORDED by Claude Code on 2026-10-26 at Sidh's instruction. Insertion only. **Facts only: the tension is not resolved, nothing is adopted, and no pre-registered rule changes.**
- No `pc-validate` step was run. The Pc engine and M1 were run on synthetic inputs only.

**1. The sign-check limitation** (results entry of 2026-10-26, commit `0a2bcb8`). Two readings of the stored relative vector are each consistent with CCSDS 508.0-B-1, for opposite Object1 assignments:
- **Reading A:** chaser − target, expressed in the **target's** RTN frame. This is CCSDS RELATIVE_* (Object2 relative to Object1, in Object1's RTN frame) if **target = Object1**.
- **Reading B:** target − chaser, expressed in the **chaser's** RTN frame. This is the same CCSDS definition if **chaser = Object1**.

The input-only sign check passes reading A (s = +1). On synthetic orbits, reading B also passes s = +1 to within the difference of the two orbits' sizes: median |e| 1.2e-16 at equal semi-major axes, 4.5e-3 at 50 km apart, 3.2e-2 at 400 km apart. **The check does not separate A from B.** It does exclude, by a wide margin, the reading "target − chaser in the target's frame" (s = −1; median |e| 1.489 train, 1.557 test).

**2. Reversal invariance of the 2D Pc** (synthetic only):
- **Script:** `E:/EDI-1/scratch/reversal_invariance_check.py`, SHA-256 `a2a84be1864f693dbf57ca96bd28bd4897dbde32b6a7da9847c0143be56625ce`.
- **Methods:**
  - the engine is `labelnoise/pc_foster.py`, unchanged (byte-identical on `phase5/e15-decision-cost` and `pc-validation`), on its 200 × 360 grid, using `log10_pc_unfloored`;
  - M1 is `pc_independent.py` exported from tag `pcv-code-v1` (blob `1e5bd364`, SHA-256 `a7b213b4…6f26f40`).
- **Cases:** 300 random cases with anisotropic target and chaser covariances (up to 10× between axes, random correlations), offsets of 0 to about 6σ, and HBR from 1.00 to 98.15 m (two decades). Engine log10 Pc ranges from −14.9 to 0.0.
- **Result:** reversing the sign of both the relative position and the relative velocity changes log10 Pc by at most **8.9e-16 (engine)** and **0 (M1)**.
- **What a reversal does to the projection plane:**
  - the encounter plane is the same set of points, because its normal ±v defines the same plane;
  - in the engine's basis, axis1 = r×v/|r×v| is unchanged and axis2 = v̂×axis1 changes sign. In M1's basis, the miss-direction axis changes sign and the other axis is unchanged;
  - either way the projected miss vector and the projected covariance become the **mirror image** of the original (one in-plane axis reflected). The hard-body disk is centred on the origin and mirror-symmetric, so Pc is unchanged.
- **The requested mutation (reverse the position only) did not make the test fail** (max |Δ| = 0 for both methods). This is exact, not chance: with the velocity fixed, reversing r flips both in-plane axes, so the miss vector and the projected covariance come out identical. A 2D Pc is invariant to it as well.
- **An alternative mutation** (flip only the R components of the position and velocity, a reflection that does not also reflect the covariance) makes the test fail: max |Δ| = 8.43 for both methods.

**3. Where the sign matters:**
- **Under C0 the sign does not affect the Pc** (item 2): the engine sums the two covariances and projects, and a reversal leaves Pc unchanged.
- **The sign enters C3** through the RTN rotation. C3's crossing angle is computed from v_t + s · v_rel, so s = +1 (C3a) and s = −1 (C3b) give different rotations of the chaser covariance.
- **Readings A and B also differ in which object's frame the vector is expressed in, and so in which covariance would be rotated.** The pre-registered C3a and C3b both rotate the chaser's covariance into the target's frame.

**4. The evidence on each side, quoted** (not resolved here):
- **Kelvins paper** (Uriot et al., arXiv:2008.03069v2, §3, p. 4; K3 in the 2026-10-24 convention section): "This involved transforming absolute time stamps and position/velocity values in relative values, respectively, in terms of time to TCA and state with respect to the target." Read literally, a state "with respect to the target" has the target as its origin. That matches reading A's direction.
- **ESA Space Debris Support reply** (2026-10-26 entry; personal communication):
  - "The target/chaser values do indeed correspond to Object1/2, which are otherwise defined as per the CCSDS standard, with covariances in RTN." If "target/chaser … Object1/2" is read in order (target = Object1), this matches reading A.
  - "As such the relative values are defined as (target - chaser)." Read literally, this matches reading B's direction (or the excluded s = −1 reading if the frame is the target's).
- The two sentences of the reply point to different readings under CCSDS if "Object1/2" is read in order. **This entry does not choose between them.**

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-26).


### 2026-10-26 — ESA Space Debris Support second reply and permission to cite

**Status:** RECORDED by Claude Code on 2026-10-26 at Sidh's instruction. Insertion only.
- The earlier entries are **not edited**: the 2026-10-26 ESA-reply entry (`89c5971`), the sign-check pre-registration and results (`a591d1a`, `0a2bcb8`), and the readings entry (`d3fd812`).
- No `pc-validate` step or Pc engine was run, and no risk, label or E3 value was read.

**The reply, verbatim** (the signatory's name withheld):

> Dear Siddharth, 1. They are each given in the objects respective RTN frame, as per CCSDS 2. My mistake, you are correct that it should be chaser-target, again as per CCSDS (chaser being object2, target being object1). Yes feel free to cite this clarification. Best regards, [name withheld]

- **Received:** 2026-10-26, before 19:56 IST (exact time not recorded).
- **In reply to** Sidh's follow-up question on the frames and the sign.
- **Status as a source:** personal communication from the dataset provider's support channel.
- **Permission:** granted to cite the clarification ("Yes feel free to cite this clarification"). Permission to use the signatory's name was **not** given, so the name stays withheld.
- **Suggested citation:** "ESA Space Debris Office, personal communication, 26 October 2026".

**What it establishes:**
- Each object's covariance (`t_*`, `c_*`) is given in **that object's own RTN frame** ("each given in the objects respective RTN frame, as per CCSDS").
- The relative values are **chaser − target** ("it should be chaser-target, again as per CCSDS").
- **chaser = Object2, target = Object1** ("chaser being object2, target being object1").
- **The first reply's "(target - chaser)" was corrected by the sender** ("My mistake").

**Not stated verbatim:** the frame in which the relative vector's components are expressed.
- It is implied by "as per CCSDS".
- The CCSDS text puts it in Object1's RTN frame, i.e. the target's: CCSDS 508.0-B-1, Table 3-2, p. 3-3 (S3), and Annex E, §E1, p. E-1 (S6).

**Premise status, updated** (supersedes, for interpretation only, the table in the 2026-10-26 ESA-reply entry; neither the earlier entries nor the pre-registration is edited):

| Premise or reading | Evidence | Status |
|---|---|---|
| P1: each covariance in its own object-centred RTN frame | this reply, item 1 | **confirmed by the data's source** |
| P2: the dataset follows the CCSDS conventions | this reply ("as per CCSDS", twice); the first reply | **confirmed by the data's source** |
| P3: target = CCSDS Object1 | this reply ("target being object1") | **confirmed by the data's source** |
| C3a, reading A: chaser − target, target's RTN frame | this reply (sign, roles); CCSDS S3/S6 (frame); consistent with the input-only sign check (`0a2bcb8`) | **the documented convention** |
| C3b: target − chaser, target's frame (s = −1) | this reply; **the input-only sign check** (results entry 2026-10-26, `0a2bcb8`: median abs e 1.489 train, 1.557 test) | **contradicted** by the source and by the sign check |
| Reading B: target − chaser, chaser's frame (chaser = Object1) | this reply: chaser = Object2, relative = chaser − target | **excluded by the reply** |
| The sign check cannot separate readings A and B (`d3fd812`) | reading B is excluded by the source | **moot** |

**The engine differs from the documented convention:**
- The Pc engine sums the two covariances directly, with **no inter-object frame rotation**.
- See `src/kelvins_conformal/labelnoise/pc_foster.py`:
  - the module docstring, lines 19–20: "Each object's covariance is taken in a common RTN frame and summed directly (no inter-object frame rotation). This is the standard first-order treatment.";
  - the code, lines 266–276, ending in `cov = (cov_t + cov_c) * float(covariance_scale)`.
- Under the documented convention, the chaser's covariance is in the chaser's own RTN frame. The engine (convention C0) therefore **differs from the documented convention**, by omitting the rotation of the chaser covariance into the target's frame.

**Effect on E3 and E14: unmeasured.** Both **stand as recorded**. Nothing is re-run, and no E3, E14 or gate number changes.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-26).


### 2026-10-26 — AMENDMENT to the Pc validation pre-registration: C3a designated the documented convention (Sidh)

**Status:** AMENDMENT decided by Sidh on 2026-10-26, recorded by Claude Code. Insertion only.
- **The pre-registration is not edited.** That is the 2026-10-14 reconstruction, the 2026-10-24 confirmation (`d181408`) with its convention section, and the 2026-10-25 entry (`1ecbc11`).
- **The validation YAML is not changed.** `config/experiments/pc_validation.yaml` on `pc-validation` keeps canonical SHA-256 `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`, as in `f71cf0d`.
- **No real-data run has occurred.** No `pc-validate` step has run on any real event, real CDM or E3's sample.

**The amendment:**
1. **C3a is designated the documented convention.** It is the convention for the comparison with the reported risk.
2. **C0 is retained as the engine baseline,** and for continuity with E3 and E14, whose labels and comparisons use the C0 input assembly.
3. **C3b is retained in the run** as a **"contradicted by source" control.** It is **reported without any rule**: no flag, no finding and no threshold attach to its result.
4. **C3c is not added.** It is not run.
5. **C1 and C4 are unchanged.** C1 stays the negative control, under its insensitivity rule and its +0.602 expectation report. C4a and C4b stay reported side by side against `max_risk_estimate`, under their 10 pp rule.
6. **The existing 10 pp flag rule applies to C3a.** If C3a changes overall within-0.5 agreement, in either set, by more than 10 percentage points relative to C0, it is reported as a finding, and E3's partial-hold disposition and E14 are flagged for Sidh's review.

**What the designation rests on:**
- **The ESA Space Debris Support reply of 2026-10-26** (second-reply entry, `605270b`; "ESA Space Debris Office, personal communication, 26 October 2026"). It confirms:
  - each covariance is in its own object's RTN frame;
  - the relative values are chaser − target;
  - chaser = Object2 and target = Object1, as per CCSDS.
- **It does not rest on any validation result,** because none exists. The input-only sign check (`0a2bcb8`) is consistent with C3a, but it is not the basis of the designation.

**Disclosure, repeated:**
- **E3's 65.0% within ±0.5 log10** (56.8% excluding floor-to-floor) **was already known when the convention list was drafted,** and when this amendment was decided.
- The list and this designation are therefore not blind to the outcome they might move.
- What limits that exposure: the designation follows the data's source; every convention is still run and reported; and no result changes the engine, E3, E14 or any gate without a separate decision recorded by Sidh.

**Not changed by this amendment:**
- the engine;
- the YAML, and with it the `pc-validate` guard's recorded hash;
- the runner's code;
- any E3, E14 or gate number.

How the runner's outputs map onto this amendment (C3b's flag column, and marking C3a) is a separate matter, listed for Sidh. **No code change is made here.**

**Decided by:** Sidh (2026-10-26). **Recorded by:** Claude Code.


### 2026-10-27 — ESA Space Debris Support: second and third replies, attribution agreed

**Status:** RECORDED by Claude Code on 2026-10-27 at Sidh's instruction. Insertion only.
- **It supplements, and does not edit,** the 2026-10-26 entries on the first reply (`89c5971`) and the second reply (`605270b`).
  - That second-reply entry gave the time as "before 19:56 IST (exact time not recorded)". The mail header now gives **19:31:48 IST**.
  - It recorded the relative vector's frame as "not stated verbatim". **The third reply now states it.**
- No `pc-validate` step or Pc engine was run, and no risk, label or E3 value was read.
- Per Sidh's instruction for this public repository, the sender's name, employer and email address are not written here. The signatory's name is replaced by "[name withheld]".

**Timeline** (times from the mail headers, UTC timestamps converted to IST):

| When (IST) | Message |
|---|---|
| 2026-10-24 13:14:57 | Sidh's question on the frames of the `t_*`, `c_*` and `relative_*` fields |
| 2026-10-26 14:28:52 | Reply 1 (already recorded, `89c5971`; its "(target - chaser)" later corrected by the sender) |
| 2026-10-26 17:00:36 | Sidh's follow-up on frames and sign |
| 2026-10-26 19:31:48 | **Reply 2** |
| 2026-10-26 20:00:25 | Sidh's note proposing the attribution and asking to confirm the relative-vector frame |
| 2026-10-26 20:45:39 | **Reply 3** |

**Reply 2, verbatim** (2026-10-26 19:31:48 IST):

> Dear Siddharth, 1. They are each given in the objects respective RTN frame, as per CCSDS 2. My mistake, you are correct that it should be chaser-target, again as per CCSDS (chaser being object2, target being object1). Yes feel free to cite this clarification. Best regards, [name withheld]

**Reply 3, verbatim** (2026-10-26 20:45:39 IST):

> Dear Siddharth, Your proposed attribution sounds good to me, thank you! Correct, this is in the Object1's RTN frame as per CCSDS Of course we'd be happy if you shared the final paper, feel free to reach out to this inbox again for this.

**Status as a source:** personal communication from the dataset provider's support channel.
- **Agreed attribution:** "ESA Space Debris Office, personal communication, 26 October 2026" (proposed by Sidh, accepted in reply 3).
- **The name:** permission to use the sender's name was **not** given, so it stays withheld.
- **The final paper** may be sent to the same inbox when it is final (reply 3).

**What the replies establish** (verified from the data's source):
- **target = Object1 and chaser = Object2** (reply 2);
- each covariance (`t_*`, `c_*`) is in **that object's own RTN frame** (reply 2, item 1);
- the relative values are **chaser − target** (reply 2, item 2);
- the relative values are **expressed in Object1's, i.e. the target's, RTN frame** (reply 3, consistent with CCSDS 508.0-B-1, Table 3-2, p. 3-3, and Annex E, §E1, p. E-1);
- **the first reply's "(target - chaser)" was corrected by the sender** ("My mistake", reply 2).

**Premise status, updated.** This supersedes, for interpretation only, the tables in the `89c5971` and `605270b` entries. Neither those entries nor the pre-registration is edited.

| Premise or reading | Evidence | Status |
|---|---|---|
| P1: each covariance in its own object-centred RTN frame | reply 2, item 1 | **confirmed by the data's source** |
| P2: the dataset follows the CCSDS conventions | replies 2 and 3 ("as per CCSDS") | **confirmed by the data's source** |
| P3: target = CCSDS Object1 | reply 2 ("target being object1") | **confirmed by the data's source** |
| Frame of the relative vector: Object1's (target's) RTN | reply 3 | **confirmed by the data's source** |
| C3a, reading A: chaser − target, in the target's RTN frame | replies 2 and 3; consistent with the input-only sign check (`0a2bcb8`) | **the documented convention** |
| C3b: target − chaser, in the target's frame (s = −1) | replies 2 and 3; **the input-only sign check** (results entry 2026-10-26, `0a2bcb8`: median abs e 1.489 train, 1.557 test) | **contradicted** by the source and by the sign check |
| Reading B: target − chaser, in the chaser's frame (chaser = Object1) | reply 2 (chaser = Object2; chaser − target); reply 3 (Object1's frame) | **excluded** |
| The sign check cannot separate readings A and B (`d3fd812`) | reading B is excluded | **moot** |

**The engine differs from the documented convention:**
- The Pc engine sums the two covariances directly, with **no inter-object frame rotation**.
- See `src/kelvins_conformal/labelnoise/pc_foster.py`:
  - the module docstring, lines 19–20: "Each object's covariance is taken in a common RTN frame and summed directly (no inter-object frame rotation). This is the standard first-order treatment.";
  - the code, lines 266–276, ending in `cov = (cov_t + cov_c) * float(covariance_scale)`.
- Under the documented convention, the chaser's covariance is in the chaser's own RTN frame. The engine (convention C0) therefore **differs from the documented convention**, by omitting the rotation of the chaser covariance into the target's frame.

**Effect on E3 and E14: unmeasured.** Both **stand as recorded**. Nothing is re-run, and no E3, E14 or gate number changes.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-27).


### 2026-10-27 — AMENDMENT to the Pc validation pre-registration, restated: C3a designated the documented convention (Sidh); basis updated to ESA replies 2 and 3

**Status:** AMENDMENT decided by Sidh, restated on 2026-10-27, recorded by Claude Code. Insertion only.
- **The designation is the same as in the 2026-10-26 amendment entry (`fb4f957`).** It is restated here in full so its basis can name both replies. It adds no rule and removes none.
- **The pre-registration is not edited:** the 2026-10-14 reconstruction, the 2026-10-24 confirmation (`d181408`) with its convention section, and the 2026-10-25 entry (`1ecbc11`).
- **The validation YAML is not changed.** `config/experiments/pc_validation.yaml` on `pc-validation` keeps canonical SHA-256 `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`.
- **No real-data run has occurred.** No `pc-validate` step has run on any real event, real CDM or E3's sample.

**The amendment:**
1. **C3a is designated the documented convention.** It is the convention for the comparison with the reported risk.
2. **C0 is retained as the engine baseline,** and for continuity with E3 and E14.
3. **C3b is retained in the run** as a **"contradicted by source" control.** It is **reported without any rule**: no flag, no finding and no threshold attach to it.
4. **C3c is not added.**
5. **C1 and C4 are unchanged.**
6. **The existing 10 pp flag rule applies to C3a.**

**What the designation rests on:**
- **The ESA Space Debris Support replies of 2026-10-26.** Attribution: "ESA Space Debris Office, personal communication, 26 October 2026". The replies are recorded in `605270b` and `fd1ce8a`.
  - **Reply 2:** each covariance is in its own object's RTN frame; the relative values are chaser − target; chaser = Object2 and target = Object1.
  - **Reply 3:** the relative values are in Object1's RTN frame.
- **It does not rest on any validation result,** because none exists. The input-only sign check (`0a2bcb8`) is consistent with C3a, but it is not the basis.

**Disclosure:**
- **E3's 65.0% within ±0.5 log10 was already known when the convention list was drafted,** and when this amendment was decided and restated.
- **No real-data run has occurred.**

**Not changed:** the engine, the YAML, the runner's code, and any E3, E14 or gate number.

**Decided by:** Sidh (2026-10-26; restated 2026-10-27). **Recorded by:** Claude Code.


### 2026-10-27 — ESA Space Debris Support: third reply, exact times

**Status:** RECORDED by Claude Code on 2026-10-27 at Sidh's instruction. Insertion only. No earlier entry is edited.
- **This overlaps the 2026-10-27 entry `fd1ce8a`**, which already recorded reply 3, the timeline and the attribution.
- It is entered as instructed, and it **corrects one detail of `fd1ce8a`:** that entry quoted reply 3 without its closing signature line. The verbatim text, with the name withheld, ends with "[name withheld]" (below).
- The sender's name, employer and email address are not written here.

**Reply 3, verbatim** (2026-10-26 20:45:39 IST; signatory's name withheld):

> Dear Siddharth, Your proposed attribution sounds good to me, thank you! Correct, this is in the Object1's RTN frame as per CCSDS Of course we'd be happy if you shared the final paper, feel free to reach out to this inbox again for this. [name withheld]

**Exact times** (from the mail headers, UTC converted to IST):
- Sidh's email: 13:14:57, 24 Oct 2026.
- Reply 1: 14:28:52, 26 Oct.
- Sidh's follow-up: 17:00:36, 26 Oct.
- Reply 2: 19:31:48, 26 Oct.
- Sidh's note proposing the attribution and asking to confirm the relative-vector frame: 20:00:25, 26 Oct.
- Reply 3: 20:45:39, 26 Oct.

These supply the reply-2 time recorded as "not recorded" in the 2026-10-26 entry (`605270b`), which is not edited.

**Recorded:**
- **Agreed attribution:** "ESA Space Debris Office, personal communication, 26 October 2026".
- **The name** stays withheld.
- **The sender welcomes the final paper,** to be sent to the same inbox when final.

**Establishes** (verified from the data's source): the relative vector is expressed in **Object1's (the target's) RTN frame**.

**Premise table, updated** (earlier entries not edited):

| Premise | Status |
|---|---|
| Frame of the relative vector: Object1's (target's) RTN | **confirmed by the data's source** (reply 3) |

All other rows stand as in `fd1ce8a`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-27).


### 2026-10-27 — C3a: the source's specification compared with the implementation (facts only)

**Status:** RECORDED by Claude Code on 2026-10-27 at Sidh's instruction. Insertion only. **Facts only: no code changed, no test added, nothing run, nothing adopted.**
- **The implementation compared:** `src/kelvins_conformal/models/pc_validation_runner.py` at tag `pcv-code-v1` (commit `4a65ccb`, branch `pc-validation`), read with `git show`. Line numbers refer to that file at that commit.
- **The engine:** `src/kelvins_conformal/labelnoise/pc_foster.py`, byte-identical on both branches.

**Basis marks:**
- **[S]** given by the data's source: ESA replies 2 and 3 (`fd1ce8a`, `af4847b`), and CCSDS 508.0-B-1 as they cite it;
- **[D]** follows from the definitions (CCSDS S7: R = pos/|pos|, N = pos×vel/|pos×vel|, T = N×R);
- **[A]** an approximation.

**Units** (raw documentation, `data/raw/raw_data/raw_data_2015-2019.txt`):
- `relative_position_*` in m (lines 44–46);
- `relative_velocity_*` in m/s (lines 47–49);
- `x_j2k_sma` in km (line 88);
- μ = 398600.4418 km³/s² (validation YAML).

| # | Specification | Basis | Implementation (line) | Result |
|---|---|---|---|---|
| 1 | Target covariance in the target's RTN frame, as given | [S] | `t_*` untouched; only `c_*` is rewritten (322, 331) | Same |
| 2 | Chaser covariance in the chaser's RTN frame, rotated into the target's | [S]; the rotation [D] | `rot @ C_c @ rot.T` written to `c_*` (331) | Same |
| 3 | Relative position and velocity = chaser − target, in the target's RTN frame | [S] | C3a `sign = +1` (311); chaser velocity = v_t + v_rel (299). The engine receives the relative fields unchanged | Same |
| 4 | Target velocity (0, v_t, 0), with v_t = √(μ/`t_j2k_sma`) | **[A] circular target** | `sqrt(mu / t_j2k_sma) * 1000`, km/s → m/s (296) | Same; units consistent |
| 5 | Chaser position = **(1000·a_t + rel_R, rel_T, rel_N), in metres** | rel [S]; the target at (a_t, 0, 0) is **[A]** (r ≈ a_t) | **Not computed.** The chaser is taken as lying along the target's R axis: **[A] position along R**. `relative_position_*` is not read | **Difference** |
| 6 | Chaser velocity = (0, v_t, 0) + v_rel, in the target's RTN axes | v_rel [S]; (0, v_t, 0) [A] | Only the T and N components are used (297–299); `relative_velocity_r` is not read | **Difference, with no effect while position ∥ R** (N = R × v does not depend on v_R); second order otherwise |
| 7 | Chaser axes by definition | [D] | Closed form: R_c = target R; T_c = (0, cos θ, sin θ); N_c = (0, −sin θ, cos θ); θ = atan2(v_cN, v_cT) (299, 312–313) | **Algebraically identical when position ∥ R.** Otherwise R_c does not tilt with the offset: the same difference as row 5, of order ‖offset‖/a_t (1.4e-4 for a 1 km offset on synthetic orbits, `a482fc5`) |
| 8 | Rotation M with the chaser's axes as its columns | [D] | `rot` columns are R_c, T_c, N_c (313); it maps chaser-RTN to target-RTN components (305–306) | Same direction; no transpose |
| 9 | Rotated covariance = M·C_c·Mᵀ | [D] | `rot @ C_c @ rot.T` (331) | Same |
| 10 | Combined = C_t + M·C_c·Mᵀ | [D] from [S] | Written back as sigmas and correlations (281–286); the engine rebuilds and sums them (`pc_foster.py` 266–276); `covariance_scale` 1.0 (332) | Same, up to rounding in the round trip |

**Unit correction (row 5):**
- The source formula as first written in Sidh's brief, "(a_t + rel_R, rel_T, rel_N)", **omitted the unit conversion**: a_t is in km (line 88) and rel_R is in m (line 45).
- The consistent form, in metres, is **(1000·a_t + rel_R, rel_T, rel_N)**.

**Fields read for C3a:**
- **By the implementation:** `c_sigma_r`, `c_sigma_t`, `c_sigma_n`, `c_ct_r`, `c_cn_r`, `c_cn_t`, `t_j2k_sma`, `relative_velocity_t`, `relative_velocity_n`.
- **Also needed by the source's specification:** `relative_velocity_r`, `relative_position_r`, `relative_position_t`, `relative_position_n`.

**Summary of differences:**
- **None** in rotation direction, transpose, sign or units.
- **The one substantive difference** (rows 5–7): the implementation rotates about the target's R axis only, using the [A] position-along-R approximation. The source builds the chaser's axes from the offset position.
- Both share the [A] circular-target approximations (rows 4–5).

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-27).


### 2026-10-27 — PRE-REGISTRATION: input-only bound on the C3a position-along-R approximation

**Status:** PRE-REGISTERED by Claude Code on 2026-10-27 at Sidh's instruction, **before the check is written or run**. Insertion only.
- **No script exists at the time of this commit.**
- **No covariance, risk, label or E3 value is read.** No `pc-validate` step and no Pc engine is run.
- The result is **reported without any rule**. Sidh decides afterwards whether the implementation stands as the designated C3a.
- Because only inputs are read, that decision **cannot depend on the outcome of the comparison with the reported risk.**

**Question.** How large is the difference between the two rotations?
- **The implemented C3a rotation:** about the target's R axis, from `relative_velocity_t`, `relative_velocity_n` and the circular speed. This is `pc_validation_runner.py` at tag `pcv-code-v1`, lines 289–314.
- **The rotation from the source's formulation** (C3a comparison entry, `3a5ce30`):
  - chaser position (1000·`t_j2k_sma` + rel_R, rel_T, rel_N) in m;
  - chaser velocity (0, v_t, 0) + v_rel in m/s;
  - chaser axes by definition: R = pos/|pos|, N = pos×vel/|pos×vel|, T = N×R.

**Data read**, with only these columns (pandas `usecols`):
- **Files:** `data/raw/kelvins_competition_data/train_data.zip` (`train_data.csv`) and `test_data.csv`. **Not opened:** `test_data_private.csv`, the label file (as in the 2026-10-26 sign check).
- **Columns:** `relative_position_r`, `relative_position_t`, `relative_position_n`, `relative_velocity_r`, `relative_velocity_t`, `relative_velocity_n`, `t_j2k_sma`. Nothing else.
- **Units, from the raw documentation** (`data/raw/raw_data/raw_data_2015-2019.txt`):
  - `relative_position_*` in **m** (lines 44–46);
  - `relative_velocity_*` in **m/s** (lines 47–49);
  - `x_j2k_sma` in **km** (line 88).
- μ = 398600.4418 km³/s².

**Method**, per CDM (all in the target's RTN axes):
- **Circular speed:** v_t = √(μ / `t_j2k_sma`) · 1000, in m/s.
- **M_impl:** θ = atan2(`relative_velocity_n`, v_t + `relative_velocity_t`), and M_impl = [[1, 0, 0], [0, cos θ, −sin θ], [0, sin θ, cos θ]].
  - The script reimplements this.
  - In its selftest it must equal the tag's own `crossing_angle` and `c3_rotation` (their source text extracted from `pcv-code-v1` with `git show`, read only) to 1e-15 on every synthetic case.
- **M_source:**
  - pos = (1000·`t_j2k_sma` + rel_R, rel_T, rel_N) in m;
  - vel = (0, v_t, 0) + (`relative_velocity_r`, `_t`, `_n`) in m/s;
  - R = pos/|pos|, N = pos×vel/|pos×vel|, T = N×R;
  - M_source = [R T N], the chaser's axes as columns.
- **The angle of the rotation Q = M_implᵀ · M_source,** computed in a form that stays accurate at small angles:
  - cos φ = (trace Q − 1)/2;
  - sin φ = |(Q₃₂ − Q₂₃, Q₁₃ − Q₃₁, Q₂₁ − Q₁₂)| / 2;
  - **φ = atan2(sin φ, cos φ)**, in radians.
- **The first-order tilt:** eps = √(rel_T² + rel_N²) / (1000·`t_j2k_sma`), in radians.
- **Excluded and counted, per split:** rows with a non-finite value in a read column; rows with `t_j2k_sma` ≤ 0; rows with |pos × vel| = 0.

**Reported, per split** (train, test):
- n read, n used, and the exclusions;
- the percentiles **50, 90, 99, 99.9 and the maximum** of φ, and of eps;
- the **number of CDMs with φ above 1e-4, 1e-3 and 1e-2 rad**.

Counts are per CDM, not per event.

**What it does and does not measure:**
- It measures **only the difference between the two rotations.** Both share the circular-target approximations (target velocity (0, v_t, 0), target at radius a_t).
- It says nothing about how much either rotation changes a Pc, because no covariance is read.

**Selftest, required before the run** (synthetic only):
- **Setup:** a circular target orbit, and a circular chaser orbit with a known inclination and RAAN difference. The chaser is placed at a chosen offset from the target: a chosen angle along its own orbit from the line where the two planes meet, and a chosen difference in radius. The relative state is built from the inertial states and expressed in the target's RTN axes.
- **The exact angle:** the angle between M_impl and the true rotation A_tᵀ·A_c (both RTN frames built from the inertial states), computed by an independent route (`scipy.spatial.transform.Rotation`).
- **Pass condition:** the script's φ must equal that exact angle **within 1e-9 rad**, on every case.
- **Closed-form cases:**
  - a coplanar offset of d metres along T, where φ = atan(d / (1000·a));
  - a purely radial offset, where φ = 0.
- **Mutation:** transposing M_source must make the selftest fail.

The script lives in `E:/EDI-1/scratch/`, not the repository. Its SHA-256 and the sample sizes go in the results entry.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-27).


### 2026-10-27 — RESULTS: input-only bound on the C3a position-along-R approximation (pre-registered in 18689b0)

**Status:** RECORDED by Claude Code on 2026-10-27 at Sidh's instruction. Insertion only. **Facts only: no recommendation, no rule applied, nothing adopted, no code changed.**
- No covariance, risk, label or E3 value was read.
- No `pc-validate` step and no Pc engine was run.
- Whether the implementation stands as the designated C3a is **Sidh's decision**, taken after this.

**Provenance:**
- **Pre-registration:** commit `18689b0`, pushed 2026-10-27 at about 02:45 IST, before the script existed.
- **Script:** `E:/EDI-1/scratch/c3a_bound_check.py`, outside the repository. SHA-256 `8451dcb44ff7c37aa71bbda42f7470eab0ce0ee1e1fd7fca780df841c0c635a5`.
- **Results file:** `E:/EDI-1/scratch/c3a_bound_results.json`, written 2026-10-27 at about 02:47 IST. SHA-256 `8ea31a8cf23524d63b839adc83bde6f25a0c5a0aa1a0d34973c2d273aa3cca6a`.
- **Read:** only `relative_position_r`, `relative_position_t`, `relative_position_n`, `relative_velocity_r`, `relative_velocity_t`, `relative_velocity_n` and `t_j2k_sma`, from `train_data.csv` (in `train_data.zip`) and `test_data.csv`. `test_data_private.csv` was not opened.

**Selftest, run before the real data** (it also runs automatically before every real run):
- **96 inertial cases:**
  - four inclination and RAAN pairs, target radii of 6,900 and 7,200 km;
  - the chaser placed 0, 1e-5, 1e-4 or 1e-3 rad along its own orbit from the planes' line of intersection, with a radius difference of 0, +0.5 or −2 km;
  - the exact angle computed by an independent route (`scipy.spatial.transform.Rotation`).
  - **Result:** max |φ − exact| = **2.1e-16** (tolerance 1e-9).
- **The script's M_impl equals the tag's own `c3_rotation`** (extracted read-only from `pcv-code-v1`): max difference **0** (tolerance 1e-15).
- **Closed-form cases:**
  - a coplanar offset d along T, against φ = atan(d/(1000·a)): max error 8.7e-19;
  - a purely radial offset, against φ = 0: max |φ| 8.3e-17.
- **Mutation:** transposing M_source makes the selftest fail. The inertial cases are then off by up to 2.17 rad and the radial cases by 2.73 rad; the selftest exits with code 1. The script was restored byte for byte, with the SHA-256 above.
  - The coplanar closed-form case passes even under the transpose, because transposing a rotation about a single axis only reverses its sign, and the angle is the same.

**Sample sizes:**
- **train:** 162,634 CDMs read, 162,634 used.
- **test:** 24,484 read, 24,484 used.
- **Excluded:** none (0 non-finite, 0 non-positive semi-major axis, 0 zero angular momentum).

**Results.** φ is the angle of M_implᵀ·M_source; eps = √(rel_T² + rel_N²)/(1000·a_t). Both in radians.

| Split | Quantity | p50 | p90 | p99 | p99.9 | max |
|---|---|---|---|---|---|---|
| train | φ | 1.763e-3 | 5.493e-3 | 7.959e-3 | 9.069e-3 | 9.753e-3 |
| train | eps | 1.763e-3 | 5.493e-3 | 7.959e-3 | 9.068e-3 | 9.753e-3 |
| test | φ | 1.438e-3 | 5.063e-3 | 7.771e-3 | 8.955e-3 | 9.598e-3 |
| test | eps | 1.438e-3 | 5.062e-3 | 7.772e-3 | 8.955e-3 | 9.595e-3 |

| Split | n | φ > 1e-4 rad | φ > 1e-3 rad | φ > 1e-2 rad |
|---|---|---|---|---|
| train | 162,634 | 153,715 (94.5%) | 107,326 (66.0%) | 0 |
| test | 24,484 | 22,775 (93.0%) | 14,718 (60.1%) | 0 |

**In degrees:** the medians are 0.101° (train) and 0.082° (test); the maxima are 0.559° (train) and 0.550° (test).

**Observed:** at every reported percentile, φ and eps agree to within 0.03% of each other. The largest relative gap is 2.7e-4, at the test maximum (9.598e-3 against 9.595e-3).

**What this does not measure:**
- the effect of either rotation on any Pc, because no covariance was read;
- the circular-target approximations, which the two rotations share.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-27).


### 2026-10-27 — PRE-REGISTRATION: C3a variant sensitivity, input-only

**Status:** PRE-REGISTERED by Claude Code on 2026-10-27 at Sidh's instruction, **before the check is written or run**. Insertion only.
- **No script exists at the time of this commit.**
- **Read:** the position-covariance sigma and correlation fields of both objects, the relative state and `t_j2k_sma`. **Not read:** any risk, label or E3 value; `test_data_private.csv` is not opened.
- **No `pc-validate` step is run and the Pc engine is not run.** No function of `pc_foster.py` is called; its projection is reimplemented (below).
- The decision rule below is **fixed now, before any result exists.** Applying it here only says which branch holds; nothing is implemented in this step.

**Question.** How much does the choice between the two C3a rotations change the combined position covariance as seen in the encounter plane?
- **M_impl:** the implemented C3a rotation, about the target's R axis (`pc_validation_runner.py` at tag `pcv-code-v1`, lines 289–314).
- **M_source:** the source's formulation (`3a5ce30`; the angle between the two was bounded in `5a9756e`):
  - chaser position (1000·`t_j2k_sma` + rel_R, rel_T, rel_N) in m;
  - chaser velocity (0, v_t, 0) + v_rel in m/s, with v_t = √(μ/`t_j2k_sma`)·1000;
  - axes R = pos/|pos|, N = pos×vel/|pos×vel|, T = N×R, as the columns of M_source.

**Data read**, with only these columns (pandas `usecols`):
- **Files:** the same as the previous check (`18689b0`): `data/raw/kelvins_competition_data/train_data.zip` (`train_data.csv`) and `test_data.csv`.
- **Columns (19):**
  - `t_sigma_r`, `t_sigma_t`, `t_sigma_n`, `t_ct_r`, `t_cn_r`, `t_cn_t`;
  - `c_sigma_r`, `c_sigma_t`, `c_sigma_n`, `c_ct_r`, `c_cn_r`, `c_cn_t`;
  - `relative_position_r`, `relative_position_t`, `relative_position_n`;
  - `relative_velocity_r`, `relative_velocity_t`, `relative_velocity_n`;
  - `t_j2k_sma`.
- **Units:** as in `18689b0` (relative position in m, relative velocity in m/s, `t_j2k_sma` in km); μ = 398600.4418 km³/s².

**Method**, per CDM, all in the target's RTN axes:
- **Covariances:** C_t from the `t_*` fields and C_c from the `c_*` fields, built as `position_covariance_rtn` builds them (`pc_foster.py` lines 49–66): diagonal sigma², off-diagonals correlation·sigma·sigma, with `x_ct_r` as (T, R), `x_cn_r` as (N, R) and `x_cn_t` as (N, T).
- **M_impl and M_source:** as in `18689b0`. In the selftest, M_impl must equal the tag's own `c3_rotation` (extracted read-only with `git show`, as before) to 1e-15.
- **Combined covariances:** Sigma_impl = C_t + M_impl·C_c·M_implᵀ and Sigma_src = C_t + M_source·C_c·M_sourceᵀ.
  - These are computed directly as 3×3 matrices. The runner's write-back as sigmas and correlations, rebuilt by the engine, is not reproduced; it differs only by rounding.
- **Encounter-plane projection,** reimplemented from the engine's `bplane_projection` (`pc_foster.py` lines 69–92):
  - r = relative position, v = relative velocity;
  - axis1 = (r×v)/|r×v|, axis2 = v̂×axis1;
  - the engine's fallback when r×v = 0 (seed (1, 0, 0), or (0, 1, 0) if |seed·v̂| > 0.9, made orthogonal to v̂) is reproduced, and such rows are counted;
  - P = [axis1; axis2] (2×3), and Sigma2D = P·Sigma·Pᵀ for both Sigma_impl and Sigma_src, with the same P.
  - **The in-plane basis does not affect the reported quantities:** the determinant and eigenvalues of a 2×2 matrix are unchanged by a rotation of its orthonormal basis, so only the plane matters. The plane depends only on v, which both variants share.
- **Quantities:**
  - q = 0.5·log10(det Sigma2D_impl / det Sigma2D_src);
  - ρ = log10(λmin_impl / λmin_src), the log ratio of the smaller eigenvalues of the two 2×2 matrices;
  - the chaser ratio `c_sigma_t` / `c_sigma_r`.
- **Excluded and counted, per split:**
  - a non-finite value in any read column;
  - `t_j2k_sma` ≤ 0;
  - |pos×vel| = 0 for the chaser state of M_source;
  - zero relative velocity (encounter plane undefined, as in the engine);
  - det Sigma2D ≤ 0, or λmin ≤ 0, in either variant (a covariance that is not positive definite in the plane).

**Reported, per split** (train, test). Counts are per CDM, not per event; percentiles use numpy's default (linear) method.
- n read, n used, each exclusion count, and the number of rows that used the r×v = 0 fallback;
- the percentiles **50, 90, 99, 99.9 and the maximum** of |q| and of |ρ|;
- the **number of CDMs with |q| above 0.01, 0.05 and 0.1**;
- the **median and 90th percentile of `c_sigma_t` / `c_sigma_r`**, over the rows used.

**What it does and does not measure:**
- **q is a proxy for the effect on Pc.** Pc also depends on the direction of the miss vector relative to the axes of Sigma2D, and on the hard-body radius, neither of which q captures.
- No risk, label or E3 value is read, and the engine is not run.
- Both variants share the circular-target approximations (target velocity (0, v_t, 0), target at radius a_t).

**Decision rule, fixed in advance** (Sidh's, from the brief):
- **If the 99th percentile of |q| is below 0.05 in both splits:** the implemented C3a stands as the designated convention, with this bound documented.
- **Otherwise:** the source formulation becomes the designated C3a, and the implementation is kept as a labelled approximation. This is done through a dated amendment, a code change, tests and a new tag, all before any real-data run.
- The results entry states which branch holds. **It implements nothing.**

**Selftest, required before the run** (synthetic only):
- **Analytic case:**
  - a diagonal chaser covariance diag(σ_R², σ_T², σ_N²) with σ_R ≠ σ_T, and a zero target covariance;
  - two rotations about N, by θ1 and θ2, used in place of M_impl and M_source;
  - relative velocity along T and relative position in the R–N plane, so the encounter plane is the R–N plane, perpendicular to T;
  - there det Sigma2D = σ_N²·(σ_R²·cos²θ + σ_T²·sin²θ), so q is known in closed form, and so is λmin = min(σ_N², σ_R²·cos²θ + σ_T²·sin²θ);
  - **pass:** the script's q and ρ within **1e-9** of the closed form on every case, and **q = 0 exactly when θ1 = θ2.**
- **M_source against the exact rotation:**
  - the synthetic circular-orbit cases of `18689b0` (target and chaser orbits with known inclination and RAAN, the relative state built from the inertial states);
  - **pass:** M_source within 1e-9 of the exact A_tᵀ·A_c, element by element;
  - **pass:** q computed with M_source within 1e-9 of q computed with A_tᵀ·A_c, for a full (non-diagonal) synthetic chaser covariance.
- **The projection:** on random synthetic r and v, plus an r ∥ v case, P must be orthonormal (P·Pᵀ = I to 1e-12) and perpendicular to v (|P·v̂| ≤ 1e-12).
- **Mutation:** transposing M_source must make the selftest fail.
  - The analytic case alone cannot catch it: transposing a rotation about one axis only reverses the sign of θ, and the closed form depends on cos² and sin².
  - The exact-rotation cases must catch it.

The script lives in `E:/EDI-1/scratch/`, not the repository. Its SHA-256, the sample sizes and the branch of the rule that applies go in the results entry.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-27).


### 2026-10-27 — RESULTS: C3a variant sensitivity, input-only (pre-registered in 1201af5)

**Status:** RECORDED by Claude Code on 2026-10-27 at Sidh's instruction. Insertion only. **Facts, and which branch of the pre-registered rule holds. Nothing is implemented, no code in the repository is changed, and nothing is amended here.**
- **Read:** only the 19 pre-registered columns. **Not read:** any risk, label or E3 value; `test_data_private.csv` was not opened.
- **No `pc-validate` step and no Pc engine was run.** No function of `pc_foster.py` was called.

**Provenance:**
- **Pre-registration:** commit `1201af5`, committed and pushed 2026-10-27 at 15:31 IST, before the script existed.
- **Script:** `E:/EDI-1/scratch/c3a_sensitivity_check.py`, outside the repository. SHA-256 `dfa801c0286859c0b5a4768dd2822d129eda3cb64a7a64e1f094f5b099648032`.
- **Real run:** 2026-10-27, 15:33:33 to 15:33:50 IST. The selftest ran first in the same process and passed.
- **Results file:** `E:/EDI-1/scratch/c3a_sensitivity_results.json`. SHA-256 `b1c45b5f01fef877ef46736e73dbe2faabc1bc0974e81fd9edc76e0f402d61bf`.
- **Files:** `train_data.csv` (in `train_data.zip`) and `test_data.csv`, the same as in `18689b0`.

**Selftest** (synthetic only):
- **Analytic case:**
  - 1,176 cases: four diagonal chaser covariances, a zero target covariance, θ1 and θ2 from seven angles each, three relative positions in the R–N plane (one parallel to v, using the fallback), and two along-T velocities;
  - max |q − closed form| = **4.4e-14**, and max |ρ − closed form| = **8.8e-14** (tolerance 1e-9);
  - **q = 0 exactly** on every case with θ1 = θ2.
- **Exact rotation:**
  - the 96 synthetic orbit cases of `18689b0`, 8 of them through the r×v = 0 fallback;
  - max |M_source − A_tᵀ·A_c| = **5.6e-16**, and max |q(M_source) − q(exact)| = **1.2e-14**, for a full (non-diagonal) chaser covariance (tolerance 1e-9);
  - **M_impl equals the tag's `c3_rotation`** (extracted read-only from `pcv-code-v1`): max difference **0** (tolerance 1e-15).
- **Projection:**
  - 1,004 cases, 4 of them through the fallback;
  - max |P·Pᵀ − I| = 6.7e-16, and max |P·v̂| = 2.2e-16 (tolerance 1e-12);
  - the hand case r = R, v = T gives the axes (N, R) exactly.
- **One correction to the test input before any real data was read:**
  - On the first selftest run, the projection part failed. Its "r ∥ v" input was r = 3·v. In floating point, 3·v is not exactly parallel to v, so r×v was rounding noise rather than 0, the fallback did not trigger, and the axes came from noise.
  - The engine (`pc_foster.py` line 82) also tests for exactly 0, so it behaves the same way.
  - The input was changed to r = 2·v. Scaling by a power of 2 is exact, so the cross product is exactly 0 and the case tests the fallback as intended.
  - **No tolerance or criterion was changed.**
- **Mutation** (`E:/EDI-1/scratch/mutate_c3a_sensitivity.py`, SHA-256 `a094ae010d53a4007301cb9693b9a0087829465004ae13da0d65383efdd7757c`): **transposing M_source makes the selftest fail** (exit code 1).
  - In the exact-rotation cases, max |M_source − A_tᵀ·A_c| = 1.77 and max |q(M_source) − q(exact)| = 0.52.
  - The analytic case still passes under the transpose, as the pre-registration stated it would.
  - The script was restored byte for byte, with the SHA-256 above.

**Sample sizes:**
- **train:** 162,634 CDMs read, **162,623** used. 11 were excluded for a non-finite value in a read column.
- **test:** 24,484 read, **24,478** used. 6 were excluded for a non-finite value.
- **No other exclusions:** 0 non-positive `t_j2k_sma`, 0 zero angular momentum, 0 zero relative velocity, and 0 rows not positive definite in the plane.
- **Fallback:** 0 used rows needed the r×v = 0 fallback.

**Results.** q = 0.5·log10(det Sigma2D_impl / det Sigma2D_src); ρ = log10(λmin_impl / λmin_src).

| Split | Quantity | p50 | p90 | p99 | p99.9 | max |
|---|---|---|---|---|---|---|
| train | abs(q) | 7.02e-6 | 2.42e-4 | **0.1016** | 0.910 | 1.182 |
| train | abs(ρ) | 8.39e-6 | 4.81e-4 | 0.2032 | 1.819 | 2.364 |
| test | abs(q) | 6.87e-6 | 2.98e-4 | **0.1073** | 0.900 | 1.030 |
| test | abs(ρ) | 8.29e-6 | 6.00e-4 | 0.2146 | 1.801 | 2.061 |

| Split | n used | abs(q) > 0.01 | abs(q) > 0.05 | abs(q) > 0.1 |
|---|---|---|---|---|
| train | 162,623 | 3,420 (2.10%) | 2,099 (1.29%) | 1,636 (1.01%) |
| test | 24,478 | 641 (2.62%) | 367 (1.50%) | 251 (1.03%) |

**Chaser `c_sigma_t` / `c_sigma_r`**, over the rows used:
- **train:** median **53.1**, 90th percentile **247.9**;
- **test:** median **75.9**, 90th percentile **271.6**.

**Which branch of the rule holds:**
- The 99th percentile of |q| is **0.1016 (train) and 0.1073 (test)**. Both are above 0.05, so the condition "below 0.05 in both splits" fails.
- **The second branch holds:** the source formulation becomes the designated C3a, with the implementation kept as a labelled approximation, through a dated amendment, a code change, tests and a new tag, all before any real-data run.
- **None of that is done here.** No amendment, code change, test or tag is made in this entry.

**What this does and does not measure:**
- **q is a proxy for the effect on Pc.** Pc also depends on the direction of the miss vector relative to the axes of Sigma2D, and on the hard-body radius; q captures neither.
- No Pc was computed, and the effect on any Pc, risk, label or E3/E14 result is not measured.
- Counts are per CDM, not per event.

**Diagnostic, NOT pre-registered,** recorded for transparency only; it does not enter the rule.
- **Script:** `E:/EDI-1/scratch/c3a_sensitivity_diag.py`, SHA-256 `b3d141f4de3bea6b41f68b3074f548ea8e26af1710d27214d84cfe0ad40f92ec`. It reads the same 19 columns and takes φ from the `18689b0` script.
- **In the rows with |q| > 0.1:**
  - ρ = 2q to within 3.2e-4 (train) and 2.2e-4 (test), so the change is almost entirely in the smaller in-plane eigenvalue;
  - the median of φ·`c_sigma_t`/`c_sigma_r` is **2.32 (train) and 2.40 (test)**, against 0.069 and 0.087 in the rows with |q| ≤ 0.01;
  - the median `c_sigma_t`/`c_sigma_r` is about 365 (train) and 368 (test), against about 52 and 74;
  - **q > 0 in 98.8% (train) and 100% (test)** of these rows: the implemented rotation gives the larger projected determinant.
- **Across all rows used,** the Spearman correlation of |q| with φ·`c_sigma_t`/`c_sigma_r` is 0.44 (train) and 0.49 (test).
- **Observed:** a tilt φ below 0.01 rad matters where the chaser covariance is long along T, because φ·σ_T then becomes comparable to σ_R or larger, and it leaks into the thin direction in the plane. This observation explains the size of q. It is not a further result.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-27).


### 2026-10-27 — AMENDMENT to the Pc validation pre-registration: C3a: second branch of the sensitivity rule

**Status:** AMENDMENT, recorded by Claude Code on 2026-10-27 at Sidh's instruction. Insertion only.
- **No earlier entry is edited**, and the validation YAML (`config/experiments/pc_validation.yaml`) is **not edited on either branch.**
- **Pushed before any code change.** No real-data step has been run under this amendment or before it: no `pc-validate` step on real events, and no Pc engine on real data.

**The rule, fixed before the check** (pre-registration `1201af5`, 2026-10-27):
- If the 99th percentile of |q| is below 0.05 in both splits, the implemented C3a stands as the designated convention.
- Otherwise, the source formulation becomes the designated C3a, and the implementation is kept as a labelled approximation, through a dated amendment, a code change, tests and a new tag, all before any real-data run.
- Here q = 0.5·log10(det Sigma2D_impl / det Sigma2D_src), the combined position covariance projected onto the encounter plane.

**Outcome** (results entry `ea82d8c`; script `E:/EDI-1/scratch/c3a_sensitivity_check.py`, SHA-256 `dfa801c0286859c0b5a4768dd2822d129eda3cb64a7a64e1f094f5b099648032`):
- the 99th percentile of |q| is **0.1016 (train, n = 162,623)** and **0.1073 (test, n = 24,478)**;
- both are above 0.05, so **the second branch holds.**

**Basis of the designation:**
- It follows from a rule **fixed before the check** and applied to **input-only data**: the sigma and correlation fields, the relative state and `t_j2k_sma`.
- No risk, label or E3 value was read, and no Pc was computed.
- It therefore **cannot depend on agreement with the reported risk.**

**The conventions from this amendment on:**
- **C3a, the designated convention: the source formulation.** Per CDM, in the target's RTN axes, with v_t = √(μ/`t_j2k_sma`)·1000 m/s:
  - chaser position **(1000·`t_j2k_sma` + rel_R, rel_T, rel_N)** in m;
  - chaser velocity **(0, v_t, 0) + v_rel** in m/s;
  - chaser axes **R = pos/|pos|, N = pos×vel/|pos×vel|, T = N×R**;
  - **M** with the chaser's axes as its columns;
  - **combined = C_t + M·C_c·Mᵀ.**
  - **The unit conversion 1000·a_t (km to m) is part of the specification** (`3a5ce30`, unit correction).
  - Relative position and velocity are read as chaser − target, in the target's RTN frame (ESA replies 2 and 3).
- **C3a_R: the previous implementation, retained as a labelled approximation.**
  - It is the rotation about the target's R axis by atan2(v_rel_N, v_t + v_rel_T), as in `pc_validation_runner.py` at tag `pcv-code-v1`, lines 289–314.
  - It is **reported without the 10 pp flag rule.**
- **C3b: a control, reported without any rule.**
  - Its computation is **unchanged**: the C3a_R construction with the relative velocity read as target − chaser.
  - It is not rebuilt on the source formulation.
- **The 10 pp flag rule** (`conventions_material_change_pp`) **applies to C3a.**
  - C0, C1 (the negative control, under its own insensitivity rule), C3a_R and C3b are never flagged.
- **C0, C1 and C4 (C4a, C4b) are unchanged.** This includes C4's flag rule.

**How the YAML relates to this amendment** (the YAML is not edited):
- **The conventions list** (C0, C1, C3a, C3b, C4a, C4b) does not contain C3a_R. **The runner adds C3a_R in code, immediately after C3a,** under this amendment.
- **The YAML's description of C3a** ("rotated into the target RTN frame about R by the crossing angle, circular-orbit approximation") describes **what is now C3a_R**. This amendment supersedes it.
- **The comment on `conventions_material_change_pp`** ("conventions other than C1") is superseded by the flag rule above. **The value 10.0 is unchanged.**
- **The YAML's canonical SHA-256 is unchanged:** `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`.

**Order of work:**
- **The code change precedes any real-data run.** It is made on `pc-validation`, tests first, after this entry is merged there, and tagged `pcv-code-v2`.
- **The guard of `kc pc-validate` will additionally require this entry's heading,** and that of the 2026-10-26 C3a designation amendment (`fb4f957`), in DECISIONS.md at the `--prereg-commit`.

**Not measured:** the effect of the C3a designation, and of C3a against C0, on E3 and E14 **remains unmeasured.**

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-27).


### 2026-10-30 — Pc validation: first real-data stage authorised

**Status:** AUTHORISATION (Sidh), recorded by Claude Code on 2026-10-30 at Sidh's instruction. Insertion only.
- **Pushed before the run.** No `kc pc-validate` step has been run on real data before this entry.
- **No earlier entry is edited**, and the validation YAML is not edited.

**What is run:**
- **Pre-registration commit:** `--prereg-commit c3d364b` (the merge of phase5 into `pc-validation`, which holds the confirmation entry and both C3a amendments).
- **Code:** tag **`pcv-code-v2`** (commit `e82322e`), checked out detached.
- **Validation YAML:** canonical SHA-256 **`7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`**, unchanged.
- **The first stage is the steps `sample`, `self-convergence` and `gate`, in that order, and nothing else.**
- **Not authorised by this entry:** the `compare`, `m2` and `conventions` steps.

**Accepted as implemented (Sidh):**
- **C3a_R** is implemented in code (`convention_ids`, which adds it after C3a). The YAML's C3a description text describes C3a_R. **Accepted.**
- **C3b** stays the registered computation: the rotation about R with the relative velocity's sign reversed. **This is a note on the name only**; the computation is not changed.

**Reading `test_data_private.csv`:**
- **Sidh authorises reading `test_data_private.csv` for the pre-registered stratified sample and the validation steps only.**
- **Why:**
  - it holds the official-test target CDMs' inputs and their reported risk;
  - no model is evaluated;
  - E14 already read it.
- **How the stage-1 steps use it** (code at `pcv-code-v2`, read with `git show`):
  - `sample`: `official_test_target_cdms` reads all its rows and columns (schema-checked), and stratifies on `true_risk` (renamed `target_log_risk`, written to the sample table as `reported`) with E3's edges.
  - `self-convergence` and `gate`: re-read it, to take the full rows of the 270 sampled events.

**Pending, before the `conventions` step:**
- **As stated by Sidh:** the new C3a raises an error on a row with zero chaser angular momentum or a non-finite input. This must be amended, tested and tagged before the `conventions` step.
- **Observed on synthetic rows at `pcv-code-v2`** (Claude Code, 2026-10-30, the tag's `src` exported with `git archive`; no real data):
  - **zero chaser angular momentum raises `ValueError`;**
  - **a non-finite input does not raise.** NaN in a relative position, `t_j2k_sma` or a chaser sigma, or inf in a relative velocity, propagates into the rotated chaser covariance as NaN, and `engine_eval` then records the per-event error "missing required field".
  - How the amendment should treat each case is Sidh's decision.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-30).


### 2026-10-30 — RESULTS: Pc validation, first real-data stage (sample, self-convergence, gate; authorised in 59340f2)

**Status:** RECORDED by Claude Code on 2026-10-30 at Sidh's instruction. Insertion only. **Facts only: no recommendation, no comparison of the engine with the independent methods, and nothing read against E3 or E14.**
- **Run:** only `sample`, `self-convergence` and `gate`. **Not run:** `compare`, `m2`, `conventions`.
- **Interpretation is Sidh's.**

**Run identity:**
- **Run id:** `pcv-stage1-2026-10-30T03:09:21+05:30`, the start of the `sample` step.
- **Code:** tag `pcv-code-v2`, commit `e82322e46626212195fabfd3ef1632a473872527`, checked out detached; tree clean.
- **Pre-registration:** `--prereg-commit c3d364b`; the guard accepted it for all three steps.
- **Validation YAML:** canonical SHA-256 `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`.
- **Base config hash:** `00d1cb2ddd3bf10c415095aebaf67dcb863eb2a5dc4dc930744dad51566b67f5`.
- **Inputs checked beforehand:**
  - `reports/tables/e3_full_comparison.csv` SHA-256 `4a2863cd013e0c3e3f3cbd37c4eaeb1a400bf81f48e637b5fcc95845b4aa471a`, as expected;
  - `data/processed/events.parquet` present, though none of the three steps reads it.
- **Machine before the run:** commit headroom 14.43 GB of 38.18 GB; free RAM 2.52 GB of 15.71 GB.
  - The 5-second sampler (`E:/EDI-1/logs/pcv_stage1_commit.log`, 75 samples, covering both runs) recorded a minimum headroom of **12.30 GB**.

**Step timings** (wall clock; logs `E:/EDI-1/logs/pcv_<step>.log`):

| Step | Start (IST) | Wall clock | Exit | Tables written |
|---|---|---|---|---|
| `sample` | 03:09:21 | 16 s | 0 | `pcv_sample_official.csv`, `pcv_sample_e3.csv` |
| `self-convergence` | 03:09:37 | 35 s | 0 | `pcv_engine.csv`, `pcv_self_convergence.csv` |
| `gate` | 03:10:12 | 101 s | 0 | `pcv_independent.csv`, `pcv_gate.csv` |

- **Total:** about 2.5 minutes. Each step also wrote its `pcv_provenance_<step>.json`.
- **The committed estimate** (`4a65ccb`, all six steps, 370 events): about 2 minutes to 1 hour (56.8 min, the worst case at 2x). Data loading was not included. The stop rule (a step over 2x that upper bound) was not approached.

**Sample:**
- **Official-test draw (270 events, all unique):** floor (== −30) 30; (−30, −15] 30; (−15, −10] 30; (−10, −6] 30; (−6, 0] 150.
- **E3 set (100 events):** 20 in each of the five strata.
- **SHA-256:**
  - `pcv_sample_official.csv`: `75940f08e2d577ece44850d8de4e11cff7ab23d6910100a6834706209d0f2937`;
  - `pcv_sample_e3.csv`: `045d30003473f155423885f88ca14cac5e72421ce9242b65b21f78709004e2b1`.

**Self-convergence** (engine at 1x against 2x grid; e_s is the 95th percentile of the absolute difference; tau_s = max(0.01, 3·e_s)):

| Set | Stratum | n | Non-finite pairs | e_s | tau_s |
|---|---|---|---|---|---|
| official | floor (== −30) | 30 | 0 | 4.710e-2 | 0.1413 |
| official | (−30, −15] | 30 | 0 | 7.739e-6 | 0.01 |
| official | (−15, −10] | 30 | 0 | 4.194e-7 | 0.01 |
| official | (−10, −6] | 30 | 0 | 1.883e-7 | 0.01 |
| official | (−6, 0] | 150 | 0 | 3.298e-7 | 0.01 |
| e3 | floor (== −30) | 20 | 0 | 1.145e-4 | 0.01 |
| e3 | (−30, −15] | 20 | 0 | 7.540e-7 | 0.01 |
| e3 | (−15, −10] | 20 | 0 | 4.476e-7 | 0.01 |
| e3 | (−10, −6] | 20 | 0 | 4.968e-8 | 0.01 |
| e3 | (−6, 0] | 20 | 0 | 6.110e-7 | 0.01 |

**Gate: M1 against M3** (`pcv_gate.csv`; threshold: median |Δlog10| ≤ 0.005):

| Set | Events with both values | Without one | Median |Δlog10| | Max |Δlog10| | Outcome |
|---|---|---|---|---|---|
| official | 262 | 8 | 9.555e-6 | 2.393e-3 | **pass** |
| e3 | 100 | 0 | 2.148e-5 | 2.364e-3 | **pass** |

- **M1:** converged for all 370 events (`m1_ier` = 0 throughout).
- **Assembly errors:** none.
- **M3:** escalated to 1e7 samples for 14 events: 12 in the official floor stratum and 2 in the E3 floor stratum.
- **Events without an independent value, per stratum:**
  - **official floor (== −30): 8 of 30 lack an M3 value** (M3 not informative after escalation; sample indices 4, 6, 12, 16, 19, 24, 28, 29);
  - every other stratum, in both sets: 0.
- **"Not informative":**
  - In the official floor stratum, 8 of 30 events (26.7%) lack an independent value. That is above the pre-registered 10% (`not_informative_if_frac_missing_above: 0.10`).
  - The classification itself is made by the `compare` step, which was not run.
  - No other stratum has a missing value.

**Determinism:**
- **The stage was run a second time** at the same commit, with the same `--prereg-commit`. The output went to `E:/EDI-1/runs/pcv_stage1_rerun/tables`, through a copy of `config/default.yaml` that differs only in `paths.tables_dir`, with a copy of `e3_full_comparison.csv` (same SHA-256). Timings: 14 s, 34 s, 110 s.
- **All 7 CSV tables are byte-identical** between the two runs.
- **The 3 provenance JSON files differ only in `base_config_hash`** (the changed `tables_dir`), `written_utc`, and the written table paths. Their commit, pre-registration commit and YAML hash are the same.

**Hashes:**
- **File:** `reports/hashes/PCV-stage1.sha256.csv`, 9 files (6 tables and 3 provenance sidecars of the first run), status `first-recorded`.
- **Columns:** as in `E1-E3.sha256.csv`, plus `pc_validation_yaml_sha256`, `prereg_commit`, `run_id` and `step`.
- **Written by** `E:/EDI-1/scratch/hash_pcv_stage1.py` (SHA-256 `b3f935b8a923eeb49bbab1b4fa49e9cc87cd5123fc5d80934652db839bd8341a`), outside the repository.

| File | SHA-256 |
|---|---|
| `pcv_sample_official.csv` | `75940f08e2d577ece44850d8de4e11cff7ab23d6910100a6834706209d0f2937` |
| `pcv_sample_e3.csv` | `045d30003473f155423885f88ca14cac5e72421ce9242b65b21f78709004e2b1` |
| `pcv_engine.csv` | `b04dd89e584b3f7e3ca7d7923b9710c0c6d02562cb3bae3b0ec8da1087c623cf` |
| `pcv_self_convergence.csv` | `100abf15c0aa906a5f0cff4510b2df2182dab1e12fd73ed273979f2cb36603c7` |
| `pcv_independent.csv` | `f35b6900ec273c390ebc349a2990d01f62fb85db1979e4750498dc6d0114eedf` |
| `pcv_gate.csv` | `195b13d94fd22d5be736bd1c7a7df29ffa355282f1f909c410c557a60452eaa0` |
| `pcv_provenance_sample.json` | `f289b4c77bce6a4a345be672d2d1bd7d7b86cfa5ff19e880c9e50653784965bf` |
| `pcv_provenance_self_convergence.json` | `7fb8d4104924ef4713f902ec958ca5c60145fbfb8ac223a678e3d36293ef3be5` |
| `pcv_provenance_gate.json` | `425f893fa19c7e8b0971988bc921a252384358ae613fad48b5c2f02d10c57685` |

**What the stage read** (code at `pcv-code-v2`):
- `test_data_private.csv` (all columns) for the official-test rows, as authorised in `59340f2`;
- `train_data.csv` (in `train_data.zip`) for the E3 rows;
- `e3_full_comparison.csv`. Only its `event_uid`, `time_to_tca`, `stratum` and `reported` columns are used; the whole file is parsed.
- **The reported risk** is used to stratify and to check the E3 rows (reported == risk). It is carried into the sample tables and `pcv_engine.csv` as the column `reported`. **No step compared it with anything.**

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-30).


### 2026-10-30 — Pc validation: compare step authorised

**Status:** AUTHORISATION (Sidh), recorded by Claude Code on 2026-10-30 at Sidh's instruction. Insertion only.
- **Pushed BEFORE the `compare` step runs.** Every fact below was established **before compare**, from the stage-1 tables and the code and text at fixed commits.
- **Scope:** only `kc pc-validate compare --prereg-commit c3d364b`, from tag `pcv-code-v2` (`e82322e`), detached.
- **Not authorised:** `m2`, `conventions`, any edit to code, the YAML or tags, any C3a amendment, any merge, and anything touching `main`.

**Decisions recorded by Sidh in sending this instruction:**
1. **The pre-registered rules stand unchanged:** the 10% not-informative rule, `missing_independent_value_policy: exclude`, and the tau rule. **Nothing is revised after seeing stage 1.**
2. **The official floor stratum will be classified by the rule exactly as the compare step computes it.** That classification is not a new decision.
3. **Only the `compare` step is authorised now.**
4. **Interpretation of the compare result is deferred to Sidh.**

**Correction to the stage-1 results entry (`e3d0b95`):**
- That entry, and its commit message, say "All 7 CSV tables are byte-identical". **The correct count is 6.**
- Stage 1 wrote 6 CSV tables and 3 JSON provenance sidecars, 9 files in all. All 9 are in `reports/hashes/PCV-stage1.sha256.csv`.

| File | Type | Step |
|---|---|---|
| `pcv_sample_official.csv` | CSV | `sample` |
| `pcv_sample_e3.csv` | CSV | `sample` |
| `pcv_engine.csv` | CSV | `self-convergence` |
| `pcv_self_convergence.csv` | CSV | `self-convergence` |
| `pcv_independent.csv` | CSV | `gate` |
| `pcv_gate.csv` | CSV | `gate` |
| `pcv_provenance_sample.json` | JSON | `sample` |
| `pcv_provenance_self_convergence.json` | JSON | `self-convergence` |
| `pcv_provenance_gate.json` | JSON | `gate` |

- The rerun comparison covered all 9 files. **The 6 CSV tables are byte-identical.** The 3 JSON sidecars differ only in `base_config_hash`, `written_utc` and the table paths.
- That is the only correction; the 9-file hash count was right.

**Pre-registered draw sizes** (verbatim):
- **The official set,** `config/experiments/pc_validation.yaml` at `c3d364b`:
  - line 17: `  # population sizes floor 1,673; (-30,-15] 108; (-15,-10] 138; (-10,-6] 98; (-6,0] 150.`
  - line 19: `    take_all_strata: ["(-6, 0]"]          # all 150 high-risk events`
  - line 20: `    per_stratum_n: 30                     # floor, (-30,-15], (-15,-10], (-10,-6]`
- **The E3 set:**
  - YAML line 23: `  # E3's existing 100 training-pool CDMs, matched on (event_uid, time_to_tca); all 100 match`
  - `config/default.yaml` line 225: `  n_sample_cdms: 100         # ~100 CDMs, stratified across risk levels (E3 spec)`
  - line 226: `  n_risk_strata: 5           # stratification bins for the sample`
  - line 231: `  # numbers of CDMs are drawn per non-empty stratum, so the sample spans the risk`
- **The draw matches:** official 30 / 30 / 30 / 30 / 150, and E3 20 × 5.

**Official floor stratum, independent methods only** (`pcv_independent.csv`; `pcv_engine.csv` not opened for this):
- **The 8 events with no M3 value** (sample indices 4, 6, 12, 16, 19, 24, 28, 29):
  - M1 log10 Pc min / median / max: −258939 / −52260 / −2847.4;
  - all M1 converged;
  - M3 not informative, escalated, n = 1e7; its relative SE at 1e7 min / median / max 0.005119 / 0.010793 / 0.023067.
- **The 22 events with an M3 value:**
  - M1 log10 Pc min / median / max: −91541.7 / −842.994 / −23.4397;
  - M3 informative for all 22;
  - 18 at n = 1e6, relative SE min / median / max 5.548e-5 / 0.001171 / 0.004873;
  - 4 escalated to 1e7, relative SE 0.002544 / 0.003728 / 0.004806.
- **Not recorded in the table:**
  - the relative SE at 1e6 of escalated events (only the final value is kept);
  - any HBR or sigma column.

**Self-convergence** (`pcv_self_convergence.csv`):
- **Included:** all events in every stratum. n_nonfinite_pairs is 0 everywhere, and e_s uses only finite pairs (runner line 211).
- **official:** floor e_s 0.04710491521764182, tau_s 0.14131474565292546; every other stratum tau_s 0.01, with e_s:
  - (−30, −15] 7.739e-6;
  - (−15, −10] 4.194e-7;
  - (−10, −6] 1.883e-7;
  - (−6, 0] 3.298e-7.
- **e3:** tau_s 0.01 in every stratum, with e_s floor 1.145e-4; (−30, −15] 7.540e-7; (−15, −10] 4.476e-7; (−10, −6] 4.968e-8; (−6, 0] 6.110e-7.
- **The max grid difference is not in this table.** It was not computed, because `pcv_engine.csv` was not opened before compare.

**M1 against M3 per stratum: descriptive, NOT pre-registered, no threshold applied** (`pcv_independent.csv`):

| Set | Stratum | n | With both | Median abs Δ | p95 abs Δ | Max abs Δ |
|---|---|---|---|---|---|---|
| official | floor (== −30) | 30 | 22 | 2.9657e-4 | 1.8684e-3 | 2.3929e-3 |
| official | (−30, −15] | 30 | 30 | 1.0577e-4 | 6.4876e-4 | 9.4767e-4 |
| official | (−15, −10] | 30 | 30 | 7.8350e-6 | 1.5196e-4 | 4.3675e-4 |
| official | (−10, −6] | 30 | 30 | 4.4055e-6 | 1.4158e-4 | 3.2449e-4 |
| official | (−6, 0] | 150 | 150 | 7.3835e-6 | 1.9307e-4 | 5.7398e-4 |
| e3 | floor (== −30) | 20 | 20 | 1.4439e-4 | 1.5374e-3 | 2.3645e-3 |
| e3 | (−30, −15] | 20 | 20 | 4.2414e-5 | 2.4195e-4 | 4.0197e-4 |
| e3 | (−15, −10] | 20 | 20 | 1.5765e-5 | 1.3666e-4 | 4.0636e-4 |
| e3 | (−10, −6] | 20 | 20 | 9.4606e-6 | 5.8791e-5 | 7.1657e-5 |
| e3 | (−6, 0] | 20 | 20 | 9.2352e-6 | 1.0210e-4 | 1.9496e-4 |

- The set-level values reproduce `pcv_gate.csv`: official median 9.554863951599657e-06 on 262 events; e3 2.147582179645724e-05 on 100.

**Compare semantics: code at `pcv-code-v2`** (`src/kelvins_conformal/models/pc_validation_runner.py`), verbatim:
- **(i) Per-method fractions, lines 234–248:**
  - `    missing = lacks & ~err                    # an engine error stays a disagreement even if the method lacks a value`
  - `    eff[err] = math.inf                       # engine error: a disagreement (item 9 as amended)`
  - `        keep = ~missing`
  - `    frac = float(np.mean(e <= tau))`
  - The agreement test is lines 250–251: `    agree = (frac >= float(agreement["min_frac_within"]) and not bool(np.any(e > float(agreement["max_abs_any"])))` and `             and med <= float(agreement["max_median_abs"]))`.
- **(ii) Both methods, line 283:** `    agree = bool(s1["agree"] and s3["agree"])`
  - **There is no event-level "agrees with both" fraction.** Each method is judged on its own denominator.
  - An event with an M1 value and no M3 value is **counted in M1's fraction and excluded from M3's**, unless the engine erred on it, in which case it stays in both as a disagreement.
- **(iii) The 10% rule, lines 282 and 284:**
  - `    frac_lacking = float(np.mean(l1 | l3)) if err.size else math.nan`
  - `    not_informative = bool(err.size == 0 or frac_lacking > threshold)`
  - **The denominator is all of the stratum's events,** engine-error events included, and the test is strictly greater than 0.10.
- **The tau source, line 602:** `        tau = float(sc.loc[(sc["set"] == set_name) & (sc["stratum"] == stratum), "tau_s"].iloc[0])`

**Pre-registered text at `c3d364b`, verbatim:**
- **(iv) YAML,** `config/experiments/pc_validation.yaml` lines 33–34 and 36–53:

```
gate_m1_m3:
  max_median_abs_dlog10: 0.005 # step (ii): M1 vs M3 must agree, else outcome b'
agreement:
  tau_floor: 0.01              # tau_s = max(tau_floor, tau_mult * e_s)
  tau_mult: 3.0                # e_s = per-stratum 95th pct of |engine(2x) - engine(1x)|
  min_frac_within: 0.95
  max_abs_any: 0.1
  max_median_abs: 0.005
  # Item 9, AMENDED (Sidh 2026-10-24): agreement requires the engine to agree with BOTH M1 and M3,
  # and an engine evaluation error counts as a DISAGREEMENT (it is not excluded).
  require_both_m1_m3: true
  engine_errors_count_as_disagreement: true
  # SET by Sidh on 2026-10-25, before any real-data run (was OPEN, null): an event with no valid
  # independent value (M1 non-convergence, or M3 "not informative") is EXCLUDED from that method's
  # agreement fractions. Engine evaluation errors still count as disagreements (above). Excluded
  # events are listed per stratum. A stratum is classed "not informative" if more than 10% of its
  # events lack an M1 or an M3 value.
  missing_independent_value_policy: exclude
  list_excluded_events_per_stratum: true
  not_informative_if_frac_missing_above: 0.10
```

- **DECISIONS.md at `c3d364b`:**
  - 2026-10-24 confirmation, item 9: "engine evaluation errors **count as disagreements**; agreement **requires both M1 and M3**";
  - the 2026-10-14 reconstruction, section 4: "≥ 95% of the stratum's events lie within τ_s", "no event lies beyond 0.1", "the median |Δ| is ≤ 0.005", "The floor stratum is judged on unfloored values";
  - 2026-10-25 (c): "excluded from that method's agreement fractions" and "more than 10% of its events lack an M1 or an M3 value".

**Go/no-go:**
- **The code and the pre-registered text agree on (i) to (iv).** Neither defines an event-level joint fraction for (ii); both judge each method separately and require both.
- The engine values entering compare are the unfloored ones (`engine_log10` = `log10_pc_unfloored`, runner line 543), as the text requires.

**Expected runtime:**
- `compare` evaluates no Pc. It reads the four stage-1 tables and classifies them, so it is expected to take seconds, plus Python start-up.
- **The committed estimate** (`4a65ccb`, all six steps) is about 2 minutes to 1 hour. The stop rule is a run over 2x the 56.8-minute upper bound.

**Not measured:** the effect on E3 and E14 is unmeasured, and this step does not measure it.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-30).


### 2026-10-30 — RESULTS: Pc validation, compare step (authorised in b3aef60)

**Status:** RECORDED by Claude Code on 2026-10-30 at Sidh's instruction. Insertion only. **Facts only: no interpretation, and nothing related to E3's within-tolerance fraction, to E14 or to reported risk.**
- **Interpretation of this result is Sidh's** (decision 4 of `b3aef60`).
- **Not run:** `m2`, `conventions`.
- **Not changed:** code, the YAML, tags, `main`.

**Run:**
- **Command:** `kc pc-validate compare --prereg-commit c3d364b`, from tag `pcv-code-v2` (HEAD `e82322e46626212195fabfd3ef1632a473872527`), detached; tree clean.
- **Timing:** started 2026-10-30 03:27:55 +0530, ended 03:27:59; **4 s**, exit 0 (`E:/EDI-1/logs/pcv_compare.log`).
- **Headroom:** 14.02 GB before the start. The 5-second sampler (`E:/EDI-1/logs/pcv_stage2_commit.log`, 26 samples) recorded a minimum of 13.32 GB.
- **The guard accepted `c3d364b`.** YAML canonical SHA-256 `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`; base config hash `00d1cb2ddd3bf10c415095aebaf67dcb863eb2a5dc4dc930744dad51566b67f5`.
- **Written:** `pcv_agreement.csv` (10 rows, 25 columns), `pcv_excluded.csv` (8 rows), `pcv_out_of_tolerance.csv`, and `pcv_provenance_compare.json`.
  - `pcv_out_of_tolerance.csv` is 2 bytes, a single CRLF: **no rows and no header**, because the frame written was empty.

**Results** (`pcv_agreement.csv`; policy `exclude`; engine errors count as disagreements):

| Set | Stratum | Events | With M1 | With M3 | Lacking M1 or M3 | Engine errors | tau_s | vs M1: within / n | vs M3: within / n | agree_m1 | agree_m3 | Both | Classification |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| official | floor (== −30) | 30 | 30 | 22 | 8 / 30 = 0.2667 | 0 | 0.1413 | 30 / 30 | 22 / 22 | **False** | True | False | **not informative** |
| official | (−30, −15] | 30 | 30 | 30 | 0 / 30 | 0 | 0.01 | 30 / 30 | 30 / 30 | True | True | True | agree |
| official | (−15, −10] | 30 | 30 | 30 | 0 / 30 | 0 | 0.01 | 30 / 30 | 30 / 30 | True | True | True | agree |
| official | (−10, −6] | 30 | 30 | 30 | 0 / 30 | 0 | 0.01 | 30 / 30 | 30 / 30 | True | True | True | agree |
| official | (−6, 0] | 150 | 150 | 150 | 0 / 150 | 0 | 0.01 | 150 / 150 | 150 / 150 | True | True | True | agree |
| e3 | floor (== −30) | 20 | 20 | 20 | 0 / 20 | 0 | 0.01 | 20 / 20 | 20 / 20 | True | True | True | agree |
| e3 | (−30, −15] | 20 | 20 | 20 | 0 / 20 | 0 | 0.01 | 20 / 20 | 20 / 20 | True | True | True | agree |
| e3 | (−15, −10] | 20 | 20 | 20 | 0 / 20 | 0 | 0.01 | 20 / 20 | 20 / 20 | True | True | True | agree |
| e3 | (−10, −6] | 20 | 20 | 20 | 0 / 20 | 0 | 0.01 | 20 / 20 | 20 / 20 | True | True | True | agree |
| e3 | (−6, 0] | 20 | 20 | 20 | 0 / 20 | 0 | 0.01 | 20 / 20 | 20 / 20 | True | True | True | agree |

- **Gate outcome carried in each row:** pass (both sets).
- **Engine errors:** none in any stratum.
- **Out-of-tolerance events** (|d| > tau_s): **0** for M1 and for M3 in every stratum, so `pcv_out_of_tolerance.csv` is empty.
- **Excluded events:** 8, all official floor, method M3, listed in `pcv_excluded.csv`. Sample indices 4, 6, 12, 16, 19, 24, 28, 29; each reason is "M3 not informative" at n = 1e7.

**Official floor stratum, denominators stated:**
- **The 10% rule:** 8 of 30 events lack an M1 or an M3 value. 8 / 30 = 0.26666666666666666 > 0.10, so the classification as the rule computes it is **"not informative"**.
- **vs M1:** denominator 30 (no M1 missing); 30 within tau_s = 0.14131474565292546.
  - median |d| 6.270981532452424e-05; **max |d| 0.1152001978480257**;
  - **`agree_m1` = False:** the max exceeds `max_abs_any` = 0.1, so "no event lies beyond 0.1" fails.
- **vs M3:** denominator 22 (8 excluded); 22 within tau_s.
  - median |d| 0.0002986139894538; max |d| 0.0038119065866339;
  - `agree_m3` = True.
- **The one event with |d| > 0.1 against any method** (recomputed in the verification below): official floor, sample index 28, `test_858`.
  - |engine − M1| = 0.1152; it has no M3 value.
  - **It is not in `pcv_out_of_tolerance.csv`,** because that file lists |d| > tau_s and 0.1152 ≤ 0.1413.
  - It is in `pcv_excluded.csv` for M3.
  - No other event in either set has |d| > 0.1 against M1 or M3.

**95% Clopper–Pearson intervals on the within-tau fractions: DESCRIPTIVE, not a criterion.** Every fraction is 1:
- 30 / 30: [0.8843, 1];
- 22 / 22 (official floor, M3): [0.8456, 1];
- 150 / 150: [0.9757, 1];
- 20 / 20: [0.8316, 1].

**Independent verification** (outside the repository; does not import the runner):
- **Script:** `E:/EDI-1/scratch/verify_pcv_compare.py`, SHA-256 `999c25bb12fed7e6b80948fbc1fd077a74743076250f7c79bc517d3c1399eaff`.
- **What it recomputes,** from `pcv_engine.csv`, `pcv_independent.csv` and the tau_s of `pcv_self_convergence.csv`, every column of `pcv_agreement.csv`:
  - counts, missing counts, fractions, medians, maxima;
  - the per-method and both-method flags, the fraction lacking, the not-informative flag, the classification;
  - the out-of-tolerance and excluded lists.
- **Result:** **0 mismatches.** The out-of-tolerance list (0) and the excluded list (8) are equal. The same holds on the rerun's tables.
- **The first version of the script reported 22 differences, all in the last digits of floats,** and no difference in any count, flag or classification. The cause was that version itself: it parsed the CSVs with pandas' default float parser, whereas the runner uses `float_precision="round_trip"`. With round-trip parsing, and recomputed floats passed through the writer's own `to_csv` before an exact comparison, there are 0 mismatches.
- **Output:** `E:/EDI-1/scratch/pcv_compare_verify.json`, SHA-256 `1a9cdff2d3a8bd890d033d3aae8a4788239b91880353b72fbf771e24ee5dc1d8`.

**Determinism:**
- **Rerun:** compare ran again at the same HEAD with the same `--prereg-commit`, into `E:/EDI-1/runs/pcv_stage2_rerun/tables`, through a copy of `config/default.yaml` that differs only in `paths.tables_dir`.
  - Its inputs were the four stage-1 tables copied from the stage-1 rerun folder, each byte-identical to the repository copy.
  - Timing: 03:29:46 to 03:29:51 +0530, 5 s, exit 0 (`E:/EDI-1/logs/pcv_compare_rerun.log`).
- **`pcv_agreement.csv`, `pcv_excluded.csv` and `pcv_out_of_tolerance.csv` are byte-identical** across the two runs.
- **`pcv_provenance_compare.json` differs only in `base_config_hash`, `written_utc` and the table paths.**

**Hashes:**
- **`reports/hashes/PCV-stage2.sha256.csv`:** 4 files, status `first-recorded`, with the stage-1 columns plus `identical_across_two_runs`. Written by `E:/EDI-1/scratch/hash_pcv_stage2.py` (SHA-256 `450160982887881f0d065ea11505b36988669c5e8b24d55decda18dec3c2f1f5`).
- **`reports/hashes/PCV-stage1.sha256.csv`:** `identical_across_two_runs` added in a separate commit (`5974a1e`). True for the 6 CSV tables and False for the 3 JSON sidecars; status unchanged.

| File | SHA-256 | Identical across two runs |
|---|---|---|
| `pcv_agreement.csv` | `c4be913591000627a15e204135ebb4657becd0e426074e743c5bbc0e424092e3` | True |
| `pcv_excluded.csv` | `b224de59608e78555fc82f512bb0c5cc954e17c5cd7838f2c937b769d993e737` | True |
| `pcv_out_of_tolerance.csv` | `7eb70257593da06f682a3ddda54a9d260d4fc514f645237f5ca74b08f8da61a6` | True |
| `pcv_provenance_compare.json` | `81ee55172eee98e090933bbd6d7956e878d8d2bdc97e1ca657a8446fca987a4f` | False |

**Not measured:** the effect on E3 and E14 is unmeasured.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-30).


### 2026-10-30 — Pc validation: m2 stopped at pre-run check; a-priori skip defect

**Status:** RECORDED by Claude Code on 2026-10-30 at Sidh's instruction. Insertion only. **Facts only, recorded before any fix.**
- **Not run:** `m2`, `conventions`.
- **Not changed:** code, the YAML, tags; no amendment, no merge, nothing touching `main`.
- **Not opened in this round:** `test_data_private.csv`, `train_data.csv`, `pcv_engine.csv`.
- **Where the facts below about the 370 sampled events come from:** the pre-run check of the previous round, which read `pcv_independent.csv` only.

**The defect:**
- **Pre-registered text:**
  - DECISIONS.md at `c3d364b`, line 4211 (2026-10-24 confirmation, item 8): "a priori "not informative" if 100/Pc_M1 exceeds the cap".
  - Line 3484–3485 (2026-10-14 reconstruction): "treating an event as "not informative" without sampling when 100/Pc_M1 exceeds the cap".
  - YAML at `c3d364b`: line 81 `  cap: 100000000               # per-event sample cap`; line 82 `  min_hits_target: 100         # stop once relative SE <= 10% (~100 hits)`.
- **Code at `pcv-code-v2`,** `src/kelvins_conformal/labelnoise/pc_independent.py`:
  - line 277: `    if prior_log10_pc is not None and math.isfinite(prior_log10_pc):`
  - line 278: `        if min_hits / (10.0 ** prior_log10_pc) > cap:`
  - line 279: `            return M2Result(0, 0, math.nan, math.inf, False, "not informative (a priori)")`
- **What happens:** for M1 below about −323.3, `10.0 ** prior_log10_pc` underflows to exactly 0.0, and line 278 raises `ZeroDivisionError`. The text gives "not informative (a priori)" for these events, since 100/Pc_M1 far exceeds the cap.
- **Nothing catches it:**
  - `step_m2` calls `pi.pc_m2(...)` at `pc_validation_runner.py` lines 651–653 with no exception handling;
  - the `pc-validate` command in `cli.py` catches only `OutputLockError`, `PreregGuardError` and `OpenDecisionError`.
  - **So the `m2` step would abort at the first affected event, before writing any table.** `pcv_m2.csv` is written only at the end of the step.
- **Synthetic reproduction** (the tag's `src` exported with `git archive`; geometry mx 5000, my 0, sx 10, sy 10, hbr 5; cap 100, min_hits 100; no real data):
  - prior −5.0, −6.0, −6.5, −300.0 and −323.0: `'not informative (a priori)'`;
  - prior −324.0 and −2847.4: `ZeroDivisionError: float division by zero`;
  - `10.0**-323.0` = 1e-323, and `10.0**-324.0` = 0.0.
- **Test coverage:** the M2 unit tests at the tag pass a prior only once, −12.0 (`tests/test_pc_independent.py` line 155). **No test covers M1 below −323.**

**Affected sampled events** (M1 log10 Pc below the underflow point, from `pcv_independent.csv`):
- **30 of the 370:** 22 in the official floor stratum and 8 in the E3 floor stratum; 0 elsewhere.
- **The first in table order** is official floor, sample index 1, M1 −2426.749.

**M2 eligibility under the pre-registered rule,** evaluated in log space (an event is skipped a priori when M1 < −6):

| Set | Stratum | Events | Eligible | Skipped a priori | Would raise at line 278 |
|---|---|---|---|---|---|
| official | floor (== −30) | 30 | 0 | 30 | 22 |
| official | (−30, −15] | 30 | 0 | 30 | 0 |
| official | (−15, −10] | 30 | 1 | 29 | 0 |
| official | (−10, −6] | 30 | 1 | 29 | 0 |
| official | (−6, 0] | 150 | 130 | 20 | 0 |
| e3 | floor (== −30) | 20 | 0 | 20 | 8 |
| e3 | (−30, −15] | 20 | 0 | 20 | 0 |
| e3 | (−15, −10] | 20 | 0 | 20 | 0 |
| e3 | (−10, −6] | 20 | 4 | 16 | 0 |
| e3 | (−6, 0] | 20 | 17 | 3 | 0 |

- **In total, 153 eligible and 217 skipped.** No M1 lies within 0.01 of −6. The smallest eligible M1 is −5.9731631915116.
- **M2's scope:** only 130 of the 150 official (−6, 0] events, 17 of the 20 E3 (−6, 0] events, and 6 others (official (−15, −10] 1, official (−10, −6] 1, E3 (−10, −6] 4) are eligible.
- **`compare` does not read `pcv_m2.csv`.** Its inputs are `pcv_engine.csv`, `pcv_self_convergence.csv`, `pcv_independent.csv` and `pcv_gate.csv` (runner line 593), so the compare result (`af60835`) does not depend on M2.

**Provenance of the M3 0.5% target:**
- **The earlier wording:** the reconstructed YAML (`8d322fd`, 2026-10-14T23:40:32+05:30), line 47, read `  rel_se_escalate: 0.01        # rerun once at n_escalated if relative SE > 1% [to be re-confirmed by Sidh]`.
  - The reconstructed DECISIONS text gives no number. Lines 3476–3477 say the sample size and the escalation rule "are in the YAML [to be re-confirmed by Sidh]".
  - The confirmation entry numbers its checklist "as in the 2026-10-23 checkpoint", which is not a repository file.
- **The change:** commit `d181408` (2026-10-24T13:17:22+05:30) replaced that line with `rel_se_target: 0.005` and the comment "Item 7, AMENDED (Sidh 2026-10-24): target relative SE 0.5%".
  - In the same commit, DECISIONS item 7 reads: "**amended**: target relative SE **0.5%**. 1e6 samples, rerun once at 1e7 if missed. An event still above 0.5% at 1e7 is **"not informative"** for M3".
- **The 0.5% supersedes the 1%.** `d181408` is an ancestor of `c3d364b` and precedes the first real-data step (stage 1 `sample`, 2026-10-30 03:09:21 +0530) by six days.

**The M2 comparator:**
- **No pre-registered text names one.** The text says only "judged within 3 standard errors" (DECISIONS line 3482), "judged within 3 SE" (line 4211), and `  n_se: 3.0                    # judged within 3 SE, in log10 via the delta method` (YAML line 84).
- The nearest context is the order heading "3. **Engine vs independent.**" (line 3493).
- **The implementation** (`pc_independent.py` lines 295–299, called at runner line 654) judges M2 against the **unfloored engine value** (`engine_log10` = `log10_pc_unfloored`). It requires |log10 p_hat − engine| ≤ 3·rel_se/ln 10, and gives None when M2 is not informative.

**Decisions recorded by Sidh in sending this instruction:**
1. **This stop is recorded in DECISIONS.md as facts, before any fix.**
2. **The fix will evaluate the skip rule in log space:** log10(min_hits) − M1 > log10(cap).
   - It will not use exception handling, and it will not change the cap rule or the skip policy.
   - **The fix is NOT made in this round.**
3. **Before any fix, the rest of the pipeline is audited on synthetic deep-tail inputs,** so that one amendment and one new tag cover everything found.
4. **The M2 comparator** (the unfloored engine value, within 3 SE in log10) **is an implementation choice that the text does not name.** It is recorded here, before any `m2` run.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-30).


### 2026-10-31 — PRE-REGISTRATION: Pc validation input-only validity count (370 sampled rows)

**Status:** PRE-REGISTERED by Claude Code on 2026-10-31 at Sidh's instruction, **before the check is written or run**. Insertion only.
- **No script exists at the time of this commit.**
- **This is a data-validity check only.** It reads no risk, label or reported value and no `pcv_engine.csv`. No `m2` or `conventions` step is run, and the Pc engine is not run.
- **The one risk-derived item it reads** is the `stratum` label from the sample tables. That label is a band of reported risk, is needed for the per-stratum reporting, and was already published in the stage-1 entries. The reported value itself is not read.

**Sidh's decisions recorded with this entry:**
- **Order:** this count is pre-registered, then run. **The fix of D1 and D2 (`0c34eb5`) proceeds only if the count finds zero invalid rows.** If it finds any, the work stops after a facts-only results entry.
- **U9 and U10 stay loud failures.** No skip logic is added.
- **The guard** will follow the C3a precedent and require the new amendment headings.
- **No `m2` or `conventions` run** in this round.

**Rows: the target CDM rows of all 370 sampled events.**
- **Official set, 270 rows:** the `event_uid` values of `reports/tables/pcv_sample_official.csv`, taken from `test_data_private.csv`, where `event_uid` = "test_" + `event_id`. That file holds one row per event.
- **E3 set, 100 rows:** the rows of `reports/tables/pcv_sample_e3.csv`, taken from `train_data.csv` (in `train_data.zip`) by the E3 join on (`event_uid`, `time_to_tca`), where `event_uid` = "train_" + `event_id`.
- **Sample tables:** read with `usecols` = `event_uid`, `time_to_tca`, `stratum`. **`reported` is not read.** Their SHA-256 must equal the stage-1 record (`75940f08…` official, `045d3000…` E3) before they are used.
- **Join rule, fixed now.** Every CSV is read with `float_precision="round_trip"`, whereas the runner reads the training file with pandas' default parser. So a `time_to_tca` may differ in its last bits between the sample table and a round-trip read.
  - An exact match on (`event_uid`, `time_to_tca`) is tried first.
  - A sample row with no exact match is matched within the same `event_uid` to the single row with |Δ`time_to_tca`| ≤ 1e-9. The number of rows matched this way is reported.
  - For the official set, the row is found by `event_uid`, and its `time_to_tca` is checked the same way.
  - **Any sample row with zero matches or more than one match stops the script.** It reports no count, and that is recorded as a failed run.

**Columns read from the raw files** (`usecols`, nothing else):
- **Join keys, used for row identity only:** `event_id`, `time_to_tca`.
- **The engine's 20 `REQUIRED_FIELDS`** (`pc_foster.py` lines 35–41):
  - `relative_position_r`, `relative_position_t`, `relative_position_n`;
  - `relative_velocity_r`, `relative_velocity_t`, `relative_velocity_n`;
  - `t_sigma_r`, `t_sigma_t`, `t_sigma_n`, `t_ct_r`, `t_cn_r`, `t_cn_t`;
  - `c_sigma_r`, `c_sigma_t`, `c_sigma_n`, `c_ct_r`, `c_cn_r`, `c_cn_t`;
  - `t_span`, `c_span`.
- **Plus `t_j2k_sma`,** 21 input columns in all. The correlation fields C3a reads, and the `t_*` equivalents the engine uses, are already among the 20.
- **Not read:** `true_risk`, `risk`, `max_risk_estimate`, `max_risk_scaling`, and every other column. So this count says nothing about C4's scaling factor.
- **Numeric parsing:** `pandas.to_numeric(errors="coerce")`, as `data._coerce_types` does. An unparseable value becomes NaN and counts as non-finite.

**Definition of an invalid row.** A row is invalid if any of these holds:
1. **`non_finite`:** any of the 21 input columns is non-finite (NaN, +inf or −inf);
2. **`sma_nonpositive`:** `t_j2k_sma` ≤ 0;
3. **`sigma_nonpositive`:** any of the six sigma columns ≤ 0;
4. **`ang_mom_zero_or_nonfinite`:** the chaser's angular-momentum magnitude is exactly 0 or non-finite, computed with the source formulation:
   - position (1000·`t_j2k_sma` + `relative_position_r`, `relative_position_t`, `relative_position_n`) in metres;
   - velocity (`relative_velocity_r`, √(μ/`t_j2k_sma`)·1000 + `relative_velocity_t`, `relative_velocity_n`) in m/s;
   - μ = 398600.4418 km³/s² (validation YAML, `constants.mu_earth_km3_s2`);
   - magnitude = |pos × vel|. Where `t_j2k_sma` ≤ 0 or is non-finite, the magnitude is taken as NaN, so criterion 4 also holds.

A row may meet several criteria; it is counted once in the total.

**Reporting:**
- **Per set and stratum:** n rows, n invalid, and the count for each of the four criteria.
- **The sample indices of any invalid rows,** with their criteria.
- **The number of rows matched by the tolerance rule,** per set.
- **No input value is reported,** and no comparison with any Pc, risk or label is made.

**Selftest, required before the real rows are read** (synthetic only, built into the script):
- **Rows, each with its exact expected criteria:**
  - a clean row (none);
  - a known zero-angular-momentum row, where position and velocity are parallel, all inputs finite (`ang_mom_zero_or_nonfinite` only);
  - a NaN in a column that does not enter the angular momentum, such as `t_span` (`non_finite` only);
  - +inf in a column that does enter it (`non_finite` and `ang_mom_zero_or_nonfinite`);
  - `t_j2k_sma` = 0 and `t_j2k_sma` = −1 (`sma_nonpositive` and `ang_mom_zero_or_nonfinite`);
  - a zero sigma and a negative sigma (`sigma_nonpositive` only);
  - finite inputs whose cross product overflows (`ang_mom_zero_or_nonfinite` only).
- **The join:** a one-bit difference in `time_to_tca` is matched and counted; a sample row with no match, and one with two matches, each stop the script.
- **Mutation:** dropping the non-finite check must make the selftest fail. The script is then restored byte for byte, with a SHA-256 check.

**The script** will be `E:/EDI-1/scratch/pcv_input_validity_check.py`, outside the repository. Its SHA-256 goes in the results entry.

**Go or no-go:** if the count of invalid rows is not exactly 0 in every set and stratum, the work stops after a facts-only results entry. The fix does not proceed.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-31).


### 2026-10-31 — Pc validation: m2 a-priori skip and non-finite M1 - amendment

**Status:** AMENDMENT, recorded by Claude Code on 2026-10-31 at Sidh's instruction. Insertion only.
- **Pushed before any code change.** Tests come first on `pc-validation`, then the code, then a new annotated tag `pcv-code-v3`.
- **No `m2` or `conventions` step is run** in this round.
- **No earlier entry is edited, and the validation YAML is not edited.** No cap, threshold, policy or tau changes.

**The input-only count came first** (pre-registered in `8cfa940`):
- **Result: 0 invalid rows in every set and stratum**, across 370 rows (official 270, E3 100).

| Set | Stratum | n | Invalid | non_finite | sma_nonpositive | sigma_nonpositive | ang_mom_zero_or_nonfinite |
|---|---|---|---|---|---|---|---|
| official | floor (== −30) | 30 | 0 | 0 | 0 | 0 | 0 |
| official | (−30, −15] | 30 | 0 | 0 | 0 | 0 | 0 |
| official | (−15, −10] | 30 | 0 | 0 | 0 | 0 | 0 |
| official | (−10, −6] | 30 | 0 | 0 | 0 | 0 | 0 |
| official | (−6, 0] | 150 | 0 | 0 | 0 | 0 | 0 |
| e3 | floor (== −30) | 20 | 0 | 0 | 0 | 0 | 0 |
| e3 | (−30, −15] | 20 | 0 | 0 | 0 | 0 | 0 |
| e3 | (−15, −10] | 20 | 0 | 0 | 0 | 0 | 0 |
| e3 | (−10, −6] | 20 | 0 | 0 | 0 | 0 | 0 |
| e3 | (−6, 0] | 20 | 0 | 0 | 0 | 0 | 0 |

- **Script:** `E:/EDI-1/scratch/pcv_input_validity_check.py`, SHA-256 `1d453cb297d29a57a763ad1f8a9bd51d70939cfd683757444a217b669fdc8d5e`. Results `E:/EDI-1/scratch/pcv_input_validity_results.json`, SHA-256 `79ff30fceabc83baf111a9f1f17c151412043c2ea7ce9a55fd66e450b54472ce`. Run 2026-10-31, 00:10:32 to 00:10:41 +0530.
- **Selftest:** 12 synthetic row cases and the join cases pass. Dropping the non-finite check fails 5 row cases (exit 1); the script was restored byte for byte.
- **Join:** every sample row matched exactly one raw row. 160 official and 7 E3 rows matched by the pre-registered tolerance rule, because the runner read the raw files with the default float parser and this check reads them with `round_trip`.
- **Read:** the 21 input columns, the two join keys, and `stratum` from the sample tables. No risk, label or reported value, and no `pcv_engine.csv`. This says nothing about `max_risk_scaling`, which was not read.

**The deviations of the code from the pre-registered text** (recorded in `0c34eb5`; audited on synthetic inputs):
- **The text.**
  - DECISIONS.md at `c3d364b`, line 4211, item 8: "a priori "not informative" if 100/Pc_M1 exceeds the cap".
  - Lines 3484–3485: "treating an event as "not informative" without sampling when 100/Pc_M1 exceeds the cap".
  - YAML line 81 `  cap: 100000000               # per-event sample cap`; line 82 `  min_hits_target: 100         # stop once relative SE <= 10% (~100 hits)`.
- **D1.** `pc_independent.py` line 278, `        if min_hits / (10.0 ** prior_log10_pc) > cap:`, raises `ZeroDivisionError` for M1 below about −323.3, where `10.0 ** M1` underflows to 0.0. The text gives "not informative (a priori)". This affects 30 of the 370 sampled events, and would abort the step before it writes any table.
- **D2.** An M1 of −inf (`pc_independent.py` line 181) is not treated as exceeding the cap.
  - `pc_m2` line 277 tests `math.isfinite(prior_log10_pc)`, so it samples to the cap and reports "not informative", not "not informative (a priori)".
  - `step_m2` also filters it first. Runner line 653 reads `                       prior_log10_pc=r["m1_log10"] if math.isfinite(r["m1_log10"]) else None)`, so a −inf M1 reaches `pc_m2` as `None`.
  - No sampled event has this M1: all 370 are finite.

**The fix** (Sidh's decision 1), exactly:
- **`pc_independent.py`, lines 277–278.** The skip test is evaluated in log space, and only a NaN M1 is left out of it:
  - `    if prior_log10_pc is not None and not math.isnan(prior_log10_pc):`
  - `        if math.log10(min_hits) - prior_log10_pc > math.log10(cap):`
- **`pc_validation_runner.py`, line 653.** So that a −inf M1 reaches that test, the filter becomes:
  - `                       prior_log10_pc=r["m1_log10"] if not math.isnan(r["m1_log10"]) else None)`
  - This line is required by D2: without it, decision 1 would not take effect in the `m2` step. It changes the handling of −inf only.
- **M1 = −inf** gives "not informative (a priori)". **M1 = NaN is unchanged:** there is no prior, and M2 samples as before.
- **No exception handling is added.** No cap, threshold, policy or tau changes.

**Equivalence for finite M1 above −323:**
- The old and new tests were compared on 7,230,001 values of M1 in [−323, 0], including 2,000,000 random values in [−6.001, −5.999], at the pre-registered min_hits 100 and cap 1e8: **0 differences.**
- **One exception exists at the boundary, from rounding.** Within 20 representable values of −6, the two tests differ at exactly one float: M1 = −6.000000000000001, where the old test skips and the new test samples. At M1 = −6.0 exactly, both sample.
- **No sampled M1 lies within 0.01 of −6** (`0c34eb5`), so no sampled event's outcome changes for this reason. The smallest eligible M1 is −5.9731631915116.
- The eligibility table of `0c34eb5` stands: 153 eligible, 217 skipped a priori.

**What the fix touches:**
- `pc_m2` is called only by `step_m2` and by the synthetic timing script. Stage 1 and `compare` do not call it, so their tables and hashes are unaffected.
- `compare` does not read `pcv_m2.csv`.

**Known behaviours, NOT changed by this amendment** (audit of 2026-10-30; decisions 2 and 3):

| # | Behaviour |
|---|---|
| U1 | `pc_m2` with a NaN prior (M1 not converged) samples to the cap, with no skip |
| U2 | `m2_consistent` returns False for an engine value of −inf or NaN; `step_m2` passes None for a non-finite engine value |
| U3 | `self_convergence_e_s` drops a pair with one grid finite and the other −inf; it is counted in `n_nonfinite_pairs` |
| U4 | `tau_s(nan)` returns 0.01; the step does not call it with NaN |
| U5 | `classify_stratum` with a NaN difference where the method has a value keeps it in the denominator; the median becomes NaN and agree is False |
| U6 | `c1_expectation_report` drops ±inf and NaN silently |
| U7 | `finding_flags` does not flag a NaN change, and flags ±inf |
| U8 | C4a and C4b with a NaN `max_risk_scaling` return None, recorded as `excluded_k_nonpositive` |
| U9 | C3a, C3a_R and C3b with `t_j2k_sma` ≤ 0 raise (`ZeroDivisionError` or `ValueError`), uncaught in `step_conventions` |
| U10 | C3a with zero chaser angular momentum raises `ValueError`, uncaught in `step_conventions` |
| U11 | M1 and M3 with a zero principal sigma raise, uncaught in `step_gate` |

**Decisions recorded by Sidh:**
1. **The fix is limited to D1 and D2,** as set out above.
2. **U1–U8 and U11 are NOT changed.** They are listed here as known untested behaviours.
3. **U9 and U10 stay as loud failures (raise).** No skip logic is added. The count above found no row that would trigger them among the 370 sampled rows.

**The guard** will additionally require, at `--prereg-commit`, the heading of the stop entry (`0c34eb5`) and the heading of this amendment, following the C3a precedent. `c3d364b` will therefore be refused from `pcv-code-v3` on. The commit to use is Sidh's to choose.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-31).


### 2026-10-31 — Pc validation: m2 authorised at pcv-code-v3

**Status:** AUTHORISATION (Sidh), recorded by Claude Code on 2026-10-31 at Sidh's instruction. Insertion only.
- **Pushed BEFORE the `m2` step runs** and before the parser comparison below has a script.
- **Scope:** only `kc pc-validate m2 --prereg-commit 718bc7c`, from tag `pcv-code-v3` (`9451035`), detached.
- **Not authorised:** `conventions`; any change to code, the YAML or tags; any amendment; any merge; anything touching `main`.

**Decisions recorded by Sidh in sending this instruction:**
1. **`pcv-code-v3` is the code for the remaining validation steps.**
2. **`--prereg-commit` is `718bc7c`.**
3. **Only the `m2` step is authorised for running.**
4. **The `max_risk_scaling` count is not done.** C4 already records k ≤ 0 and NaN as excluded rows.
5. **Interpretation of any result is deferred to Sidh.**

**The M2 comparator, carried over from `0c34eb5`:** the unfloored engine value, within 3 SE in log10. It is an implementation choice that the pre-registered text does not name, stated here before the run.

**Runtime estimate:** the committed M2 cost (`4a65ccb`) is "M2 0.37 s per 1e7 chunk, 3.69 s to the 1e8 cap". For the 153 eligible events, that is at most 153 × 3.69 s = 564.6 s, or 9.4 min, plus data loading. **The stop limit is 2x that, about 18.8 min.** The 217 skipped events are not sampled.

**The loader and its parser** (`src/kelvins_conformal/data.py` at `pcv-code-v3`):
- line 87: `            return pd.read_csv(io.TextIOWrapper(fh, encoding="utf-8"))`
- lines 95–97: `    return pd.read_csv(`, `        cfg.path("raw_dir") / "kelvins_competition_data" / "test_data_private.csv"`, `    )`
- **Neither sets `float_precision`, so both use pandas' default fast parser.** The repository already notes its behaviour, in `robustness_runner.py` line 656: "pandas' default fast parser can read a 17-digit" and line 657 "float back one ULP away from the double that was written."
- **Why 167 of 370 rows needed the tolerance join in Part A** (160 official, 7 E3):
  - the sample tables hold the double the default parser produced, written back exactly by `to_csv`;
  - Part A read the raw files with `round_trip`, which gives the exact double for the same text;
  - where those two doubles differ in their last bits, the exact-match join finds no row, and the pre-registered tolerance rule matched it.
  - That explanation is checked by the comparison below.
- **Every step goes through the same loader, so the rows are the same everywhere.**
  - `step_sample` calls `official_test_target_cdms` and `_read_train` (runner lines 498, 506).
  - `_sample_rows`, used by `self-convergence`, `gate`, `m2` and `conventions`, calls the same two (lines 479, 483).
  - Official rows are found by `event_uid` alone (line 479).
  - E3 rows are merged on (`event_uid`, `time_to_tca`), loader parse against loader parse, so they match exactly (lines 485–486).
  - The engine and M1, M2 and M3 all receive those rows.

**PRE-REGISTRATION: parser comparison, input columns only.** No script exists at the time of this commit. It runs after this push and before the `m2` step.
- **Question:** for the 370 target rows, how far does the loader's parse differ from an exact parse?
- **Rows:** the same 370 as `8cfa940`. Official by `event_uid`; E3 by an exact (`event_uid`, `time_to_tca`) match under the loader's parse, as the runner does it. Any sample row without exactly one match stops the script.
- **Columns:** `event_id` and `time_to_tca` as keys, and the same 21 input columns as `8cfa940`, by `usecols`. **No risk, label or reported column.** `max_risk_scaling` and `max_risk_estimate` are not read. From the sample tables: `event_uid`, `time_to_tca`, `stratum` only, read with `round_trip`.
- **Two parses of the same files:**
  - **loader parse:** `pandas.read_csv` with no `float_precision`, as `data.py` does. This is the one deliberate use of the default parser, because that parser is what is being measured;
  - **exact parse:** `float_precision="round_trip"`.
  - Both then go through `pandas.to_numeric(errors="coerce")`, as `_coerce_types` does. Rows are aligned by file position, and `event_id` must be equal row by row.
- **Reported, per set and in total:**
  - of 21 × 370 = 7,770 values, how many differ between the two parses, and that count per column;
  - the largest relative difference |loader − exact| / |exact|, and the largest difference in units in the last place;
  - values that are non-finite in either parse, or where the exact value is 0, are compared for equality and counted separately;
  - **for `time_to_tca`:** the same count per set, which should equal 160 and 7 if the explanation above is right; and the length of its raw text, min / median / max, per set.
- **Not done:** no Pc, engine, M1, M2 or M3 value is recomputed. The effect of the differences on any result is not measured.
- **Selftest:** on a synthetic CSV written to a scratch folder, the script's count of differing values and of ULPs must equal an independent count made with Python's `float()` on the same text, for a set containing at least one value where the two parsers differ.
- **Mutation:** making both parses use `round_trip` must make the selftest fail. The script is restored byte for byte.
- **The script** will be `E:/EDI-1/scratch/pcv_parser_compare.py`, outside the repository. Its SHA-256 goes in the results entry.

**Conventions step: description for the next stage.** Read-only; the step is not run and not authorised.
- **(i) Events, rows and tables** (runner at `pcv-code-v3`, lines 665–719):
  - **Reads:** `pcv_engine.csv` (line 666, required to exist), and through `_sample_rows` the full rows of the 370 sampled events, in both sets.
  - **Evaluates** each event once per convention, through `convention_ids`: C0, C1, C3a, C3a_R, C3b, C4a, C4b.
  - **Writes:** `pcv_conventions.csv`, `pcv_convention_summary.csv`, `pcv_c1_expectation.csv` (lines 717–719), plus its provenance sidecar.
- **(ii) "Overall within-0.5 agreement."**
  - **Text:** DECISIONS.md at `718bc7c`, line 4286: "Agreement is the fraction within ±0.5 log10 of `risk` (C0, C1, C3a, C3b) or of `max_risk_estimate` (C4a, C4b), reported per set (official-test sample; E3's 100) and per stratum". Line 4377: "If any convention other than C1 changes overall within-0.5 agreement, in either set, by more than 10 percentage points relative to C0". **The text does not define how strata are weighted in "overall".**
  - **Code:** lines 694–696: `    overall = (used.groupby(["set", "convention"], sort=False)`, `               .agg(n=("within_tol", "size"), n_errors=("error", lambda e: int((e != "").sum())),`, `                    frac_within=("within_tol", "mean")).reset_index().assign(stratum="ALL"))`.
  - **So "overall" is the pooled, unweighted mean over a set's rows.** In the official set, that means 150 of 270 rows come from (−6, 0]. In the E3 set, each stratum has 20 of 100. It is not weighted to the population.
  - `within_tol` (line 689) uses the floored `log10_pc` and the anchor, with tolerance `reported_tolerance` 0.5. For C4a and C4b, rows with k ≤ 0 or NaN are left out of `used`.
- **(iii) The 10 pp rule.**
  - **Text:** line 4377 as above; the amendment `8d64986`: "The 10 pp flag rule (`conventions_material_change_pp`) applies to C3a"; "C0, C1 (the negative control, under its own insensitivity rule), C3a_R and C3b are never flagged"; "C0, C1 and C4 (C4a, C4b) are unchanged. This includes C4's flag rule."
  - **YAML** line 119: `conventions_material_change_pp: 10.0     # a change in overall within-0.5 agreement > 10 pp (conventions other than C1) is a finding; flags E3's partial hold and E14 for Sidh's review`. The comment is superseded by `8d64986`; the value stands.
  - **Code:** `FLAG_RULE_CONVENTIONS: tuple[str, ...] = ("C3a", "C4a", "C4b")` (line 63), used by `finding_flags` on the ALL rows, on the change against C0.
  - **C1:** exempt; its insensitivity rule (line 4385, "less than 10 percentage points") is computed at line 708, and its expectation report at lines 712–716. **C3a_R and C3b:** no rule.
  - **A rule the code does not compute.** Lines 4392–4393: "C4a vs C4b are reported side by side against `max_risk_estimate`. If they differ by more than 10 pp, that is a finding on scaling semantics". The runner has no such comparison. Both fractions are in `pcv_convention_summary.csv`, so it can be read from that table.
  - **C4's change against C0** compares fractions with different anchors: `max_risk_estimate` for C4, and `reported` for C0.
- **(iv) Runtime:** the committed estimate (`4a65ccb`) has no separate figure for this step. Its formula (`pc_validation_timing.py` lines 127–129) adds `n_conv * t["engine_1x_s"]["median"]` per event, with the median 3.1 ms. With `n_conv` = 7 now, that is 370 × 7 × 3.1 ms = about 8 s, plus data loading. The study-wide range stays about 2 minutes to 1 hour.
- **(v) Input columns not already covered.**
  - Stage 1 and the count cover the 20 `REQUIRED_FIELDS` and `t_j2k_sma`.
  - The step additionally uses **`max_risk_scaling`** (C4's k) and **`max_risk_estimate`** (C4's anchor), and `reported`, which comes from `true_risk` or `risk` (the anchor for C0, C1, C3a, C3a_R and C3b).
  - Those are the columns the previous checks did not read.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-31).


### 2026-10-31 — RESULTS: Pc validation, m2 step and parser comparison (authorised and pre-registered in 1011121)

**Status:** RECORDED by Claude Code on 2026-10-31 at Sidh's instruction. Insertion only. **Facts only: no interpretation, and nothing related to E3, to E14 or to reported risk.**
- **Interpretation of this result is Sidh's** (decision 5 of `1011121`).
- **Not run:** `conventions`.
- **Not changed:** code, the YAML, tags, `main`.

**Run:**
- **Command:** `kc pc-validate m2 --prereg-commit 718bc7c`, from tag `pcv-code-v3` (HEAD `9451035db95c208c218c729bfbc74cb45b58fee9`), detached; tree clean.
- **Timing:** 2026-10-31 00:59:32 to 01:05:02 +0530; **330 s**, exit 0 (`E:/EDI-1/logs/pcv_m2.log`). The stop limit was about 18.8 min.
- **Headroom:** 15.99 GB before the start. The 5-second sampler (`E:/EDI-1/logs/pcv_stage3_commit.log`, 142 samples, covering both runs) recorded a minimum of 14.53 GB.
- **The guard accepted `718bc7c`.** YAML canonical SHA-256 `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`; base config hash `00d1cb2ddd3bf10c415095aebaf67dcb863eb2a5dc4dc930744dad51566b67f5`.
- **Inputs:** `pcv_engine.csv`, `pcv_independent.csv` and the two sample tables from stage 1, unchanged (their SHA-256 values match `PCV-stage1.sha256.csv`).
- **Written:** `pcv_m2.csv` (370 rows, 11 columns) and `pcv_provenance_m2.json`.

**Results** (`pcv_m2.csv`). "Not informative" here means the cap was reached with fewer than 100 hits. "Consistent" is `consistent_with_engine`: the unfloored engine value within 3 SE in log10.

| Set | Stratum | Events | Eligible | Skipped a priori | Informative | Not informative | Consistent: True | Consistent: False |
|---|---|---|---|---|---|---|---|---|
| official | floor (== −30) | 30 | 0 | 30 | 0 | 0 | 0 | 0 |
| official | (−30, −15] | 30 | 0 | 30 | 0 | 0 | 0 | 0 |
| official | (−15, −10] | 30 | 1 | 29 | 1 | 0 | 1 | 0 |
| official | (−10, −6] | 30 | 1 | 29 | 1 | 0 | 1 | 0 |
| official | (−6, 0] | 150 | 130 | 20 | 129 | 1 | 129 | 0 |
| e3 | floor (== −30) | 20 | 0 | 20 | 0 | 0 | 0 | 0 |
| e3 | (−30, −15] | 20 | 0 | 20 | 0 | 0 | 0 | 0 |
| e3 | (−15, −10] | 20 | 0 | 20 | 0 | 0 | 0 | 0 |
| e3 | (−10, −6] | 20 | 4 | 16 | 4 | 0 | 4 | 0 |
| e3 | (−6, 0] | 20 | 17 | 3 | 17 | 0 | 17 | 0 |
| **all** | | **370** | **153** | **217** | **152** | **1** | **152** | **0** |

**Informative events:**

| Set | Stratum | Hits min / median / max | Relative SE min / median / max | n min / median / max |
|---|---|---|---|---|
| official | (−15, −10] | 161 / 161 / 161 | 0.07881 / 0.07881 / 0.07881 | 2e7 / 2e7 / 2e7 |
| official | (−10, −6] | 118 / 118 / 118 | 0.09206 / 0.09206 / 0.09206 | 3e7 / 3e7 / 3e7 |
| official | (−6, 0] | 100 / 144 / 28012 | 0.00597 / 0.08333 / 0.10000 | 1e7 / 2e7 / 9e7 |
| e3 | (−10, −6] | 100 / 108.5 / 118 | 0.09206 / 0.09604 / 0.10000 | 2e7 / 5e7 / 7e7 |
| e3 | (−6, 0] | 100 / 141 / 6754 | 0.01216 / 0.08421 / 0.10000 | 1e7 / 2e7 / 9e7 |

**The one not-informative event:** official (−6, 0], sample index 157, `test_1492`: 92 hits at n = 1e8, relative SE 0.104257.

**The 30 deep-tail events** (M1 below the underflow point; 22 official floor, 8 E3 floor): **all are labelled "not informative (a priori)", with n = 0.** No event was sampled for lack of a skip, and the step did not raise.

**95% Clopper–Pearson intervals: DESCRIPTIVE, not a criterion.**
- Informative of eligible: official (−6, 0] 129 / 130 [0.9579, 0.9998]; e3 (−6, 0] 17 / 17 [0.8049, 1]; e3 (−10, −6] 4 / 4 [0.3976, 1]; official (−15, −10] and (−10, −6], each 1 / 1 [0.025, 1].
- Consistent of informative: official (−6, 0] 129 / 129 [0.9718, 1]; e3 (−6, 0] 17 / 17 [0.8049, 1]; e3 (−10, −6] 4 / 4 [0.3976, 1]; official (−15, −10] and (−10, −6], each 1 / 1 [0.025, 1].

**Independent verification** (outside the repository; does not import the runner or `pc_independent`):
- **Script:** `E:/EDI-1/scratch/verify_pcv_m2.py`, SHA-256 `83ad7c83c267148eaf27c1a61aa2d30d5e5a7be8785f885df10e5c61b2b2cbe5`. Output `E:/EDI-1/scratch/pcv_m2_verify.json`, SHA-256 `018b2f32d4a67ae267f5545ae0f573eca772a192abe3352155354c70ed38ef2e`.
- **Read:** `pcv_m2.csv`; the keys and `m1_log10` of `pcv_independent.csv`; the keys and `engine_log10` of `pcv_engine.csv`, by `usecols`, so `reported` was not read. The engine value is needed to recompute `consistent_with_engine`. Every CSV used `round_trip`.
- **Recomputed on all 370 rows and compared exactly:** the a-priori skip, n and hits for skipped rows, `p_hat`, `rel_se`, the status, the stopping rule, and `consistent_with_engine`.
- **Result: 0 mismatches.** Eligible 153 and skipped 217, as expected. The same holds on the rerun's table.

**Determinism:**
- **Rerun:** `m2` ran again at the same HEAD with the same `--prereg-commit`, into `E:/EDI-1/runs/pcv_stage3_rerun/tables`, through a copy of `config/default.yaml` differing only in `paths.tables_dir`. Its four input tables were copied from the stage-1 rerun folder, each byte-identical to the repository copy. Timing: 01:06:00 to 01:11:12 +0530, 312 s, exit 0 (`E:/EDI-1/logs/pcv_m2_rerun.log`).
- **`pcv_m2.csv` is byte-identical across the two runs.**
- **`pcv_provenance_m2.json` differs only in `base_config_hash`, `written_utc` and the table path.**

**Hashes:** `reports/hashes/PCV-stage3.sha256.csv`, 2 files, status `first-recorded`, with the stage-2 columns including `identical_across_two_runs`. Written by `E:/EDI-1/scratch/hash_pcv_stage3.py` (SHA-256 `04ed93468e07b98b3cbc18c41b46c0fb5f4727dbff043c6970786d66a554bf05`).

| File | SHA-256 | Identical across two runs |
|---|---|---|
| `pcv_m2.csv` | `9fb564664eddfe36bdffa794a3a5fda0567ec371d69c2cec42b3946b8450812b` | True |
| `pcv_provenance_m2.json` | `6d49f4ced9bee51b5a71767bd92f234390e7779ee111162bade40707e9878e71` | False |

**Parser comparison** (pre-registered in `1011121`):
- **Script:** `E:/EDI-1/scratch/pcv_parser_compare.py`, SHA-256 `8bb43d0986465db08efad38f80933be83355da841864f2a7e806e28dd7e7ed9d`. Results `E:/EDI-1/scratch/pcv_parser_compare_results.json`, SHA-256 `4d9ed8318265be6cc23c56034bc57a826270cd95a2e0899587ae705967d82a67`. Run 2026-10-31, 00:58:48 to 00:59:07 +0530, before the `m2` step.
- **Selftest:** on 8,004 synthetic values, 2,317 differed between the parsers, and the script's count and largest ULP equalled an independent count with Python's `float()`. **Mutation:** with both parses set to `round_trip`, the selftest fails (exit 1); the script was restored byte for byte.
- **Read:** the 21 input columns and the keys, by `usecols`. No risk, label or reported column. Every sample row matched exactly once under the loader's parse.

| Set | Input values | Differ | Largest relative difference | Largest difference in ULP | Zero or non-finite, compared for equality | Of those, differ |
|---|---|---|---|---|---|---|
| official | 5,670 | 1,028 | 9.279e-14 | 834 | 33 | 0 |
| e3 | 2,100 | 386 | 1.039e-13 | 888 | 6 | 0 |
| **total** | **7,770** | **1,414** | **1.039e-13** | **888** | 39 | 0 |

- **Per column, official / e3 values that differ:**
  - relative position and velocity (6 columns), `t_span`, `c_span`: 0 / 0;
  - `t_j2k_sma`: 8 / 5;
  - `t_sigma_r`, `_t`, `_n`: 11, 36, 8 / 6, 13, 4;
  - `c_sigma_r`, `_t`, `_n`: 33, 31, 46 / 10, 10, 8;
  - `t_ct_r`, `t_cn_r`, `t_cn_t`: 103, 182, 218 / 57, 50, 85;
  - `c_ct_r`, `c_cn_r`, `c_cn_t`: 83, 86, 183 / 37, 29, 72.
- **Largest ULP per kind of column:** sigmas 2, `t_j2k_sma` 1, correlations 888 (`t_ct_r`, E3). The 888 is larger than the "one ULP" of the repository's comment in `robustness_runner.py`.
- **`time_to_tca`:** differs in **160 of 270 official rows and 7 of 100 E3 rows, equal to the tolerance-matched counts of Part A.** The explanation in `1011121` holds. Raw text length, min / median / max: official 9 / 19 / 22, e3 16 / 17 / 19.
- **Under the loader's parse, all 370 rows match exactly.** Every validation step uses that parse, so the rows are the same in all of them.
- **Not measured:** the effect of these differences on any Pc, M1, M2, M3 or table. No value was recomputed.

**Recorded by:** Claude Code, at Sidh's instruction (2026-10-31).


### 2026-11-01 — Pc validation: conventions step - definitions fixed before the run

**Status:** PRE-REGISTRATION and AUTHORISATION (Sidh), recorded by Claude Code on 2026-11-01 at Sidh's instruction, **before any script below exists and before the `conventions` step runs.** Insertion only.
- **Scope:** only `kc pc-validate conventions --prereg-commit 718bc7c`, from tag `pcv-code-v3` (`9451035`), detached.
- **Not authorised:** any change to code, the YAML or tags; any amendment of conventions or thresholds; any merge; anything touching `main`.
- **Interpretation is deferred to Sidh.**

**Decisions recorded by Sidh in sending this instruction:**
1. **The `m2` outcome is accepted as the pre-registered result.**
2. **The loader and the code comment are not changed in this round.**
3. **The primary "overall within-0.5 agreement" is the pooled unweighted mean over the set's rows, exactly as coded** (runner lines 694–696).
   - On the E3 set, with 20 rows per stratum, it equals E3's original definition.
   - **On the official set the sample is 30/30/30/30/150, so the top stratum is 55.6% of the sample (150 of 270) against 6.9% of the population (150 of 2,167).** The primary official figure is not an estimate for the official population.
4. **Descriptive only, not triggering any flag:**
   - (a) a population-weighted overall: weights 1673/108/138/98/150 over 2,167 for the official strata, equal weights for E3;
   - (b) the overall excluding floor-to-floor pairs, as E3 reported separately (56.8% against 65.0%).
5. **The 10 pp flag rule applies to the PRIMARY figure, per set ("either set"), for C3a, C4a and C4b,** as `FLAG_RULE_CONVENTIONS` has it. C1 keeps its insensitivity rule; C3a_R and C3b have no rule. Nothing about this changes.
6. **The pre-registered rule "C4a vs C4b differ by more than 10 pp" is computed from `pcv_convention_summary.csv` by a pre-registered scratch script.** No code change and no new tag.
7. **A reproduction check gates interpretation.**
8. **Only the `conventions` step is authorised for running.**

**What is known at this point:**
- **E3's 65.0% within ±0.5 log10 (56.8% excluding floor-to-floor) was known when the convention list was drafted,** as the 2026-10-24 confirmation entry states, and is known now.
- **No conventions result exists at the time of this commit.** No `pcv_conventions.csv`, `pcv_convention_summary.csv` or `pcv_c1_expectation.csv` has been written, and no script below exists.
- **One qualification:** C0 is the unchanged engine, and `pcv_engine.csv` (stage 1) holds both the floored engine value and `reported` for the 370 rows. That table was loaded by the stage-2 verification script, which did not use `reported`. **No within-0.5 figure has been computed from it for any row or set,** and none is computed before the run.

**Code and text quoted (Step 1). The code agrees with decisions (3)–(6).**

**(a) The summary, `pc_validation_runner.py` at `pcv-code-v3`:**
- line 689: `    df["within_tol"] = (df["log10_pc"] - df["anchor_value"]).abs() <= tol`
- line 690: `    used = df[~df["excluded_k_nonpositive"]]`
- per stratum, lines 691–693: `    summ = (used.groupby(["set", "convention", "stratum"], sort=False)`, `            .agg(n=("within_tol", "size"), n_errors=("error", lambda e: int((e != "").sum())),`, `                 frac_within=("within_tol", "mean")).reset_index())`
- overall, lines 694–696: `    overall = (used.groupby(["set", "convention"], sort=False)`, `               .agg(n=("within_tol", "size"), n_errors=("error", lambda e: int((e != "").sum())),`, `                    frac_within=("within_tol", "mean")).reset_index().assign(stratum="ALL"))`
- change against C0, lines 698–700: `    c0 = summ[summ["convention"] == "C0"].set_index(["set", "stratum"])["frac_within"]`, `    summ["change_vs_c0_pp"] = [100.0 * (f - c0.get((s, st), math.nan))`, `                               for s, st, f in zip(summ["set"], summ["stratum"], summ["frac_within"], strict=False)]`
- flag, line 707: `    summ["finding_flag_e3_e14"] = finding_flags(summ, threshold_pp=thr)`

**(b) The C4a-vs-C4b rule,** DECISIONS.md at `718bc7c`, lines 4392–4394, verbatim: "**C4a vs C4b** are reported side by side against `max_risk_estimate`. If they differ by more than 10 pp, that is a finding on scaling semantics, flagged against E14's Q-LBL-02 resolution for Sidh's review."
- **The text names no metric and no set.** It sits in the decision rule whose metric is within-0.5 agreement, reported per set.

**(c) Floor-to-floor and the 56.8%:**
- `notebooks/00b_pc_spike.ipynb`, cell 9 line 3: `floor = cfg.target.floor_sentinel_value`; `config/default.yaml` line 52: `  floor_sentinel_value: -30.0   # [verify] against the observed minimum in E1`.
- Cell 11 line 24: `comp["both_at_floor"] = np.isclose(comp["reported"], floor) & np.isclose(comp["recomputed"], floor)`, where line 14 sets `recomputed=r.log10_pc`, the floored value.
- Cell 15 line 14: `err_block(ok[~ok["both_at_floor"]], "excluding floor-to-floor matches")`; cell 19 lines 3–4: `nf = ok[~ok["both_at_floor"]]`, `prop_nf = float(nf["within_tol"].mean())`.
- DECISIONS.md at `718bc7c`, line 617: "**56.8%** excluding floor-to-floor matches (CI [0.457, 0.679])".

**(d) The runner reports neither figure.** `pc_validation_runner.py` at the tag contains no floor-to-floor exclusion and no population weighting.

**(e) The regenerated E3 table,** `reports/tables/e3_full_comparison.csv`, SHA-256 `4a2863cd013e0c3e3f3cbd37c4eaeb1a400bf81f48e637b5fcc95845b4aa471a`:
- 100 rows, 20 per stratum, all with status `ok`;
- `within_tol` true on 65; `both_at_floor` true on 19; of the other 81, `within_tol` true on 46 (46 / 81 = 56.8%);
- tolerance 0.5: `config/default.yaml` line 239 `    abs_log10_risk: 0.5      # |recomputed - reported| in log10 units, per CDM`, and validation YAML line 90 `reported_tolerance: 0.5`;
- grid: `recompute_pc_for_row` defaults, 200 × 360 (cell 11 line 13), the same as validation YAML lines 29–30;
- `pcv_sample_e3.csv` holds the same rows in the same order, so `sample_index` equals the row position. `event_uid` is not unique in it, so rows are aligned by position, not by `event_uid` alone.

**Definitions fixed here:**
- **Primary overall:** the `frac_within` of the rows with `stratum` = ALL in `pcv_convention_summary.csv`.
- **Population-weighted overall (descriptive):** Σ w_s · `frac_within`_s over the five strata of a set, from the per-stratum summary rows.
  - **official:** floor (== −30) 1673/2167, (−30, −15] 108/2167, (−15, −10] 138/2167, (−10, −6] 98/2167, (−6, 0] 150/2167.
  - **e3:** 1/5 each.
- **Excluding floor-to-floor (descriptive):** among the rows used, a row is a floor-to-floor pair if `np.isclose(anchor_value, -30.0) & np.isclose(log10_pc, -30.0)`, with numpy's default tolerances, as cell 11 line 24 does. `log10_pc` is the floored value. The figure is the mean of `within_tol` over the remaining rows. An engine-error row (NaN) is not a pair and stays in.
  - E3 defined this on `reported`. For C4a and C4b the anchor is `max_risk_estimate`; applying the same test to that anchor is a choice made here.
- **C4a vs C4b rule:** |`frac_within`(C4a) − `frac_within`(C4b)| × 100 on the primary overall, per set. **It holds if that exceeds 10 in either set.** Equal to 10 does not hold. Per-stratum differences are listed as descriptive and enter no rule.

**The reproduction check (the gate),** script A below, mode `repro`. It runs right after the step, before any other convention is looked at. **All of these must hold:**
1. the E3 table and `pcv_sample_e3.csv` have the recorded SHA-256 values;
2. `pcv_conventions.csv` has exactly 100 rows with `set` = e3 and `convention` = C0, with `sample_index` 0 to 99, no `error`, none excluded;
3. by position, `event_uid` equals the E3 table's, and `anchor_value` equals its `reported` exactly;
4. **|`log10_pc` − `recomputed`| ≤ 1e-9 log10 on every row.** This tolerance is fixed by reasoning, not from data: the same engine, grid and loader give the same doubles, and the measured parser difference is at most 1.04e-13 relative on values capped at −30, so anything above 1e-9 would be a real difference;
5. `within_tol` equals the E3 table's on every row;
6. **the within-0.5 count is 65 of 100;**
7. excluding floor-to-floor, it is 46 of 81.

The script uses only the C0 rows of the E3 set, and prints only these checks. **If any fails: stop, report the facts, and do not continue.**

**Script A: `E:/EDI-1/scratch/pcv_conv_descriptive.py`,** modes `selftest`, `repro`, `run`. It reads tables only, with `float_precision="round_trip"`.
- **`run` inputs:** `pcv_conventions.csv`, `pcv_convention_summary.csv`.
- **Output 1,** `E:/EDI-1/scratch/pcv_conv_descriptive_overall.csv`, one row per set and convention: `set`, `convention`, `n_used`, `n_within`, `overall_primary`, `overall_pop_weighted`, `n_floor_to_floor`, `n_excl_floor_to_floor`, `n_within_excl_floor_to_floor`, `overall_excl_floor_to_floor`.
- **Output 2,** `E:/EDI-1/scratch/pcv_conv_c4_rule.csv`, one row per set and stratum including ALL: `set`, `stratum`, `frac_c4a`, `frac_c4b`, `abs_diff_pp`, `exceeds_10pp` (ALL rows only; empty otherwise).
- **It also checks** that its own pooled mean equals `overall_primary`.
- **Selftest (synthetic):** hand-computed weights, floor-to-floor counts and the C4 rule, including a difference of exactly 10 pp; the repro check must pass on a matching table, and fail on a deviation above 1e-9, a changed count, and a changed `event_uid`.
- **Mutation:** replacing `&` with `|` in the floor-to-floor test must make the selftest fail. The script is restored byte for byte.

**Script B: `E:/EDI-1/scratch/verify_pcv_conventions.py`,** modes `selftest`, `run`.
- **It recomputes from the raw inputs.** With the repository at the tag (it asserts HEAD `9451035`), it takes the 370 rows through the tag's own loader (`official_test_target_cdms`, `_read_train`, `_coerce_types`), joins them itself to the sample tables, applies the tag's `apply_convention`, and evaluates the tag's `recompute_pc_for_row` at 200 × 360.
- **It does not call** `step_conventions`, `_sample_rows`, `engine_eval`, `finding_flags` or `c1_expectation_report`. It computes the within-0.5 flags, per-stratum and overall agreement, changes against C0, excluded counts, error counts, the flag column, the C1 insensitivity column and the C1 expectation report with its own code.
- **The loader's default parser is used here on purpose,** because the check must reproduce what the step read. Tables are read with `round_trip`.
- **Compared exactly** (after the writer's own serialization) with `pcv_conventions.csv`, `pcv_convention_summary.csv` and `pcv_c1_expectation.csv`. Any difference is reported.
- **It adds 95% Clopper–Pearson intervals to every agreement fraction: DESCRIPTIVE, not a criterion.** Output `E:/EDI-1/scratch/pcv_conv_verify.json`.
- **Selftest (synthetic):** a difference of exactly 0.5 counts as within; an excluded row leaves the denominator; an error row stays in it; hand-computed change against C0 and flags; Clopper–Pearson against the closed form for k = n.
- **Mutation:** replacing `<=` with `<` in the within-0.5 test must make the selftest fail. The script is restored byte for byte.

**Runtime and stop limit:** the estimate is 370 × 7 × 3.1 ms, about 8 s, plus data loading, about 30 s from stage 1 (`self-convergence` took 35 s with about 9 s of engine time). **The stop limit is 2x that, 76 s.**

**Determinism:** if the step takes under 30 minutes, it is rerun into a separate folder and the tables compared byte for byte. `reports/hashes/PCV-stage4.sha256.csv` follows the stage-3 columns.

**Not measured:** the effect on E3 and E14 remains unmeasured at this commit.

**Recorded by:** Claude Code, at Sidh's instruction (2026-11-01).


### 2026-11-01 — RESULTS: Pc validation, conventions step (definitions fixed in 60445bb)

**Status:** RECORDED by Claude Code on 2026-11-01 at Sidh's instruction. Insertion only. **Facts only. Rule outcomes are stated as facts; nothing is said about what any result means for E3, E14, Gate 3 or Contribution 2.**
- **Interpretation is Sidh's** (decision 8 of `60445bb`).
- **Not changed:** code, the YAML, tags, conventions, thresholds, `main`.

**Run:**
- **Command:** `kc pc-validate conventions --prereg-commit 718bc7c`, from tag `pcv-code-v3` (HEAD `9451035db95c208c218c729bfbc74cb45b58fee9`), detached; tree clean.
- **Timing:** 2026-11-01 21:02:50 to 21:03:24 +0530; **34 s**, exit 0 (`E:/EDI-1/logs/pcv_conventions.log`). The stop limit was 76 s.
- **Headroom:** 10.22 GB before the start. The 5-second sampler (`E:/EDI-1/logs/pcv_stage4_commit.log`, 27 samples, covering both runs) recorded a minimum of 8.90 GB.
- **The guard accepted `718bc7c`.** YAML canonical SHA-256 `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`; base config hash `00d1cb2ddd3bf10c415095aebaf67dcb863eb2a5dc4dc930744dad51566b67f5`.
- **Written:** `pcv_conventions.csv` (2,590 rows, 12 columns), `pcv_convention_summary.csv` (84 rows, 10 columns), `pcv_c1_expectation.csv` (10 rows, 6 columns), `pcv_provenance_conventions.json`.

**The reproduction gate passed, before any other convention was looked at** (`pcv_conv_descriptive.py repro`, C0 rows of the E3 set only):
- 100 rows, `sample_index` 0 to 99, no error, none excluded;
- `event_uid` equal by position; `anchor_value` equal to the E3 table's `reported` exactly;
- **max |`log10_pc` − `recomputed`| = 0.0** (tolerance 1e-9);
- `within_tol` equal on every row;
- **within-0.5 count 65 of 100; excluding floor-to-floor, 46 of 81.**

**Primary overall within-0.5 agreement, as coded** (`pcv_convention_summary.csv`, rows with stratum ALL). No row was excluded (`excluded_k_nonpositive` 0 everywhere) and there were no engine errors in any convention, set or stratum.

| Set | Convention | Rows | Within | Primary overall | Change vs C0 (pp) | 95% CP (descriptive) | `finding_flag_e3_e14` |
|---|---|---|---|---|---|---|---|
| official | C0 | 270 | 190 | 0.7037 | 0 | [0.6454, 0.7575] | no |
| official | C1 | 270 | 66 | 0.2444 | −45.926 | [0.1944, 0.3002] | no (exempt) |
| official | C3a | 270 | 261 | 0.9667 | +26.296 | [0.9377, 0.9846] | **yes** |
| official | C3a_R | 270 | 246 | 0.9111 | +20.741 | [0.8706, 0.9422] | no (no rule) |
| official | C3b | 270 | 123 | 0.4556 | −24.815 | [0.3951, 0.5170] | no (no rule) |
| official | C4a | 270 | 236 | 0.8741 | +17.037 | [0.8285, 0.9112] | **yes** |
| official | C4b | 270 | 138 | 0.5111 | −19.259 | [0.4498, 0.5722] | **yes** |
| e3 | C0 | 100 | 65 | 0.6500 | 0 | [0.5482, 0.7427] | no |
| e3 | C1 | 100 | 33 | 0.3300 | −32.000 | [0.2392, 0.4312] | no (exempt) |
| e3 | C3a | 100 | 97 | 0.9700 | +32.000 | [0.9148, 0.9938] | **yes** |
| e3 | C3a_R | 100 | 79 | 0.7900 | +14.000 | [0.6971, 0.8651] | no (no rule) |
| e3 | C3b | 100 | 40 | 0.4000 | −25.000 | [0.3033, 0.5028] | no (no rule) |
| e3 | C4a | 100 | 88 | 0.8800 | +23.000 | [0.7998, 0.9364] | **yes** |
| e3 | C4b | 100 | 31 | 0.3100 | −34.000 | [0.2213, 0.4103] | **yes** |

- C4a and C4b are measured against `max_risk_estimate`, the others against `reported`. Their change against C0 compares fractions with different anchors (recorded in `1011121`).

**Per-stratum within-0.5 agreement** (`frac_within`; official n = 30, 30, 30, 30, 150; e3 n = 20 each). 95% Clopper–Pearson intervals for each are in `pcv_conv_verify.json` (descriptive).

| Set | Convention | floor (== −30) | (−30, −15] | (−15, −10] | (−10, −6] | (−6, 0] |
|---|---|---|---|---|---|---|
| official | C0 | 0.9333 | 0.2333 | 0.5667 | 0.6333 | 0.7933 |
| official | C1 | 0.9333 | 0.0333 | 0.0333 | 0.3333 | 0.1733 |
| official | C3a | 1.0000 | 0.9667 | 0.9667 | 0.9333 | 0.9667 |
| official | C3a_R | 1.0000 | 0.6667 | 0.9000 | 0.8000 | 0.9667 |
| official | C3b | 1.0000 | 0.1000 | 0.4667 | 0.3333 | 0.4400 |
| official | C4a | 0.9333 | 0.9333 | 0.8667 | 0.8333 | 0.8600 |
| official | C4b | 0.0000 | 0.0000 | 0.0333 | 0.5667 | 0.8000 |
| e3 | C0 | 1.0000 | 0.4000 | 0.4500 | 0.6500 | 0.7500 |
| e3 | C1 | 0.9500 | 0.2500 | 0.2000 | 0.1500 | 0.1000 |
| e3 | C3a | 1.0000 | 1.0000 | 0.9000 | 0.9500 | 1.0000 |
| e3 | C3a_R | 1.0000 | 0.5000 | 0.5500 | 0.9000 | 1.0000 |
| e3 | C3b | 1.0000 | 0.1500 | 0.2000 | 0.3500 | 0.3000 |
| e3 | C4a | 0.8500 | 1.0000 | 0.7500 | 0.9500 | 0.8500 |
| e3 | C4b | 0.0000 | 0.0000 | 0.1000 | 0.7500 | 0.7000 |

**Descriptive figures: no flag attaches to them** (`E:/EDI-1/scratch/pcv_conv_descriptive_overall.csv`, SHA-256 `b20837f571f7628f9283193279ce37abd98314cc970fbfffa2d4b98ed6c985f6`):

| Set | Convention | Population-weighted overall | Floor-to-floor pairs | Excluding floor-to-floor: within / rows | Excluding floor-to-floor |
|---|---|---|---|---|---|
| official | C0 | 0.8518 | 28 | 162 / 242 | 0.6694 |
| official | C1 | 0.7514 | 28 | 38 / 242 | 0.1570 |
| official | C3a | 0.9909 | 30 | 231 / 240 | 0.9625 |
| official | C3a_R | 0.9657 | 30 | 216 / 240 | 0.9000 |
| official | C3b | 0.8523 | 30 | 93 / 240 | 0.3875 |
| official | C4a | 0.9195 | 0 | 236 / 270 | 0.8741 |
| official | C4b | 0.0831 | 0 | 138 / 270 | 0.5111 |
| e3 | C0 | 0.6500 | 19 | 46 / 81 | 0.5679 |
| e3 | C1 | 0.3300 | 19 | 14 / 81 | 0.1728 |
| e3 | C3a | 0.9700 | 20 | 77 / 80 | 0.9625 |
| e3 | C3a_R | 0.7900 | 20 | 59 / 80 | 0.7375 |
| e3 | C3b | 0.4000 | 20 | 20 / 80 | 0.2500 |
| e3 | C4a | 0.8800 | 0 | 88 / 100 | 0.8800 |
| e3 | C4b | 0.3100 | 0 | 31 / 100 | 0.3100 |

**The C1 reports:**
- **Insensitivity rule, as the code computes it** (`c1_insensitive_to_hbr`): **False in both sets** (change −45.926 pp official, −32.000 pp e3).
- **Expectation report** (`pcv_c1_expectation.csv`; median log10 Pc(C1) − log10 Pc(C0), unfloored, against +0.602; no pass or fail):

| Set | floor (== −30) | (−30, −15] | (−15, −10] | (−10, −6] | (−6, 0] |
|---|---|---|---|---|---|
| official | 4.995083 | 0.641010 | 0.604437 | 0.603036 | 0.602204 |
| e3 | 0.759696 | 0.612202 | 0.609663 | 0.602370 | 0.602266 |

**The C4a vs C4b rule** (`E:/EDI-1/scratch/pcv_conv_c4_rule.csv`, SHA-256 `6f8405a79d714a8363d59041708c2f9887b165079caed23eae2e5f3e7f6562d8`), on the primary overall:
- **official:** 0.8741 vs 0.5111, a difference of **36.296 pp**; exceeds 10 pp: **yes**.
- **e3:** 0.8800 vs 0.3100, a difference of **57.000 pp**; exceeds 10 pp: **yes**.
- Per-stratum differences (descriptive), pp, floor to (−6, 0]: official 93.33, 93.33, 83.33, 26.67, 6.00; e3 85.00, 100.00, 65.00, 20.00, 15.00.

**Scripts:**
- `E:/EDI-1/scratch/pcv_conv_descriptive.py`, SHA-256 `982743b2f26e114f1a917c96827e0b78cc1cd98fa1a5f7810e0fb2487d781092`.
  - Selftest passes. **Mutation:** replacing `&` with `|` in the floor-to-floor test fails it (exit 1); restored byte for byte.
- `E:/EDI-1/scratch/verify_pcv_conventions.py`, SHA-256 `28bb2e0d758d4428799f0133ade4f2b5ee879d644e89d9cd4506cad23f75c86d`.
  - Selftest passes. **Mutation:** replacing `<=` with `<` in the within-0.5 test fails it (exit 1); restored byte for byte.

**Independent verification from the raw inputs:**
- The script took the 370 rows through the tag's loader, `apply_convention` and `recompute_pc_for_row`, without calling `step_conventions`, `_sample_rows`, `engine_eval`, `finding_flags` or `c1_expectation_report`.
- **Result: 0 mismatches.** All 2,590 rows of `pcv_conventions.csv`, every compared column of `pcv_convention_summary.csv`, and `pcv_c1_expectation.csv` are equal exactly.
- Output: `E:/EDI-1/scratch/pcv_conv_verify.json`, SHA-256 `e53d247f699b815893361273590303853854d1a10551af528651bcba92d0fbf2`.

**Determinism:**
- **Rerun:** the step ran again at the same HEAD with the same `--prereg-commit`, into `E:/EDI-1/runs/pcv_stage4_rerun/tables`, through a copy of `config/default.yaml` differing only in `paths.tables_dir`. Its three input tables were copied from the stage-1 rerun folder, each byte-identical to the repository copy. Timing: 21:04:23 to 21:05:00 +0530, 37 s, exit 0 (`E:/EDI-1/logs/pcv_conventions_rerun.log`).
- **All 3 CSV tables are byte-identical** across the two runs.
- **`pcv_provenance_conventions.json` differs only in `base_config_hash`, `written_utc` and the table paths.**

**Hashes:** `reports/hashes/PCV-stage4.sha256.csv`, 4 files, status `first-recorded`, with the stage-3 columns including `identical_across_two_runs`. Written by `E:/EDI-1/scratch/hash_pcv_stage4.py` (SHA-256 `f4e87e9632c13d7c8ac6605fb79a7907a9680258e6f52081e922bb2b426d9e5b`).

| File | SHA-256 | Identical across two runs |
|---|---|---|
| `pcv_conventions.csv` | `a83d82e4408e05ebc3e0be786f306700421537aab544bbfdf83c46c7068f13f5` | True |
| `pcv_convention_summary.csv` | `44ee7c5f2ef777ab027b13064fdfe94b0c54a702414f2f4edfa81b7de6e8ff66` | True |
| `pcv_c1_expectation.csv` | `72b5249a9de295a74e0cf6341730c1dc3d565238249765dca8157f39e95b57f8` | True |
| `pcv_provenance_conventions.json` | `1a8a472b671a19008de45d534e7d94c73d69bc1c83e506aea481d25217cb76c8` | False |

**Recorded by:** Claude Code, at Sidh's instruction (2026-11-01).


### 2026-12-05 — Pc validation: review of E3 and E14 after the conventions flags - E14 re-run under C3a to be pre-registered

**Status:** DECISION (Sidh), recorded by Claude Code on 2026-12-05 at Sidh's instruction. Insertion only. **Facts only.**
- **Nothing was run.** No experiment, no `kc labelnoise`, no Pc engine evaluation on real events.
- **Not changed:** code, tests, notebooks, config, YAMLs, tags, branches, `main`.
- **Heads when recorded:** `phase5/e15-decision-cost` `aeea39d`; `pc-validation` `9451035` (tag `pcv-code-v3`); `main` `640fda6`.

**The rules that require this review,** verbatim (line breaks joined):
- Confirmation entry (`d181408`), "Decision rule (fixed before running)", lines 4377–4382 at `aeea39d`: "**If any convention other than C1 changes overall within-0.5 agreement, in either set, by more than 10 percentage points relative to C0:**" / "report it as a **finding**;" / "**flag E3's partial-hold disposition** (Assumption A4: 65.0% against an 80% bar) for Sidh's review;" / "**flag E14** for Sidh's review, since its labels come from the same engine and the same C0 input assembly (`rescale.py:117–120`)."
- Same entry, lines 4392–4394: "**C4a vs C4b** are reported side by side against `max_risk_estimate`. If they differ by more than 10 pp, that is a finding on scaling semantics, flagged against E14's Q-LBL-02 resolution for Sidh's review."
- C3a amendment (`fb4f957`), line 4718: "6. **The existing 10 pp flag rule applies to C3a.** If C3a changes overall within-0.5 agreement, in either set, by more than 10 percentage points relative to C0, it is reported as a finding, and E3's partial-hold disposition and E14 are flagged for Sidh's review."

**The rule outcomes that triggered it,** quoted from "RESULTS: Pc validation, conventions step (definitions fixed in 60445bb)" (`aeea39d`, lines 6162–6177, flagged rows only, and lines 6229–6230):

| Set | Convention | Rows | Within | Primary overall | Change vs C0 (pp) | 95% CP (descriptive) | `finding_flag_e3_e14` |
|---|---|---|---|---|---|---|---|
| official | C3a | 270 | 261 | 0.9667 | +26.296 | [0.9377, 0.9846] | **yes** |
| official | C4a | 270 | 236 | 0.8741 | +17.037 | [0.8285, 0.9112] | **yes** |
| official | C4b | 270 | 138 | 0.5111 | −19.259 | [0.4498, 0.5722] | **yes** |
| e3 | C3a | 100 | 97 | 0.9700 | +32.000 | [0.9148, 0.9938] | **yes** |
| e3 | C4a | 100 | 88 | 0.8800 | +23.000 | [0.7998, 0.9364] | **yes** |
| e3 | C4b | 100 | 31 | 0.3100 | −34.000 | [0.2213, 0.4103] | **yes** |

- "**official:** 0.8741 vs 0.5111, a difference of **36.296 pp**; exceeds 10 pp: **yes**."
- "**e3:** 0.8800 vs 0.3100, a difference of **57.000 pp**; exceeds 10 pp: **yes**."

**Decisions recorded by Sidh in sending this instruction:**
1. **In the review of E3's partial hold and E14 that the flag rules require: pre-register a re-run of E14 under C3a, and keep the C0 results on record.**
2. **The recorded C0 results for E3 and E14, E3's partial-hold disposition and the Gate 3 decision stand as recorded.** This step replaces none of them and reopens none of them.
3. **E3 under C3a is already known from the conventions step (97 of 100 on the E3 set).** No revised E3 verdict is made here. Any later one must be labelled post hoc.
4. **The re-run keeps E14's scaling grid and variance-scale semantics (Q-LBL-02 (a)) unchanged.** The review of Q-LBL-02 raised by the C4a-vs-C4b rule stays open.

**What is already known at this commit:**
- **C3a recomputed values at s = 1 exist for the sampled rows of the conventions step:** 270 official-test target CDMs and the 100 E3 training CDMs, in `pcv_conventions.csv` (SHA-256 `a83d82e4408e05ebc3e0be786f306700421537aab544bbfdf83c46c7068f13f5`), floored (`log10_pc`) and unfloored (`log10_pc_unfloored`).
  - The official sample's (−6, 0] stratum has n = 150: all 150 official high-risk events (decision 3 of `60445bb`, line 6052: "the top stratum is 55.6% of the sample (150 of 270) against 6.9% of the population (150 of 2,167)").
  - **A pre-registration of the E14 re-run is therefore not blind to those labels.**
- The C3a per-stratum within-0.5 agreement for both sets is on record (results entry, lines 6187 and 6194).
- **No E14 quantity under C3a has been computed as coverage.** No C3a label has been computed at any s other than 1, and none at s = 1 for the 1,897 official-test target CDMs outside the sample.

**What stands and what stays open:**
- The C0 results of E3 and E14, the 2026-09-16 A4 / Q-LBL-01 entry (PARTIAL HOLD) and both 2026-09-18 Gate 3 entries are unchanged (decision 2).
- The Q-LBL-02 review raised by the C4a-vs-C4b rule stays open (decision 4).
- The draft pre-registration is written outside the repository, to `E:/EDI-1/scratch/e14_c3a_prereg_draft.md`, and is not committed with this entry.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-05).


### 2026-12-05 — PRE-REGISTRATION: E14 re-run under C3a (an amendment decided after the conventions results)

**Status:** PRE-REGISTRATION, recorded by Claude Code on 2026-12-05 at Sidh's instruction. Insertion only. **Nothing in it has run.**
- Decision entry: `6933416` on `phase5/e15-decision-cost` ("Pc validation: review of E3 and E14 after the conventions flags - E14 re-run under C3a to be pre-registered").
- Line numbers below are DECISIONS.md at `aeea39d` unless stated. Lines up to 6260 are the same at `6933416`; from 6261 on they are +47 at `6933416`.
- Options Sidh did not choose are kept visible and marked "not chosen".

**Sidh's decisions recorded with this entry (2026-12-05):**
- **F1:** option (c), no rule. C3a figures are reported beside C0, and the Gate 3 stratum-pattern sentence is marked as a C0 statement.
- **F2a:** "holds" only if all 14 points (7 scales, 2 arms) cover exactly 145 of 150 events, compared as integer counts. A curve that is flat at another count is reported as "flat, at a different level" and counts as "changed".
- **F2b:** option (b). "holds" only if the C3a 95th-percentile shift is at most 4.34 log-units in both arms at every s. The comparison with the recorded 1.9 is reported beside it, with no rule.
- **F3:** (a) and (b) are both evaluated and reported separately. A "monotone" sentence needs (a) for all three narrow pairs. A "degrades" sentence needs (b) for all three.
- **F4:** option (a) for the direct arm, labelled in advance as partly foreseeable and not a blind test.
- **F5:** option (a), report only. **F7:** option (a), report only.
- **K1:** Stages 1 and 2 run on CPython 3.13.11 taken from the nuget.org package "python" 3.13.11, unpacked under `E:/EDI-1`, with a separate venv built from `uv.lock`. The system install is not changed.
- **K2:** `pcv-code-v3`. **K3:** the run 1 cache is moved aside and run 2 searches again. **K4:** stop after a facts-only entry. **K5:** `--out-dir` as a CLI and papermill parameter.
- **K7:** include the cross-check, run immediately after the C3a labels exist and before any C3a coverage is computed.
- **K8:** persist the label-shift table for both conventions.
- **K9:** option H-b, over all 2,167 official-test target CDMs at s = 1 on C3a-assembled rows, M1 and M3, under item 9's agreement rule. It gets its own pre-registration before any code. Stage 2 is not authorised until its facts are recorded. On any disagreement or engine error: stop, and Sidh decides. It does not validate the rotation, which is shared code, and s other than 1 stays outside it; both are disclosed.

**Order of work:** environment (K1), then Stage 0, then Stage 1, then H-b (its own pre-registration and authorisation), then Stage 2. **Each needs its own authorisation from Sidh.**

#### A. What is already known, who has seen it, and what has not been computed

**Known, and public since `aeea39d` (pushed 2026-11-01 to the public repository).** Seen by Sidh, by Claude Code (the sessions that ran and verified the conventions step), by the review chat (which read the public repository), and by anyone who reads the repository.
- Primary overall within-0.5 agreement, C3a (results entry, lines 6166 and 6173):
  - `| official | C3a | 270 | 261 | 0.9667 | +26.296 | [0.9377, 0.9846] | **yes** |`
  - `| e3 | C3a | 100 | 97 | 0.9700 | +32.000 | [0.9148, 0.9938] | **yes** |`
- Per-stratum C3a agreement (lines 6187 and 6194; columns floor (== −30), (−30, −15], (−15, −10], (−10, −6], (−6, 0]; official n = 30, 30, 30, 30, 150; e3 n = 20 each):
  - `| official | C3a | 1.0000 | 0.9667 | 0.9667 | 0.9333 | 0.9667 |`
  - `| e3 | C3a | 1.0000 | 1.0000 | 0.9000 | 0.9500 | 1.0000 |`
- Descriptive (no flag attaches): population-weighted overall, official C3a 0.9909; excluding floor-to-floor, official C3a 231 / 240 = 0.9625, e3 C3a 77 / 80 = 0.9625 (lines 6206 and 6213).
- **The official (−6, 0] sample stratum is the whole high-risk stratum.** Decision 3 of `60445bb` (line 6052): "the top stratum is 55.6% of the sample (150 of 270) against 6.9% of the population (150 of 2,167)". The recorded C0 figures agree: E14 finding 2 gives "**(−6,0] 79.3%**" (line 1466) and the conventions step gives official C0 (−6, 0] 0.7933 (line 6185).
  - **Consequence, stated as a fact:** E14's anchor-agreement figure for the (−6, 0] band at s = 1 under C3a is already on record. It is the 0.9667 above. Nothing about it is blind.
- **Labels at s = 1 under C3a exist** in `pcv_conventions.csv` (SHA-256 `a83d82e4408e05ebc3e0be786f306700421537aab544bbfdf83c46c7068f13f5`) for the 370 sampled rows, floored (`log10_pc`) and unfloored (`log10_pc_unfloored`). These include all 150 official high-risk events. So the direct-arm C3a label at s = 1 of every event in E14's primary focus stratum already exists on disk. The C3a rows of that table were not opened in preparing this entry.
- Known before the conventions step and unchanged: E3 C0 65.0% (56.8% excluding floor-to-floor), and every C0 E14 number in §F.

**Not computed by anyone, as far as the record shows:**
- any coverage under C3a, for any method, learner, level, arm, population or scale;
- any C3a label at s ≠ 1;
- any C3a label at s = 1 for the 1,897 official-test target CDMs outside the sample;
- which events would fall out of E14's populations under C3a (a non-finite anchor, or a `PcComputationError` at some scale);
- any M1, M2 or M3 value on C3a-assembled inputs (§H);
- the validity of C3a's inputs on the 1,897 unsampled official-test target CDMs (§B).

#### B. Stage 0 — input-only: is C3a defined on all 2,167 official-test target CDMs? (no Pc)

**Rows.** Every row of `data.official_test_target_cdms(cfg)`, the frame E14 itself reads (`labelnoise_runner.py` line 321). The script asserts 2,167 rows and 2,167 distinct `event_uid`.

**Read.** The 20 `REQUIRED_FIELDS` and `t_j2k_sma` (21 input columns, as in the 2026-10-31 count, `8cfa940`), plus `event_uid` and `target_log_risk`. `target_log_risk` is read only to assign the published risk band of each row, for the per-band counts, and for check 7 below. Not read: `max_risk_estimate`, `max_risk_scaling`, `pcv_*` tables. **No Pc engine function is called.**

**A row is "C3a-undefined" if any of these holds.** Criteria 1–4 are copied from `8cfa940` (lines 5747–5755):
1. `non_finite`: any of the 21 input columns is non-finite (parsed with `pandas.to_numeric(errors="coerce")`, as `data._coerce_types` does);
2. `sma_nonpositive`: `t_j2k_sma` ≤ 0;
3. `sigma_nonpositive`: any of the six sigma columns ≤ 0;
4. `ang_mom_zero_or_nonfinite`: |pos × vel| exactly 0 or non-finite, with the source formulation and μ = 398600.4418 km³/s² (validation YAML `constants.mu_earth_km3_s2`);
5. **new:** `rotated_nonfinite`: after the tag's own `apply_convention(row, "C3a", mu_km3_s2=mu)` (called, not re-implemented), any of `c_sigma_r`, `c_sigma_t`, `c_sigma_n`, `c_ct_r`, `c_cn_r`, `c_cn_t` is non-finite, or the call raises. This is an input transform, not a Pc evaluation.

**Reported, not criteria:**
- 6. the number of rows where a rotated correlation has |ρ| > 1;
- 7. the number of rows with `target_log_risk` > 0. This bears only on the statement that the anchored arm's s = 1 label (`clip(y_reported, −30, 0)`) equals the reported label on every defined event. Negative control E6 does not rely on it: E6 compares C0 with C3a, and both apply the same clip.

**Output.** Counts overall and per published band (floor, (−30, −15], (−15, −10], (−10, −6], (−6, 0]): n, n undefined, count per criterion. `event_uid` of any undefined row. Facts only.

**Handling, fixed now (K4, decided):**
- **0 undefined rows:** Stage 1 may proceed, if authorised.
- **One or more:** stop after a facts-only results entry. Sidh decides. No row is patched, imputed or silently dropped (CLAUDE.md §10). This follows the 2026-10-31 precedent: "U9 and U10 stay loud failures."

**Script.** `E:/EDI-1/scratch/e14c3a_stage0_validity.py`, adapted from `pcv_input_validity_check.py` (SHA-256 `1d453cb2…`). Selftest with synthetic rows, one per criterion, plus a valid row. **Mutation:** dropping criterion 5 must make the selftest fail; then the script is restored byte for byte.

**Known before Stage 0:** 0 invalid in the 370 sampled rows by criteria 1–4 (line 5792). Over all 24,484 test CDMs, the input-only sensitivity check excluded 6 for a non-finite value. It found 0 non-positive `t_j2k_sma` and 0 zero angular momentum (lines 5168–5169). Whether any of those 6 is a target-defining CDM is not on record.

#### C. Stage 1 — C0 reproduction gate

**Commit (K2, decided):** tag `pcv-code-v3` (`9451035`), detached, tree clean.
- These files on the E14 path are byte-identical between `9451035` and `phase5/e15-decision-cost`: `rescale.py`, `pc_foster.py`, `labelnoise_runner.py`, `conformal_runner.py`, `split.py`, `weights.py`, `weighted.py`, `cqr.py`, `diagnostics.py`, `runner.py`, `gbm.py`, `data.py`, `features.py`, `reporting.py`, `config.py`, `config/default.yaml`, `04_labelnoise.ipynb`, `uv.lock`, `pyproject.toml`.
- **`cli.py` differs:** the tag adds the `pc_validate` command, 51 inserted lines after `manuscript`, and nothing else. The `labelnoise` command and `_run_notebook` are the same.
- The diff from `dc89c9e` (the sidecar's commit) to that tree is read in the Step 3 inventory as not able to change an E14 output. That reading is **from reading the code, not tested**; Stage 1 is the test.

**Interpreter (K1, decided):** CPython 3.13.11 from the nuget.org package "python" 3.13.11, unpacked under `E:/EDI-1`, with a separate venv built from `uv.lock`. The system install is not changed.
- This is the same version as the 3.13.11 the records name ("Python 3.13.11 (the system interpreter)", line 3770). **It is not shown to be the same build.** A Stage 1 mismatch therefore cannot be attributed away from the interpreter by this choice.
- The full `sys.version` string of the interpreter used is recorded, beside any surviving full string for the earlier 3.13.11.

**Command:** `kc labelnoise`, with the separate venv's own executables after sourcing `E:/EDI-1/env.sh`. No `--config`: the notebook calls `load_config()` with no argument (cell 1, line 15), so `--config` would not reach it. Config hash `00d1cb2ddd3bf10c415095aebaf67dcb863eb2a5dc4dc930744dad51566b67f5`.

**Two runs:**
- **Run 1** from an empty search cache. `artifacts/` does not exist today, so the 24-trial GBM search runs.
  - After run 1, copy the 9 `e14_*` tables, the figures, `04_labelnoise.html` and the regenerated sidecar to `E:/EDI-1/runs/e14_c0_run1/`, with SHA-256.
  - Restore the tracked sidecar with `git checkout -- reports/04_labelnoise_provenance.json`.
- **Run 2 (K3, decided):** the run 1 cache file is moved aside, not deleted, to `E:/EDI-1/runs/e14_c0_run1/`, so run 2 searches again. Same copy and restore, to `E:/EDI-1/runs/e14_c0_run2/`.
  - **Stage 2 consumes the run 2 cache file,** which stays in `artifacts/search_cache/`. Its SHA-256 is recorded in Stage 1.
- The regenerated sidecars are kept in `E:/EDI-1/regenerated_sidecars/` (precedent: line 3827).

**All of these must hold (checked by a pre-registered scratch script with a selftest and one mutation):**
1. **Bytes:** SHA-256 of `e14_coverage.csv` = `8282d5d9d5bf63fdb6a2e5bfdca526fd5a4b24d51892981c0c8bf4b5a3d9a10b`, `e14_trend.csv` = `0dc9ba0d20918b2d0ff5af11d838d3053daab41e8f73cdef171eb1c61fff48d3`, `e14_conditional_coverage_anomaly_ci.csv` = `bfd0473611bfb78ad6c54c796bc8b44e6a625732f7c51c6a3968620be97eac67` (`reports/manuscript_manifest.json` lines 286–287, 307–308, 426), in both runs.
2. **Determinism:** all 9 `e14_*` tables byte-identical across the two runs.
3. **Search:** in each run, `best_objective_value` equals `23.801101479171347` exactly (line 1448). `best_params` and `best_objective_value` are equal across the two runs.
   - **Cache file bytes are not compared:** `cached_search` writes `wall_clock_seconds` into the file (`runner.py` line 567), so two searches give different bytes.
   - No committed record of the GBM `best_params` values exists, so they are recorded first here.
4. **Numbers:** every committed E14 number reproduced at the precision it was written to, from the regenerated tables:
   - E14 findings entry lines 1441–1530, the integrity check (ii) included;
   - Gate 3, lines 341–348 and 6319–6327;
   - captions F07 and F08 (`reports/manuscript_captions.md` lines 63 and 71) and T13 row 2;
   - REVIEWER_CHECKLIST lines 94, 229 and 318.
   The script lists each number with its source line before it reads any table.
   - **Figures written as approximate, listed now before any table is read.** Each is reported beside its table value and is **not part of the pass or fail** of Stage 1:
     - line 1494: `E11_weighted_rule`/GBM "≈ **0.47**";
     - line 1495: `E12_cqr_weighted_rule`/GBM "≈ **0.20–0.27**", `E10_naive_official`/GBM "≈ **0.27–0.28**";
     - line 1496: persistence "≈ **0.96**";
     - line 1522: CQR seed sd "~0.027";
     - line 348: "GBM ≈ 0.47, CQR ≈ 0.20–0.27" and persistence "≈ 0.96";
     - lines 6326–6327: "GBM ≈0.47, CQR ≈0.20–0.27" and persistence "(≈0.96)".
   - **Known now:** persistence is written as approximately 0.96 (lines 348, 1496, 6327), while the annotation (line 1513) and the tables give 0.967, which rounds to 0.97.
5. **Not regenerable by the committed notebook, stated in advance:**
   - the label-shift figures of finding 3, "median |Δ| ≤ 0.12 log-units; 95th percentile ≤ 1.9". They were never persisted (manifest note on F07) and no notebook cell computes them. Stage 2's code persists them, and its C0 values are compared there at the written precision.
   - the E9–E11 references "0.926" and "0.896" of the integrity check (ii). These come from E11, not E14.
6. **After each run:** tree clean once the sidecar is restored; HEAD unchanged; no file outside `reports/tables`, `reports/figures`, `reports/04_labelnoise.html`, `artifacts/` and the sidecar written in the repository.

**On any mismatch:** stop, report the facts, Sidh decides. **The comparisons are exact (bytes) or at written precision (numbers), fixed here. No tolerance is chosen after a difference has been seen.** No Stage 2 code is written before Stage 1 passes, unless Sidh says otherwise.

**Precedent:** the E14 entry recorded the GBM search reproducing its cache bit-for-bit (line 1448), and the E1–E3 regeneration reproduced 3 of 3 committed hashes (line 3787).

#### D. Stage 2 — C3a

**The only change is the chaser covariance assembly.**
- Each target-defining CDM row is passed through the tag's `apply_convention(row, "C3a", mu_km3_s2=mu)`. That replaces the six `c_*` covariance fields with those of R·C_chaser·Rᵀ, where R = `c3a_source_rotation(row)`, and returns `covariance_scale` 1.0.
- The transformed row then goes to the unchanged `rescale.regenerate_labels`. This means `recompute_pc_for_row(..., covariance_scale=s)`, so s multiplies C_target + R·C_chaser·Rᵀ. These are the variance-scale semantics of Q-LBL-02 (a), unchanged (decision 4).

**Unchanged:** grid {0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0}; arms direct and anchored (amended definition, lines 1407–1416); methods E10_naive_official, E11_weighted_rule, E12_cqr_weighted_rule; learners persistence and GBM; levels {0.80, 0.90, 0.95}; seeds 42/43/44; populations m7_all and m7_high_risk (original reported label > −6); bootstrap 2,000 event-level resamples, plus Clopper–Pearson; integration grid 200 × 360; floor −30. **Calibration labels and models are untouched (Q-LBL-03).**

**C0 outputs are never overwritten.**
- Stage 2 writes nothing under `reports/`. The tracked sidecar and the `e14_*` tables are not touched.
- C3a tables are named `e14c3a_*`. The C0 tables Stage 2 recomputes in the same process (for §E) are named `e14c0_*`.
- All of them go to an output folder outside the repository, `E:/EDI-1/runs/e14_c3a/`.

**How the separate location is achieved without editing `config/default.yaml`:**
- The config hash is SHA-256 over the whole raw YAML, paths included (`config.py`, `compute_config_hash`). It keys the search cache (`runner.py` line 537: `{experiment}_{config_hash[:16]}_seed{seed}.json`).
- A copied YAML that differs only in `paths.*` therefore changes the hash. That misses Stage 1's GBM cache, runs a fresh 24-trial search, and stamps a different hash. The existing notebook would also ignore it.
- **Decided (K5):** the new command takes `--out-dir` as a CLI and papermill parameter, **not a config key**. The notebook loads `config/default.yaml` unchanged, so the hash stays `00d1cb2d…` and the run 2 cache file `e6_gbm_00d1cb2ddd3bf10c_seed42.json` from Stage 1 is a cache hit.
- The code refuses an `--out-dir` inside the repository.

**How C0 and C3a are guaranteed to be evaluated against identical intervals:**
- One process. Learners are fitted once per seed, and `labelnoise_runner._intervals` is called once per (seed, level).
- The **same `Interval` objects** are passed to the coverage loop for every convention. Labels never enter `_intervals`: it reads `cal["y"]`, the predictions and the weights only (lines 120–160).
- Recorded as a check (§E2): the SHA-256 of each interval's `lo` and `hi` float64 bytes, per (seed, level, method, learner), written next to each convention's rows.

**Order inside the run; any failure stops it before the next step:**
1. Fit, then intervals.
2. C0 labels, then C0 coverage. **Check E9:** the `e14c0_*` coverage, trend and anomaly tables, serialised as `write_table_atomic` writes them, have the three committed SHA-256 values.
3. C3a labels.
4. **The K7 cross-check, immediately** (§E). On a mismatch the run stops here, before any C3a coverage is computed.
5. C3a coverage.
6. Checks E1–E8.
7. Only if all hold: write the `e14c3a_*` tables.

On a failure, only a facts file is written, the C3a coverage tables are not written, and Sidh decides.

**Also persisted, for both conventions:**
- **the label-shift table (K8, decided):** median and 95th percentile of |y_s − y_1| per arm in the high-risk stratum at each s. Its C0 values are checked against "≤ 0.12" and "≤ 1.9" at written precision. It is also the C3a quantity F2b needs.
- **the per-seed raw coverage rows** (`e14c0_coverage_raw`, `e14c3a_coverage_raw`), which carry `n_covered` (for F2a) and `frac_infinite_width` (for E7). The aggregated coverage table carries neither.

#### E. Negative controls, fixed before the run

Each is an exact-equality test (`numpy.array_equal` on float64, or byte equality of serialised tables), computed in the Stage 2 process:

| # | Must be identical between C0 and C3a | Why, by construction | Test |
|---|---|---|---|
| E1 | GBM `best_params`, `best_objective_value`; the SHA-256 of the cache file read | Stage 2 reads the Stage 1 run 2 cache file; a cache hit does not rewrite it | `best_params` and `best_objective_value` equal Stage 1 run 2's; the file's SHA-256 equals the one recorded in Stage 1 |
| E2 | every interval's `lo`, `hi` per (seed, level, method, learner) | `_intervals` reads no regenerated label | SHA-256 of the arrays, equal across conventions |
| E3 | `test["y"]`, `cal["y"]`, `weights.rule.w`, `weights.rule.test_weight`, `sup` | no label regeneration touches them | SHA-256 equal |
| E4 | M7 eligibility, the high-risk mask, and n per (arm, population) | eligibility is computed on the untransformed frame; the high-risk mask uses the original label | equal arrays and counts. This holds only if no C3a-specific `failed` or non-finite anchor appears; if one does, it is a failure here, not a silent population change |
| E5 | `e14_representativeness`, `e14_failure_check`, `e14_eligibility` | computed from reported labels and eligibility only | byte equality, C3a vs C0 serialisation |
| E6 | anchored arm at s = 1: every label, and every coverage row (all methods, learners, levels, populations) | y = clip(y_reported + (a − a), −30, 0) with a finite anchor a, i.e. clip(y_reported, −30, 0) under any convention (`rescale.py` lines 140–150) | `array_equal` on labels; equality of every column of the s = 1 anchored rows. In particular the anchored rows of the anomaly table equal 0.467 / 0.200 / 0.967 |
| E7 | `median_width_mean` in every row of the aggregated coverage table; `frac_infinite_width` in every per-seed raw coverage row | functions of the interval only. The aggregated `e14_coverage` table does not carry `frac_infinite_width`; the raw rows, which Stage 2 persists, do | column equality, in each table |
| E8 | bootstrap draws | `default_rng(seed)`, index matrix (n_boot, n): depends on seed and n only (`conformal_runner.py` lines 289–291) | implied by E4 and E6; tested directly by digest of the index matrix for one (seed, n) |
| E9 | `e14c0_coverage`, `e14c0_trend`, `e14c0_conditional_coverage_anomaly_ci` | same code and inputs as Stage 1 | SHA-256 equal to the three committed values |

**Positive cross-check (not a negative control; K7, decided):** for the 270 sampled official rows, the C3a `log10_pc_unfloored` at s = 1 equals `pcv_conventions.csv`'s C3a `log10_pc_unfloored` exactly (same engine, transform, μ, grid and loader). It runs immediately after the C3a labels exist and before any C3a coverage is computed. This check reads the C3a rows of that table, which no step before Stage 2 does.

**Action if any differs:** stop. No C3a coverage table is written, and no C3a coverage number is printed. A facts-only entry records which control failed and by how much. Sidh decides. No control is relaxed after it fails.

#### F. Claim by claim

"Invariant" means invariant by construction, provided §E holds. Sidh's choices are marked **chosen**; the other options are kept and marked **not chosen**.

| # | Recorded statement (verbatim; source) | C0 figure | Invariant? | "holds" / "changed" rule |
|---|---|---|---|---|
| F1 | E14 finding 2 (lines 1464–1469): "**89.8% overall — but that is carried by floor-to-floor matches** (99.1% of the 1,673 floored events)"; "(−30,−15] **25.0%**, (−15,−10] **58.0%**, (−10,−6] **63.3%**, **(−6,0] 79.3%**"; "recomputation is most faithful exactly where operations care, worst in the deep-safe tail." Gate 3 (line 341): "Assumption A4's stratum-dependent structure (best agreement in the operationally relevant (−6,0] risk band, worst in the deep-safe tail) replicated closely at 20× the original sample size (E3: n=100; E14: n=2,167), confirming this is a real, stable property of the recomputation approach rather than small-sample noise." Checklist line 94: "Recomputation accuracy itself is stratum-dependent and best where it matters: within ±0.5 log10 for 75% of the (−6, 0] band in E3 (n = 100), replicated at n = 2,167 in E14 (79.3% in that band)." | 89.8 / 25.0 / 58.0 / 63.3 / 79.3% | **No.** The (−6, 0] value under C3a is already known (0.9667, §A); the other bands are known only on 30-row samples (0.9667, 0.9667, 0.9333) | **Chosen: (c) no rule.** C3a figures are reported beside C0, and the Gate 3 stratum-pattern sentence is marked as a C0 statement. Not blind, disclosed. **Not chosen: (a) ordinal:** "holds" iff (−6, 0] is the highest of the four non-floor bands **and** (−30, −15] the lowest; ties count as "changed". **Not chosen: (b) gap:** "holds" iff (−6, 0] minus (−30, −15] ≥ 10 pp |
| F2a | Finding 3 (lines 1472–1474): "coverage is **0.9667 at every one of the seven grid points, in both label arms** — slope exactly 0.00, range 0.00 pp." Gate 3 (line 346): "**Binding manuscript scoping — the flat primary curve (persistence, 0.9667 at all seven grid points):** this MUST be reported with its diagnosed cause, not as evidence of noise-robustness." | 0.9667 × 7, both arms; n = 150 (145 of 150 covered) | **Anchored arm at s = 1: yes** (E6). Every other point: no | **Chosen:** "holds" only if all 14 points (7 scales, 2 arms) cover exactly 145 of 150 events, compared as integer counts (`n_covered` in the per-seed raw rows, at every seed). A curve flat at another count is reported as "flat, at a different level" and counts as "changed". **Not chosen: (a)** range = 0.00 pp in both arms; this does not test the level, so a curve flat at another count would hold. **Not chosen: (b)** range ≤ 1 / 150 = 0.67 pp in both arms; in floating point 145/150 − 144/150 = 0.00666666666666671 > 1/150, so as written it would fail on a one-event difference. **Not chosen: (c)** every point's 95% CP interval contains 0.9667 |
| F2b | Finding 3 (lines 1474–1476): "the label shift that 0.8×–2.0× rescaling actually induces in the high-risk stratum is **tiny** (median |Δ| ≤ 0.12 log-units; 95th percentile ≤ 1.9), while persistence's 90% interval is **43.4 log-units wide**." | ≤ 0.12; ≤ 1.9; 43.4 | **Width: yes** (E7). Shift: no | **Chosen: (b)** "holds" only if the C3a 95th-percentile shift is at most 4.34 log-units (an order of magnitude below the width) in both arms at every s. The comparison with the recorded 1.9 is reported beside it, with no rule. **Not chosen: (a)** ≤ 1.9 in both arms. **Not chosen: (c)** report only |
| F3 | Finding 4 (lines 1484–1491): "`E11_weighted_rule` / GBM: **0.8965 → 0.8597**, slope **−0.031** per unit s (95% CI [−0.034, −0.028]), Spearman ρ = **−1.00** (perfectly monotone)."; "`E12_cqr_weighted_rule` / GBM: **0.8696 → 0.8043**, slope **−0.056** (CI [−0.066, −0.046]), ρ = −1.00."; "`E10_naive_official` / GBM: **0.8369 → 0.7933**, slope −0.037, ρ = −1.00."; "`E11_weighted_rule` / persistence: **0.9197 → 0.9368** — a slight *increase*, ρ = +1.00."; "The anchored arm on the 494 uncensored events is far steeper for the learned models (E11/GBM **0.7335 → 0.5189**)". Gate 3 (line 344): "The narrow-interval methods (E11/GBM, E12/CQR) show a clean, monotone degradation in coverage as covariance miscalibration increases (Spearman ρ = −1.00 across the grid) — a real, physically sensible dose-response finding." | as quoted; direct arm, m7_all, 90%, n = 2,167 | **No.** The direct arm changes at every s; the anchored arm changes at s ≠ 1 (line 4183: the differencing "does not by construction cancel an assembly effect that changes how log10 Pc responds to scaling") | **Chosen: (a) and (b) are both evaluated and reported separately.** **(a)** Spearman ρ = −1.00 for each of the three narrow pairs (E11/GBM, E12/GBM, E10/GBM), direct arm, m7_all, 90% (the condition `manuscript.py` line 910 enforces). **(b)** each pair's 95% slope CI lies entirely below 0. A "monotone" sentence needs (a) for all three narrow pairs; a "degrades" sentence needs (b) for all three. **Not chosen: (c)** (a) and (b) combined into one verdict. The anchored 494-event curve and the persistence increase are reported beside C0, with no rule |
| F4 | Annotation to finding 5 (lines 1511–1513): "`E11_weighted_rule` / GBM: **0.467 [0.387, 0.544]** (anchored); **0.500 [0.420, 0.580]** (direct)"; "`E12_cqr_weighted_rule` / GBM: **0.200 [0.138, 0.262]** (anchored); **0.269 [0.200, 0.340]** (direct)"; "`E11_weighted_rule` / persistence: **0.967 [0.933, 0.993]** (both arms)". Gate 3 (line 348): "conditional coverage on TRUE high-risk events is markedly poor for the narrow/informative methods (GBM ≈ 0.47, CQR ≈ 0.20–0.27) despite good marginal coverage, while persistence's wide, uninformative intervals achieve conditional coverage ≈ 0.96." Also F08 caption, T13 row 2 (anchored), checklist lines 229 and 318 | as quoted; n = 150, s = 1, 90% | **Anchored arm: yes** (E6). **Direct arm: no** (C3a labels at s = 1 for these 150 events exist, §A; their coverage has not been computed) | **Chosen: (a) for the direct arm, labelled in advance as partly foreseeable and not a blind test:** "holds" iff, under C3a, GBM's and CQR's bootstrap upper bounds are < 0.90 and both lie below persistence's lower bound (the conditions `manuscript.py` lines 978–980 check, applied to the direct arm). Partly foreseeable because C3a is within 0.5 of the reported label at s = 1 for 145 of the 150 high-risk events (§A), and the anchored-arm (reported-label) bootstrap upper bounds for GBM and CQR are 0.544 and 0.262 (lines 1511–1512). That does not bound the direct-arm coverage. **Not chosen: (b)** each C3a direct point estimate inside its C0 direct bootstrap interval. **Not chosen: (c)** report only |
| F5 | A4 resolution (lines 289–291): "The partial hold is therefore about *input-field fidelity under anonymisation*, not about a broken implementation." Also (lines 294–296): "Agreement is **strongly stratum-dependent**, and critically is **best in the operationally relevant high-risk band** (median |Δ| ≈ 0.06 in the (−6, 0] risk stratum) and **worst in the deep-safe tail**" | E3: 65.0% (56.8%) | **No** | **No holds/changed rule.** Decision 3 forbids a revised E3 verdict here and requires any later one to be labelled post hoc. **Chosen: (a)** report E14's C3a anchor-agreement table beside the quote, with no reading. **Not chosen: (b)** Sidh records a reading later, labelled post hoc |
| F6 | Finding 1 (lines 1454–1461): "**2,167 / 2,167** official-test events are M7-eligible"; "(KS statistic 0.0, p = 1.0; high-risk prevalence gap 0.000 pp)"; "only **494** events carry an uncensored reported label, the other 1,673 sitting at the −30 sentinel." Gate 3 (line 342), and "**The pre-registered failure criterion is NOT met.**" (lines 1457–1458) | as quoted | **Yes**, unless Stage 0 finds undefined rows (E4, E5) | Exact equality (E5). Any difference is a control failure, not a result |
| F7 | Integrity check (ii) (lines 1449–1451): "E11 weighted at 90%: **persistence 0.9239 vs 0.926 recorded, GBM 0.8920 vs 0.896 recorded**" | 0.9239, 0.8920 (direct, s = 1) | **No** | **Chosen: (a)** report the C3a direct s = 1 values beside 0.926 / 0.896, with no rule. **Not chosen: (b)** "closer" iff |C3a − recorded| < |C0 − recorded| for both learners |
| F8 | Finding 6 (lines 1521–1523): "Persistence is seed-invariant (sd = 0.000, expected — it fits nothing). GBM sd across 3 seeds is 0.001–0.003 for split conformal and ~0.027 for CQR" | as quoted | **Persistence sd = 0: yes** (persistence intervals and labels are seed-free). GBM and CQR sd: no | Report only |
| F9 | F07 caption (`manuscript_captions.md` line 63): "(s = 1 reproduces the reported labels)" | n/a | True of the anchored arm only, under C0 and under C3a alike (E6). Panel (b) uses the direct arm (`manuscript.py` line 878) | No rule. Wording is Sidh's |

#### G. Reporting

- **Side by side, always:** for each row of §F, a table with columns C0 (committed) | C3a | rule outcome. Each C0 value is taken from the committed tables (or the Stage 2 `e14c0_*` tables, byte-identical by E9).
- **Label:** "AMENDMENT to the E14 pre-registration, decided by Sidh on 2026-12-05 (`6933416`), after the Pc validation conventions results (`aeea39d`). Not blind to C3a labels at s = 1 for the 370 sampled rows, which include all 150 high-risk events."
- **No confirmatory test.** Q-STAT-04 (line 114): "Every other comparison — across nominal levels, across base learners, across methods (split conformal vs. CQR), across horizons — is reported descriptively with confidence intervals and is NOT subjected to formal hypothesis testing." Trend statistics are descriptive (E14 pre-registration item 9). No p-value is presented as a test of C0 against C3a.
- **What the manuscript may and may not say. A proposal for Sidh; manuscript wording is not decided here.**
  - **If any §E control fails:** nothing from C3a is reported as a result; only the failure is recorded.
  - **Under every outcome:**
    - C0 numbers are not replaced by C3a numbers, and C3a is not presented as the pre-registered primary;
    - the `e14_*` manifest hashes stay the C0 tables unless Sidh decides otherwise;
    - the Gate 3 entries and the A4 disposition stand as recorded (decision 2);
    - any statement about E3 or A4 under C3a is labelled post hoc (decision 3);
    - **any statement resting on F1 or F4 says that the outcome was partly known beforehand.**
  - **A rule "holds":** the manuscript may say the C0 finding "also holds when the chaser covariance is rotated into the target frame (C3a, the documented convention), in an amendment decided after the convention results were known", citing both figures.
  - **A rule "changed":** the manuscript may not state the C0 sentence alone. Both figures are stated, with the amendment label. Whether the Gate 3 scoping sentences need new wording is Sidh's.
  - **F1 and F5:** whatever the outcome, no sentence may present C3a agreement as "confirming" A4's explanation. The explanation is recorded as a C0-era statement.
- **Note:** `manuscript.py` `_require` checks (lines 866–867, 873, 910, 978–980) are written against the C0 tables. Building any artifact from C3a tables is outside this pre-registration.

#### H. Engine validation scope for C3a inputs

**Which inputs the M1 / M2 / M3 comparisons used (quoted):**
- DECISIONS.md lines 3464–3471: "**Shared independent input assembly**"; "HBR under convention C0"; "It implements the **same conventions** as the engine. The checks therefore validate the integration and the code, **not the conventions**".
- `pc_independent.py` at `pcv-code-v3`, docstring: "Independent input assembly (convention C0, the same convention as the engine, written separately)".
- `pc_validation_runner.py` at `pcv-code-v3`:
  - M1 and M3: `step_gate`, line 566, `for row in _sample_rows(cfg, set_name).to_dict("records"):`, then line 571, `g = pi.geometry_from_row(row)`;
  - M2: `step_m2`, lines 643–644, `rows_by_key = {(s, int(r["sample_index"])): r for s in _sets(pcv)`, `for r in _sample_rows(cfg, s).to_dict("records")}`, then line 654, `g = pi.geometry_from_row(rows_by_key[(r["set"], int(r["sample_index"]))])`.
  - The rows are untransformed: **C0 assembly, 370 sampled rows, covariance scale 1 only.** No M-method was run on a C3a-transformed row or at s ≠ 1.
- Result on record (compare step, lines 5568–5577): every stratum "agree", except the official floor stratum, which was "not informative".

**Decision (K9):**
- **Not chosen: H-a, disclose only.**
- **Chosen: H-b**, over all 2,167 official-test target CDMs at s = 1 on C3a-assembled rows, M1 and M3, under item 9's agreement rule (≥ 95% within tau_s, none beyond 0.1, median ≤ 0.005).
  - It gets its own pre-registration before any code, and its own authorisation.
  - **Stage 2 is not authorised until its facts are recorded.**
  - On any disagreement or engine error: stop, and Sidh decides.
  - **Disclosed:** it does not validate the rotation, which is shared code (`apply_convention`), and s other than 1 stays outside it. The rotation is covered only by the tag's tests, e.g. `test_c3a_source_formulation_is_exact_for_circular_orbits_1_km_apart` (`tests/test_pc_validation_c3_geometry.py` line 152).
- Engine-time cost, from `E:/EDI-1/scratch/pcv_timing.json` (machine of 2026-10-25: M1 median 2.23 ms, bound 13.0 ms; M3 0.079 s at 1e6 samples, 0.78 s at 1e7; engine 2× grid median 20.5 ms):
  - the chosen scope, all 2,167 rows at s = 1: M1 about 5–28 s; M3 about 3 min, up to about 31 min if every row escalates; self-convergence about 44 s;
  - not chosen: the 370 sampled rows only (M1 under 5 s; M3 about 30 s, up to about 5.3 min; self-convergence about 8 s); adding s = 0.8 and s = 2.0 (about three times the above).
  - Writing, testing and tagging the code is the main cost: one working round, as for `pcv-code-v3`.

#### I. Code plan (no code is written in this step)

**Branch.**
- New branch `e14-c3a`, from tag `pcv-code-v3` (`9451035`). Only that line has `apply_convention`; `phase5` does not.
- Then merge `phase5/e15-decision-cost`, once it holds the committed pre-registration, so that the pre-registration commit is an ancestor of HEAD. Precedent: `718bc7c`, "Merge phase5/e15-decision-cost into pc-validation: bring the m2 amendment in reach of the guard".
- Nothing touches `main`.

**Unchanged, asserted by a test that compares their blob hashes with the tag's:** `rescale.py`, `pc_foster.py`, `labelnoise_runner.py`, `conformal_runner.py`, `notebooks/04_labelnoise.ipynb`, `config/default.yaml`, `config/experiments/pc_validation.yaml`.

**New files (additive):**
- `src/kelvins_conformal/labelnoise/conventions_e14.py`, with `c3a_target_frame(target, mu)`:
  - row by row, it calls `pc_validation_runner.apply_convention(row, "C3a", mu_km3_s2=mu)`. The tagged transform is **imported and called, not rewritten**;
  - it asserts the returned scale is 1.0;
  - it asserts that only the six `c_*` covariance fields differ from the input.
- `src/kelvins_conformal/models/labelnoise_convention_runner.py`, with `run_e14_conventions(cfg, *, out_dir, conventions=("C0", "C3a"))`:
  - it imports `_fit_learners`, `_intervals`, `_mask_for`, `trend_statistics`, `representativeness`, `anchor_agreement_by_stratum` and `failure_criterion_check` from `labelnoise_runner`, and `regenerate_labels` from `rescale`;
  - intervals are computed once per (seed, level); conventions loop inside; the label-shift table and the per-seed raw coverage rows are persisted; §E runs in-process before any `e14c3a_*` table is written.
- `notebooks/04b_labelnoise_c3a.ipynb`, with papermill parameters `OUT_DIR` and `PREREG_COMMIT`. It writes only under `OUT_DIR`.
- `cli.py`: a new command `kc labelnoise-convention --convention C3a --out-dir <dir> --prereg-commit <sha>`. Other conventions are refused.
- μ from `load_pcv_config()`, i.e. `constants.mu_earth_km3_s2` = 398600.4418. Its canonical SHA-256 `7c59124f…` is stamped into the provenance.

**Guard.** `--prereg-commit` is required. It must resolve to a commit that is an ancestor of HEAD, and DECISIONS.md at that commit must hold this pre-registration's heading as a heading line (not a mention). The validation YAML's canonical SHA-256 must equal `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`. It reuses `_resolve_commit`, `_is_ancestor` and `canonical_sha256` from `pc_validation_runner`.

**Tests, written first and committed failing; then the code:**
1. `conventions_e14.apply_convention is pc_validation_runner.apply_convention` (reuse, not copy).
2. On a synthetic row with an offset chaser, the C3a frame differs from C0 in exactly the six `c_*` fields.
3. On synthetic rows, the C3a label at s = 1 equals `engine_eval(apply_convention(row, "C3a"))`'s unfloored value exactly.
4. The C0 path of the new runner gives labels byte-identical to `rescale.regenerate_labels` on the same frame.
5. The anchored arm at s = 1 is identical across conventions (E6) on a synthetic set.
6. The same `Interval` objects feed both conventions; digests are equal (E2).
7. A failing negative control writes no `e14c3a_*` coverage table.
8. A C3a-undefined row is a loud failure (K4).
9. The guard refuses: no commit, a non-ancestor, a missing heading, a mention instead of a heading, a changed YAML.
10. `--out-dir` inside the repository is refused.
11. The unchanged-files assertion.
12. The K7 cross-check runs after the C3a labels exist and before any C3a coverage is computed; a mismatch stops the run there.

**One mutation.** In `c3a_target_frame`, replace `"C3a"` with `"C0"` (no rotation). Tests 2 and 3 must fail. Then the file is restored byte for byte.

**Tag.** Annotated `e14c3a-code-v1` at the commit where the full suite passes (`uv run --no-sync pytest`). Stage 2 runs detached at that tag, with `--prereg-commit <sha of the committed pre-registration>`.

#### J. Runtime, headroom, sampler, stop limits

**Sources, all on record:**
- Engine: median 3.08 ms, max 5.88 ms per evaluation at 200 × 360 (`pcv_timing.json`, 2026-10-25, Python 3.13.11).
  - E14 labels: 2,167 × 7 = 15,169 evaluations, about 47 s (median) to 89 s (max) per convention.
- Fitting: no E14 timing is on record. The nearest analogues:
  - E12's re-run with a cache hit took "~21 min" (line 3010); it fits GBM point and quantile heads for 3 seeds, as E14 does;
  - E17's "Seed 42's learners fitted in 5 min 10 s" (line 2616).
- GBM 24-trial search: **no duration is on record for GBM.** On record: "~3.5 h" for the MC-dropout search (lines 2440, 3131), and "about 45 min" estimated for three searches (line 1799). 3.5 h is used here as an upper planning figure.
- Startup and loading: CLI and kernel startup, 35 s (the table at line 3780).
- Bootstrap: 1,260 `coverage_with_ci` calls per convention (3 seeds × 3 levels × 5 method-learner pairs × 2 arms × 2 populations × 7 scales; the 5 pairs are E10 and E11 on each learner, plus E12 on GBM). No timing is on record; Stage 1 measures it.
- EXPERIMENT_PLAN's "3–6 hours" (line 353) is a planning estimate, not a measurement.

**Estimates:**

| Stage | Estimate | Stop limit (2× the estimate, as in line 6131) |
|---|---|---|
| Stage 0 | under 1 min | 2 min |
| Stage 1, each run (both search, K3) | about 30 min plus the search (≤ 3.5 h): ≤ 4 h | 8 h |
| Stage 2 (cache hit, two label passes) | about 32 min | 1 h 05 min, **replaced by twice the measured Stage 1 time (the longer of the two runs) where that is larger**, recorded in an entry before Stage 2 starts |
| H-b | its own estimate | its own stop limit, in its own pre-registration |

**Headroom.**
- No stage starts unless Windows commit headroom is **≥ 6 GB**. At 2026-12-05 20:12: 20.84 GB, limit 38.18 GB, E: free 126.22 GB.
- **The 5-second sampler** (`E:/EDI-1/scratch/commit_sampler.ps1`) runs for the whole of each stage. It logs to `E:/EDI-1/logs/e14c3a_stage{0,1,2}_commit.log`.
- **If any sample falls below 6 GB, the run is stopped.** The facts are recorded and Sidh decides.

**Other stops:**
- A run past its stop limit is stopped, not extended.
- Any `.write_lock` conflict stops the run.
- Stage 2 does not start unless Stage 1 passed, H-b's facts are recorded, the guard accepts the commit, and §E's inputs exist (the Stage 1 run 2 cache file, with the SHA-256 recorded in Stage 1).

#### K. Questions put to Sidh, and the decisions recorded

| # | Question | Decided (Sidh, 2026-12-05) | Not chosen |
|---|---|---|---|
| K1 | **Interpreter.** The venv's base interpreter is now Python 3.13.17 (system install updated about 2026-11-12). The E14 sidecar, the E1–E3 regeneration and every Pc validation stage recorded 3.13.11 | CPython 3.13.11 from the nuget.org package "python" 3.13.11, unpacked under `E:/EDI-1`, with a separate venv built from `uv.lock`; the system install is not changed. Same version as the recorded 3.13.11, **not shown to be the same build**; full `sys.version` strings are recorded (§C) | Run on 3.13.17 and record it |
| K2 | **Stage 1 commit** | `pcv-code-v3` (`9451035`) | `f931aac`, the original E14 code and config hash `30b803eb…`; or both |
| K3 | **Stage 1 run 2** | The run 1 cache is moved aside (not deleted); run 2 searches again | Keep the cache, so run 2 does not search |
| K4 | **Stage 0 undefined rows** | Stop after a facts-only entry | Exclude such rows uniformly from both conventions in Stage 2 only |
| K5 | **Output location (§D)** | `--out-dir` as a CLI and papermill parameter, config unchanged, cache hit | A copied YAML differing only in `paths.*` |
| K6 | **The F-rule thresholds** | As recorded in §F | The options marked "not chosen" in §F |
| K7 | **Positive cross-check against `pcv_conventions.csv`'s C3a rows (§E)** | Included, run immediately after the C3a labels exist and before any C3a coverage is computed | Omit it |
| K8 | **The label-shift table** for both conventions | Persisted for both conventions | C0-only |
| K9 | **Engine validation (§H)** | H-b over all 2,167 rows at s = 1, M1 and M3, own pre-registration first; Stage 2 not authorised until its facts are recorded | H-a, disclose only |

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-05).


### 2026-12-05 — AMENDMENT to the E14 re-run pre-registration (Stage 1 check 4); environment build and Stage 0 authorised

**Status:** decisions by Sidh, recorded by Claude Code on 2026-12-05 (system clock 22:38 IST) before any download, environment build or run. Insertion only. They refer to the pre-registration in `ae2cb9a` (DECISIONS.md lines 6308–6634 at that commit).

**(1) AMENDMENT to Stage 1 check 4 (§C).** "T13 row 2" is removed from the list of committed number sources.
- Reason: the T13 table is not committed. `reports/manuscript_tables/` is ignored by git (`.gitignore` line 13).
- T13 is built from `e14_conditional_coverage_anomaly_ci`. `reports/manuscript_manifest.json` pins that table's SHA-256 for T13 (`T13_five_manifestations`, lines 408 and 426): `bfd0473611bfb78ad6c54c796bc8b44e6a625732f7c51c6a3968620be97eac67`. Stage 1 check 1 already requires that table byte for byte.
- Nothing else in check 4 changes.
- **No Stage 1 result exists at the time of this amendment.** Stage 1 has not run.

**(2) Two details added in `ae2cb9a` are accepted:**
- F2a counts are `n_covered` in the per-seed raw rows, at every seed.
- The Stage 2 stop limit uses the longer of the two Stage 1 runs.

**(3) One download is authorised:** `python.3.13.11.nupkg` from `https://api.nuget.org/v3-flatcontainer/python/3.13.11/python.3.13.11.nupkg`, 14,244,897 bytes. Gate: size and the published SHA-512 (base64) `8SIimxFpKP3QBWntIg3MZ2Y3Zf+ePq0+fcaZaV7OmBTeAZHFuZg9f2vxjyg7nKz16N0ChBtDwrqfdNyJCOQB7w==`; otherwise stop. Before `tools/python.exe` is run, its Authenticode signature must be Valid with signer Python Software Foundation; otherwise stop.

**(4) `uv sync --locked --offline` is allowed once,** to build `E:/EDI-1/venv-py31311`, as an exception to the command rule (extras `models`, `notebooks`, `dev`; `UV_PYTHON_DOWNLOADS=never`). No online sync and no other download. If the sync fails for a missing wheel or build backend: stop and list what is missing; fetch nothing.

**(5) Stage 0 (§B) is authorised** on the new venv, if every environment gate passes: package versions equal `uv.lock`; the existing `.venv` and `uv.lock` unchanged; a papermill kernel running inside the new venv; the full test suite at `pcv-code-v3` matching its recorded pass and skip counts with no failures and no tracked file changed. Stage 0 runs once, under the 2-minute stop limit and the headroom sampler. Whatever the count of undefined rows, the work stops after a facts-only results entry.

**(6) The bare vertical bars in the F2b and F7 table cells stay.** DECISIONS.md is append-only.

**Not authorised:** Stage 1, H-b, Stage 2; `kc labelnoise`; any Pc engine or M-method evaluation on real events; changes to repository code, tests, notebooks, config or YAMLs; new branches, merges or tags; changes to the system Python or the existing `.venv`; anything touching `main`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-05).


### 2026-12-05 — RESULTS: E14 re-run under C3a: Python 3.13.11 environment built; Stage 0 input-only validity (facts only)

**Status:** facts only, recorded by Claude Code on 2026-12-05 (system clock 22:57 IST). Insertion only. Pre-registered in `ae2cb9a` (§B Stage 0, §C interpreter); authorised in `c0f6549` (decisions (3)–(5)). Whatever the count, work stops after this entry. **Stage 1, H-b and Stage 2 have not run.**

#### Environment (K1)

**Download (decision 3), 22:39:19–22:39:22 IST.**
- `python.3.13.11.nupkg` from `https://api.nuget.org/v3-flatcontainer/python/3.13.11/python.3.13.11.nupkg` into the new, empty folder `E:/EDI-1/downloads_py31311`.
- **Gate: pass.** Size 14,244,897 bytes; SHA-512 (base64) `8SIimxFpKP3QBWntIg3MZ2Y3Zf+ePq0+fcaZaV7OmBTeAZHFuZg9f2vxjyg7nKz16N0ChBtDwrqfdNyJCOQB7w==`, equal to the published value. SHA-256 `56060654f7a552992cf27f64ac427001446f2c3f15b6acb41b1b8f38a75b5403`.
- No other file was downloaded.

**Unpack.**
- To `E:/EDI-1/py31311-nuget` with `zipfile.extractall`, run by the existing `.venv` Python with `-I`, after re-checking size and SHA-512 and refusing absolute or `..` paths.
- The archive holds 1,330 entries: the 1,327 counted earlier plus the three packaging parts `_rels/.rels`, `[Content_Types].xml` and one `.psmdcp` file.

**Signature, checked before `tools/python.exe` was run. Gate: pass.**
- `Get-AuthenticodeSignature`: Status `Valid` ("Signature verified."). Signer `CN=Python Software Foundation, O=Python Software Foundation, L=Beaverton, S=Oregon, C=US`.
- Issuer `CN=Microsoft ID Verified CS EOC CA 01`; thumbprint `8D923DF5C519614F7CEBF78DFF9EB00533D33161`.
- The certificate's NotAfter is 2025-12-08 16:19:09. The signature carries a Microsoft Public RSA Time Stamping Authority timestamp, which is why it is still Valid.
- `python313.dll`, `python3.dll` and `pythonw.exe`: also Valid, same signer.
- SHA-256: `python.exe` `29d6486dc5fa86c9d19db9d390fdbb62c4830e2b305761723c0b42e6f3596954`; `python313.dll` `e7119fc5892eab890d44f6df05f44d50cf8c390c35d152e589e0c35781ca8d05`.

**Full `sys.version` of the interpreter used:** `3.13.11 (tags/v3.13.11:6278944, Dec  5 2025, 16:26:58) [MSC v.1944 64 bit (AMD64)]`.
- No full `sys.version` string survives for the 3.13.11 the earlier records name (line 3770). Only the bare version "3.13.11" is on record. **The two are the same version; that they are the same build is not shown.**

**Venv (decision 4), 22:45:23–22:45:51 IST.**
- Command, run once from `E:/EDI-1/repo` on `phase5`: `UV_PROJECT_ENVIRONMENT=E:/EDI-1/venv-py31311 UV_PYTHON_DOWNLOADS=never uv sync --locked --offline --python E:/EDI-1/py31311-nuget/tools/python.exe --extra models --extra notebooks --extra dev`, with uv 0.12.1.
- **Gate: pass.** Exit 0: "Resolved 168 packages", "Installed 136 packages". Nothing was fetched.
- Build backend: `hatchling` 1.32.4 and `editables` 0.6, both from the local uv cache. The project's `WHEEL` file reads "Generator: hatchling 1.32.4", as in the existing `.venv`.
- Log: `E:/EDI-1/logs/uv_sync_venv_py31311.log`.

**Confirmations. Gate: pass.**
- The venv's `sys.version` is as above. `sys.base_prefix` is `E:/EDI-1/py31311-nuget/tools` and `sys._base_executable` is `E:/EDI-1/py31311-nuget/tools/python.exe`. `pyvenv.cfg` has `version_info = 3.13.11`.
- **Packages against `uv.lock`:** a scratch script walked the lock graph from `kelvins-conformal` with the extras `models`, `notebooks` and `dev`, evaluating every marker for this interpreter, and compared names and versions with `importlib.metadata`. 136 expected, 136 installed, **0 differences.** Run without `dev`, the same script reports 4 differences, which shows it detects them.
- **Existing `.venv` and `uv.lock` unchanged:**
  - `.venv` tree fingerprint, SHA-256 over sorted (path, size, mtime_ns) of 36,843 files: `d62c2738e7a18ecafe44d30357f65b8806a7fae071b79a77ba16d86f5aac0743` before and after;
  - `uv.lock` `8cfba7914fe08a365b2efd87f65d6a864aa072bb1fb06c3b01e241038ebb0487`, `pyproject.toml` and `.venv/pyvenv.cfg` unchanged;
  - the tracked tree was clean after the sync.
- **Papermill:** a one-cell scratch notebook, run by the new venv's `papermill` with kernel `python3` and writing in `E:/EDI-1/scratch/papermill_check`, printed `sys.executable` = `E:/EDI-1/venv-py31311/Scripts/python.exe` and the `sys.version` above. The only kernel spec visible is the venv's own, `E:/EDI-1/venv-py31311/share/jupyter/kernels/python3`.

**Test suite, 22:48:13–22:55:15 IST.**
- Run detached at `pcv-code-v3` (`9451035`) on a clean tree, with `E:/EDI-1/venv-py31311/Scripts/pytest.exe`. Commit headroom before the run: 19.29 GB.
- **Record:** the annotated tag `pcv-code-v3`, line 9 of its message (`git cat-file -p pcv-code-v3`): "full suite 499 passed, 1 skipped". DECISIONS.md records no count for this commit.
- **Result:** "499 passed, 1 skipped in 414.46s (0:06:54)", exit 0. The skip is `tests/test_manuscript.py:65`, "experiment tables not present (full-data artifacts are not in CI)".
- **Gate: pass.** The counts equal the record, there are no failures, and no tracked file changed (`git status --porcelain` empty; HEAD unchanged).
- New files: four, all ignored by git, under `.pytest_cache/` (`.gitignore`, `CACHEDIR.TAG`, `README.md`, `v/cache/nodeids`). No other file in the repository, outside `.git` and `.venv`, was added or changed (path, size and mtime listing before and after).
- Log: `E:/EDI-1/logs/pytest_venv_py31311_pcv-code-v3.log`.

#### Stage 0 (§B), exactly as pre-registered

**Input data. Gate: pass.** All 6 files in `reports/hashes/data_raw.sha256.csv` match on bytes, MD5 and SHA-256. Among them is `test_data_private.csv`, 3,042,300 bytes, `f623dd155544edad62ad606b821104488403a88f259fd6779eece454202641c9`. The record is identical at `9451035` and `ae2cb9a`.

**Script.** `E:/EDI-1/scratch/e14c3a_stage0_validity.py`, SHA-256 `71fe47160ec00cd59566dd60db6a5a4df29e50f054af32b16c8c8cde05cf3bdd`.
- The rows are read through the tag's `data.official_test_target_cdms(cfg)`, which reads the file whole. The script then keeps only `event_uid`, `target_log_risk` and the 21 input columns, and uses nothing else.
- Criteria 1–4 are copied from `pcv_input_validity_check.py`. Criterion 5 calls the tag's `apply_convention(row, "C3a", mu_km3_s2=mu)` on the 21 inputs of each row; a raise counts.
- mu = 398600.4418, read from the validation YAML. Its canonical SHA-256, `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`, was checked by the script. The YAML is not edited.
- Bands use the tag's `assign_strata` with `pc_spike.risk_strata_edges` [−30, −15, −10, −6, 0]. A row above 0 or non-finite would have been labelled separately; there were none.
- No Pc engine function is called. `pcv_conventions.csv` is not opened.

**Selftest: pass**, with 11 synthetic rows: a valid row, rows for criteria 1–5 (one of them meets criterion 5 only), a check-6 row, and the band assignment.
- **Mutation:** criterion 5 dropped (`mutate_e14c3a_stage0.py`, `342fdab93d367721cf2af58c037cb1467a12c1d932133e8b033127d1259749d4`). The selftest fails with exit 1; 6 cases fail, among them the criterion-5-only row.
- SHA-256 before `71fe4716…`, under mutation `11cbb9ddd6c7c9ae3215fb8d54c9fea8df78db32f1e9de780a91eb525c05004f`, after `71fe4716…`: restored byte for byte.

**Run.** Detached at `pcv-code-v3`, on `E:/EDI-1/venv-py31311`, under the 2-minute stop limit, with the 5-second sampler logging to `E:/EDI-1/logs/e14c3a_stage0_commit.log`.
- Commit headroom before the run: 19.24 GB. Lowest sample during the run: 18.31 GB.
- Run 1: 22:55:45.39–22:55:52.62 IST (7.2 s), exit 0, run once. Output `E:/EDI-1/runs/e14c3a_stage0/run1/e14c3a_stage0_results.json`, 3,173 bytes, SHA-256 `1ec82e7d3ae2b35c640370c4d883aefd51baa84a82e48f96b5c42b4b3d0caf81`.
- A second run, into the separate folder `run2`, ran only to compare outputs: 22:56:14.07–22:56:20.11 IST, exit 0, lowest sample 18.50 GB (`E:/EDI-1/logs/e14c3a_stage0_run2_commit.log`). Its output is **byte-identical** to run 1's.
- The script asserted 2,167 rows and 2,167 distinct `event_uid`.

**Counts** (from the results file; criteria counts are per row and may overlap):

| band | n | undefined | 1 non_finite | 2 sma | 3 sigma | 4 ang_mom | 5 rotated | check 6 | check 7 |
|---|---|---|---|---|---|---|---|---|---|
| floor (== −30) | 1,673 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| (−30, −15] | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| (−15, −10] | 138 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| (−10, −6] | 98 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| (−6, 0] | 150 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **overall** | **2,167** | **0** | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

- **C3a-undefined rows: 0.** No `event_uid` to list. `apply_convention` raised for no row and emitted no numpy warning.
- **Check 6** (a rotated chaser correlation with abs value > 1): 0 rows.
- **Check 7** (`target_log_risk` > 0): 0 rows.
- The per-band sizes equal the population sizes recorded in the validation YAML (floor 1,673; 108; 138; 98; 150).
- Under §B's handling rule, 0 undefined rows means Stage 1 may proceed **if authorised**. It is not authorised by this entry.

**Hash record:** `reports/hashes/E14C3A-stage0.sha256.csv`, one row, with the columns of `PCV-stage4.sha256.csv`. Status `first-recorded`; `identical_across_two_runs` True.

**Other scratch scripts:** `compare_venv_to_lock.py` `e1804f50646c5fa3b0edc50d85600231497fab07f44e36c96bb4b0c5a2bd6608`; `venv_fingerprint.py` `acccb41f73a05aaac8b7adc9bac37f487408f313b4dcfb1aff4e3720c9251fb5`; `list_tree.py` `59ca314bfa46543ea51fc29d3ef3419d401a45a65c805437ab956b915041fa36`; `verify_data_raw_hashes.py` `1c2358c155a4707cb872620cc3cc2a88d3f458542799bd294bfebbc558b96b55`.

**Not done:** Stage 1, H-b, Stage 2; `kc labelnoise`; any Pc engine or M-method evaluation; any change to repository code, tests, notebooks, config or YAMLs; any branch, merge or tag; any change to the system Python or the existing `.venv`; anything on `main`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-05).


### 2026-12-05 — AMENDMENT to the E14 re-run pre-registration: Stage 1 check 4, numbers that no output of the run holds or whose row the record does not fix

**Status:** decided by Sidh as drafted, recorded by Claude Code on 2026-12-05 (draft 23:17 IST; recorded 23:18 IST, system clock). Insertion only. **No Stage 1 output exists:** neither run has started, and no `e14_*` table has been opened.
- It amends check 4 of §C of `ae2cb9a`, as already amended in `c0f6549` ("T13 row 2" removed). Nothing else in §C changes.
- Line numbers: DECISIONS.md at `aeea39d` (the pre-registration's basis); `reports/manuscript_captions.md` and `REVIEWER_CHECKLIST.md` at `d6a22bd` (identical at `9451035`).

**Why.** Before writing the checker, every number in check 4's sources was mapped to the output of this run that holds it, by reading code only. Most map to one table row and column, or to rendered output. Nine items do not: five have no output of this run, and four could be held by more than one row, with nothing in the record or the code to say which. The full inventory is `E:/EDI-1/scratch/e14_stage1_check4_inventory.md`.

#### Items with no output of this run

| # | Source | As written | What it is |
|---|---|---|---|
| 1 | line 343 | "log10 Pc > 1" | the impossible median label of the anchored arm before the 2026-09-16 amendment; the current code does not produce it |
| 2 | lines 1463, 1467, 341, 6320; checklist line 94 | "100", "75%" | E3 figures; `kc labelnoise` writes no E3 output |
| 3 | lines 1467, 341, 6320 | "20×" | 2,167 / 100, rounded; its denominator is the E3 figure |
| 4 | line 1477 | "one to two orders of magnitude" | a ratio of the interval width to the check-5 label shift, which is not regenerated |
| 5 | lines 1451–1452 | "(iii) ... max abs Δ ≤ 1e-9" | a limit the code enforces: `labelnoise_runner.py` lines 325–330 raise a `ValueError` above it; no output records the maximum |

**Decided (Sidh):**
- **Items 1–4:** listed in the Stage 1 results as not held by any output of this run; reported, not part of pass or fail.
- **Item 5:** part of pass or fail, as "each run completes without the `ValueError` of `labelnoise_runner.py` line 327". The run log is the evidence. A run that exits 0 meets it.
- **Not chosen (alternative):** item 5 reported only, like items 1–4.

#### Items whose output row the record does not fix

**Decided rule (Sidh), one for all four:** where a source states a number without fixing its output row, and code does not fix it either, the number is reported beside the value of **every** candidate row at the written precision, and is **not part of pass or fail**. Where the same quantity appears elsewhere in the sources with its row fixed, that occurrence carries the pass or fail. No candidate row is chosen by comparing its value with the written number.

| # | Source | As written | Candidate rows (all reported) | Row-fixed occurrence carrying pass or fail |
|---|---|---|---|---|
| 6 | lines 1476, 346; checklist line 94 | "43.4" (persistence's 90% interval width) | `e14_coverage` `median_width_mean`, E11_weighted_rule/persistence/0.9/s = 1.0: direct/m7_all; anchored/m7_all; direct/m7_high_risk; anchored/m7_high_risk | caption F07 (line 63): direct/m7_all/s = 1.0, fixed by `manuscript.py` lines 869–870 |
| 7 | line 1522 | "GBM sd across 3 seeds is 0.001–0.003 for split conformal" | min and max of `coverage_sd` over the GBM rows of E10_naive_official and E11_weighted_rule: all rows; and per method, arm, population and level | **none.** This figure is reported only, with no pass or fail anywhere |
| 8 | lines 344, 6323; checklist line 94 | "Spearman ρ = −1.00" (line 344: E11/GBM and E12/CQR; line 6323: "narrow-interval methods"; checklist: "all three") | `e14_trend` `spearman_rho` at nominal 0.9 for E11/GBM, E12/GBM and E10/GBM, in each arm and population | lines 1484–1487 (direct arm, whole set, nominal 90%, stated at line 1483) and caption F07 (`manuscript.py` lines 878–879) |
| 9 | checklist lines 229, 318 | "0.467 [0.387, 0.544]", "0.200 [0.138, 0.262]", "0.967 [0.933, 0.993]"; "0.20–0.47", "0.97" | `e14_conditional_coverage_anomaly_ci`, both arms, for E11/GBM, E12/GBM and E11/persistence | lines 1511–1513 (arm stated per value) and caption F08 (`manuscript.py` lines 973–977) |

**Not chosen (alternatives), per item:**
- **Item 6:** (a) pass only if all four candidate widths round to 43.4; (b) map lines 1476 and 346 and checklist line 94 to direct/m7_all, as the caption code does.
- **Item 7:** (a) pass only if the min and max over all E10 and E11 GBM rows, at 3 dp, are exactly 0.001 and 0.003; (b) a subset Sidh names.
- **Item 8:** (a) map to direct/m7_all/0.9, as at lines 1483–1487 and in the caption code; (b) pass only if ρ = −1.00 in every arm and population for the pairs named.
- **Item 9:** (a) map to the anchored arm; (b) pass only if both arms match.

#### What does not change
- The approximate figures of check 4 stay reported only, as listed in `ae2cb9a`.
- Check 5's items stay excluded.
- Every other number of check 4 keeps its mapping and written precision, as in the inventory.
- Checks 1, 2, 3 and 6, the two runs, the stop limits, the headroom rule and the handling of a mismatch are unchanged.
- No expected value, source line or comparison rule changes after any output of a run exists.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-05).


### 2026-12-05 — Stage 1 of the E14 re-run under C3a: checker, wrapper and number list fixed before run 1

**Status:** recorded by Claude Code on 2026-12-05 (system clock 23:37 IST), before either Stage 1 run. Insertion only. Pre-registration `ae2cb9a` §C, as amended in `c0f6549` and `9c9a3c3`. **No Stage 1 output exists.** No `e14_*` table or figure is on disk; `artifacts/` does not exist.

**Sidh's decisions with the Stage 1 prompt (2026-12-05):**
1. The environment and Stage 0 results (`d6a22bd`) are accepted.
2. Stage 1 is authorised: run 1 and run 2, on `E:/EDI-1/venv-py31311`, detached at `pcv-code-v3`. Run 2 may start without a further message only if run 1 exits 0 and every check that can be evaluated after one run passes.
3. `.pytest_cache/` is not deleted. Before each run a listing (path, size, mtime) of the repository outside `.git` is taken, so that check 6 is judged on what the run itself wrote.
4. The runs set `PYTHONDONTWRITEBYTECODE=1`, so that no bytecode cache is written into the repository during a run.

**Scripts (all in `E:/EDI-1/scratch`), SHA-256:**
- checker `e14c3a_stage1_check.py`: `46d22dbca2da919b7bfc45cfb5fcc4e168f7424b710a087de039e6c2faa0dad6`;
- mutation `mutate_e14c3a_stage1_check.py`: `b97d025af28c10ef2ea51fb8a5c269d8ff02b7af0086fe133205f74cf68bd120`;
- wrapper `e14c3a_stage1_wrapper.py`: `559794e4c2cf4e1ccb13f43b2ae859dda13a0cd1320dd24a0c3d378b9df8316c`;
- orchestrator `e14c3a_stage1_orchestrator.py`: `7276d0eff3a44fba3fcaab1365e8ffb7ac1a64b452fe47d6ea54d533cd17c11b`;
- launcher `e14c3a_stage1_launch.ps1`: `540db863413f051f680f6efacbc40be6760f442a90050e795b9b7d104e7764ce`.

#### Checker (checks 1, 2, 3, 4 and 6 of §C)
- **Check 1:** SHA-256 of `e14_coverage.csv`, `e14_trend.csv` and `e14_conditional_coverage_anomaly_ci.csv` in each run equal the manifest values (`8282d5d9…`, `0dc9ba0d…`, `bfd04736…`).
- **Check 2:** all 9 `e14_*` tables byte-identical across the two runs.
- **Check 3:** in each run's cache file `best_objective_value` is `23.801101479171347` exactly (compared as `repr` of the parsed float); `best_params` and `best_objective_value` equal across runs. Cache file bytes are not compared.
- **Check 4:** the 160 numbers below, in each run.
- **Check 6:** the files changed between the two listings lie only under `reports/tables/`, `reports/figures/`, `artifacts/`, or are `reports/04_labelnoise.html` or the sidecar; `git status --porcelain` is empty after the sidecar restore; HEAD is `9451035` before and after.
- **Item 5 of `9c9a3c3`:** the run exits 0 without a stop, and the run log does not contain "target-CDM labels disagree" (the `ValueError` of `labelnoise_runner.py` line 327).
- **Comparison rule, fixed now:** the observed value is formatted at the written precision with Python's `format()` and compared as a string with the written number, after replacing the Unicode minus with "-" and dropping a trailing "%". A formatted negative zero ("-0.00") counts as "0.00". Integers compare as integers. Rows are selected by exact text match and `numpy.isclose` on `nominal` and `scale`; a selection that should hold one row and holds any other number is a failure. CSV reads use `float_precision="round_trip"`.
- **Modes:** `after-run1` evaluates checks 1, 3, 4, 6 and item 5 on run 1; `full` evaluates everything on both runs. The checker writes `E:/EDI-1/runs/e14_c0_checks_<mode>.json` and refuses to evaluate if its selftest fails.

**Number list (check 4).** DEC = DECISIONS.md at `aeea39d`; CAP = `reports/manuscript_captions.md`; RCL = `REVIEWER_CHECKLIST.md` (both identical at `9451035` and `9c9a3c3`). Rows of CAP numbers are those `manuscript.py` selects (lines 862–922 and 954–987). Coverage rows are at nominal 0.9 unless stated.

| id | source | as written | compared as | precision | output |
|---|---|---|---|---|---|
| N001 | DEC 1447 | 24 | `24` | d | search cache `n_trials` |
| N002 | DEC 1448 | 23.801101479171347 | `23.801101479171347` | repr | search cache `best_objective_value` |
| N003 | DEC 1450 | 0.9239 | `0.9239` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9, scale = 1.0 |
| N004 | DEC 1450 | 0.8920 | `0.8920` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 1.0 |
| N005 | DEC 1454 | 2,167 | `2,167` | ,d | `e14_eligibility` one row `n_m7_eligible` |
| N006 | DEC 1454 | 2,167 | `2,167` | ,d | `e14_eligibility` one row `n_official_test` |
| N007 | DEC 1455 | 0% | `0` | .0f | `e14_eligibility` one row `frac_m7_eligible` (1 - value) x 100 |
| N008 | DEC 1457 | 0.0 | `0.0` | .1f | `e14_representativeness` every row (2) `ks_statistic` |
| N009 | DEC 1457 | 1.0 | `1.0` | .1f | `e14_representativeness` every row (2) `ks_pvalue` |
| N010 | DEC 1457 | 0.000 pp | `prevalence gap = 0.000 pp` | text | `e14_failure_check` one row, text contains `observed`; criterion = unrepresentative |
| N011 | DEC 1458 | 150 | `150` | d | `e14_eligibility` one row `n_analysis_direct_high_risk` |
| N012 | DEC 1458 | 150 | `150` | d | `e14_eligibility` one row `n_analysis_anchored_high_risk` |
| N013 | DEC 1459 | 494 | `494` | d | `e14_eligibility` one row `n_analysis_anchored` |
| N014 | DEC 1460 | 1,673 | `1,673` | ,d | `e14_anchor_agreement` one row `n`; stratum = floor (== -30) |
| N015 | DEC 1460 | −30 | `-30` | count | `e14_anchor_agreement` at least one row; stratum = floor (== -30) |
| N016 | DEC 1463 | 2,167 | `2,167` | ,d | `e14_anchor_agreement` one row `n`; stratum = ALL |
| N017 | DEC 1464 | ±0.5 | `tolerance = +/-0.5 log10` | text | rendered `04_labelnoise.html` contains the text |
| N018 | DEC 1464 | 89.8% | `89.8` | .1f | `e14_anchor_agreement` one row `frac_within_tolerance` x 100; stratum = ALL |
| N019 | DEC 1465 | 99.1% | `99.1` | .1f | `e14_anchor_agreement` one row `frac_within_tolerance` x 100; stratum = floor (== -30) |
| N020 | DEC 1465 | 1,673 | `1,673` | ,d | `e14_anchor_agreement` one row `n`; stratum = floor (== -30) |
| N021 | DEC 1466 | 25.0% | `25.0` | .1f | `e14_anchor_agreement` one row `frac_within_tolerance` x 100; stratum = (-30, -15] |
| N022 | DEC 1466 | 58.0% | `58.0` | .1f | `e14_anchor_agreement` one row `frac_within_tolerance` x 100; stratum = (-15, -10] |
| N023 | DEC 1466 | 63.3% | `63.3` | .1f | `e14_anchor_agreement` one row `frac_within_tolerance` x 100; stratum = (-10, -6] |
| N024 | DEC 1466 | 79.3% | `79.3` | .1f | `e14_anchor_agreement` one row `frac_within_tolerance` x 100; stratum = (-6, 0] |
| N025 | DEC 1472 | 150 | `150` | d | `e14_coverage` every row (14) `n`; population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N026 | DEC 1472 | 90% | `90` | count | `e14_coverage` at least one row; nominal = 0.9 |
| N027 | DEC 1473 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = direct, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N028 | DEC 1473 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = anchored, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N029 | DEC 1473 | seven | `7` | d | `e14_coverage` number of distinct `scale`; population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N030 | DEC 1473 | 0.00 | `0.00` | .2f | `e14_trend` one row `slope_per_unit_scale`; arm = direct, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N031 | DEC 1473 | 0.00 pp | `0.00` | .2f | `e14_trend` one row `coverage_range_pp`; arm = direct, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N032 | DEC 1473 | 0.00 | `0.00` | .2f | `e14_trend` one row `slope_per_unit_scale`; arm = anchored, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N033 | DEC 1473 | 0.00 pp | `0.00` | .2f | `e14_trend` one row `coverage_range_pp`; arm = anchored, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N034 | DEC 1475 | 0.8 | `0.8` | .1f | sidecar `scaling_grid` (min) |
| N035 | DEC 1475 | 2.0 | `2.0` | .1f | sidecar `scaling_grid` (max) |
| N036 | DEC 1483 | 2,167 | `2,167` | ,d | `e14_coverage` every row `n`; arm = direct, population = m7_all, nominal = 0.9 |
| N037 | DEC 1483 | 0.8 | `0.8` | .1f | sidecar `scaling_grid` (min) |
| N038 | DEC 1483 | 2.0 | `2.0` | .1f | sidecar `scaling_grid` (max) |
| N039 | DEC 1484 | 0.8965 | `0.8965` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 0.8 |
| N040 | DEC 1484 | 0.8597 | `0.8597` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 2.0 |
| N041 | DEC 1484 | −0.031 | `-0.031` | +.3f | `e14_trend` one row `slope_per_unit_scale`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N042 | DEC 1484 | −0.034 | `-0.034` | +.3f | `e14_trend` one row `slope_lo`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N043 | DEC 1484 | −0.028 | `-0.028` | +.3f | `e14_trend` one row `slope_hi`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N044 | DEC 1484 | −1.00 | `-1.00` | +.2f | `e14_trend` one row `spearman_rho`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N045 | DEC 1484 | 0.8696 | `0.8696` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9, scale = 0.8 |
| N046 | DEC 1484 | 0.8043 | `0.8043` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9, scale = 2.0 |
| N047 | DEC 1484 | −0.056 | `-0.056` | +.3f | `e14_trend` one row `slope_per_unit_scale`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9 |
| N048 | DEC 1484 | −0.066 | `-0.066` | +.3f | `e14_trend` one row `slope_lo`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9 |
| N049 | DEC 1484 | −0.046 | `-0.046` | +.3f | `e14_trend` one row `slope_hi`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9 |
| N050 | DEC 1484 | −1.00 | `-1.00` | +.2f | `e14_trend` one row `spearman_rho`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9 |
| N051 | DEC 1484 | 0.8369 | `0.8369` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9, scale = 0.8 |
| N052 | DEC 1484 | 0.7933 | `0.7933` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9, scale = 2.0 |
| N053 | DEC 1484 | −0.037 | `-0.037` | +.3f | `e14_trend` one row `slope_per_unit_scale`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9 |
| N054 | DEC 1484 | −1.00 | `-1.00` | +.2f | `e14_trend` one row `spearman_rho`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9 |
| N055 | DEC 1484 | 0.9197 | `0.9197` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9, scale = 0.8 |
| N056 | DEC 1484 | 0.9368 | `0.9368` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9, scale = 2.0 |
| N057 | DEC 1484 | +1.00 | `+1.00` | +.2f | `e14_trend` one row `spearman_rho`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N058 | DEC 1489 | 494 | `494` | d | `e14_coverage` every row (7) `n`; arm = anchored, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N059 | DEC 1490 | 0.7335 | `0.7335` | .4f | `e14_coverage` one row `coverage_mean`; arm = anchored, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 0.8 |
| N060 | DEC 1490 | 0.5189 | `0.5189` | .4f | `e14_coverage` one row `coverage_mean`; arm = anchored, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 2.0 |
| N061 | DEC 1509 | 150 | `150` | d | `e14_conditional_coverage_anomaly_ci` every row (6) `n` |
| N062 | DEC 1510 | 3 | `3` | d | `e14_conditional_coverage_anomaly_ci` every row (6) `n_seeds` |
| N063 | DEC 1510 | 2,000 | `2,000` | ,d | sidecar `bootstrap_resamples` |
| N064 | DEC 1511 | 0.467 | `0.467` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = anchored, method = E11_weighted_rule, learner = gbm |
| N065 | DEC 1511 | 0.387 | `0.387` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = anchored, method = E11_weighted_rule, learner = gbm |
| N066 | DEC 1511 | 0.544 | `0.544` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = anchored, method = E11_weighted_rule, learner = gbm |
| N067 | DEC 1511 | 0.500 | `0.500` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = direct, method = E11_weighted_rule, learner = gbm |
| N068 | DEC 1511 | 0.420 | `0.420` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = direct, method = E11_weighted_rule, learner = gbm |
| N069 | DEC 1511 | 0.580 | `0.580` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = direct, method = E11_weighted_rule, learner = gbm |
| N070 | DEC 1511 | 0.200 | `0.200` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = anchored, method = E12_cqr_weighted_rule, learner = gbm |
| N071 | DEC 1511 | 0.138 | `0.138` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = anchored, method = E12_cqr_weighted_rule, learner = gbm |
| N072 | DEC 1511 | 0.262 | `0.262` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = anchored, method = E12_cqr_weighted_rule, learner = gbm |
| N073 | DEC 1511 | 0.269 | `0.269` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = direct, method = E12_cqr_weighted_rule, learner = gbm |
| N074 | DEC 1511 | 0.200 | `0.200` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = direct, method = E12_cqr_weighted_rule, learner = gbm |
| N075 | DEC 1511 | 0.340 | `0.340` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = direct, method = E12_cqr_weighted_rule, learner = gbm |
| N076 | DEC 1511 | 0.967 | `0.967` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = anchored, method = E11_weighted_rule, learner = persistence |
| N077 | DEC 1511 | 0.933 | `0.933` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = anchored, method = E11_weighted_rule, learner = persistence |
| N078 | DEC 1511 | 0.993 | `0.993` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = anchored, method = E11_weighted_rule, learner = persistence |
| N079 | DEC 1511 | 0.967 | `0.967` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = direct, method = E11_weighted_rule, learner = persistence |
| N080 | DEC 1511 | 0.933 | `0.933` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = direct, method = E11_weighted_rule, learner = persistence |
| N081 | DEC 1511 | 0.993 | `0.993` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = direct, method = E11_weighted_rule, learner = persistence |
| N082 | DEC 1521 | 0.000 | `0.000` | .3f | `e14_coverage` every row `coverage_sd`; learner = persistence |
| N083 | DEC 1522 | 3 | `3` | d | sidecar `seeds` (len) |
| N084 | DEC 341 | 2,167 | `2,167` | ,d | `e14_eligibility` one row `n_official_test` |
| N085 | DEC 342 | 2,167 | `2,167` | ,d | `e14_eligibility` one row `n_m7_eligible` |
| N086 | DEC 342 | 0% | `0` | .0f | `e14_eligibility` one row `frac_m7_eligible` (1 - value) x 100 |
| N087 | DEC 342 | 1.0 | `1.0` | .1f | `e14_representativeness` every row (2) `ks_pvalue` |
| N088 | DEC 346 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = direct, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N089 | DEC 346 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = anchored, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N090 | DEC 346 | seven | `7` | d | `e14_coverage` number of distinct `scale`; population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N091 | DEC 6320 | 2,167 | `2,167` | ,d | `e14_eligibility` one row `n_official_test` |
| N092 | DEC 6322 | 0% | `0` | .0f | `e14_eligibility` one row `frac_m7_eligible` (1 - value) x 100 |
| N093 | DEC 6322 | 1.0 | `1.0` | .1f | `e14_representativeness` every row (2) `ks_pvalue` |
| N094 | DEC 6324 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = direct, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N095 | DEC 6324 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = anchored, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N096 | DEC 6324 | seven | `7` | d | `e14_coverage` number of distinct `scale`; population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N097 | CAP 63 | 0.8 | `0.8` | g | `e14_coverage` minimum of `scale` |
| N098 | CAP 63 | 2 | `2` | g | `e14_coverage` maximum of `scale` |
| N099 | CAP 63 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = direct, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N100 | CAP 63 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = anchored, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N101 | CAP 63 | seven | `7` | d | `e14_coverage` number of distinct `scale`; population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N102 | CAP 63 | 43.4 | `43.4` | .1f | `e14_coverage` one row `median_width_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9, scale = 1.0 |
| N103 | CAP 63 | 23.6 | `23.6` | .1f | `e14_coverage` one row `median_width_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 1.0 |
| N104 | CAP 63 | 5.5 | `5.5` | .1f | `e14_coverage` one row `median_width_mean`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9, scale = 1.0 |
| N105 | CAP 63 | 0.8965 | `0.8965` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 0.8 |
| N106 | CAP 63 | 0.8597 | `0.8597` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 2.0 |
| N107 | CAP 63 | −0.031 | `-0.031` | +.3f | `e14_trend` one row `slope_per_unit_scale`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N108 | CAP 63 | −0.034 | `-0.034` | +.3f | `e14_trend` one row `slope_lo`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N109 | CAP 63 | −0.028 | `-0.028` | +.3f | `e14_trend` one row `slope_hi`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N110 | CAP 63 | −1.00 | `-1.00` | +.2f | `e14_trend` one row `spearman_rho`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9 |
| N111 | CAP 63 | 0.8696 | `0.8696` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9, scale = 0.8 |
| N112 | CAP 63 | 0.8043 | `0.8043` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9, scale = 2.0 |
| N113 | CAP 63 | −0.056 | `-0.056` | +.3f | `e14_trend` one row `slope_per_unit_scale`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9 |
| N114 | CAP 63 | −0.066 | `-0.066` | +.3f | `e14_trend` one row `slope_lo`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9 |
| N115 | CAP 63 | −0.046 | `-0.046` | +.3f | `e14_trend` one row `slope_hi`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9 |
| N116 | CAP 63 | −1.00 | `-1.00` | +.2f | `e14_trend` one row `spearman_rho`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9 |
| N117 | CAP 63 | 0.8369 | `0.8369` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9, scale = 0.8 |
| N118 | CAP 63 | 0.7933 | `0.7933` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9, scale = 2.0 |
| N119 | CAP 63 | −0.037 | `-0.037` | +.3f | `e14_trend` one row `slope_per_unit_scale`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9 |
| N120 | CAP 63 | −0.041 | `-0.041` | +.3f | `e14_trend` one row `slope_lo`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9 |
| N121 | CAP 63 | −0.033 | `-0.033` | +.3f | `e14_trend` one row `slope_hi`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9 |
| N122 | CAP 63 | −1.00 | `-1.00` | +.2f | `e14_trend` one row `spearman_rho`; arm = direct, population = m7_all, method = E10_naive_official, learner = gbm, nominal = 0.9 |
| N123 | CAP 63 | 0.9197 | `0.9197` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9, scale = 0.8 |
| N124 | CAP 63 | 0.9368 | `0.9368` | .4f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9, scale = 2.0 |
| N125 | CAP 63 | +0.013 | `+0.013` | +.3f | `e14_trend` one row `slope_per_unit_scale`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N126 | CAP 63 | +0.011 | `+0.011` | +.3f | `e14_trend` one row `slope_lo`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N127 | CAP 63 | +0.015 | `+0.015` | +.3f | `e14_trend` one row `slope_hi`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N128 | CAP 63 | +1.00 | `+1.00` | +.2f | `e14_trend` one row `spearman_rho`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N129 | CAP 63 | 3 | `3` | d | sidecar `seeds` (len) |
| N130 | CAP 71 | 2,167 | `2,167` | ,d | `e14_coverage` one row `n`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9, scale = 1.0 |
| N131 | CAP 71 | 0.924 | `0.924` | .3f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = persistence, nominal = 0.9, scale = 1.0 |
| N132 | CAP 71 | 0.892 | `0.892` | .3f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E11_weighted_rule, learner = gbm, nominal = 0.9, scale = 1.0 |
| N133 | CAP 71 | 0.857 | `0.857` | .3f | `e14_coverage` one row `coverage_mean`; arm = direct, population = m7_all, method = E12_cqr_weighted_rule, learner = gbm, nominal = 0.9, scale = 1.0 |
| N134 | CAP 71 | 150 | `150` | d | `e14_conditional_coverage_anomaly_ci` one row `n`; arm = anchored, method = E11_weighted_rule, learner = gbm |
| N135 | CAP 71 | 0.467 | `0.467` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = anchored, method = E11_weighted_rule, learner = gbm |
| N136 | CAP 71 | 0.387 | `0.387` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = anchored, method = E11_weighted_rule, learner = gbm |
| N137 | CAP 71 | 0.544 | `0.544` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = anchored, method = E11_weighted_rule, learner = gbm |
| N138 | CAP 71 | 0.500 | `0.500` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = direct, method = E11_weighted_rule, learner = gbm |
| N139 | CAP 71 | 0.420 | `0.420` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = direct, method = E11_weighted_rule, learner = gbm |
| N140 | CAP 71 | 0.580 | `0.580` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = direct, method = E11_weighted_rule, learner = gbm |
| N141 | CAP 71 | 0.200 | `0.200` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = anchored, method = E12_cqr_weighted_rule, learner = gbm |
| N142 | CAP 71 | 0.138 | `0.138` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = anchored, method = E12_cqr_weighted_rule, learner = gbm |
| N143 | CAP 71 | 0.262 | `0.262` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = anchored, method = E12_cqr_weighted_rule, learner = gbm |
| N144 | CAP 71 | 0.269 | `0.269` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = direct, method = E12_cqr_weighted_rule, learner = gbm |
| N145 | CAP 71 | 0.200 | `0.200` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = direct, method = E12_cqr_weighted_rule, learner = gbm |
| N146 | CAP 71 | 0.340 | `0.340` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = direct, method = E12_cqr_weighted_rule, learner = gbm |
| N147 | CAP 71 | 0.967 | `0.967` | .3f | `e14_conditional_coverage_anomaly_ci` one row `coverage_mean`; arm = anchored, method = E11_weighted_rule, learner = persistence |
| N148 | CAP 71 | 0.933 | `0.933` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_lo_mean`; arm = anchored, method = E11_weighted_rule, learner = persistence |
| N149 | CAP 71 | 0.993 | `0.993` | .3f | `e14_conditional_coverage_anomaly_ci` one row `boot_hi_mean`; arm = anchored, method = E11_weighted_rule, learner = persistence |
| N150 | CAP 71 | 3 | `3` | d | sidecar `seeds` (len) |
| N151 | RCL 94 | 0.8 | `0.8` | .1f | sidecar `scaling_grid` (min) |
| N152 | RCL 94 | 2.0 | `2.0` | .1f | sidecar `scaling_grid` (max) |
| N153 | RCL 94 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = direct, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N154 | RCL 94 | 0.9667 | `0.9667` | .4f | `e14_coverage` every row (7) `coverage_mean`; arm = anchored, population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N155 | RCL 94 | seven | `7` | d | `e14_coverage` number of distinct `scale`; population = m7_high_risk, method = E11_weighted_rule, learner = persistence, nominal = 0.9 |
| N156 | RCL 94 | ±0.5 | `tolerance = +/-0.5 log10` | text | rendered `04_labelnoise.html` contains the text |
| N157 | RCL 94 | 2,167 | `2,167` | ,d | `e14_anchor_agreement` one row `n`; stratum = ALL |
| N158 | RCL 94 | 79.3% | `79.3` | .1f | `e14_anchor_agreement` one row `frac_within_tolerance` x 100; stratum = (-6, 0] |
| N159 | RCL 229 | 150 | `150` | d | `e14_conditional_coverage_anomaly_ci` every row (6) `n` |
| N160 | RCL 318 | 150 | `150` | d | `e14_conditional_coverage_anomaly_ci` every row (6) `n` |

**Reported, not part of pass or fail:**
- Items 1–4 of `9c9a3c3` (DEC 343 "log10 Pc > 1"; the E3 figures "100" and "75%"; "20×"; "one to two orders of magnitude").
- Items 6–9 of `9c9a3c3`, beside every candidate row: "43.4" (four `median_width_mean` rows); the GBM seed sd range (min and max of `coverage_sd` over all E10 and E11 GBM rows, and per method, arm, population and level); "ρ = −1.00" (`spearman_rho` for E11, E12 and E10 on GBM, each arm and population); the checklist's conditional-coverage values (both arms).
- Approximate figures, beside their table values: DEC 1494, 348 and 6326 "≈ 0.47" (E11/GBM, anomaly table, both arms); "≈ 0.20–0.27" (E12/GBM, both arms); DEC 1495 "≈ 0.27–0.28" (E10/GBM, high-risk, s = 1, both arms, coverage table); DEC 1496, 348 and 6327 "≈ 0.96" (persistence, both arms); DEC 1522 "~0.027" (min and max of E12 `coverage_sd`); DEC 1501 "roughly half".
- Check 5 items stay excluded: DEC 1475–1476 and 346 (median abs Δ ≤ 0.12; 95th percentile ≤ 1.9); DEC 1450 (0.926, 0.896).
- **Classified here, before any run, open to Sidh:** the "95%" CI levels at DEC 1484–1486 and 1510 and CAP 63 and 71 are method constants in code (`labelnoise_runner.py` line 286; `coverage_with_ci`), not outputs of the run. They are listed, not compared. The "90%" and "s = 1.0" of the sources are the row filters above; one listed check (DEC 1472) requires rows at nominal 0.9 to exist.

**Selftest: pass**, 16 cases on synthetic run folders built from the number list. Each case states exactly which flags must fail; every other flag must pass.
- The clean case passes, with 0 of 160 numbers failing.
- Check 4 fails, with only check 4 failing, for: a coverage value off in the 4th decimal (in both runs, and in run 1 in `after-run1` mode); ρ −0.99 instead of −1.00; a bootstrap bound rounding to 0.341; a duplicated row that makes a selection ambiguous; a different printed tolerance.
- Check 1 fails for an expected hash that differs. Check 2 fails for one table that differs between runs.
- Check 3 fails for a run-2 objective one representable double away, and for different `best_params`.
- Check 6 fails for a file written outside the allowed paths, and for a tree not clean after the restore.
- Item 5 fails for the label `ValueError` text in the log; the wrapper flag fails for an exit code of 1.
- A negative-zero slope passes as "0.00".
- **Mutation:** `compare()` made to return True always. The selftest then fails (exit 1): the four check-4 value cases and the objective case no longer fail as required. The file was restored byte for byte: SHA-256 `46d22dbc…` before and after; mutated `edbe2aa4e9be344213b488a2744a3ca215dd98c5716e2f052cdbd1ee7f116b98`.
- Two selftest expectations were corrected before this entry: "23.801101479171348" parses to the same double as the recorded value, so that case uses `math.nextafter`; and one count of affected numbers was 3, not 4. A first mutation run was not caught because the negative cases were not isolated (a value edit also changed a hash); the selftest was rewritten to state the exact failing flags, and the mutation is now caught.

#### Wrapper (one run, never retried)
- **Gates before each run:** HEAD `9451035`; `git status --porcelain` empty; `artifacts/search_cache/` absent or empty; the 6 `data_raw` files and `events.parquet` (`f2f52564…`) match `reports/hashes`; no kc, papermill, pytest or kernel process running; commit headroom ≥ 6 GB; `PYTHONDONTWRITEBYTECODE=1` and `env.sh` variables present.
- **During:** `E:/EDI-1/venv-py31311/Scripts/kc.exe labelnoise` from `E:/EDI-1/repo`, output to `E:/EDI-1/logs/e14c3a_stage1_run<n>_kc.log`. A 5-second sampler (`GetPerformanceInfo`) logs to `E:/EDI-1/logs/e14c3a_stage1_run<n>_commit.log`. Any sample below 6 GB, or 8 h elapsed, stops the whole process tree (`taskkill /T /F`).
- **After an exit 0 without a stop (§C):**
  - the 9 tables, the `e14_*` figures, `04_labelnoise.html` and the sidecar are copied to `E:/EDI-1/runs/e14_c0_run<n>/`, with a SHA-256 manifest;
  - the sidecar is also kept in `E:/EDI-1/regenerated_sidecars/`;
  - `git checkout -- reports/04_labelnoise_provenance.json`;
  - the search cache must hold only `e6_gbm_00d1cb2ddd3bf10c_seed42.json`. Run 1 moves it (not deleted) to `E:/EDI-1/runs/e14_c0_run1/`. Run 2 leaves it in `artifacts/search_cache/` for Stage 2 and copies it for the checker. Its SHA-256 is recorded.
- **After any other outcome:** facts only. Nothing is copied, restored or moved.
- Start, end, exit code, lowest headroom sample and the stop reason go to `E:/EDI-1/runs/e14_c0_run<n>/wrapper_status.json`.

**Stop paths, tested on a harmless dummy process tree (a Python process that starts a child; both sleep 600 s), not on kc:**
- **Stop limit** (set to 8 s for the test): stopped at 10.7 s; `taskkill` ended 4 processes (two venv launchers and two interpreters); parent and child not alive afterwards. Exit code 1.
- **Headroom** (threshold set to 100,000 GB for the test, checked from 4 s so the child exists): stopped at 5.5 s ("headroom 17.40 GB below 100000.0 GB"); 4 processes ended; parent and child not alive afterwards.
- Both tests ran in the detached context below.

**Detached start.**
- The launcher calls `Win32_Process.Create` through CIM. It starts Git bash, which sources `E:/EDI-1/env.sh`, exports `PYTHONDONTWRITEBYTECODE=1` and runs the orchestrator with the venv's Python.
- Verified on the test launch (bash PID 31712):
  - bash's parent is `WmiPrvSE.exe`, and `IsProcessInJob` is False for bash and for the venv launcher it starts;
  - the Claude Code chain (`claude.exe` to `cmd.exe` to `powershell.exe`) is in a job;
  - the orchestrator's interpreter is in a job created by the venv launcher, whose own job status is False, so it cannot be the Claude Code job;
  - the test kept running and writing its heartbeat after the launching call had returned;
  - a one-cell papermill run in that context used the kernel `E:/EDI-1/venv-py31311/Scripts/python.exe` on 3.13.11;
  - `git` was on the path, and the `env.sh` variables and `PYTHONDONTWRITEBYTECODE=1` were present.
- **Orchestrator:** wrapper run 1, then checker `after-run1`, then wrapper run 2, then checker `full`. It stops at the first non-zero exit and never retries.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-05).


### 2026-12-06 — RESULTS: E14 re-run under C3a, Stage 1 run 1 (facts only): check 4 failed on 1 of 160 (N059, a transcription error at line 1490); run 2 authorised after the result

**Status:** facts and Sidh's decisions, recorded by Claude Code on 2026-12-06 (system clock 03:22 IST). Insertion only. Stage 1 as pre-registered in `ae2cb9a` §C, amended in `c0f6549` and `9c9a3c3`, with checker, wrapper and number list fixed in `b2a9305`. **Run 2 has not run.** Stage 1 is not complete; whether it counts as passed is Sidh's.

**Sidh's decisions (2026-12-06, after run 1's result was seen):**
1. Run 1's check 4 is recorded as **FAILED, 159 of 160**. No expected value, checker, source line or comparison rule is changed.
2. The cause is recorded as a transcription error in the E14 findings entry, as confirmed below: 0.7335 is the anchored E11/GBM value at s = 1.0, while the value at s = 0.8 is 0.7557. Line 1490 is annotated, not edited.
3. **Run 2 is authorised as an amendment to the earlier condition** (`b2a9305`, decision 2) that every after-run-1 check pass. **This amendment was decided after the result was seen.**

#### Run 1 (detached at `pcv-code-v3`, `E:/EDI-1/venv-py31311`)
- Launched 2026-12-06 02:31:15 IST, after a restart at 02:29:02 with sleep and hibernate on AC set to never. All pre-run gates passed: HEAD `9451035`, clean tree, `artifacts/` absent, the 6 `data_raw` files and `events.parquet` matching, no other kc, papermill, pytest or kernel process, headroom 27.43 GB, `PYTHONDONTWRITEBYTECODE=1`.
- `kc labelnoise` ran from 02:31:22 to 03:06:58 IST: **2,135.8 s (35.6 min)**, exit 0, no stop. 428 samples; lowest headroom **19.46 GB**.
- The GBM search ran from an empty cache. Its cache file (SHA-256 `1a288bfc98d69eab757682ad3600e4f39b97ab1642198467633798a033fcefbd`) was moved, not deleted, to `E:/EDI-1/runs/e14_c0_run1/`.
- The sidecar was restored with `git checkout`; afterwards `git status --porcelain` was empty and HEAD was `9451035`. The regenerated sidecar is kept as `E:/EDI-1/regenerated_sidecars/04_labelnoise_provenance_e14c0_run1.json`.
- Copied with SHA-256 to `E:/EDI-1/runs/e14_c0_run1/`: the 9 tables, 10 figures, `04_labelnoise.html` and the sidecar.

**Checker `after-run1` (`E:/EDI-1/runs/e14_c0_checks_after-run1.json`), selftest pass:**
- **Check 1: pass.** `e14_coverage.csv` `8282d5d9…`, `e14_trend.csv` `0dc9ba0d…`, `e14_conditional_coverage_anomaly_ci.csv` `bfd04736…` equal the manifest values.
- **Check 3: pass.** `best_objective_value` `23.801101479171347`. `best_params`: learning_rate 0.02, num_leaves 63, min_data_in_leaf 40, feature_fraction 0.5, bagging_fraction 1.0, lambda_l2 0.0. This is the first committed record of these values.
- **Check 6: pass.** 22 paths changed between the listings, all under the allowed paths.
- **Item 5: pass.** Exit 0, and no label `ValueError` in the log.
- **Check 4: FAILED, 159 of 160.** N059, DECISIONS.md line 1490 at `aeea39d`: written 0.7335, observed **0.7557** (anchored, m7_all, E11_weighted_rule, GBM, nominal 0.9, s = 0.8). Every other number matched at its written precision, including N060 (0.5189 at s = 2.0).
- The orchestrator stopped at 03:07:35 IST, as built. Nothing further ran.

**The other 6 tables of run 1, SHA-256:**
- `e14_representativeness` and `e14_m7_representativeness`: `d9abc47790ff14334ea0ae9f3e1aa0b9b97487b6683495963a87bd9fad442ee0`;
- `e14_anchor_agreement`: `ae520749d1dbf9d7b6e5fc71601070d8698364b2d7ef9e42df823e3b4aab4f67`;
- `e14_failure_check`: `07c568148312ca3194e710041dbbe13d60fcb5678183a846511384dbb5bcdc93`;
- `e14_eligibility`: `6f10dae887098234d02ac592084c44c791d48a4dcf1d6c3504b2ac6eb1da3011`;
- `e14_scaling_sensitivity`: `b14cb2d895a01f6148d7fc4d69b658ac550c3fbecf95e23059fde281744d8c11`.

#### The cause of the N059 failure (read-only check before this entry)
- Run 1's `e14_coverage.csv` is byte-identical to the table the manifest pins (`8282d5d9…`, check 1). Its rows for anchored, m7_all, E11_weighted_rule, GBM, nominal 0.9 (n = 494):
  - s = 0.8: `0.7557354925775979`, **0.7557** at 4 dp;
  - s = 1.0: `0.733468286099865`, **0.7335**;
  - s = 2.0: `0.5188933873144399`, **0.5189**.
- 0.7335 at 4 dp occurs in no other row of the table.
- The cause is as stated in decision (2): line 1490 writes "0.7335 → 0.5189" for s = 0.8 → 2.0, while 0.7335 is the value at s = 1.0.
- Line 1490 was written in commit `7c9c50d` (2026-09-12 20:56 +0530, under a heading dated 2026-09-16; on dates see the 2026-10-14 date-provenance entry).
- **Where the figure appears.** No match for 0.7335, or for any figure derived from it, in `reports/manuscript_captions.md`, `REVIEWER_CHECKLIST.md` or `README.md`, on `phase5` or at `pcv-code-v3`. Searched: 0.7335, 0.734, 0.73, 73.35, 73.4%, 0.7557, 0.756, 0.2146, 0.215, 21.4–21.5 pp, 0.5189, 0.519. Across all tracked files, 0.7335 occurs only in DECISIONS.md:
  - line 1490, the original;
  - line 6498, a verbatim quotation of line 1490 in the F3 row of the C3a pre-registration (`ae2cb9a`); F3 reports the anchored 494-event curve beside C0, with no rule;
  - line 6898, N059 in the Stage 1 number list (`b2a9305`).

> **[ANNOTATION 2026-12-06 — DECISIONS.md line 1490, E14 finding 4]** "(E11/GBM **0.7335 → 0.5189**)" is written for s = 0.8 → 2.0. In the table the manifest pins (`e14_coverage.csv`, `8282d5d9…`; anchored arm, all M7 events, n = 494, E11_weighted_rule, GBM, nominal 90%), the value at s = 0.8 is **0.7557**. 0.7335 is the value at s = 1.0. The value at s = 2.0 is 0.5189, as written. Line 1490 is not edited. The quotation at line 6498 carries the same figure. Found by Stage 1 check 4 (N059), run 1.

**Not done:** run 2 (it follows this entry), H-b, Stage 2; any C3a label or coverage; opening `pcv_conventions.csv`; any change to code, tests, notebooks, config, YAMLs, the checker or the wrapper; any branch, merge or tag; anything on `main`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — RESULTS: E14 re-run under C3a, Stage 1 (C0 reproduction gate), both runs (facts only)

**Status:** facts only, recorded by Claude Code on 2026-12-06 (system clock 03:57 IST). Insertion only. Stage 1 as pre-registered in `ae2cb9a` §C, amended in `c0f6549` and `9c9a3c3`, with checker, wrapper and number list fixed in `b2a9305`. Run 1 and the authorisation of run 2 after its result are in `2402fb4`. **Whether Stage 1 counts as passed is Sidh's.** H-b and Stage 2 have not run.

#### Runs
| | run 1 | run 2 |
|---|---|---|
| kc start | 2026-12-06T02:31:22+05:30 | 2026-12-06T03:24:00+05:30 |
| kc end | 2026-12-06T03:06:58+05:30 | 2026-12-06T03:56:31+05:30 |
| duration | 2135.8 s (35.6 min) | 1950.5 s (32.5 min) |
| exit code, stop | 0, none | 0, none |
| headroom before; lowest of samples | 27.43 GB; 19.46 GB of 428 | 22.43 GB; 16.99 GB of 391 |
| pre-run gates | all pass | all pass |
| files changed between listings (check 6) | 22 | 22 |
| search cache file SHA-256 | `1a288bfc98d69eab757682ad3600e4f39b97ab1642198467633798a033fcefbd` (moved to `E:/EDI-1/runs/e14_c0_run1/`) | `7569e7a4123f05c8090f8bdb7f4205e160b16435e671fb7b4e3d9211cca8f1a4` (stays in `artifacts/search_cache/` for Stage 2) |

- Interpreter: `3.13.11 (tags/v3.13.11:6278944, Dec  5 2025, 16:26:58) [MSC v.1944 64 bit (AMD64)]` (`E:/EDI-1/venv-py31311`; the sidecar records "3.13.11"). Both runs detached at `pcv-code-v3` (`9451035`), launched detached through WMI, `PYTHONDONTWRITEBYTECODE=1`.
- Run 2 was started by `e14c3a_stage1_run2_orchestrator.py` (`9bec66619f7d8b73d6a77f6fa33e25e89b29cd443d00a3ae79fe4ade574c80aa`) through `e14c3a_stage1_launch_run2.ps1` (`203292f5eaa53e26dce4ace85ac8a7c6d70fc748565a1c84fb3b75d1568986b3`). The wrapper (`559794e4c2cf4e1c…`) and checker (`46d22dbca2da919b…`) are the files recorded in `b2a9305`, unchanged.
- Before run 2, `PendingFileRenameOperations` held 13 queued operations, all delayed deletes: Gaming Services and Microsoft Office update leftovers, Office font files and a printer-driver folder. The Windows Update and servicing restart flags were absent. As before run 1, this was judged not to be a pending restart; that judgement is open to Sidh.
- Sleep and hibernate on AC were never; the machine was on AC throughout.

#### Checks
| check | run 1 | run 2 |
|---|---|---|
| wrapper (exit 0, no stop, post-steps done) | **pass** | **pass** |
| 1: three table hashes equal the manifest | **pass** | **pass** |
| 3: `best_objective_value` = 23.801101479171347 | **pass** | **pass** |
| 4: 160 numbers at written precision | **FAIL**, 159 of 160 | **FAIL**, 159 of 160 |
| item 5: no label `ValueError` | **pass** | **pass** |
| 6: writes only to allowed paths; clean tree; HEAD unchanged | **pass** | **pass** |
| 2: all 9 tables byte-identical across runs | **pass** (both) | |
| 3: `best_params` and `best_objective_value` equal across runs | **pass** (both) | |

- **Checker overall (full mode): all pass = False.** Results file `E:/EDI-1/runs/e14_c0_checks_full.json`.
- **Run 1, failed:** N059, DEC line 1490: written 0.7335, observed 0.7557.
- **Run 2, failed:** N059, DEC line 1490: written 0.7335, observed 0.7557.
- `best_params` run 1: `{"learning_rate": 0.02, "num_leaves": 63, "min_data_in_leaf": 40, "feature_fraction": 0.5, "bagging_fraction": 1.0, "lambda_l2": 0.0}`; run 2: `{"learning_rate": 0.02, "num_leaves": 63, "min_data_in_leaf": 40, "feature_fraction": 0.5, "bagging_fraction": 1.0, "lambda_l2": 0.0}`. `best_objective_value` run 1 23.801101479171347, run 2 23.801101479171347.
- Tables not byte-identical across runs: none.
- Other outputs across runs: the 5 PNG figures are byte-identical. The rest differ only in run metadata: the sidecar in `executed_utc` only; the cache file in `wall_clock_seconds` only (as `runner.py` line 567 leads one to expect); the 5 PDF figures are byte-identical once `/CreationDate` is removed; `04_labelnoise.html` differs in 12 lines: `executed_utc` and the kernel's temporary folder name (`ipykernel_<pid>`) in 5 printed matplotlib warnings.

#### Stage 2 stop limit (§J)
§J gives Stage 2 a stop limit of 1 h 05 min, replaced by twice the measured Stage 1 time of the longer run where that is larger. The longer run is run 1, 2135.8 s; twice that is 4271.6 s (71.2 min). **Stage 2 stop limit: 4271.6 s (71.2 min)**, the replacement.

#### Every listed number (check 4)
DEC = DECISIONS.md at `aeea39d`; CAP = `reports/manuscript_captions.md`; RCL = `REVIEWER_CHECKLIST.md`. Mapping as listed in `b2a9305`.

| id | source | written | compared as | run 1 observed | run 2 observed | result |
|---|---|---|---|---|---|---|
| N001 | DEC 1447 | 24 | `24` | 24 | 24 | pass |
| N002 | DEC 1448 | 23.801101479171347 | `23.801101479171347` | 23.801101479171347 | 23.801101479171347 | pass |
| N003 | DEC 1450 | 0.9239 | `0.9239` | 0.9239 | 0.9239 | pass |
| N004 | DEC 1450 | 0.8920 | `0.8920` | 0.8920 | 0.8920 | pass |
| N005 | DEC 1454 | 2,167 | `2,167` | 2,167 | 2,167 | pass |
| N006 | DEC 1454 | 2,167 | `2,167` | 2,167 | 2,167 | pass |
| N007 | DEC 1455 | 0% | `0` | 0 | 0 | pass |
| N008 | DEC 1457 | 0.0 | `0.0` | 0.0 over 2 rows | 0.0 over 2 rows | pass |
| N009 | DEC 1457 | 1.0 | `1.0` | 1.0 over 2 rows | 1.0 over 2 rows | pass |
| N010 | DEC 1457 | 0.000 pp | `prevalence gap = 0.000 pp` | KS p = 1, prevalence gap = 0.000 pp | KS p = 1, prevalence gap = 0.000 pp | pass |
| N011 | DEC 1458 | 150 | `150` | 150 | 150 | pass |
| N012 | DEC 1458 | 150 | `150` | 150 | 150 | pass |
| N013 | DEC 1459 | 494 | `494` | 494 | 494 | pass |
| N014 | DEC 1460 | 1,673 | `1,673` | 1,673 | 1,673 | pass |
| N015 | DEC 1460 | −30 | `-30` | 1 rows | 1 rows | pass |
| N016 | DEC 1463 | 2,167 | `2,167` | 2,167 | 2,167 | pass |
| N017 | DEC 1464 | ±0.5 | `tolerance = +/-0.5 log10` | found | found | pass |
| N018 | DEC 1464 | 89.8% | `89.8` | 89.8 | 89.8 | pass |
| N019 | DEC 1465 | 99.1% | `99.1` | 99.1 | 99.1 | pass |
| N020 | DEC 1465 | 1,673 | `1,673` | 1,673 | 1,673 | pass |
| N021 | DEC 1466 | 25.0% | `25.0` | 25.0 | 25.0 | pass |
| N022 | DEC 1466 | 58.0% | `58.0` | 58.0 | 58.0 | pass |
| N023 | DEC 1466 | 63.3% | `63.3` | 63.3 | 63.3 | pass |
| N024 | DEC 1466 | 79.3% | `79.3` | 79.3 | 79.3 | pass |
| N025 | DEC 1472 | 150 | `150` | 150 over 14 rows | 150 over 14 rows | pass |
| N026 | DEC 1472 | 90% | `90` | 140 rows | 140 rows | pass |
| N027 | DEC 1473 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N028 | DEC 1473 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N029 | DEC 1473 | seven | `7` | 7 | 7 | pass |
| N030 | DEC 1473 | 0.00 | `0.00` | 0.00 | 0.00 | pass |
| N031 | DEC 1473 | 0.00 pp | `0.00` | 0.00 | 0.00 | pass |
| N032 | DEC 1473 | 0.00 | `0.00` | 0.00 | 0.00 | pass |
| N033 | DEC 1473 | 0.00 pp | `0.00` | 0.00 | 0.00 | pass |
| N034 | DEC 1475 | 0.8 | `0.8` | 0.8 | 0.8 | pass |
| N035 | DEC 1475 | 2.0 | `2.0` | 2.0 | 2.0 | pass |
| N036 | DEC 1483 | 2,167 | `2,167` | 2,167 over 35 rows | 2,167 over 35 rows | pass |
| N037 | DEC 1483 | 0.8 | `0.8` | 0.8 | 0.8 | pass |
| N038 | DEC 1483 | 2.0 | `2.0` | 2.0 | 2.0 | pass |
| N039 | DEC 1484 | 0.8965 | `0.8965` | 0.8965 | 0.8965 | pass |
| N040 | DEC 1484 | 0.8597 | `0.8597` | 0.8597 | 0.8597 | pass |
| N041 | DEC 1484 | −0.031 | `-0.031` | -0.031 | -0.031 | pass |
| N042 | DEC 1484 | −0.034 | `-0.034` | -0.034 | -0.034 | pass |
| N043 | DEC 1484 | −0.028 | `-0.028` | -0.028 | -0.028 | pass |
| N044 | DEC 1484 | −1.00 | `-1.00` | -1.00 | -1.00 | pass |
| N045 | DEC 1484 | 0.8696 | `0.8696` | 0.8696 | 0.8696 | pass |
| N046 | DEC 1484 | 0.8043 | `0.8043` | 0.8043 | 0.8043 | pass |
| N047 | DEC 1484 | −0.056 | `-0.056` | -0.056 | -0.056 | pass |
| N048 | DEC 1484 | −0.066 | `-0.066` | -0.066 | -0.066 | pass |
| N049 | DEC 1484 | −0.046 | `-0.046` | -0.046 | -0.046 | pass |
| N050 | DEC 1484 | −1.00 | `-1.00` | -1.00 | -1.00 | pass |
| N051 | DEC 1484 | 0.8369 | `0.8369` | 0.8369 | 0.8369 | pass |
| N052 | DEC 1484 | 0.7933 | `0.7933` | 0.7933 | 0.7933 | pass |
| N053 | DEC 1484 | −0.037 | `-0.037` | -0.037 | -0.037 | pass |
| N054 | DEC 1484 | −1.00 | `-1.00` | -1.00 | -1.00 | pass |
| N055 | DEC 1484 | 0.9197 | `0.9197` | 0.9197 | 0.9197 | pass |
| N056 | DEC 1484 | 0.9368 | `0.9368` | 0.9368 | 0.9368 | pass |
| N057 | DEC 1484 | +1.00 | `+1.00` | +1.00 | +1.00 | pass |
| N058 | DEC 1489 | 494 | `494` | 494 over 7 rows | 494 over 7 rows | pass |
| N059 | DEC 1490 | 0.7335 | `0.7335` | 0.7557 | 0.7557 | **FAIL** |
| N060 | DEC 1490 | 0.5189 | `0.5189` | 0.5189 | 0.5189 | pass |
| N061 | DEC 1509 | 150 | `150` | 150 over 6 rows | 150 over 6 rows | pass |
| N062 | DEC 1510 | 3 | `3` | 3 over 6 rows | 3 over 6 rows | pass |
| N063 | DEC 1510 | 2,000 | `2,000` | 2,000 | 2,000 | pass |
| N064 | DEC 1511 | 0.467 | `0.467` | 0.467 | 0.467 | pass |
| N065 | DEC 1511 | 0.387 | `0.387` | 0.387 | 0.387 | pass |
| N066 | DEC 1511 | 0.544 | `0.544` | 0.544 | 0.544 | pass |
| N067 | DEC 1511 | 0.500 | `0.500` | 0.500 | 0.500 | pass |
| N068 | DEC 1511 | 0.420 | `0.420` | 0.420 | 0.420 | pass |
| N069 | DEC 1511 | 0.580 | `0.580` | 0.580 | 0.580 | pass |
| N070 | DEC 1511 | 0.200 | `0.200` | 0.200 | 0.200 | pass |
| N071 | DEC 1511 | 0.138 | `0.138` | 0.138 | 0.138 | pass |
| N072 | DEC 1511 | 0.262 | `0.262` | 0.262 | 0.262 | pass |
| N073 | DEC 1511 | 0.269 | `0.269` | 0.269 | 0.269 | pass |
| N074 | DEC 1511 | 0.200 | `0.200` | 0.200 | 0.200 | pass |
| N075 | DEC 1511 | 0.340 | `0.340` | 0.340 | 0.340 | pass |
| N076 | DEC 1511 | 0.967 | `0.967` | 0.967 | 0.967 | pass |
| N077 | DEC 1511 | 0.933 | `0.933` | 0.933 | 0.933 | pass |
| N078 | DEC 1511 | 0.993 | `0.993` | 0.993 | 0.993 | pass |
| N079 | DEC 1511 | 0.967 | `0.967` | 0.967 | 0.967 | pass |
| N080 | DEC 1511 | 0.933 | `0.933` | 0.933 | 0.933 | pass |
| N081 | DEC 1511 | 0.993 | `0.993` | 0.993 | 0.993 | pass |
| N082 | DEC 1521 | 0.000 | `0.000` | 0.000 over 168 rows | 0.000 over 168 rows | pass |
| N083 | DEC 1522 | 3 | `3` | 3 | 3 | pass |
| N084 | DEC 341 | 2,167 | `2,167` | 2,167 | 2,167 | pass |
| N085 | DEC 342 | 2,167 | `2,167` | 2,167 | 2,167 | pass |
| N086 | DEC 342 | 0% | `0` | 0 | 0 | pass |
| N087 | DEC 342 | 1.0 | `1.0` | 1.0 over 2 rows | 1.0 over 2 rows | pass |
| N088 | DEC 346 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N089 | DEC 346 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N090 | DEC 346 | seven | `7` | 7 | 7 | pass |
| N091 | DEC 6320 | 2,167 | `2,167` | 2,167 | 2,167 | pass |
| N092 | DEC 6322 | 0% | `0` | 0 | 0 | pass |
| N093 | DEC 6322 | 1.0 | `1.0` | 1.0 over 2 rows | 1.0 over 2 rows | pass |
| N094 | DEC 6324 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N095 | DEC 6324 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N096 | DEC 6324 | seven | `7` | 7 | 7 | pass |
| N097 | CAP 63 | 0.8 | `0.8` | 0.8 | 0.8 | pass |
| N098 | CAP 63 | 2 | `2` | 2 | 2 | pass |
| N099 | CAP 63 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N100 | CAP 63 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N101 | CAP 63 | seven | `7` | 7 | 7 | pass |
| N102 | CAP 63 | 43.4 | `43.4` | 43.4 | 43.4 | pass |
| N103 | CAP 63 | 23.6 | `23.6` | 23.6 | 23.6 | pass |
| N104 | CAP 63 | 5.5 | `5.5` | 5.5 | 5.5 | pass |
| N105 | CAP 63 | 0.8965 | `0.8965` | 0.8965 | 0.8965 | pass |
| N106 | CAP 63 | 0.8597 | `0.8597` | 0.8597 | 0.8597 | pass |
| N107 | CAP 63 | −0.031 | `-0.031` | -0.031 | -0.031 | pass |
| N108 | CAP 63 | −0.034 | `-0.034` | -0.034 | -0.034 | pass |
| N109 | CAP 63 | −0.028 | `-0.028` | -0.028 | -0.028 | pass |
| N110 | CAP 63 | −1.00 | `-1.00` | -1.00 | -1.00 | pass |
| N111 | CAP 63 | 0.8696 | `0.8696` | 0.8696 | 0.8696 | pass |
| N112 | CAP 63 | 0.8043 | `0.8043` | 0.8043 | 0.8043 | pass |
| N113 | CAP 63 | −0.056 | `-0.056` | -0.056 | -0.056 | pass |
| N114 | CAP 63 | −0.066 | `-0.066` | -0.066 | -0.066 | pass |
| N115 | CAP 63 | −0.046 | `-0.046` | -0.046 | -0.046 | pass |
| N116 | CAP 63 | −1.00 | `-1.00` | -1.00 | -1.00 | pass |
| N117 | CAP 63 | 0.8369 | `0.8369` | 0.8369 | 0.8369 | pass |
| N118 | CAP 63 | 0.7933 | `0.7933` | 0.7933 | 0.7933 | pass |
| N119 | CAP 63 | −0.037 | `-0.037` | -0.037 | -0.037 | pass |
| N120 | CAP 63 | −0.041 | `-0.041` | -0.041 | -0.041 | pass |
| N121 | CAP 63 | −0.033 | `-0.033` | -0.033 | -0.033 | pass |
| N122 | CAP 63 | −1.00 | `-1.00` | -1.00 | -1.00 | pass |
| N123 | CAP 63 | 0.9197 | `0.9197` | 0.9197 | 0.9197 | pass |
| N124 | CAP 63 | 0.9368 | `0.9368` | 0.9368 | 0.9368 | pass |
| N125 | CAP 63 | +0.013 | `+0.013` | +0.013 | +0.013 | pass |
| N126 | CAP 63 | +0.011 | `+0.011` | +0.011 | +0.011 | pass |
| N127 | CAP 63 | +0.015 | `+0.015` | +0.015 | +0.015 | pass |
| N128 | CAP 63 | +1.00 | `+1.00` | +1.00 | +1.00 | pass |
| N129 | CAP 63 | 3 | `3` | 3 | 3 | pass |
| N130 | CAP 71 | 2,167 | `2,167` | 2,167 | 2,167 | pass |
| N131 | CAP 71 | 0.924 | `0.924` | 0.924 | 0.924 | pass |
| N132 | CAP 71 | 0.892 | `0.892` | 0.892 | 0.892 | pass |
| N133 | CAP 71 | 0.857 | `0.857` | 0.857 | 0.857 | pass |
| N134 | CAP 71 | 150 | `150` | 150 | 150 | pass |
| N135 | CAP 71 | 0.467 | `0.467` | 0.467 | 0.467 | pass |
| N136 | CAP 71 | 0.387 | `0.387` | 0.387 | 0.387 | pass |
| N137 | CAP 71 | 0.544 | `0.544` | 0.544 | 0.544 | pass |
| N138 | CAP 71 | 0.500 | `0.500` | 0.500 | 0.500 | pass |
| N139 | CAP 71 | 0.420 | `0.420` | 0.420 | 0.420 | pass |
| N140 | CAP 71 | 0.580 | `0.580` | 0.580 | 0.580 | pass |
| N141 | CAP 71 | 0.200 | `0.200` | 0.200 | 0.200 | pass |
| N142 | CAP 71 | 0.138 | `0.138` | 0.138 | 0.138 | pass |
| N143 | CAP 71 | 0.262 | `0.262` | 0.262 | 0.262 | pass |
| N144 | CAP 71 | 0.269 | `0.269` | 0.269 | 0.269 | pass |
| N145 | CAP 71 | 0.200 | `0.200` | 0.200 | 0.200 | pass |
| N146 | CAP 71 | 0.340 | `0.340` | 0.340 | 0.340 | pass |
| N147 | CAP 71 | 0.967 | `0.967` | 0.967 | 0.967 | pass |
| N148 | CAP 71 | 0.933 | `0.933` | 0.933 | 0.933 | pass |
| N149 | CAP 71 | 0.993 | `0.993` | 0.993 | 0.993 | pass |
| N150 | CAP 71 | 3 | `3` | 3 | 3 | pass |
| N151 | RCL 94 | 0.8 | `0.8` | 0.8 | 0.8 | pass |
| N152 | RCL 94 | 2.0 | `2.0` | 2.0 | 2.0 | pass |
| N153 | RCL 94 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N154 | RCL 94 | 0.9667 | `0.9667` | 0.9667 over 7 rows | 0.9667 over 7 rows | pass |
| N155 | RCL 94 | seven | `7` | 7 | 7 | pass |
| N156 | RCL 94 | ±0.5 | `tolerance = +/-0.5 log10` | found | found | pass |
| N157 | RCL 94 | 2,167 | `2,167` | 2,167 | 2,167 | pass |
| N158 | RCL 94 | 79.3% | `79.3` | 79.3 | 79.3 | pass |
| N159 | RCL 229 | 150 | `150` | 150 over 6 rows | 150 over 6 rows | pass |
| N160 | RCL 318 | 150 | `150` | 150 over 6 rows | 150 over 6 rows | pass |

#### Reported, not part of pass or fail (run 1; run 2's tables are identical where check 2 passed)
- Items 1–4 of `9c9a3c3`: not held by any output of this run.
- **Item 6, "43.4"** (DEC 1476, 346; RCL 94), `median_width_mean` of E11/persistence at 90%, s = 1.0: direct/m7_all 43.4458; direct/m7_high_risk 43.4458; anchored/m7_all 43.4458; anchored/m7_high_risk 43.4458.
- **Item 7, GBM seed sd "0.001–0.003"** (DEC 1522), min and max of `coverage_sd`: all E10+E11 GBM rows 0.0000–0.0416; E10_naive_official/anchored/m7_all/0.8 0.0012–0.0082; E10_naive_official/anchored/m7_all/0.9 0.0058–0.0155; E10_naive_official/anchored/m7_all/0.95 0.0042–0.0162; E10_naive_official/anchored/m7_high_risk/0.8 0.0038–0.0115; E10_naive_official/anchored/m7_high_risk/0.9 0.0154–0.0234; E10_naive_official/anchored/m7_high_risk/0.95 0.0102–0.0214; E10_naive_official/direct/m7_all/0.8 0.0005–0.0029; E10_naive_official/direct/m7_all/0.9 0.0027–0.0037; E10_naive_official/direct/m7_all/0.95 0.0010–0.0040; E10_naive_official/direct/m7_high_risk/0.8 0.0067–0.0139; E10_naive_official/direct/m7_high_risk/0.9 0.0200–0.0416; E10_naive_official/direct/m7_high_risk/0.95 0.0168–0.0346; E11_weighted_rule/anchored/m7_all/0.8 0.0107–0.0203; E11_weighted_rule/anchored/m7_all/0.9 0.0031–0.0100; E11_weighted_rule/anchored/m7_all/0.95 0.0051–0.0126; E11_weighted_rule/anchored/m7_high_risk/0.8 0.0067–0.0176; E11_weighted_rule/anchored/m7_high_risk/0.9 0.0000–0.0077; E11_weighted_rule/anchored/m7_high_risk/0.95 0.0168–0.0278; E11_weighted_rule/direct/m7_all/0.8 0.0057–0.0078; E11_weighted_rule/direct/m7_all/0.9 0.0003–0.0030; E11_weighted_rule/direct/m7_all/0.95 0.0017–0.0026; E11_weighted_rule/direct/m7_high_risk/0.8 0.0133–0.0168; E11_weighted_rule/direct/m7_high_risk/0.9 0.0038–0.0204; E11_weighted_rule/direct/m7_high_risk/0.95 0.0102–0.0192.
- **Item 8, "ρ = −1.00"** (DEC 344, 6323; RCL 94), `spearman_rho` at 90%: E11_weighted_rule/gbm/direct/m7_all -1.0000; E11_weighted_rule/gbm/direct/m7_high_risk -0.9370; E11_weighted_rule/gbm/anchored/m7_all -1.0000; E11_weighted_rule/gbm/anchored/m7_high_risk -0.9910; E12_cqr_weighted_rule/gbm/direct/m7_all -1.0000; E12_cqr_weighted_rule/gbm/direct/m7_high_risk -0.5766; E12_cqr_weighted_rule/gbm/anchored/m7_all -1.0000; E12_cqr_weighted_rule/gbm/anchored/m7_high_risk -0.3706; E10_naive_official/gbm/direct/m7_all -1.0000; E10_naive_official/gbm/direct/m7_high_risk -0.9636; E10_naive_official/gbm/anchored/m7_all -1.0000; E10_naive_official/gbm/anchored/m7_high_risk -0.9643.
- **Item 9, the checklist's conditional coverage** (RCL 229, 318), coverage [bootstrap lo, hi], both arms: E11_weighted_rule/gbm/direct 0.5000 [0.4200, 0.5800]; E11_weighted_rule/gbm/anchored 0.4667 [0.3867, 0.5444]; E12_cqr_weighted_rule/gbm/direct 0.2689 [0.2000, 0.3401]; E12_cqr_weighted_rule/gbm/anchored 0.2000 [0.1378, 0.2623]; E11_weighted_rule/persistence/direct 0.9667 [0.9333, 0.9933]; E11_weighted_rule/persistence/anchored 0.9667 [0.9333, 0.9933].
- **Approximate figures beside table values:**
  - DEC 1494; 348; 6326, "≈ 0.47 (E11/GBM)": direct 0.5000; anchored 0.4667.
  - DEC 1495; 348; 6326, "≈ 0.20–0.27 (E12/GBM)": direct 0.2689; anchored 0.2000.
  - DEC 1495, "≈ 0.27–0.28 (E10/GBM)": direct 0.2800; anchored 0.2711.
  - DEC 1496; 348; 6327, "≈ 0.96 (persistence)": direct 0.9667; anchored 0.9667.
  - DEC 1501, "roughly half (learned models)": direct E11_weighted_rule 0.5000; direct E12_cqr_weighted_rule 0.2689; anchored E11_weighted_rule 0.4667; anchored E12_cqr_weighted_rule 0.2000.
  - DEC 1522, "~0.027 (CQR seed sd)": E12 coverage_sd min 0.0005; E12 coverage_sd max 0.0619.
- Check 5 stays excluded (median abs Δ ≤ 0.12, 95th percentile ≤ 1.9; 0.926, 0.896). The "95%" CI levels are listed, not compared.

**Hashes:** every table, figure, `04_labelnoise.html`, the regenerated sidecar and both cache files are in `reports/hashes/E14-C0-stage1.sha256.csv`. The regenerated sidecars are kept in `E:/EDI-1/regenerated_sidecars/`; the copies and SHA-256 manifests are in `E:/EDI-1/runs/e14_c0_run1/` and `e14_c0_run2/`.

**Not done:** H-b, Stage 2; any C3a label or coverage; opening `pcv_conventions.csv`; any change to code, tests, notebooks, config, YAMLs, the checker or the wrapper; any rerun; any branch, merge or tag; anything on `main`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — E14 re-run under C3a: Stage 1 recorded as NOT PASSED as pre-registered; going on to H-b as a stated deviation (decided after the result)

**Status:** Sidh's decisions, recorded by Claude Code on 2026-12-06 (system clock 04:08 IST). Insertion only. They refer to the Stage 1 results in `b5e8ac8`, the run 1 entry and line 1490 annotation in `2402fb4`, and the pre-registration in `ae2cb9a` §C, as amended in `c0f6549` and `9c9a3c3`.

**Decisions (Sidh, 2026-12-06):**
1. **Stage 1 is recorded as NOT PASSED as pre-registered.** Check 4 failed on one number, N059, in both runs (DECISIONS.md line 1490 at `aeea39d`: written 0.7335, observed 0.7557). The cause is the transcription error annotated in `2402fb4`. Checks 1, 2, 3 and 6 and item 5 passed in both runs.
2. **Decided after seeing the result, and labelled so:** the C0 reproduction is accepted as sufficient to go on to H-b and, later, Stage 2, **as a stated deviation from §C**. §C (line 6426): "No Stage 2 code is written before Stage 1 passes, unless Sidh says otherwise." §J (line 6618): "Stage 2 does not start unless Stage 1 passed, H-b's facts are recorded, ...". The failure stays visible and **is to be disclosed wherever Stage 2 is reported.**
3. The judgement that the queued file operations (`PendingFileRenameOperations`) before run 1 and run 2 were not a pending restart is accepted.
4. The run 2 search cache, `artifacts/search_cache/e6_gbm_00d1cb2ddd3bf10c_seed42.json` (SHA-256 `7569e7a4123f05c8090f8bdb7f4205e160b16435e671fb7b4e3d9211cca8f1a4`), is kept for Stage 2. The run 1 cache stays in `E:/EDI-1/runs/e14_c0_run1/` (SHA-256 `1a288bfc98d69eab757682ad3600e4f39b97ab1642198467633798a033fcefbd`).

**What follows:** a DRAFT pre-registration for H-b (§H, K9 of `ae2cb9a`) is written to `E:/EDI-1/scratch`, not committed. Nothing is run. H-b and Stage 2 each still need Sidh's authorisation, and Stage 2 still needs H-b's facts recorded first (§J of `ae2cb9a`).

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — PRE-REGISTRATION: H-b, independent M1 and M3 on C3a-assembled official-test target CDMs at s = 1 (E14 re-run under C3a)

**Status:** PRE-REGISTRATION, recorded by Claude Code on 2026-12-06 (system clock 04:30 IST) at Sidh's instruction, from the reviewed draft of the same day (SHA-256 `feca9adf…`) with Sidh's decisions written in. Insertion only. **Nothing in it has run; no H-b result exists.** No code existed when the decisions were made.
- Scope as fixed in §H (K9) of `ae2cb9a`; nothing fixed there is changed here.
- Every choice not fixed by a source was a numbered question in §M; Sidh's decisions are recorded below and marked in §M.
- Line numbers: DECISIONS.md at `7ae3628` (lines up to 6807 are the same at `ae2cb9a`). Code and YAML at tag `pcv-code-v3` (`9451035`) unless stated.

**Sidh's decisions (2026-12-06, made before any H-b result exists):**
1. Questions 1, 2, 3, 5, 6, 7, 8, 9, 10, 11 and 13: option (a).
2. Question 4: option (a), **plus one more stop condition:** any floor-stratum row where the engine, M1 or M3 value is above −30 and the engine differs from a valid M1 or M3 value by more than `max_abs_any` (0.1), whatever the stratum's classification. These are rows that could change an E14 label. This uses no new threshold.
3. Question 12: the linking check is added now, not later. Stage 2's unfloored C3a labels at s = 1 must equal H-b's engine values exactly, else stop. It is recorded as a separate amendment to `ae2cb9a`, decided before any H-b result.

#### A. Scope, as fixed (not changed here)
DECISIONS.md lines 6537–6541, §H of `ae2cb9a` (K9):
- "**Chosen: H-b**, over all 2,167 official-test target CDMs at s = 1 on C3a-assembled rows, M1 and M3, under item 9's agreement rule (≥ 95% within tau_s, none beyond 0.1, median ≤ 0.005)."
- "It gets its own pre-registration before any code, and its own authorisation."
- "**Stage 2 is not authorised until its facts are recorded.**"
- "On any disagreement or engine error: stop, and Sidh decides."
- "**Disclosed:** it does not validate the rotation, which is shared code (`apply_convention`), and s other than 1 stays outside it."
- Line 6608 (§J): "| H-b | its own estimate | its own stop limit, in its own pre-registration |".

Following from this: M2 is not part of H-b; the E3 training-pool set is not part of H-b; s = 1 only.

#### B. What is already known before H-b, and what is not blind
- **C0, sampled rows** (compare step, lines 5568–5577): every stratum "agree", except the official floor stratum, "not informative" (8 of 30 events lack an M3 value; `agree_m1` False, max |d| 0.1152).
- **Stage 0** (`d6a22bd`): C3a is defined on all 2,167 rows (0 undefined by criteria 1–5); no rotated correlation with abs value > 1; no `target_log_risk` > 0.
- **C3a labels at s = 1 for the 270 official sampled rows exist** in `pcv_conventions.csv` (line 6342). H-b does not open that file; the K7 cross-check stays in Stage 2 (lines 6485 and 6630).
- **Disclosed in advance:** H-b's engine values on C3a rows at s = 1 are, row for row, the unfloored direct-arm C3a labels at s = 1 that Stage 2 will compute.
  - `rescale.py` builds `y_direct` as `np.maximum(unfloored, floor_sentinel)` from `recompute_pc_for_row(row, ..., covariance_scale=s)` at 200 × 360.
  - H-b's `engine_eval` calls the same function at the same grid (runner lines 430–440).
  - Line 6348 lists "any C3a label at s = 1 for the 1,897 official-test target CDMs outside the sample" as not computed by anyone. **H-b computes them.** No coverage is computed, and §M question 11 (option (a), decided) fixes what H-b may report about them.

#### C. Rows, loader, transform, methods
- **Rows:** every row of `data.official_test_target_cdms(cfg)` (`data.py` line 244): "The target-defining CDM of every official-test event, one row per event." E14 reads the same frame (`labelnoise_runner.py` line 321). The run asserts 2,167 rows and 2,167 distinct `event_uid`, as Stage 0 did.
- **Row index:** the loader's row position (0 to 2,166), recorded per row. It is used only for seeds (§J; question 6).
- **C3a transform:** the tag's `apply_convention(row, "C3a", mu_km3_s2=mu)` (runner lines 372–393), **imported and called, not rewritten**. It uses `c3a_source_rotation` (lines 331–351).
  - mu = 398600.4418 from the YAML (`constants.mu_earth_km3_s2`, line 95).
  - The returned covariance scale is asserted to be 1.0.
  - Only the six `c_*` covariance fields may differ from the input row; this is asserted.
- **Engine:** `engine_eval(new_row, n_radial=200, n_angular=360)` (runner lines 430–440; YAML lines 29–30), covariance scale 1. "errors are captured per event, never raised" (line 431).
- **Refined engine, for e_s:** the same at `refined_factor` 2, 400 × 720 (YAML line 31).
- **Independent assembly:** `pc_independent.geometry_from_row(new_row)` (lines 117–126): "Convention C0, assembled independently of the engine: covariances summed, HBR = mean span". On a C3a row it sums the target covariance and the **already-rotated** chaser covariance; this is what "C3a-assembled" means here.
- **M1:** `log10_pc_m1(g, epsrel=1e-10, limit=500, peak_grid_points=2001)` (lines 173–198; YAML lines 55–64). Non-convergence "is an EVENT-LEVEL FAILURE of M1 for that event" (YAML lines 58–59).
- **M3:** `log10_pc_m3(g, seed=..., n_samples=1000000, n_escalated=10000000, rel_se_target=0.005, chunk=1000000)` (lines 247–257; YAML lines 66–77). An event still above target at 1e7 is "not informative" for M3 (YAML lines 68–70).
- **Not used:** M2; `pcv_conventions.csv`; the reported label (except for the strata, §D); `max_risk_*`.
- **Parameters:** read from `config/experiments/pc_validation.yaml` **at the tag, unchanged** (canonical SHA-256 `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`; question 8).

#### D. Strata
- The five published bands of the reported label `target_log_risk`, by the tag's `assign_strata` (runner lines 173–186) with `pc_spike.risk_strata_edges` [−30, −15, −10, −6, 0] (`config/default.yaml` line 233).
- Sizes (YAML line 17, confirmed by Stage 0, `d6a22bd`): floor (== −30) 1,673; (−30, −15] 108; (−15, −10] 138; (−10, −6] 98; (−6, 0] 150.
- Stratifying by the reported label, not by the C3a engine value, keeps the strata of the C0 comparison and E14's populations (question 1).

#### E. e_s and tau_s for C3a rows
- **Definition, as fixed** (lines 3489–3491): "`recompute_pc_for_row` and `log10_pc_unfloored` are run at the configured grid of 200 × 360 and at 2× (400 × 720). For each stratum, e_s is the 95th percentile of |Δlog10|."
- Line 3496: "**Per stratum:** τ_s = max(0.01, 3·e_s) log10." YAML lines 37–38: `tau_floor: 0.01`, `tau_mult: 3.0`.
- **Code:** `self_convergence_e_s` (runner lines 212–218), "over pairs where both are finite"; `tau_s` (lines 221–222).
- **For H-b (question 2, option (a), decided):** e_s is recomputed per stratum from the engine at 1× and 2× on **the C3a rows themselves, all rows of the stratum**. The C0 values (lines 5344–5348, from 30 or 150 sampled C0 rows) are reported beside them, not used.
- The count of non-finite pairs per stratum is reported, as in the C0 table (line 5342).

#### F. Gate: M1 against M3
- Line 3492: "**M1 vs M3 gate.** The median |Δlog10| must be ≤ 0.005, else **outcome b′**." YAML lines 33–34; `m1_m3_gate` (runner lines 225–232), over events where both are valid.
- **H-b:** one set, the 2,167 C3a rows. Outcome b′ is a stop (§I).

#### G. Agreement rule (item 9, as fixed)
- Lines 3497–3502: "**"Agree"** means all three hold: ≥ 95% of the stratum's events lie within τ_s; no event lies beyond 0.1; the median |Δ| is ≤ 0.005." "**Every** out-of-tolerance event is listed." "**The floor stratum is judged on unfloored values.**"
- Line 4212, item 9 amended: "engine evaluation errors **count as disagreements**; agreement **requires both M1 and M3**".
- YAML lines 44–53: `require_both_m1_m3: true`; `engine_errors_count_as_disagreement: true`; `missing_independent_value_policy: exclude`; `list_excluded_events_per_stratum: true`; `not_informative_if_frac_missing_above: 0.10`. Set by Sidh on 2026-10-25 "before any real-data run" (lines 4427–4434).
- **Code:** `classify_stratum` (runner lines 261–300), applied unchanged to d = engine (unfloored) − method, per stratum, with that stratum's tau_s.
  - A stratum is "not informative" if more than 10% of its events lack an M1 or an M3 value. Otherwise it is "agree" (both methods) or "disagree".
  - Engine values: unfloored (`engine_log10` = `log10_pc_unfloored`, runner line 547).
- **Outputs per stratum,** as the C0 compare step: counts, missing counts, fractions within tau_s, medians, maxima, `agree_m1`, `agree_m3`, classification, the out-of-tolerance list, the excluded list.

#### H. The floor stratum
- **Facts:**
  - The floor holds 1,673 of the 2,167 rows (77.2%).
  - In the C0 comparison on 30 sampled floor rows it was "not informative": 8 / 30 = 0.2667 > 0.10 lacked an M3 value (line 5585). `agree_m1` was False, because one event, `test_858`, had |engine − M1| = 0.1152 > 0.1 (lines 5586–5596).
  - Floor e_s was 4.710e-2, so tau_s was 0.1413 (line 5344), against 0.01 in every other official stratum.
  - M1 values in the floor reach far below double precision, e.g. "M1 −2426.749" (line 5667); 22 of the 30 sampled floor events had M1 below about −323.3 (lines 5654 and 5666).
  - M3 escalated for 12 of the 30 (line 5364). At 1e7 the relative SE of the 8 non-informative events ranged 0.005119 to 0.023067 (line 5452).
- **What the floor means for E14:** E14's direct label is `max(unfloored, −30)` (`rescale.py`, `y_direct`). The anchored arm is undefined where the reported label is at the sentinel (`anchored_defined = np.isfinite(anchor) & (y_reported > floor_sentinel)`). A disagreement between unfloored values that both lie below −30 cannot change an E14 label.
- **Rule (question 3, option (a), decided):** the floor stratum is classified by item 9 exactly as above, on unfloored values (line 3502), including the 10% "not informative" rule. This follows the C0 precedent: "**The official floor stratum will be classified by the rule exactly as the compare step computes it.** That classification is not a new decision." (`b3aef60`, line 5413).
- **Reported beside it, descriptive only, not part of any classification:**
  - the number of floor rows where the engine or a valid M1 or M3 value lies above −30;
  - among those, the number where |d| > tau_s or > 0.1.
- These are the rows where a floor disagreement could reach an E14 direct label.
- **Decision 2:** any such floor row where the engine differs from a valid M1 or M3 value by more than 0.1 is a stop (§I), whatever the stratum's classification.

#### I. Stop rules
- K9 (line 6540): "On any disagreement or engine error: stop, and Sidh decides."
- **Decided (question 4, option (a), plus decision 2):** H-b's outcome is "stop" if any of these holds:
  - any engine evaluation error, at 1× or 2×, on any row;
  - gate outcome b′;
  - any stratum classified "disagree";
  - any floor-stratum row where the engine, M1 or M3 value is above −30 and the engine differs from a valid M1 or M3 value by more than `max_abs_any` (0.1), whatever the stratum's classification (decision 2).
- A stratum classed "not informative" is reported with its denominators. It is not by itself a stop: the C0 precedent above was not a stop. Question 4 lists the stricter options, including whether `agree_m1` or `agree_m3` False inside a "not informative" stratum is a stop.
- **When (question 5, option (a), decided):** the run evaluates all 2,167 rows to completion and classifies, so that the facts are complete. "Stop" means nothing further runs (no second run, no Stage 2), a facts-only entry is written, and Sidh decides.
- An exception raised by the run itself (not an engine evaluation error, which is captured per event) ends the run at once. Its facts are recorded.
- **Also stops:** the stop limit (§K), commit headroom below 6 GB on the 5-second sampler, any `.write_lock` conflict, a failed guard.
- No retry. No threshold or rule changes after any output exists.

#### J. Code plan, tests, tag, seeds, outputs, hashes (nothing is written in this step)
- **Branch and tag (question 7, option (a), decided):**
  - the branch `e14-c3a` that §I of `ae2cb9a` already plans, from tag `pcv-code-v3`;
  - merge `phase5/e15-decision-cost` once it holds the committed H-b pre-registration, so that it is an ancestor of HEAD (precedent `718bc7c`, line 6551);
  - annotated tag `e14c3a-hb-v1` where the full suite passes;
  - Stage 2's `e14c3a-code-v1` (line 6586) comes later on the same branch;
  - nothing touches `main`.
- **New module** `src/kelvins_conformal/models/pcv_c3a_hb.py`. It **imports, not copies**, from `pc_validation_runner`: `apply_convention`, `engine_eval`, `self_convergence_e_s`, `tau_s`, `m1_m3_gate`, `classify_stratum`, `assign_strata`, `load_pcv_config`, `canonical_sha256`, `_resolve_commit`, `_is_ancestor`. From `pc_independent`: `geometry_from_row`, `log10_pc_m1`, `log10_pc_m3`. From `data`: `official_test_target_cdms`.
  - **Steps:**
    1. `engine`: C3a transform; engine at 1× and 2× for all rows; per-stratum e_s, tau_s.
    2. `independent`: M1 and M3 for all rows.
    3. `compare`: gate, per-stratum classification, out-of-tolerance and excluded lists, the floor descriptive counts (§H), the H-b outcome flag (§I).
  - **CLI:** `kc pc-validate-c3a <step> --prereg-commit <sha>`.
- **Guard:**
  - `--prereg-commit` required; it resolves to an ancestor of HEAD;
  - DECISIONS.md at that commit holds the H-b pre-registration heading as a heading line, not a mention;
  - the validation YAML's canonical SHA-256 equals `7c59124f…`.
  - Same design as §I (line 6568); it reuses `_resolve_commit`, `_is_ancestor`, `canonical_sha256`. `verify_prereg` itself is not reused: it requires the Pc-validation headings.
- **Unchanged, asserted by a test against the tag's blob hashes:** `pc_foster.py`, `pc_independent.py`, `pc_validation_runner.py`, `rescale.py`, `data.py`, `config/experiments/pc_validation.yaml`, `config/default.yaml`.
- **Seeds (question 6, option (a), decided):** M3 seed = `seed` + `m3.seed_offset` + row index = 42 + 0 + loader position. This is the YAML rule (lines 76–77), with the loader position in place of the sample index. M3 is the only stochastic part; each row's seed is recorded.
- **Tests, written first and committed failing; then the code:**
  1. The imported functions are the runner's and `pc_independent`'s objects (identity), not copies.
  2. On a synthetic row with an offset chaser, the C3a row differs from the input in exactly the six `c_*` fields, and the scale is 1.0.
  3. `geometry_from_row` on the C3a row differs from that on the C0 row (an offset chaser), and equals a hand assembly of C_target + R·C_chaser·Rᵀ on that row.
  4. On synthetic rows, the module's engine value equals `engine_eval(apply_convention(row, "C3a")[0])` exactly.
  5. Seeds: 42 + position, recorded per row.
  6. The outcome flag: an engine error at 1× or 2× gives "stop"; gate b′ gives "stop"; a "disagree" stratum gives "stop"; a "not informative" stratum alone does not (question 4, option (a)).
  7. The floor descriptive counts on a synthetic set with values on both sides of −30.
  8. The guard refuses: no commit, a non-ancestor, a missing heading, a mention instead of a heading, a changed YAML.
  9. The unchanged-files assertion.
  10. Output paths: `pcvc3a_*` tables only, written atomically. The module never opens `pcv_conventions.csv`; a test asserts the file name does not occur in the module.
  11. Decision 2: on a synthetic floor set, a row with an engine, M1 or M3 value above −30 and |engine − valid M1 or M3| > 0.1 gives "stop" even when the stratum is "not informative" or "agree"; the same difference with all three values at or below −30 does not; an invalid M1 or M3 value is not compared.
- **One mutation:** replace `"C3a"` with `"C0"` in the transform call. Tests 2, 3 and 4 must fail. Then the file is restored byte for byte.
- **Outputs (question 9, option (a), decided):** `reports/tables/` (gitignored), as the Pc-validation steps did:
  - `pcvc3a_engine.csv`, `pcvc3a_self_convergence.csv`, `pcvc3a_independent.csv`, `pcvc3a_gate.csv`, `pcvc3a_agreement.csv`, `pcvc3a_out_of_tolerance.csv`, `pcvc3a_excluded.csv`, `pcvc3a_floor_descriptive.csv`;
  - one provenance JSON per step (commit, prereg commit, YAML SHA-256, base config hash, input file SHA-256, `sys.version`).
- **Determinism (question 10, option (a), decided):** a second run at the same commit into a separate folder. All CSV tables byte-identical across the two, as for the Pc-validation stages (line 5375).
- **Hashes:** `reports/hashes/PCVC3A-hb.sha256.csv`, columns as `PCV-stage4.sha256.csv`, with `identical_across_two_runs`.
- **Input check before the run:** the 6 `data_raw` files and `events.parquet` against `reports/hashes`, as for Stage 0 and Stage 1.
- **Environment:** `E:/EDI-1/venv-py31311` (CPython `3.13.11 (tags/v3.13.11:6278944, Dec  5 2025, 16:26:58) [MSC v.1944 64 bit (AMD64)]`); every command sources `E:/EDI-1/env.sh`; `PYTHONDONTWRITEBYTECODE=1`; detached start, as for Stage 1.

#### K. Runtime and stop limit
- **Source:** `E:/EDI-1/scratch/pcv_timing.json` (SHA-256 `22d792cda5472513614cbe0b2c3e607bf074064bb618b3b5b8f2a912bdfbf7b1`, measured 2026-10-25 on Python 3.13.11):
  - engine 1× median 3.08 ms, max 5.88 ms;
  - engine 2× median 20.5 ms, max 37.9 ms;
  - M1 median 2.23 ms, bound 13.0 ms;
  - M3 0.0787 s at 1e6 and 0.7827 s at 1e7.

| Part, 2,167 rows | Typical | Upper |
|---|---|---|
| engine 1× | 6.7 s | 12.8 s |
| engine 2× | 44.4 s | 82.2 s |
| M1 | 4.8 s | 28.3 s (bound) |
| M3 | 170.5 s (no escalation) | 1,866.6 s (every row escalates: 2,167 × (0.0787 + 0.7827) s) |
| load, transform, classify | about 60 s | about 60 s |
| **Total, one run** | **about 4.8 min** | **about 34.2 min (2,049.8 s)** |

- The upper figure matches §H's "M3 about 3 min, up to about 31 min if every row escalates" (line 6543).
- **Stop limit:** 2× the upper estimate, as in line 5331 ("a step over 2x that upper bound"): **4,099.6 s (68.3 min) per run.**
- Commit headroom ≥ 6 GB before each run; the 5-second sampler for the whole run, logging to `E:/EDI-1/logs/pcvc3a_hb_run<n>_commit.log`. Any sample below 6 GB stops the run.

#### L. What H-b cannot show
- **It does not validate the rotation.** `apply_convention` and `c3a_source_rotation` are shared: the engine and M1/M3 both receive the same rotated `c_*` fields. The rotation is covered only by the tag's tests, e.g. `test_c3a_source_formulation_is_exact_for_circular_orbits_1_km_apart` (`tests/test_pc_validation_c3_geometry.py` line 152).
- **It does not show that C3a is the right convention.** That rests on the ESA Space Debris Office, personal communication, 26 October 2026, and the amendments of 2026-10-26 and 2026-10-27 (lines 4705, 4808).
- **It does not cover s ≠ 1**, where Stage 2 also evaluates the engine.
- **It shares the model with the engine:** both sides use the 2D short-encounter Gaussian-over-disk formulation, the same row fields, and the summed covariance with HBR = mean span ("It implements the **same conventions** as the engine", line 3464 onwards, quoted at line 6527). It tests the integration and the code on C3a inputs, not the physics.
- **It runs no M2.**
- **It cannot be blind:**
  - the C0 comparison on the sampled rows is public (lines 5568–5577);
  - C3a labels at s = 1 exist for the 270 official sampled rows (line 6342);
  - H-b itself computes the direct-arm C3a labels at s = 1 for every row before Stage 2 (§B).
- **It probably cannot classify the floor stratum.** On C0 it was "not informative" for lack of M3 values (§H); with 1,673 rows the same rule applies, and a "not informative" floor is not an agreement.
- It says nothing about coverage, about E3, E14, Gate 3 or Contribution 2, or about Stage 1, which is recorded as not passed (`7ae3628`).

#### M. Questions put to Sidh, and the decisions recorded
1. **Strata.** (a) The five published bands of the reported label, as in the C0 comparison and E14 (**chosen**). (b) Bands of the C3a engine value. (c) No strata, one pooled classification.
2. **e_s and tau_s for C3a rows.**
   - (a) **Chosen:** recompute e_s per stratum from the engine at 1× and 2× on all C3a rows of the stratum; tau_s = max(0.01, 3·e_s); the C0 sample values reported beside them.
   - (b) Reuse the C0 sample's tau_s (lines 5344–5348).
   - (c) The larger of (a) and (b) per stratum.
3. **Floor stratum.**
   - (a) **Chosen:** classified by item 9 unchanged, on unfloored values, including the 10% "not informative" rule, as in the C0 precedent (line 5413); plus the descriptive counts of §H (rows above −30), reported only.
   - (b) As (a), but the floor's classification is reported only and does not enter the stop rule.
   - (c) Judge the floor on floored values. This would contradict line 3502 ("judged on unfloored values"), so it needs an amendment to item 9 and is **not recommended**.
4. **What stops H-b.**
   - (a) **Chosen, plus decision 2:** any engine error (1× or 2×), gate b′, or any stratum "disagree"; "not informative" alone does not stop. Decision 2 adds: any floor row with an engine, M1 or M3 value above −30 and |engine − valid M1 or M3| > 0.1.
   - (b) As (a), plus any "not informative" stratum.
   - (c) As (b), plus `agree_m1` or `agree_m3` False in any stratum, whatever its classification (in C0 this would have stopped on the floor's `agree_m1` False).
   - (d) Engine errors at 1× only (the 2× run feeds only e_s).
5. **When to stop.** (a) **Chosen:** evaluate all rows, classify, then stop the progression; facts-only entry. (b) Abort the run at the first engine error.
6. **M3 seeds.**
   - (a) **Chosen:** 42 + loader position (0 to 2,166).
   - (b) 42 + position after sorting by `event_uid`.
   - (c) A new offset (for example `m3.seed_offset` + 2,000,000) so that no H-b seed equals a seed of the C0 sample. That requires a new constant, since the YAML is not changed.
7. **Branch and tag.**
   - (a) **Chosen:** branch `e14-c3a` (planned in §I) with the H-b module first; tag `e14c3a-hb-v1`.
   - (b) A new step inside `pc_validation_runner.py` on `pc-validation`, tag `pcv-code-v4`. This changes a file that Stage 2's unchanged-files test lists, so it is **not recommended**.
8. **Parameters.**
   - (a) **Chosen:** the pre-registered YAML at the tag, unchanged (`7c59124f…`); the H-b scope (rows, s = 1, M1 and M3) fixed in code and in this entry.
   - (b) A new YAML for H-b that copies the needed keys.
9. **Output location.** (a) **Chosen:** `reports/tables/pcvc3a_*` (gitignored), as the Pc-validation steps did. (b) An `--out-dir` outside the repository, as K5 does for Stage 2.
10. **Determinism check.** (a) **Chosen:** a second run into a separate folder, all CSV tables byte-identical. (b) One run only.
11. **What the H-b results entry may report about the C3a values themselves.**
    - (a) **Chosen:** agreement statistics, out-of-tolerance, excluded and error lists, the floor descriptive counts, and hashes; no comparison of the C3a engine values with the reported labels and no within-0.5 figure; the per-event table is hashed, not summarised.
    - (b) Also per-stratum medians of the C3a engine values.
    - (c) No restriction.
12. **A later check linking H-b to Stage 2.** Stage 2's unfloored C3a labels at s = 1 should equal H-b's engine values exactly. This would add a check to §E or §I of `ae2cb9a`, which this draft does not change.
    - (a) Not chosen: propose it as a separate amendment after H-b's facts are recorded.
    - (b) Not chosen: do not add it.
    - **Chosen (decision 3):** added now, before any H-b result, as a separate amendment to `ae2cb9a` recorded with this entry.
13. **Stop limit.** (a) **Chosen:** 2× the upper estimate, 4,099.6 s (68.3 min) per run. (b) A different multiple.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — AMENDMENT to the E14 re-run pre-registration (ae2cb9a): Stage 2's C3a labels at s = 1 must equal H-b's engine values

**Status:** decided by Sidh on 2026-12-06 **before any H-b result exists** (decision 3 of the H-b pre-registration recorded immediately above). Recorded by Claude Code; insertion only. It adds one check to Stage 2 of `ae2cb9a` (§D, §E, §I). Nothing else in `ae2cb9a` changes.

**The check.**
- For each of the 2,167 official-test target CDMs, Stage 2's unfloored C3a label at s = 1 (`log10_pc_unfloored` from `rescale.regenerate_labels` on the C3a frame) must equal H-b's engine value (`engine_log10` in H-b's `pcvc3a_engine.csv`, run 1, the file hashed in H-b's hash record) **exactly**.
- Rows are matched on `event_uid`; both sets must hold the same 2,167 `event_uid`.
- Equality is float equality of the parsed values (`float_precision="round_trip"`). Equal infinities count as equal. A NaN on either side is a mismatch.
- **Any mismatch, or a missing row on either side: stop**, before any C3a coverage is computed. Facts only; Sidh decides.

**Why both should be equal.** Both call `pc_foster.recompute_pc_for_row` on the row from the tag's `apply_convention(row, "C3a", mu_km3_s2=398600.4418)`, at 200 × 360 and covariance scale 1. H-b uses `engine_eval` (runner lines 430–440); Stage 2 uses `rescale.regenerate_labels` (lines 117–120). Unequal values would mean the two paths do not evaluate the same thing.

**Where it runs.** In Stage 2's order of work (`ae2cb9a` §D):
- immediately after the C3a labels exist, beside the K7 cross-check, and before any C3a coverage is computed;
- it is part of the in-process checks of §E, so a mismatch writes no `e14c3a_*` coverage table.

**Code and test (for Stage 2's code round, under §I of `ae2cb9a`):**
- the Stage 2 runner reads H-b's `pcvc3a_engine.csv` from a path given on the command line and checks its SHA-256 against H-b's hash record before use;
- one more test: on a synthetic set, an exact match passes; one differing value, a NaN, or a missing `event_uid` stops before any coverage is computed.

**Not changed:** the K7 cross-check, every other check of §E, the F rules, §J's stop limits and order, and H-b itself.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — H-b authorised on e14c3a-hb-v1; the linking-check placement accepted

**Status:** Sidh's decisions, recorded by Claude Code on 2026-12-06 (system clock 05:00 IST) before H-b runs. Insertion only. They refer to the H-b pre-registration (`5be8c03`), the Stage 2 linking amendment (`77ace8b`) and the tag `e14c3a-hb-v1` (`dae94a7`; full suite 520 passed, 1 skipped; the mutation failed tests 2, 3 and 4).

**Decisions (Sidh, 2026-12-06):**
1. The placement of the linking check and the file handling chosen in `77ace8b` are accepted:
   - the check runs beside K7, before any C3a coverage;
   - Stage 2 reads H-b's run 1 `pcvc3a_engine.csv` and checks its SHA-256 against H-b's hash record first.
2. **H-b is authorised on `e14c3a-hb-v1`:** `kc pc-validate-c3a` `engine`, `independent`, `compare` with `--prereg-commit 5be8c03`, detached at the tag.
   - **Run 1** first.
   - **Run 2**, into a separate folder, only if run 1 exits 0 and its H-b outcome is "no stop".
   - The separate folder is reached through a scratch copy of `config/default.yaml` that differs only in `paths.tables_dir` (precedent: the Pc-validation reruns, line 5374).

**As pre-registered (§I to §K of `5be8c03`):**
- **Gates before each run:** tree clean at the tag; input hashes match; no other kc, papermill or pytest process; commit headroom at least 6 GB; AC sleep and hibernate never or at least 3 hours; no pending restart.
- **During each run:** the 5-second sampler; a stop limit of 4,099.6 s per run.
- **Stop rule:** if the outcome is "stop", or anything fails or is interrupted, nothing further runs, a facts-only entry is written, and Sidh decides.
- No retry.
- **Reporting:** what question 11 option (a) allows, and no comparison of C3a values with reported labels.

**Not authorised:** Stage 2; `kc labelnoise`; any C3a coverage; opening `pcv_conventions.csv`; changes to repository code, tests, notebooks, config or YAMLs; any change of threshold or rule; new branches, merges or tags; deleting `artifacts/search_cache`; anything touching `main` or `pc-validation`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — RESULTS: H-b run 1 refused by its guard before any computation (facts only); run 2 not started

**Status:** facts only, recorded by Claude Code on 2026-12-06 (system clock 05:03 IST). Insertion only. H-b as pre-registered in `5be8c03` and authorised in `f20ae10`. Under the stop rule, **nothing further ran and Sidh decides.** No Pc engine, M1 or M3 value was computed; no `pcvc3a_*` table exists.

**What ran.**
- **Launch:** the scratch orchestrator `hb_orchestrator.py`, started detached at 05:02:14 IST through `hb_launch.ps1`, ran the wrapper `hb_wrapper.py run 1`.
- **Gates before the run, all passed:**
  - HEAD `dae94a7` (`e14c3a-hb-v1`), tree clean;
  - the 6 `data_raw` files and `events.parquet` matching `reports/hashes`;
  - no kc, papermill, pytest or kernel process;
  - commit headroom 20.20 GB;
  - `PYTHONDONTWRITEBYTECODE=1`;
  - no `pcvc3a_*` file in `reports/tables/`;
  - AC sleep and hibernate never (`0x00000000`), on AC power;
  - no Windows Update or servicing restart flag. `PendingFileRenameOperations` held the same 13 delayed deletes accepted in `7ae3628` (decision 3).
- **Stop paths of the wrapper,** tested beforehand on a dummy process tree in the detached context, both passed:
  - the overall stop limit stopped the second of three steps and ended its tree;
  - a headroom threshold above any sample stopped the second step and ended its tree.
- **Step 1, `kc pc-validate-c3a engine --prereg-commit 5be8c03`:** started 05:02:19, ended 05:02:29 IST (10.0 s), **exit code 3**. 3 sampler samples; lowest headroom 19.41 GB.
- Steps `independent` and `compare` did not start. The orchestrator stopped at 05:02:41 IST: "run 1 exit 1, outcome None; run 2 does not start."
- After the run: HEAD unchanged, `git status --porcelain` empty. The listings of the repository outside `.git` before and after (37,082 files) are identical.

**The refusal** (`E:/EDI-1/logs/pcvc3a_hb_run1_engine.log`, SHA-256 `8ce68dad001e7e80991071a57876d617a3949b2aa8e380e5e089f944f8806ea2`), verbatim:
"[pc-validate-c3a] refused: validation YAML sha256 in use 7c59124f9934cb89..., at 5be8c036a905 cff62633969105db...; pre-registered 7c59124f9934cb89..."

**Cause, as facts.**
- `verify_hb_prereg` in `pcv_c3a_hb.py` at `dae94a7` requires the canonical SHA-256 of `config/experiments/pc_validation.yaml` **at the `--prereg-commit`** to equal the pre-registered `7c59124f…`, as well as the YAML in use.
- §J of the H-b pre-registration names the second condition only: "the validation YAML's canonical SHA-256 equals `7c59124f…`". The CLI help and docstring written with the code state the first as well.
- Canonical SHA-256 of `config/experiments/pc_validation.yaml`:
  - at `5be8c03`, `77ace8b` and `f20ae10` (all `phase5`): `cff62633969105dbee01e9e2b800dc2d5b77161dd38db25d3995372e009d77a1`. The file was last changed on `phase5` in `d181408` (2026-10-24);
  - at `9451035` (`pcv-code-v3`), `bde9697` (the merge on `e14-c3a`) and `dae94a7` (`e14c3a-hb-v1`): `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`.
- **No `phase5` commit can pass this guard.** The command written down with the code used `--prereg-commit 5be8c03` without that check. The tests did not catch it: their throwaway repositories commit the same YAML on both sides.
- `verify_hb_prereg("bde9697")`, run in-process at `dae94a7` after the refusal (git reads only; no data, no step), **passes**. `bde9697` holds the H-b heading line and the tag's YAML, and is an ancestor of HEAD.

**Files.** `E:/EDI-1/runs/pcvc3a_hb_run1/wrapper_status.json` (SHA-256 `1847f08ef70cfad0e289b217f69d93e1131ea21a8718edc5c516013f164ee294`); sampler log `E:/EDI-1/logs/pcvc3a_hb_run1_commit.log` (`bf5ba0d8f56ab7999264fc8e90f54ddfa5129980017b6631a5956b7d549f581b`).
- Scratch scripts, SHA-256: `hb_wrapper.py` `c9db3c1ec8b6c0e4b5eb4db9988696559110d8cc04c17510c803efa3e5ef234e`; `hb_orchestrator.py` `2d5d7fb28ca49a9dddb3827fd0c346d27020d62ee24f8279af94581a738dab99`; `hb_launch.ps1` `0a0e24ea20d9b16085588b135ec25d5676c55c0fd7ecd633cfbfacb5848b634e`; `hb_run2_config.yaml` `2f1ffa44c0f5e807076415357726f0a05e624d1ff156952c4c4370f05133abe5`, which differs from `config/default.yaml` at the tag only in `paths.tables_dir`.
- No hash record under `reports/hashes` is written: there is no output to hash.

**Not done:** run 2; any rerun or retry, including with another `--prereg-commit`; any code, test, config or YAML change; Stage 2; any C3a coverage; opening `pcv_conventions.csv`; any branch, merge or tag; anything on `main` or `pc-validation`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — H-b rerun authorised with --prereg-commit bde9697 (decided before any H-b result)

**Status:** Sidh's decisions, recorded by Claude Code on 2026-12-06 (system clock 05:05 IST). Insertion only. **No H-b value exists:** the only attempt so far was refused by the guard before any computation (`68c4816`).

**Verified read-only before this entry:**

| | `5be8c03` | `bde9697` |
|---|---|---|
| canonical SHA-256 of `config/experiments/pc_validation.yaml` | `cff62633969105dbee01e9e2b800dc2d5b77161dd38db25d3995372e009d77a1` | `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72` (pre-registered) |
| the H-b pre-registration heading as a heading line | yes | yes |
| the linking-amendment heading as a heading line | no | yes |
| ancestor of `e14c3a-hb-v1` (`dae94a7`) | yes | yes |

- DECISIONS.md at `bde9697` is byte-identical to DECISIONS.md at `77ace8b`.
- No `pcvc3a_*` file exists in `reports/tables/` or under `E:/EDI-1/runs/`.
- The review chat found that `verify_hb_prereg` alone passes with `bde9697` and refuses `5be8c03`. The same was observed in-process after the refusal (`68c4816`).

**Decisions (Sidh, 2026-12-06, before any H-b result):**
1. **The refused attempt** (05:02 IST, `68c4816`) is recorded as a failed attempt. Its logs and run folder are kept: `E:/EDI-1/logs/pcvc3a_hb_run1_*`, `E:/EDI-1/logs/pcvc3a_hb_orchestrator_real*`, `E:/EDI-1/runs/pcvc3a_hb_run1/`.
2. **H-b is rerun on the unchanged tag `e14c3a-hb-v1`** with `--prereg-commit bde9697` instead of `5be8c03`. **No code, YAML, rule or threshold changes.**
3. **This is a new authorisation** of run 1, and of run 2 (into a separate folder) only if run 1 exits 0 with outcome "no stop".
   - Gates, stop limit (4,099.6 s per run), stop rules, outputs, records and the reporting limits of question 11 option (a) are as in `f20ae10` and the pre-registration `5be8c03`.
   - In the scratch tooling only the prereg commit value and the log and run-folder names change. The new files are copies; the old files and their SHA-256 (recorded in `68c4816`) stay as they are.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — RESULTS: H-b attempt 2, run 1 stopped by an exception in the independent step (facts only); no H-b outcome; run 2 not started

**Status:** facts only, recorded by Claude Code on 2026-12-06 (system clock 05:15 IST). Insertion only. H-b as pre-registered in `5be8c03`, rerun as authorised in `d7dda6e` with `--prereg-commit bde9697`, on the unchanged tag `e14c3a-hb-v1` (`dae94a7`).
- Under the stop rule, **nothing further ran and Sidh decides.**
- **No H-b outcome exists:** the `compare` step never ran. No M1 or M3 value was written.

**Tooling.** Attempt-2 copies of the scratch tooling, differing from the attempt-1 files (recorded in `68c4816`) only in the prereg commit value and the log and run-folder names:
- `hb_wrapper_a2.py` `9009442ef6d3c9ce0fbb0758aa166f835e45e34cfad29e80d7572ea1dc37411b`;
- `hb_orchestrator_a2.py` `e848d26956b2e520d03cd2a6b07181856418a6e3ed90137ec6b06c9e69460761`;
- `hb_launch_a2.ps1` `33506a313b8acc46390a404fa6bcf1677401c67bf9d8de852c1dc54befd6b9b8`;
- unchanged: `hb_run2_config.yaml` `2f1ffa44…` and `e14c3a_stage1_wrapper.py` `559794e4…`.
- Both stop paths of the copies were tested again on a dummy process tree in the detached context and passed.

**Gates before the run, all passed:**
- HEAD `dae94a7`, tree clean;
- the 6 `data_raw` files and `events.parquet` matching;
- no kc, papermill, pytest or kernel process;
- commit headroom 20.42 GB;
- `PYTHONDONTWRITEBYTECODE=1`;
- no `pcvc3a_*` file in `reports/tables/`;
- AC sleep and hibernate never, on AC power;
- no Windows Update or servicing restart flag; the same 13 delayed deletes in `PendingFileRenameOperations` (accepted in `7ae3628`).

**Run 1, launched detached at 05:07:33 IST:**

| Step | Start | End | Duration | Exit | Lowest headroom |
|---|---|---|---|---|---|
| `engine` | 05:07:42 | 05:09:12 | 90.0 s | **0** | 19.42 GB |
| `independent` | 05:09:12 | 05:13:52 | 280.1 s | **1** | 19.40 GB |
| `compare` | not started | | | | |

- 76 sampler samples in all; lowest headroom 19.40 GB. 370.1 s against the stop limit of 4,099.6 s.
- The orchestrator stopped at 05:14:05 IST: "run 1 exit 1, outcome None; run 2 does not start."
- After the run: HEAD unchanged, `git status --porcelain` empty. The listings of the repository outside `.git` differ only by the three `reports/tables/pcvc3a_*` files of the `engine` step; no write lock was left.

**The exception** (`E:/EDI-1/logs/pcvc3a_hb_a2_run1_independent.log`), raised in `log10_pc_m1`, `pc_independent.py` line 191 at the tag, called from `pcv_c3a_hb.py` line 204:
- "ValueError: invalid literal for int() with base 10: 'The occurrence of roundoff error is detected, which prevents the requested tolerance from being achieved. The error may be underestimated.'"
- Line 191 reads `val, abserr, ier = float(out[0]), float(out[1]), (int(out[3]) if len(out) > 3 else 0)`.
- In scipy 1.18.0 (`scipy/integrate/_quadpack_py.py`), `quad` with `full_output=1` and a non-convergence code in [1, 2, 3, 4, 5, 7] returns `retval[:-1] + (msg,)`: `(result, abserr, infodict, message)`. So `out[3]` is the message text, not the code. The message quoted is scipy's text for code 2.
- Item 6 requires non-convergence to be "an event-level failure" of M1, "never an exception" (`pc_independent.py` module docstring). The code raises instead.
- The tag's unit test `test_m1_reports_nonconvergence_as_event_failure` (`tests/test_pc_independent.py` lines 103–109) replaces `quad` with a fake that returns five elements with the code at position 3, a shape scipy does not return. So the defect was not covered.
- On C0 the defect did not arise: M1 "converged for all 370 events (`m1_ier` = 0 throughout)" (line 5362).
- **Which row raised is not recorded.** The step writes its table only at the end, and finding the row would need M1 to be evaluated again on real rows.
- `pc_independent.py` is one of the files section J of `5be8c03` lists as unchanged. **No change was made.**

**What the `engine` step wrote (question 11 option (a); the per-event table is hashed, not summarised):**
- 2,167 rows, 2,167 distinct `event_uid`, row index 0 to 2,166.
- Strata: floor 1,673; (−30, −15] 108; (−15, −10] 138; (−10, −6] 98; (−6, 0] 150.
- **Engine evaluation errors: 0 at 1× and 0 at 2×.**

| Stratum | n | Non-finite pairs | e_s | tau_s |
|---|---|---|---|---|
| floor (== −30) | 1,673 | 0 | 1.560944e-01 | 0.468283 |
| (−30, −15] | 108 | 0 | 5.941552e-06 | 0.01 |
| (−15, −10] | 138 | 0 | 5.672230e-07 | 0.01 |
| (−10, −6] | 98 | 0 | 1.940316e-07 | 0.01 |
| (−6, 0] | 150 | 0 | 2.515704e-07 | 0.01 |

- Provenance: git commit `dae94a7`, prereg commit `bde969710b6a103742051a29e2b08c6ff504ccaf`, YAML `7c59124f…`, base config hash `00d1cb2d…`, input `test_data_private.csv` `f623dd15…`, `3.13.11 (tags/v3.13.11:6278944, Dec  5 2025, 16:26:58) [MSC v.1944 64 bit (AMD64)]`.
- **Hash record:** `reports/hashes/PCVC3A-hb.sha256.csv`, 3 rows, status `first-recorded`, no second run:
  - `pcvc3a_engine.csv` `dc6c3addfc11000b67d59f4679e4e8e7862c9282800b7307f99077c6e2c60bbd`;
  - `pcvc3a_self_convergence.csv` `eb2031f33bb2168631f953b367485b33cdda5d79d0ba86bafa04cd1217712594`;
  - `pcvc3a_provenance_engine.json` `e2b76ea4d04123ce30d2ce621638874478528bb2ed546c1febdd330310a32537`.
  - Copies are in `E:/EDI-1/runs/pcvc3a_hb_a2_run1/tables/`. The originals remain in `reports/tables/` (ignored by git).
  - Left in place, these three files make the wrapper's gate "no `pcvc3a_*` file in the tables directory" fail for any later run.

**Not done:** any fix of `pc_independent.py` or other code; any rerun or retry; `compare`; run 2; Stage 2; any C3a coverage; any comparison of C3a values with reported labels; opening `pcv_conventions.csv`; deleting or moving the three `pcvc3a_*` files; any branch, merge or tag; anything on `main` or `pc-validation`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — AMENDMENT to the H-b pre-registration (5be8c03): one fix in pc_independent.py log10_pc_m1 (M1 non-convergence); new tag e14c3a-hb-v2; H-b rerun from scratch

**Status:** recorded by Claude Code on 2026-12-06 (system clock 13:10 IST), **before any H-b result exists.** Insertion only.
- **Source of the decisions:** relayed to Claude Code by the EDI-1 project thread, a Claude session working for Sidh. **Decision 1 is Sidh's own word, "A"**, answering the question put at the end of the attempt-2 checkpoint (`0140abd`).
- **Decisions 2 to 6 are the project thread's choices,** made under Sidh's delegation for decisions that are not very major. **They are not Sidh's own words.**
- It amends §J of the H-b pre-registration (`5be8c03`) in one respect: `pc_independent.py` leaves the list of files asserted unchanged against `pcv-code-v3`. Nothing else in `5be8c03`, `77ace8b` or `ae2cb9a` changes.

**What happened** (`0140abd`): in attempt 2, step `independent` raised `ValueError` in `log10_pc_m1`, at `pc_independent.py` line 191 (tag `pcv-code-v3`, unchanged in `e14c3a-hb-v1`):
- the line reads `val, abserr, ier = float(out[0]), float(out[1]), (int(out[3]) if len(out) > 3 else 0)`;
- on non-convergence, `scipy.integrate.quad(..., full_output=1)` returns four elements `(result, abserr, infodict, message)`, so `out[3]` is the message text and `int()` raises.

**Decisions:**
1. **(Sidh: "A")** The amendment permits **exactly one code change.** In `pc_independent.py` `log10_pc_m1`, a fourth element in the `quad` output is treated as non-convergence, giving `ier = 1`. The message text is not parsed. The existing event-level-failure path is then used: `M1Result(log10_pc=nan, converged=False, ier=1)`, as item 6 requires ("an event-level failure", never an exception).
   - No other line, rule, threshold, YAML, seed or stop rule changes.
2. **(project thread)** In `tests/test_pcv_c3a_hb.py`, the unchanged-files test is updated for `pc_independent.py` only: it expects the fixed file's new blob hash, with a comment citing this amendment. The other six files (`pc_foster.py`, `pc_validation_runner.py`, `rescale.py`, `data.py`, `config/experiments/pc_validation.yaml`, `config/default.yaml`) stay asserted against `pcv-code-v3`.
3. **(project thread)** A regression test uses scipy's real return shape on a genuinely non-converging integrand, under the pre-registered M1 settings (epsrel 1e-10, limit 500). It is written first and committed failing.
   - Synthetic geometry, checked before this entry on the tagged code: mx 0, my 500, sx 1e5, sy 0.01, HBR 5. Real `quad` returns four elements, and the tagged line 191 raises the same `ValueError`.
   - The existing fake-tuple test `test_m1_reports_nonconvergence_as_event_failure` is kept: with the fix it still gives `ier = 1`.
4. **(project thread)** The three `pcvc3a_*` files left in `reports/tables/` by attempt 2 are **moved, not deleted,** to `E:/EDI-1/runs/pcvc3a_hb_a2_run1_leftover/`. Their hashes stay as recorded in `0140abd` and `reports/hashes/PCVC3A-hb.sha256.csv`.
   - **The whole of H-b (`engine`, `independent`, `compare`) is rerun from scratch** for clean provenance, with `--prereg-commit bde9697` as before.
5. **(project thread)** A new annotated tag `e14c3a-hb-v2` is set where the full suite passes. `e14c3a-hb-v1` stays. Stage 2's code will be built on the v2 line later.
6. **(project thread) Disclosed:**
   - this changes a file that §J of `5be8c03` listed as unchanged;
   - the C0 Pc-validation results are unaffected: M1 "converged for all 370 events (`m1_ier` = 0 throughout)" (line 5362), so the changed branch was never taken there;
   - which official-test row raised in attempt 2 is unknown: the step writes its table only at the end, and finding the row would need M1 on real rows.

**Authorised for this step** (as relayed):
- on `e14-c3a`: the failing test first, the one-line fix, the test update of decision 2, a mutation check (with the fix reverted, the new test must fail), the full suite on `E:/EDI-1/venv-py31311`, the tag `e14c3a-hb-v2`, a push of the branch and tag;
- then the H-b rerun exactly as authorised before: same gates, stop limit (4,099.6 s per run), stop rules, run 2 only if run 1 gives "no stop", question 11 option (a) reporting, a facts-only entry and a hash record;
- AC sleep and hibernate must still be "never" at launch, else stop.

**Not authorised:** Stage 2; any C3a coverage; changes to any rule or threshold; comparing C3a values with reported labels; opening `pcv_conventions.csv`; deleting anything; `main` or `pc-validation`; downloads or installs.

**Recorded by:** Claude Code, on the project thread's instruction relaying Sidh's decision (2026-12-06).


### 2026-12-06 — RESULTS: H-b (independent M1 and M3 on C3a-assembled official-test target CDMs at s = 1), attempt 3 on e14c3a-hb-v2: outcome "no stop" in both runs (facts only)

**Status:** facts only, recorded by Claude Code on 2026-12-06 (system clock 15:03 IST). Insertion only.
- **Basis:** H-b as pre-registered in `5be8c03`, with the Stage 2 linking amendment `77ace8b`, the rerun authorisation `d7dda6e` (`--prereg-commit bde9697`) and the M1-fix amendment `3090c87`.
- **Code:** tag `e14c3a-hb-v2` (`6499dd1`; full suite 522 passed, 1 skipped). Sidh approved the tag, the push and this run directly in chat.
- **Reporting:** limited to question 11 option (a). No C3a value is compared with a reported label, and the per-event tables are hashed, not summarised.
- **What follows is Sidh's to decide:** whether Stage 2 starts, and what any of this means.

**Before the run:**
- The three files left by attempt 2 were moved, not deleted, to `E:/EDI-1/runs/pcvc3a_hb_a2_run1_leftover/`. Their SHA-256 were unchanged by the move (`dc6c3add…`, `e2b76ea4…`, `eb2031f3…`).
- **Scratch tooling,** copies of the attempt-2 files differing only in the expected tag commit (`6499dd1`) and the log and run-folder names:
  - `hb_wrapper_a3.py` `a48bd736ad4184b398f267f278a506d143e5e3ee7d1f31b17fe1234cca0900df`;
  - `hb_orchestrator_a3.py` `e6d57d962b4789b01a1a8843a3efdc18b2a569e567210042d62e8b320a3b2a6c`;
  - `hb_launch_a3.ps1` `e73e3f8c89fafc0cb61d65592eca59747845803792658f43af63ec9aeb57bbd6`;
  - run 2's tables directory came from `hb_run2_config.yaml` (`2f1ffa44…`, only `paths.tables_dir` differs).
  - Both stop paths were tested again on a dummy process tree in the detached context and passed.
- **Gates, all passed:**
  - HEAD `6499dd1`, tree clean;
  - the 6 `data_raw` files and `events.parquet` matching;
  - no kc, papermill, pytest or kernel process;
  - headroom 22.80 GB before run 1 and 23.22 GB before run 2;
  - `PYTHONDONTWRITEBYTECODE=1`;
  - no `pcvc3a_*` file in the tables directory;
  - AC sleep and hibernate never (`0x00000000`), on AC power, last boot 2026-12-06 13:06:43;
  - no Windows Update or servicing restart flag. `PendingFileRenameOperations` held 1 delayed delete.

**Runs** (`kc pc-validate-c3a <step> --prereg-commit bde9697`, detached; stop limit 4,099.6 s per run):

| | engine | independent | compare | run total | lowest headroom | exit |
|---|---|---|---|---|---|---|
| run 1 (14:19:13 to 14:40:48 IST) | 125.1 s | 1,150.5 s | 5.0 s | 1,280.7 s | 21.97 GB | 0, 0, 0 |
| run 2 (14:40:48 to 15:01:55 IST, separate folder) | 85.1 s | 1,160.5 s | 5.0 s | 1,250.6 s | 21.89 GB | 0, 0, 0 |

- Run 2 started because run 1 exited 0 with outcome "no stop", as authorised.
- After each run: HEAD unchanged, `git status --porcelain` empty.
  - Run 1 added exactly its 11 `reports/tables/pcvc3a_*` files to the repository listing.
  - Run 2, writing to `E:/EDI-1/runs/pcvc3a_hb_run2/tables`, left the listing unchanged.

#### H-b outcome
- **Run 1: "no stop", reasons: none. Run 2: "no stop", reasons: none.**
- The rule applied: question 4, option (a), plus decision 2 of `5be8c03`. Any engine error at 1× or 2×, gate b′, any stratum "disagree", or any floor row above −30 with |engine − valid M1 or M3| > 0.1 would have been a stop.

**Per-stratum classification** (item 9 as fixed; policy `exclude`; engine values unfloored):

| stratum | events | engine errors | tau_s | lacking M1 or M3 | vs M1: within / n (excluded) | median, max abs d (M1) | agree_m1 | vs M3: within / n (excluded) | median, max abs d (M3) | agree_m3 | classification |
|---|---|---|---|---|---|---|---|---|---|---|---|
| floor (== −30) | 1,673 | 0 | 0.468283 | 0.212194 | 0.964649 of 1,669 (4) | 0.000041, 25.110624 | **False** | 1.0 of 1,318 (355) | 0.000381, 0.006302 | True | **not informative** |
| (−30, −15] | 108 | 0 | 0.01 | 0 | 1.0 of 108 (0) | 0.0, 0.000081 | True | 1.0 of 108 (0) | 0.000048, 0.001426 | True | agree |
| (−15, −10] | 138 | 0 | 0.01 | 0 | 1.0 of 138 (0) | 0.0, 0.00001 | True | 1.0 of 138 (0) | 0.000004, 0.001069 | True | agree |
| (−10, −6] | 98 | 0 | 0.01 | 0 | 1.0 of 98 (0) | 0.0, 0.000002 | True | 1.0 of 98 (0) | 0.000006, 0.000288 | True | agree |
| (−6, 0] | 150 | 0 | 0.01 | 0 | 1.0 of 150 (0) | 0.0, 0.000003 | True | 1.0 of 150 (0) | 0.000006, 0.00038 | True | agree |

- Values are as written to `pcvc3a_agreement.csv` (6 decimals as displayed).
- **Floor, denominators stated:**
  - 355 of 1,673 events lack an M3 value; 355 / 1,673 = 0.212194 > 0.10, so the 10% rule gives "not informative";
  - 4 events lack an M1 value;
  - `agree_m1` is False because max abs d = 25.110624 > 0.1. The fraction within tau_s against M1 is 0.964649.
- **Gate (M1 against M3), one set:** 1,812 events compared, 355 missing; median abs Δlog10 0.000203, max 0.005796; threshold 0.005; **pass**.
- **Engine evaluation errors: 0 at 1× and 0 at 2×,** over 2,167 rows.

**e_s and tau_s** (engine 1× against 2×, all C3a rows of each stratum; 0 non-finite pairs in every stratum):
- floor e_s 1.560944e-01, tau_s 0.468283;
- (−30, −15] 5.941552e-06; (−15, −10] 5.672230e-07; (−10, −6] 1.940316e-07; (−6, 0] 2.515704e-07; tau_s 0.01 in each.
- `pcvc3a_engine.csv` and `pcvc3a_self_convergence.csv` are byte-identical to those of attempt 2 (`0140abd`).

**Floor rows that could reach an E14 label** (§H; decision 2):
- floor rows 1,673;
- rows with the engine or a valid M1 or M3 value above −30: **0**;
- among those, |d| > tau_s: 0; |d| > 0.1: **0**;
- decision-2 stop rows: none.

**Independent methods:**
- M1 did not converge for 4 events, each recorded as an event-level failure "M1 non-convergence (quad ier 1)" through the fixed path: `test_467`, `test_1190`, `test_1399`, `test_1540`, all floor.
- M3 escalated to 1e7 samples for 701 events and was "not informative" for 355, all floor.
- No input assembly errors.

**Out-of-tolerance events** (abs d > tau_s; item 9: every one listed). **59, all floor, all against M1;** none against M3, none in any other stratum.
- d = engine − M1 (log10), unfloored. All 59 are negative, from −25.111 to −0.475.
- By the floor count above, none of them has a value above −30.
- test_25 -4.007; test_47 -3.582; test_160 -1.605; test_161 -3.889; test_196 -3.197; test_206 -4.350; test_212 -0.475; test_227 -4.625; test_230 -2.497; test_265 -4.721; test_271 -3.864; test_295 -0.612; test_321 -3.308; test_333 -3.636; test_435 -1.641; test_472 -0.582; test_487 -0.757; test_504 -12.252; test_548 -9.894; test_592 -11.516; test_600 -15.858; test_691 -4.211; test_726 -0.820; test_832 -3.612; test_847 -7.658; test_860 -25.111; test_861 -0.524; test_883 -4.961; test_884 -4.636; test_888 -3.912; test_897 -2.131; test_930 -16.059; test_937 -3.448; test_998 -4.757; test_1126 -0.732; test_1186 -3.984; test_1262 -5.977; test_1294 -2.468; test_1310 -5.393; test_1322 -7.058; test_1367 -1.369; test_1498 -0.681; test_1517 -0.662; test_1542 -0.718; test_1575 -0.856; test_1578 -6.469; test_1585 -1.164; test_1606 -4.413; test_1610 -2.368; test_1627 -0.673; test_1635 -1.743; test_1657 -9.755; test_1678 -0.888; test_1703 -7.892; test_1756 -1.901; test_1768 -0.676; test_1917 -4.260; test_1954 -5.388; test_2128 -0.798

**Excluded events:** 359, all floor: 4 for M1 (above) and 355 for M3 ("M3 not informative" at n = 1e7). Listed in `pcvc3a_excluded.csv`.

**Determinism:**
- All 8 CSV tables are byte-identical across run 1 and run 2.
- The 3 provenance JSON files differ only in `base_config_hash` (run 2 through the scratch config copy: `89c714756e161a74…`; run 1 `00d1cb2d…`), `written_utc` and the table paths.

**Provenance** (run 1):
- git commit `6499dd1bcd77172f4ec24135a5b200e22deb40d9`; prereg commit `bde969710b6a103742051a29e2b08c6ff504ccaf`;
- validation YAML `7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72`; base config hash `00d1cb2ddd3bf10c415095aebaf67dcb863eb2a5dc4dc930744dad51566b67f5`;
- input `test_data_private.csv` `f623dd155544edad62ad606b821104488403a88f259fd6779eece454202641c9`;
- `3.13.11 (tags/v3.13.11:6278944, Dec  5 2025, 16:26:58) [MSC v.1944 64 bit (AMD64)]`.

**Hashes:** `reports/hashes/PCVC3A-hb-v2.sha256.csv`, 11 files of run 1 with the columns of `PCV-stage4.sha256.csv`; status `first-recorded`; `identical_across_two_runs` True for the 8 CSV, False for the 3 JSON.
- A separate file, because `PCVC3A-hb.sha256.csv` holds the partial attempt-2 record.
- **For the Stage 2 linking check (`77ace8b`), H-b's hash record is this file.** Run 1's `pcvc3a_engine.csv` is `dc6c3addfc11000b67d59f4679e4e8e7862c9282800b7307f99077c6e2c60bbd`.
- Run 1's tables are in `reports/tables/` (gitignored) and copied with a manifest to `E:/EDI-1/runs/pcvc3a_hb_a3_run1/tables/`. Run 2's are in `E:/EDI-1/runs/pcvc3a_hb_run2/tables/`.

| file | SHA-256 |
|---|---|
| `pcvc3a_engine.csv` | `dc6c3addfc11000b67d59f4679e4e8e7862c9282800b7307f99077c6e2c60bbd` |
| `pcvc3a_self_convergence.csv` | `eb2031f33bb2168631f953b367485b33cdda5d79d0ba86bafa04cd1217712594` |
| `pcvc3a_independent.csv` | `0088ce38a9e6a40e16b27381c5983475277f7b960ef0ec6667f1f514ac51f81a` |
| `pcvc3a_gate.csv` | `0639f10a3c235108069b571d5b35da0f85a3ed88667ad0a1205f9ff9899e3a80` |
| `pcvc3a_agreement.csv` | `d648e9a262fe2e7226b8aa721f82b6f1aef7b43e619aa3a1a4ba6bb6458fd172` |
| `pcvc3a_out_of_tolerance.csv` | `2b22e8d56433dd31ab652eddd8402d1743f3574be29add709275aae2b45aa6de` |
| `pcvc3a_excluded.csv` | `dab63be1bfe255447149cf6d2373fea3c998835ecb4b4be7def4c7a073835e79` |
| `pcvc3a_floor_descriptive.csv` | `a078a5584b22a08314c0e0145912537e909146347647a31a8d4681620613984f` |

**Not done:** Stage 2; `kc labelnoise`; any C3a coverage; any comparison of C3a values with reported labels; opening `pcv_conventions.csv`; any change of code, rule or threshold; deleting anything; anything on `main` or `pc-validation`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — E14 re-run under C3a: Stage 2 started (Sidh), exactly as pre-registered

**Status:** recorded by Claude Code on 2026-12-06 (system clock 15:10 IST). Insertion only. **No Stage 2 number exists; Sidh has not seen any Stage 2 number.**

**Decision.**
- The EDI-1 project thread, a Claude session working for Sidh, proposed going on to Stage 2 as its recommended option.
- Claude Code put the question to Sidh directly. **Sidh answered in chat: "Yes, start Stage 2."** The decision is therefore Sidh's own.
- The step list below is the project thread's.

**What Stage 2 is.** Stage 2 of the E14 re-run under C3a, exactly as pre-registered in `ae2cb9a` §D to §J, as amended in:
- `c0f6549` and `9c9a3c3` (Stage 1 check 4);
- `7ae3628` (Stage 1 recorded NOT PASSED, with the stated deviation to be disclosed wherever Stage 2 is reported);
- `77ace8b` (the H-b linking check);
- `3090c87` (the H-b M1 fix).

**Nothing in the pre-registration changes:** no rule, threshold, grid, seed, YAML, config or tolerance.

**Inputs carried in, as recorded:**
- Stage 1: NOT PASSED as pre-registered, the deviation accepted (`7ae3628`). The run 2 search cache `e6_gbm_00d1cb2ddd3bf10c_seed42.json` (SHA-256 `7569e7a4123f05c8090f8bdb7f4205e160b16435e671fb7b4e3d9211cca8f1a4`) is the one Stage 2 reads.
- H-b on `e14c3a-hb-v2`: "no stop" in both runs (`7ac2f90`); the hash record is `reports/hashes/PCVC3A-hb-v2.sha256.csv`. The floor stratum's "not informative" classification is carried into the Stage 2 disclosure and is not interpreted here.
- The Stage 2 stop limit is 4,271.6 s: twice the longer Stage 1 run (§J, `b5e8ac8`).

**Steps** (the project thread's list):
1. this entry;
2. Stage 2 code per §I on `e14-c3a`, with `phase5` merged in first; the guard checked for the pre-registration commit cited; tests first, committed failing; the one mutation; the full suite; annotated tag `e14c3a-code-v1`; push;
3. the run, detached at that tag, with every pre-run gate, the sampler, the stop limit, every check of §E, the K7 cross-check and the H-b linking check;
4. a facts-only results entry and hash record: C0 beside C3a, and each claim's rule outcome exactly as §F and §G define, with no interpretation.

**Stop and report** if any gate, test, negative control, stop limit, linking check or cross-check fails; if a guard refuses; if the work would need a change not listed; or if a result cannot be reported without interpretation.

**Not authorised:** any change to a rule or threshold; editing C0 results or tracked E14 tables; any interpretation for E3, E14, Gate 3, Contribution 2 or the manuscript; `main` or `pc-validation`; deletions; downloads or installs.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — Stage 2 of the E14 re-run under C3a: code, tag e14c3a-code-v1 and run wrapper fixed before the run

**Status:** recorded by Claude Code on 2026-12-06 (system clock 15:28 IST), **before Stage 2 runs.** Insertion only. **No Stage 2 output exists.** Started by Sidh (`a95c577`). Pre-registration `ae2cb9a` §D to §J, as amended (`c0f6549`, `9c9a3c3`, `7ae3628`, `77ace8b`, `3090c87`).

**Code** (branch `e14-c3a`, on `e14c3a-hb-v2`):
- `phase5` was merged in as `7936b69`. It adds only DECISIONS.md and two hash records.
- Tests were written first and committed failing (`12abb17`, 27 tests); then the code (`5721a73`).
- `src/kelvins_conformal/labelnoise/conventions_e14.py`: `c3a_target_frame`. It calls the tagged `apply_convention(row, "C3a", mu_km3_s2=mu)` on the 21 input fields of each row. It asserts scale 1.0 and that only the six `c_*` fields change. A row on which C3a is undefined is a loud failure (K4).
- `src/kelvins_conformal/models/labelnoise_convention_runner.py`: `run_e14_conventions`.
  - The E14 machinery is imported from `labelnoise_runner`; `run_e14`'s preamble, coverage loop and aggregation, and notebook 04's anomaly and sensitivity views, are reproduced line for line, so that E9 can compare bytes.
  - Learners are fitted once per seed and `_intervals` called once per (seed, level). The same `Interval` objects are then evaluated against the C0 and the C3a labels.
- `notebooks/04b_labelnoise_c3a.ipynb` (papermill parameters `OUT_DIR`, `PREREG_COMMIT`, `HB_ENGINE`), and `kc labelnoise-convention --convention C3a --out-dir --prereg-commit --hb-engine`. The notebook prints which checks passed and no coverage number.
- **Mutation** (`"C3a"` → `"C0"` in the transform call): tests 2 and 3 fail, and so do the E6 and the three K4 tests. The file was restored byte for byte (`8fbce3af…`).
- **Full suite** on `E:/EDI-1/venv-py31311`: **549 passed, 1 skipped.** Ruff clean.
- **Tag `e14c3a-code-v1` = `5721a73`,** pushed with the branch.
- The seven files §I lists as unchanged are identical to `pcv-code-v3`.

**Implementation details, fixed now, before any output:**
1. **Guard:** `--prereg-commit 7936b69`. DECISIONS.md there holds the pre-registration heading and the linking-amendment heading as heading lines, and it is an ancestor of the tag. The guard checks the canonical SHA-256 of the validation YAML **in use** (`7c59124f…`, §I). `7936b69` also holds that YAML (the H-b lesson, `68c4816`).
2. **Order in the run** (§D):
   1. fit and all intervals;
   2. C0 labels and coverage;
   3. **E9**;
   4. the C3a frame (K4);
   5. C3a labels;
   6. **K7**;
   7. **the H-b link**;
   8. C3a coverage;
   9. **E1–E8**;
   10. the tables are written only if all hold.
   - Before fitting, the search cache file must have SHA-256 `7569e7a4…` with Stage 1 run 2's `best_params` and objective. If it does not, the run stops before any fit, since a miss would start a new search.
3. **Section E as coded:**
   - **E1:** the cache SHA-256 before and after the run is equal to `7569e7a4…`; every seed's search was a cache hit with `best_params` equal to Stage 1 run 2's.
   - **E2:** per (seed, level, method, learner), the SHA-256 of the float64 bytes of `lo` and `hi` is recorded for each convention and must be equal.
   - **E3:** digests of `test["y"]`, `cal["y"]`, `weights.rule.w`, `weights.rule.test_weight` and `sup`, taken before the fit and after the C3a coverage, must be equal.
   - **E4:** the eligibility frames of the C0 and the C3a row frames are equal; the arm masks are equal; the eligibility counts table is equal; and no `failed` event occurs in either convention.
   - **E5:** `representativeness`, `failure_check` and `eligibility` are byte-equal as written by `write_table_atomic`.
   - **E6:** the anchored labels at s = 1 are `array_equal` (NaN-aware); every aggregated anchored s = 1 coverage row is equal; and the C3a anomaly table's anchored rows read 0.467 / 0.200 / 0.967 at 3 dp.
   - **E7:** `median_width_mean` per aggregated row and `frac_infinite_width` per raw row are equal, with the row keys equal.
   - **E8:** the SHA-256 of the bootstrap index matrix of `default_rng(42)` for n = the anchored high-risk n and 2,000 resamples is equal in both evaluations.
   - **E9:** the three `e14c0_*` tables, serialised by `write_table_atomic`, have the three committed SHA-256 values.
4. **K7:** `reports/tables/pcv_conventions.csv` must have SHA-256 `a83d82e4…`. Its official C3a rows (270) give `log10_pc_unfloored`, which must equal the C3a unfloored label at s = 1 exactly. Only those rows are read.
5. **H-b link (`77ace8b`):** `E:/EDI-1/runs/pcvc3a_hb_a3_run1/tables/pcvc3a_engine.csv` must have the SHA-256 recorded for `reports/tables/pcvc3a_engine.csv` in `reports/hashes/PCVC3A-hb-v2.sha256.csv` (`dc6c3add…`). Its `engine_log10` must equal the C3a unfloored label at s = 1 for all 2,167 `event_uid`, exactly. A NaN, a missing `event_uid` or any difference stops the run.
6. **The C0 label-shift check** of §D ("≤ 0.12", "≤ 1.9" at written precision) is evaluated in the results entry from the persisted `e14c0_label_shift` table. It is reported, not part of §E's stop list.
7. **Outputs:** all `e14c0_*` and `e14c3a_*` tables, the facts file `e14c3a_stage2_facts.json`, and the executed notebook and its HTML go to `E:/EDI-1/runs/e14_c3a/`. Nothing is written under the repository. On a stop, only the facts file is written there.

**Run wrapper** (scratch):
- `s2_wrapper.py` `362ed33e2b1bba6b56b2bf5a2b467c06fc7b4906a071eca56d06918ab135f0c9`, reusing `e14c3a_stage1_wrapper.py` (`559794e4…`);
- launcher `s2_launch.ps1` `676cddfd8980ba46ed5e88eefbaaaa82d8381bde621f73d621aa74c97ad30182`, detached through WMI.
- **Gates:** HEAD the tag's commit; clean tree; data hashes; the cache, `pcv_conventions.csv` and H-b engine SHA-256 as above; the output folder absent; no other kc, papermill or pytest process; headroom ≥ 6 GB; and, checked at launch, AC sleep and hibernate never.
- **During:** stop limit **4,271.6 s**; the 5-second sampler (`E:/EDI-1/logs/e14c3a_stage2_commit.log`); below 6 GB stops the tree. One run, no retry.
- Both stop paths were tested on a dummy process tree in the detached context and passed: the limit stopped at 10.3 s and the headroom stop at 5.3 s, each ending 4 processes.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — RESULTS: E14 re-run under C3a, Stage 2: every check held; section F rule outcomes, C0 beside C3a (facts only)

**Status:** facts only, recorded by Claude Code on 2026-12-06 (system clock 15:53 IST). Insertion only. **No interpretation: what any of this means for E3, E14, Gate 3, Contribution 2 or the manuscript is Sidh's.**
- **Basis:** pre-registration `ae2cb9a` §D to §J, as amended (`c0f6549`, `9c9a3c3`, `7ae3628`, `77ace8b`, `3090c87`); started by Sidh (`a95c577`); code and run details fixed before the run (`fa3a77c`).
- **Label (§G, verbatim):** "AMENDMENT to the E14 pre-registration, decided by Sidh on 2026-12-05 (`6933416`), after the Pc validation conventions results (`aeea39d`). Not blind to C3a labels at s = 1 for the 370 sampled rows, which include all 150 high-risk events."
- **Disclosed with every Stage 2 figure:**
  - **Stage 1 was recorded NOT PASSED as pre-registered.** Check 4 failed on one number (N059, the transcription error at line 1490). Going on to Stage 2 was a stated deviation from §C, decided after the result (`7ae3628`).
  - **H-b** (`7ac2f90`): outcome "no stop"; the floor stratum (1,673 rows) was classed "not informative" (355 rows lack an M3 value; `agree_m1` False, max abs d 25.11, 59 floor M1 out-of-tolerance events, all below −30). All other strata agreed.
  - **Partly known beforehand:** any statement resting on F1 or F4 rests on an outcome that was partly known beforehand (§G).

**Run.** `kc labelnoise-convention --convention C3a --out-dir E:/EDI-1/runs/e14_c3a --prereg-commit 7936b69 --hb-engine E:/EDI-1/runs/pcvc3a_hb_a3_run1/tables/pcvc3a_engine.csv`, detached at `e14c3a-code-v1` (`5721a73`) through `s2_launch.ps1` and `s2_wrapper.py`.
- **Gates, all passed:**
  - HEAD the tag, tree clean;
  - data hashes;
  - search cache `7569e7a4…`, `pcv_conventions.csv` `a83d82e4…`, H-b engine table `dc6c3add…`;
  - output folder absent;
  - no other kc, papermill or pytest process;
  - headroom 21.20 GB;
  - AC sleep and hibernate never, on AC power, no restart flag.
- **Time:** 15:28:49 to 15:51:59 IST, **1,390.5 s** against the stop limit of 4,271.6 s. Exit 0, status "complete".
  - Runner phases (seconds from start): prepared 31.4; fitted and intervals 1,075.6; C0 labels 1,181.0; C0 coverage 1,207.5; C3a labels 1,312.6; C3a coverage 1,338.9.
- 279 sampler samples; lowest headroom 18.34 GB.
- **After the run:** HEAD unchanged, `git status --porcelain` empty, the repository listing (37,099 files) unchanged. Nothing was written under the repository.
- Guard: prereg commit `7936b692f8fd884b833dfb52f8284fbba339c912`, validation YAML in use `7c59124f…`. Base config hash `00d1cb2d…`. `3.13.11 (tags/v3.13.11:6278944, Dec  5 2025, 16:26:58) [MSC v.1944 64 bit (AMD64)]`.

**Checks (all exact; all passed):**

| check | result |
|---|---|
| E1 (cache, before any fit) | SHA-256 `7569e7a4…`; `best_objective_value` 23.801101479171347; `best_params` equal to Stage 1 run 2's |
| E9 | `e14c0_coverage`, `e14c0_trend`, `e14c0_conditional_coverage_anomaly_ci` byte-identical to the committed `8282d5d9…`, `0dc9ba0d…`, `bfd04736…` |
| K4 | the C3a frame was built for all 2,167 rows; no undefined row |
| K7 | 270 of 270 official sampled rows: C3a unfloored label at s = 1 equals `pcv_conventions.csv` exactly; 0 mismatches |
| H-b link (`77ace8b`) | 2,167 of 2,167 events: C3a unfloored label at s = 1 equals H-b's `engine_log10` exactly; 0 missing, 0 mismatches |
| E1 | cache SHA-256 equal before and after; all 3 seeds a cache hit with the same `best_params` |
| E2 | 45 intervals (3 seeds × 3 levels × 5 method-learner pairs): `lo` and `hi` digests equal across conventions |
| E3 | `test["y"]`, `cal["y"]`, `weights.rule.w`, `weights.rule.test_weight`, `sup` digests equal before and after |
| E4 | eligibility, arm masks and counts equal; 0 failed events in either convention |
| E5 | `representativeness`, `failure_check`, `eligibility` byte-equal |
| E6 | anchored labels at s = 1 equal; all 30 anchored s = 1 coverage rows equal; C3a anomaly anchored rows 0.467 / 0.200 / 0.967 |
| E7 | `median_width_mean` and `frac_infinite_width` equal in every row |
| E8 | bootstrap index digest (seed 42, n 150, 2,000 resamples) `b3b8b318…`, equal |

#### Section F, C0 beside C3a (C0 from the Stage 2 `e14c0_*` tables, byte-identical to the committed ones by E9)

**F1 and F5: anchor agreement at s = 1** (within ±0.5 of the reported label; `e14c*_anchor_agreement`). **Rule: (c), no rule.** The Gate 3 stratum-pattern sentence is marked as a C0 statement. Not blind.

| stratum | n | C0 | C3a |
|---|---|---|---|
| floor (== −30) | 1,673 | 0.9910 | 1.0000 |
| (−30, −15] | 108 | 0.2500 | 0.9444 |
| (−15, −10] | 138 | 0.5797 | 0.9783 |
| (−10, −6] | 98 | 0.6327 | 0.9592 |
| (−6, 0] | 150 | 0.7933 | 0.9667 |
| ALL | 2,167 | 0.8980 | 0.9917 |

- F5: E14's C3a anchor-agreement table is reported here beside the A4 quotes of lines 289–296, with no reading (decision 3: any E3 or A4 statement under C3a is post hoc).

**F2a: the primary curve** (E11 weighted, persistence, high-risk, 90%, both arms, 7 scales, `n_covered` per seed in the raw rows).
- C0: 145 of 150 at all 14 points, every seed.
- C3a: **145 of 150 at all 14 points, every seed.**
- **Rule outcome: holds.**

**F2b: label shift and width** (high-risk, both arms, `e14c*_label_shift`).
- **Rule (C3a 95th-percentile shift ≤ 4.34 in both arms at every s): holds.** The maximum C3a 95th percentile is 1.0977. Beside the recorded 1.9: the C3a maximum is 1.0977; the C0 maximum is 1.9165.
- Persistence's 90% interval width (E11, direct, m7_all, s = 1): 43.4458 under C0 and under C3a (equal by E7).
- **The C0 label-shift check of §D, reported, not a stop** (`fa3a77c`, item 6):
  - "median |Δ| ≤ 0.12": the C0 maximum median is 0.2418 (anchored, s = 2.0), 0.24 at 2 dp. **Not met at the written precision.**
  - "95th percentile ≤ 1.9": the C0 maximum is 1.9165 (anchored, s = 2.0), 1.9 at 1 dp. **Met.**
  - How the recorded figures were computed is not on record (the manifest note on F07: printed by the E14 run, never persisted).

| s | C0 direct median / p95 | C0 anchored median / p95 | C3a direct median / p95 | C3a anchored median / p95 |
|---|---|---|---|---|
| 0.8 | 0.1012 / 0.8113 | 0.1123 / 1.0083 | 0.0991 / 0.5997 | 0.0991 / 0.5997 |
| 1.2 | 0.0721 / 0.5303 | 0.0722 / 0.6589 | 0.0680 / 0.3862 | 0.0680 / 0.3862 |
| 1.4 | 0.1235 / 0.9008 | 0.1254 / 1.1198 | 0.1162 / 0.6522 | 0.1162 / 0.6522 |
| 1.6 | 0.1601 / 1.1722 | 0.1634 / 1.4581 | 0.1585 / 0.8442 | 0.1585 / 0.8442 |
| 1.8 | 0.2026 / 1.3780 | 0.2047 / 1.7154 | 0.1950 / 0.9877 | 0.1950 / 0.9877 |
| 2.0 | 0.2379 / 1.5384 | 0.2418 / 1.9165 | 0.2204 / 1.0977 | 0.2204 / 1.0977 |

- At s = 1.0 every shift is 0. n = 150 in every row.

**F3: the narrow-interval curves** (direct, m7_all, n 2,167, 90%).

| pair | C0: s 0.8 → 2.0; slope [95% CI]; ρ | C3a: s 0.8 → 2.0; slope [95% CI]; ρ |
|---|---|---|
| E11 / GBM | 0.8965 → 0.8597; −0.0309 [−0.0341, −0.0277]; −1.00 | 0.9014 → 0.8611; −0.0350 [−0.0388, −0.0313]; −1.00 |
| E12 / GBM | 0.8696 → 0.8043; −0.0557 [−0.0657, −0.0458]; −1.00 | 0.8780 → 0.7906; −0.0737 [−0.0987, −0.0487]; −1.00 |
| E10 / GBM | 0.8369 → 0.7933; −0.0369 [−0.0410, −0.0328]; −1.00 | 0.8445 → 0.7913; −0.0460 [−0.0511, −0.0409]; −1.00 |
| E11 / persistence | 0.9197 → 0.9368; +0.0132 [+0.0114, +0.0150]; +1.00 | 0.9220 → 0.9391; +0.0132 [+0.0109, +0.0155]; +1.00 |

- **Rule (a), ρ = −1.00 for all three narrow pairs: holds under C3a.** (Exact: −1.0 for each.)
- **Rule (b), each narrow pair's 95% slope CI entirely below 0: holds under C3a.**
- Reported beside C0, no rule:
  - the anchored 494-event curve, E11/GBM: C0 0.7557 → 0.5189; C3a 0.7591 → 0.5641;
  - the persistence increase above.

**F4: high-risk conditional coverage** (n 150, s = 1, 90%; coverage [bootstrap 95%]). **Rule (direct arm; partly foreseeable, not a blind test): holds under C3a.** GBM's and CQR's direct upper bounds are below 0.90 and below persistence's direct lower bound.

| | C0 anchored | C0 direct | C3a anchored | C3a direct |
|---|---|---|---|---|
| E11 / GBM | 0.467 [0.387, 0.544] | 0.500 [0.420, 0.580] | 0.467 [0.387, 0.544] | 0.467 [0.387, 0.544] |
| E12 / GBM (CQR) | 0.200 [0.138, 0.262] | 0.269 [0.200, 0.340] | 0.200 [0.138, 0.262] | 0.198 [0.136, 0.262] |
| E11 / persistence | 0.967 [0.933, 0.993] | 0.967 [0.933, 0.993] | 0.967 [0.933, 0.993] | 0.967 [0.933, 0.993] |

**F6: scope** (exact equality, E5).
- Under both conventions: 2,167 of 2,167 M7-eligible; 494 in the anchored analysis population; 150 high-risk in each arm.
- The `representativeness` and `failure_check` tables are byte-equal (KS statistic 0.0, p 1.0; failure criterion not met).
- **Holds (equal).**

**F7: integrity check (ii)** (E11 weighted, direct, m7_all, s = 1, 90%). **Rule (a), report only.**
- Recorded: 0.926 (persistence), 0.896 (GBM).
- C0: 0.9239 and 0.8920.
- C3a: **0.9262 and 0.8956.**

**F8: seed behaviour** (report only).
- Persistence: maximum `coverage_sd` 0.0 under both.
- GBM split-conformal rows (E10, E11): `coverage_sd` from 0.0 to 0.0416 (C0), 0.0 to 0.0269 (C3a).
- CQR (E12): 0.00053 to 0.0619 (C0), 0.00027 to 0.0559 (C3a).

**F9:** no rule. "s = 1 reproduces the reported labels" is true of the anchored arm under both conventions (E6). The wording is Sidh's.

**Summary of rule outcomes, as the rules are written:**
- F2a holds; F2b holds; F3 (a) holds; F3 (b) holds; F4 holds; F6 equal.
- F1, F5, F7, F8, F9: no rule; reported above.
- The C0 label-shift "≤ 0.12" was not met at the written precision (reported, not a stop).
- No confirmatory test was made (Q-STAT-04); trend statistics are descriptive.

**Outputs and hashes:**
- `E:/EDI-1/runs/e14_c3a/`: 12 `e14c0_*` and 12 `e14c3a_*` tables, `e14c3a_stage2_facts.json` (`fa89b14d…`), and the executed notebook and its HTML.
- **Hash record:** `reports/hashes/E14C3A-stage2.sha256.csv`, 27 files. 3 are `reproduced` (the three `e14c0_*` tables E9 checked); the rest are `first-recorded`. There was a single run, so `identical_across_two_runs` is blank.
- **Key C3a tables:**
  - `e14c3a_coverage.csv` `173948aa7bb6da2774ac2742b04e66ceaeb5066fd8a7de2f3a3f5350eda26557`;
  - `e14c3a_trend.csv` `b9fdf96b6b57983a0037554c1962bcef163c05bf6aa6d25dcb69a11bc0d26ac9`;
  - `e14c3a_conditional_coverage_anomaly_ci.csv` `2ddc49ad69342d55e02fc20cefc1233b86d4fe8fe488e1893c0f2f58a20727f1`.
- The tracked `e14_*` tables, the manifest and the C0 results are not changed. Per §G, C0 numbers are not replaced, C3a is not the pre-registered primary, and the Gate 3 entries and the A4 disposition stand as recorded.

**Not done:** any interpretation; any change to a rule, threshold, C0 result or tracked E14 table; any manuscript artifact from C3a tables (outside the pre-registration, §G note); anything on `main` or `pc-validation`; deletions.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — E14 re-run under C3a: review of the Stage 2 result (Sidh; post hoc where it reads a result)

**Status:** decisions (1) to (7) below are Sidh's, made after seeing the Stage 2 result (`344f632`). Sidh adopted them on 2026-12-06 by choosing "Adopt all and send the prompt" on the project thread's proposal; their wording was drafted by the project thread and passed to Claude Code in that prompt. Every decision or annotation that reads a result is labelled **post hoc**. Recorded by Claude Code on 2026-12-06 (system clock 16:19 IST). Insertion only. **Nothing was run.**
- **Annotations, not edits.** No earlier line of this file is changed. Each annotation names the lines it annotates; those lines stay as written and are read together with this entry.
- **Line numbers** are those of this file at `344f632`, where every line named below lies above this entry and is unmoved by it.

**Verified before recording (read-only, at `344f632`):**
- Lines 285, 289–291, 341, 346, 1464–1469 and 1474–1476 hold the text quoted below.
- The Stage 2 F1 table (lines 8040–8047) and F2b table (lines 8064–8071).
- The conventions rows (`aeea39d`, lines 6169–6177): official C4a 236 of 270 (0.8741), C4b 138 of 270 (0.5111); E3 C3a 97 of 100 (0.9700), C4a 88 of 100 (0.8800), C4b 31 of 100 (0.3100).
- **Anchor-agreement counts** (within ±0.5 of the reported label, s = 1), from `E:/EDI-1/runs/e14_c3a/e14c0_anchor_agreement.csv` (SHA-256 `ae520749…`) and `e14c3a_anchor_agreement.csv` (`bbe3297b…`), both equal to `reports/hashes/E14C3A-stage2.sha256.csv`. Each count is `frac_within_tolerance` × n, an exact integer. No other table was read.

| stratum | n | C0 | C3a |
|---|---|---|---|
| (−30, −15] | 108 | 27 | 102 |
| (−15, −10] | 138 | 80 | 135 |
| (−10, −6] | 98 | 62 | 94 |
| (−6, 0] | 150 | 119 | 145 |
| **non-floor total** | **494** | **288** (58.3%) | **476** (96.4%) |

**(1) E3 / A4.**
- **The PARTIAL HOLD stands** as the pre-registered disposition (lines 281–282; line 285: 65.0% of the E3 sample within ±0.5, under C0). **It is not upgraded.**
- **Post hoc annotation to lines 281–288:** under C3a, the documented convention, E3 agreement is 97 of 100 (`aeea39d`, line 6173). E14 non-floor agreement is 476 of 494 under C3a against 288 of 494 under C0 (the counts above).
- **Annotation to lines 289–291:** "The partial hold is therefore about *input-field fidelity under anonymisation*, not about a broken implementation" is recorded as a **C0-era statement**. Post hoc: most of the shortfall is attributable to the C0 covariance-frame assembly.

**(2) E14.**
- **The pre-registered C0 results stay primary.** The C3a results are reported beside them as the amendment, with the §G label (line 7997, verbatim).
- Every rule-governed E14 finding holds under C3a: F2a, F2b, F3 (a) and (b), F4 hold; F6 equal (lines 8115–8116).

**(3) Gate 3.**
- **GO and the Q2 venue tier stand** (line 338). No numeric Gate 3 criterion changes.
- **Post hoc annotation to line 341:** the stratum-pattern sentence ("confirming this is a real, stable property of the recomputation approach rather than small-sample noise") is a **property of the C0 assembly**. Under C3a the four non-floor strata are 94.4% to 97.8% (0.9444, 0.9783, 0.9592, 0.9667; lines 8043–8046), with no high-risk-best pattern.
- The C0 per-stratum figures that sentence rests on are those at lines 1464–1469 (25.0%, 58.0%, 63.3%, 79.3%), equal to the C0 column of the Stage 2 table.
- The other Gate 3 confirmations **hold under C3a:** scoped M7 (line 342; F6), monotone degradation (line 344; F3 (a) and (b)), flat persistence (line 346; F2a, F2b) and the high-risk-conditional finding (line 348; F4).

**(4) Contribution 2 stands as scoped.**
- **Post hoc and descriptive only:** the convention choice moves non-floor label agreement by about 38 pp (288 to 476 of 494), far more than the 0.8–2.0 scale grid moves high-risk labels (C0 95th-percentile shift at most 1.92 log-units; 1.9165, line 8071).
- This may be reported as an observation, labelled post hoc, **not as a tested result.**

**(5) Convention.**
- **C0 stays the reported convention for every pre-registered result.** C3a is reported as the robustness amendment.
- Any experiment not yet run that recomputes Pc names its convention in its own pre-registration. Sidh's default there is C3a.

**(6) The 0.12 figure.**
- **Annotation to lines 1474–1476** ("median |Δ| ≤ 0.12 log-units; 95th percentile ≤ 1.9"): the persisted C0 medians reach 0.2418 (anchored, s = 2.0) and 0.2379 (direct, s = 2.0) (line 8071), so **"median |Δ| ≤ 0.12" is not reproduced.** The manuscript uses the persisted Stage 2 table. "95th percentile ≤ 1.9" is reproduced at 1 dp (1.9165).
- **Annotation to line 346** ("≤1.9 log-units at p95"): that line states only the 95th-percentile figure, which is reproduced at 1 dp (1.9165).

**(7) Q-LBL-02.**
- **The review raised by the C4a-vs-C4b rule** (lines 4392–4394; rule result at lines 6228–6230: both sets exceed 10 pp) **is closed, post hoc.** `max_risk_scaling` behaves as a variance factor: C4a 87.4% (official) / 88.0% (E3) against C4b 51.1% / 31.0%. That is consistent with resolution (a) (lines 251–252).
- **Resolution (a) and the E14 grid are unchanged.** The debris-only variant (c) stays a stretch goal (line 253), not pursued.

**Not done:** any run; any change to an earlier line of this file, to a C0 or C3a table, the manifest, `manuscript.py`, captions, README or REVIEWER_CHECKLIST; any artifact built from C3a tables; any new branch, merge or tag; anything on `main` or `pc-validation`.

**Not decided here:** the manuscript wording itself; `main`.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


### 2026-12-06 — Post hoc wording W1 to W7 after the E14 C3a Stage 2 review, applied; manuscript rebuilt

**Status:** recorded by Claude Code on 2026-12-06 (system clock 18:23 IST). Insertion only. The wording W1 to W7 is Sidh's, chosen after the Stage 2 review (`6b08ba3`, decisions 1 to 6) and passed to Claude Code in Sidh's prompt. C0 figures stay primary; every C3a reading is labelled post hoc. **Nothing was run except `kc manuscript` and the test suite.**

**Edits** (commit `9324e60`; each file keeps its CRLF line endings):
- **W1:** `REVIEWER_CHECKLIST.md` line 94, last sentence replaced ("Under the pre-registered input assembly (C0), recomputation accuracy is stratum-dependent: …").
- **W2:** `REVIEWER_CHECKLIST.md` line 161 replaced ("agreement under C0 is stratum-dependent …"). The old line's ending, "and the approximations that explain the tail were declared in code before the run", goes with the replaced text.
- **W3:** `REVIEWER_CHECKLIST.md` lines 95 and 160 kept as written, with "(post hoc: 97 of 100 under the documented convention C3a; the disposition is unchanged; DECISIONS.md 2026-12-06)" appended at the end of each line.
- **W4:** `README.md` line 51: ", and most accurate in the operationally relevant high-risk band" replaced with "; post hoc, 97 of 100 under the documented covariance-frame convention (C3a), disposition unchanged". The comma before "and" was replaced with the phrase, so that the line does not read "floor, ;".
- **W5:** the F07 caption in `src/kelvins_conformal/manuscript.py`: "(s = 1 reproduces the reported labels)" became "(in the anchored arm, s = 1 reproduces the reported labels)".
- **W6:** the F07 note in `manuscript.py` replaced with the persisted figures: under C0, median 0.24 and 95th percentile 1.92 log-units at s = 2.0 (0.2418 and 1.9165, anchored arm, `e14c0_label_shift`, Stage 2), against a 43.4-log-unit persistence interval; "median ≤ 0.12" as printed by the E14 run is not reproduced.
- No table, `_require` check or `e14_*` source hash was changed. Ruff clean.

**Manuscript rebuild:**
- `reports/tables/` and `reports/figures/` are gitignored, and this checkout lacked 27 build inputs: 25 source tables (E8, E9/E11, E11, E12, E15, E15b, E15c, E17, E6-E8 comparison) and `figures/e8_calibration_audit.png` and `.pdf`. The first `kc manuscript` stopped on the first missing table and wrote nothing.
- At Sidh's instruction, the 27 files were copied from the older checkout at `D:/D/College/Sem 3/EDI 1/Project`. Each file's SHA-256 matched the one `reports/manuscript_manifest.json` records, before and after the copy. List: `E:/EDI-1/logs/w1w6_copied_inputs.csv` (outside the repository).
- `kc manuscript` was then run at `9324e60` on a clean tree: exit 0, 13 figures and 1 table.
- **Manifest diff (GO):** `builder_git_commit` `c69896f…` became `9324e60…` (any rebuild records its commit), and the F07 note text changed. No source-table hash and no other artifact entry changed. Every file under `reports/manuscript_figures/` and `reports/manuscript_tables/` rebuilt byte-identical.
- **Captions diff:** the "Built at" line, the F07 caption (W5) and the F07 note (W6).
- SHA-256: `reports/manuscript_manifest.json` `d6deb030b775f09ae99385212a99e9635597fd362b54b09a50b177ccafc12d62`; `reports/manuscript_captions.md` `a3357297b3de02f28a35601c241e477b993847e4431d2356da199c2b9ef8eedb`.

**W7, annotation to the Gate 3 summary under "## Gate Outcomes"** (the entry "2026-09-18 — GATE 3 (E11–E14 review)", lines 8248–8262 at `9324e60`; its sentence "Confirmed: A4's stratum-dependent recomputation pattern replicated at 20× sample size" at lines 8251–8252): read together with decision (3) of `6b08ba3`. Post hoc, the stratum pattern is a property of the C0 assembly; GO and the Q2 venue tier stand. That summary is not edited.

**Tests** (full suite, `E:/EDI-1/venv-py31311`):
- At `9324e60` before the copy: 368 passed, 1 skipped (`test_full_build_is_traceable_and_deterministic`, which skips when the tables are absent).
- After the copy and rebuild: **369 passed, 0 skipped** (347 s). That test now ran.

**Not done:** any other wording change; any change to a table, a `_require` check or an `e14_*` hash in the manifest; anything built from C3a tables; any `kc labelnoise` or Pc step; any new branch, merge or tag; anything on `main` or `pc-validation`.

**Not decided here:** `main`; anything beyond W1 to W7.

**Recorded by:** Claude Code, at Sidh's instruction (2026-12-06).


## Gate Outcomes

*(Populated at each gate: date, gate number, decision — GO / PIVOT / NO-GO, summary evidence, decided by.)*

### 2026-08-01 — GATE 1 (E1–E5 review): GO on marginal, PIVOT on group-conditional
**Decided by:** Sidh.
**Evidence reviewed:** `reports/01_power_analysis.html` (E4), `reports/01b_baseline_validation.html`
(E5), and the Phase 1 findings entry above, which remains the authoritative record of the
underlying analysis.

**GATE 1 DECISION — GO on marginal coverage analysis.**
Marginal precision (5.13 pp CI half-width at n_HR = 150) came within 0.13 pp of the pre-registered
5 pp bar. This is accepted as sufficient precision to proceed. It will be reported honestly
throughout as **±5.13 pp** rather than treated as a pass/fail cliff.

**GATE 1 DECISION — PIVOT on group-conditional coverage.**
**E13 (group-conditional calibration) is DROPPED from the project scope** — dropped outright, not
merged-and-shrunk. Rationale: the derived merge threshold (200 high-risk events per group) exceeds
the entire test set's high-risk count (150), so no threshold rescues this with the available data.
This does not affect Contributions 1, 2, or 3.

**Q-STAT-01 RESOLVED — nominal coverage levels.**
Levels tested = **{80%, 90%, 95%}**, with **90% as primary** throughout.

**Q-STAT-02 RESOLVED — success margin.**
The pre-registered 5 pp marginal precision bar is confirmed as the standing target; the achieved
5.13 pp is documented as meeting it in practice, with full reasoning preserved in the Phase 1
findings entry. *This entry supersedes only the PROPOSED status of that entry, not its underlying
analysis, which stands unaltered.*

**Q-CONF-02 RESOLVED — group merging rule.**
**Moot.** No group-conditional analysis proceeds on this dataset. The question is closed, not
merged at a threshold.

**E5 agreement tolerance RESOLVED.**
The 0.001 absolute-difference criterion is confirmed as adequate — all 7 published quantities
matched well within it. The E5 pre-registration entry's PROPOSED status is lifted.

**Consequences for the plan:** E13's row in `EXPERIMENT_PLAN.md` is marked SKIPPED (the row is
retained so the record of why it was planned and why it was dropped survives). Phase 2 (E6–E8)
proceeds.
**Supersedes:** the PROPOSED status of the E4 and E5 pre-registration entries above; neither
entry's analysis or reasoning is modified.

### 2026-09-16 — GATE 2 (E9–E11 review): GO, scoped to two-sided coverage
**Decision:** GO. Rule-derived weighted conformal restores TWO-SIDED marginal coverage on the
official test set (E10 0.858 → E11 0.926 at 90%; McNemar p = 5.6e-45; machinery validated at E9,
diagnostics clean). The exact-coverage claim is scoped to two-sided intervals. A secondary,
honest finding is logged: weighting does NOT restore one-sided (upper-bound) coverage for the
learned models (shift-driven, machinery independently validated), and persistence's one-sided
numbers are separately degenerate (a 65.9% zero-atom in its signed scores) — both excluded from
the manuscript's coverage claim. E12 (CQR) and Phase 4 (E14) may proceed; E13 remains SKIPPED
(Gate 1 PIVOT). Full entry in the RESOLVED section above.
**Decided by:** Sidh, at Gate 2.

### 2026-09-18 — GATE 3 (E11–E14 review): GO, venue tier Q2 confirmed as firm target
**Decision:** GO on Contribution 2. Venue tier locked at Q2 (*Advances in Space Research* primary,
*Journal of Space Safety Engineering* secondary), not contingent on Phase 5 results, to keep E15's
design and reporting from drifting toward a "Q1-worthy" narrative. Confirmed: A4's stratum-dependent
recomputation pattern replicated at 20× sample size (E3 n=100 → E14 n=2,167); the scoped-M7
restriction bites only via the risk-focus stratum and label censoring, not field availability
(0% missingness, KS p=1.0); narrow-interval methods show clean monotone coverage degradation under
covariance miscalibration (Spearman ρ = −1.00). Binding manuscript scoping: the flat persistence
curve (0.9667 at all seven grid points) must be reported as interval-width insensitivity, not
noise-robustness. New finding flagged forward, not resolved here: high-risk-conditional coverage is
poor for the narrow/informative methods (GBM ≈0.47, CQR ≈0.20–0.27) versus persistence's wide
intervals (≈0.96) — bootstrap CIs required on these three figures before they are final. Binding on
E15: must report high-risk-conditional performance as a primary lens. Full entry in the RESOLVED
section above.
**Decided by:** Sidh, at Gate 3.
