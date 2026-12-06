"""Stage 2 of the E14 re-run under C3a: E14 under C0 and C3a against identical intervals, with section E's checks.

Pre-registered in DECISIONS.md, "PRE-REGISTRATION: E14 re-run under C3a (an amendment decided after the conventions
results)" (ae2cb9a), sections D to J, as amended (c0f6549, 9c9a3c3, 7ae3628, 77ace8b, 3090c87).

The only change between the conventions is the chaser covariance assembly of the label rows
(``conventions_e14.c3a_target_frame``). Everything else is the unchanged E14 machinery, imported from
``labelnoise_runner``: learners are fitted once per seed and ``_intervals`` is called once per (seed, level); the SAME
``Interval`` objects are then evaluated against the C0 labels and against the C3a labels. Calibration labels and
models are untouched (Q-LBL-03).

Order (section D): fit and intervals; C0 labels and coverage; E9; the C3a frame (K4: an undefined row is a loud
failure); C3a labels; the K7 cross-check and the H-b linking check (amendment 77ace8b); C3a coverage; E1-E8. Only if
every check holds are the ``e14c0_*`` and ``e14c3a_*`` tables written, to an output folder outside the repository.
On any failure only ``e14c3a_stage2_facts.json`` is written, with which check failed and by how much.
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from ..config import REPO_ROOT, Config
from ..conformal import diagnostics as diag
from ..data import load_events, official_test_target_cdms
from ..labelnoise import rescale as rs
from ..labelnoise.conventions_e14 import c3a_target_frame
from ..reporting import LOCK_NAME, write_table_atomic
from . import labelnoise_runner as lnr
from .conformal_runner import build_weights, coverage_with_ci, prepare_conformal_data
from .pc_validation_runner import (
    PCV_CONFIG_REPO_PATH,
    PreregGuardError,
    _git,
    _is_ancestor,
    _resolve_commit,
    canonical_sha256,
    load_pcv_config,
)

PREREG_HEADING = ("### 2026-12-05 — PRE-REGISTRATION: E14 re-run under C3a (an amendment decided after the "
                  "conventions results)")
LINK_HEADING = ("### 2026-12-06 — AMENDMENT to the E14 re-run pre-registration (ae2cb9a): Stage 2's C3a labels at "
                "s = 1 must equal H-b's engine values")
YAML_SHA256 = "7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72"
# E9: reports/manuscript_manifest.json lines 286-287, 307-308, 426.
COMMITTED_SHA256 = {
    "coverage": "8282d5d9d5bf63fdb6a2e5bfdca526fd5a4b24d51892981c0c8bf4b5a3d9a10b",
    "trend": "0dc9ba0d20918b2d0ff5af11d838d3053daab41e8f73cdef171eb1c61fff48d3",
    "conditional_coverage_anomaly_ci": "bfd0473611bfb78ad6c54c796bc8b44e6a625732f7c51c6a3968620be97eac67",
}
# E1: the Stage 1 run 2 cache file (b5e8ac8, 7ae3628 decision 4).
CACHE_NAME = "e6_gbm_00d1cb2ddd3bf10c_seed42.json"
CACHE_SHA256 = "7569e7a4123f05c8090f8bdb7f4205e160b16435e671fb7b4e3d9211cca8f1a4"
BEST_OBJECTIVE = 23.801101479171347
BEST_PARAMS = {"learning_rate": 0.02, "num_leaves": 63, "min_data_in_leaf": 40, "feature_fraction": 0.5,
               "bagging_fraction": 1.0, "lambda_l2": 0.0}
# K7: pcv_conventions.csv as recorded by the conventions step (aeea39d).
PCV_CONVENTIONS_SHA256 = "a83d82e4408e05ebc3e0be786f306700421537aab544bbfdf83c46c7068f13f5"
PCV_OFFICIAL_N = 270
# The H-b link (77ace8b): the hash record of H-b on e14c3a-hb-v2 (7ac2f90).
HB_RECORD_REL = "reports/hashes/PCVC3A-hb-v2.sha256.csv"
HB_ENGINE_REL = "reports/tables/pcvc3a_engine.csv"
FACTS_NAME = "e14c3a_stage2_facts.json"
NOTEBOOK_OUT = "04b_labelnoise_c3a.executed.ipynb"


# --- guard and output folder ---------------------------------------------------------------------------
def verify_prereg(prereg_commit: str | None, *, yaml_path: str | Path | None = None,
                  repo: str | Path = REPO_ROOT) -> dict:
    """Refuse unless the commit is given, is an ancestor of HEAD, and its DECISIONS.md holds the pre-registration
    heading and the linking-amendment heading as whole heading lines; and the validation YAML IN USE has the
    pre-registered canonical SHA-256 (section I; the YAML at the commit is not required to match)."""
    repo = Path(repo)
    if not prereg_commit:
        raise PreregGuardError("Stage 2 reads real data: --prereg-commit <sha> is required")
    sha = _resolve_commit(repo, prereg_commit)
    if not _is_ancestor(repo, sha):
        raise PreregGuardError(f"pre-registration commit {sha[:12]} is not an ancestor of HEAD")
    dec = _git(repo, "show", f"{sha}:DECISIONS.md")
    heads = {ln.rstrip() for ln in dec.stdout.decode("utf-8", "replace").splitlines()} if dec.returncode == 0 else set()
    for h, what in ((PREREG_HEADING, "pre-registration"), (LINK_HEADING, "linking-amendment")):
        if h not in heads:
            raise PreregGuardError(f"DECISIONS.md at {sha[:12]} does not hold the {what} heading line {h!r}")
    in_use = canonical_sha256(Path(yaml_path or repo / PCV_CONFIG_REPO_PATH).read_bytes())
    if in_use != YAML_SHA256:
        raise PreregGuardError(f"validation YAML sha256 in use {in_use[:16]}... is not the pre-registered "
                               f"{YAML_SHA256[:16]}...")
    head = _git(repo, "rev-parse", "HEAD").stdout.decode("ascii", "replace").strip()
    return {"prereg_commit": sha, "head": head, "pc_validation_yaml_sha256": in_use}


def check_out_dir(out_dir: str | Path, *, allowed: tuple[str, ...] = ()) -> Path:
    """Refuse a folder inside the repository, or one holding anything but ``allowed`` names."""
    p = Path(out_dir).resolve()
    root = REPO_ROOT.resolve()
    if p == root or root in p.parents:
        raise ValueError(f"--out-dir {p} is inside the repository; Stage 2 writes nothing under it")
    if p.exists() and any(q.name not in allowed for q in p.iterdir()):
        raise ValueError(f"--out-dir {p} exists and is not empty")
    return p


# --- small helpers ---------------------------------------------------------------------------------------
def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def table_bytes(df: pd.DataFrame, *, index: bool = True) -> bytes:
    """The exact bytes ``write_table_atomic`` writes for ``df`` (as the E14 notebook's ``save_table`` does)."""
    with tempfile.TemporaryDirectory() as d:
        p = write_table_atomic(df, Path(d) / "t.csv", index=index)
        return Path(p).read_bytes()


def interval_digest(iv) -> tuple[str, str]:
    return (sha256_bytes(np.asarray(iv.lo, dtype=np.float64).tobytes()),
            sha256_bytes(np.asarray(iv.hi, dtype=np.float64).tobytes()))


def bootstrap_index_digest(seed: int, n: int, n_boot: int) -> str:
    """E8: the index matrix ``coverage_with_ci`` draws (conformal_runner.py lines 289-290)."""
    rng = np.random.default_rng(seed)
    return sha256_bytes(rng.integers(0, n, size=(n_boot, n)).tobytes())


def _same_float(a: float, b: float) -> bool:
    if math.isnan(a) or math.isnan(b):
        return False
    return a == b


# --- data, fits, intervals ---------------------------------------------------------------------------------
def prepare(cfg: Config) -> SimpleNamespace:
    """The preamble of ``labelnoise_runner.run_e14`` (lines 304-366), unchanged."""
    events = load_events(cfg)
    data = prepare_conformal_data(cfg, events)
    weights = build_weights(cfg, data)
    seeds = list(cfg.train.seeds)
    n_boot = int(cfg.bootstrap.n_resamples)
    levels = [cfg.power.nominal_coverage_primary, *cfg.power.nominal_coverage_secondary]
    test = data.subsets["official_test"]
    uids = np.asarray(test["uids"])
    sup = diag.positivity_partition(test["recency_ok"]).supported
    target = official_test_target_cdms(cfg).set_index("event_uid").loc[uids].reset_index()
    elig_all = rs.eligibility(target)
    lab_delta = np.abs(elig_all["target_log_risk"].to_numpy(float) - test["y"])
    if np.nanmax(lab_delta) > 1e-9:
        raise ValueError(f"target-CDM labels disagree with the events table (max |delta| = "
                         f"{np.nanmax(lab_delta):.3g}); E14 must not proceed on mismatched labels")
    y_reported = test["y"]
    thr = cfg.high_risk_threshold
    is_hr = y_reported > thr
    n_test = int(uids.size)
    return SimpleNamespace(
        data=data, weights=weights, seeds=seeds, n_boot=n_boot, levels=levels,
        primary_level=cfg.power.nominal_coverage_primary, floor=cfg.target.floor_sentinel_value, thr=thr,
        test=test, uids=uids, n_test=n_test, sup=sup, target=target, elig_all=elig_all,
        elig_mask=elig_all["m7_eligible"].to_numpy(bool), y_reported=y_reported, is_hr=is_hr,
        n_threshold_ties=int(np.sum(y_reported == thr)),
        pops={"m7_all": np.ones(n_test, dtype=bool), "m7_high_risk": is_hr})


def fit_intervals(cfg: Config, ctx) -> tuple[dict, list]:
    """Learners fitted once per seed; ``_intervals`` called once per (seed, level). Returns the Interval objects."""
    ivs_all, search = {}, []
    for seed in ctx.seeds:
        preds = lnr._fit_learners(cfg, ctx.data, seed)
        search.append({"seed": seed, "best_params": dict(preds["_search_best_params"]),
                       "from_cache": bool(preds["_search_from_cache"])})
        for lvl in ctx.levels:
            ivs_all[(seed, lvl)] = lnr._intervals(cfg, ctx.data, ctx.weights, preds, lvl, ctx.sup)
    return ivs_all, search


def e3_digests(ctx) -> dict:
    cal = ctx.data.subsets["calibration"]
    return {"test_y": sha256_bytes(np.asarray(ctx.test["y"], np.float64).tobytes()),
            "cal_y": sha256_bytes(np.asarray(cal["y"], np.float64).tobytes()),
            "rule_w": sha256_bytes(np.asarray(ctx.weights.rule.w, np.float64).tobytes()),
            "rule_test_weight": repr(float(ctx.weights.rule.test_weight)),
            "sup": sha256_bytes(np.asarray(ctx.sup, bool).tobytes())}


# --- labels ------------------------------------------------------------------------------------------------
def compute_labels(frame: pd.DataFrame, grid, *, floor: float, n_radial: int, n_angular: int) -> pd.DataFrame:
    """The unchanged ``rescale.regenerate_labels`` (section D)."""
    return rs.regenerate_labels(frame, grid, floor_sentinel=floor, n_radial=n_radial, n_angular=n_angular)


def label_set(cfg: Config, ctx, frame: pd.DataFrame) -> dict:
    """Labels, arm masks and label matrices for one convention (``run_e14`` lines 332-357)."""
    grid = list(cfg.labelnoise.scaling_grid)
    labels = compute_labels(frame, grid, floor=ctx.floor, n_radial=cfg.labelnoise.n_radial,
                            n_angular=cfg.labelnoise.n_angular)
    at_anchor = labels[np.isclose(labels["scale"], 1.0)].set_index("event_uid")
    ok_direct = pd.Series(True, index=at_anchor.index) & ~at_anchor["failed"]
    ok_anchored = ok_direct & at_anchor["anchored_defined"]
    arm_ok = {"direct": lnr._mask_for(ctx.uids, ok_direct, ctx.elig_mask),
              "anchored": lnr._mask_for(ctx.uids, ok_anchored, ctx.elig_mask)}
    col = {"direct": "y_direct", "anchored": "y_anchored"}
    wide = {arm: {} for arm in lnr.ARMS}
    for s in grid:
        chunk = labels[np.isclose(labels["scale"], s)].set_index("event_uid")
        for arm in lnr.ARMS:
            wide[arm][float(s)] = chunk.reindex(ctx.uids)[col[arm]].to_numpy(float)
    return {"labels": labels, "elig": rs.eligibility(frame), "arm_ok": arm_ok, "wide": wide, "grid": grid,
            "n_failed": int(at_anchor["failed"].sum())}


# --- coverage and tables ------------------------------------------------------------------------------------------
def coverage_rows(cfg: Config, ctx, ivs_all: dict, ls: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The coverage loop of ``run_e14`` (lines 371-396), over the given Interval objects, in the same order."""
    rows, digs = [], []
    for seed in ctx.seeds:
        for lvl in ctx.levels:
            ivs = ivs_all[(seed, lvl)]
            for (method, lrn), iv in ivs.items():
                lo, hi = interval_digest(iv)
                digs.append({"seed": seed, "nominal": lvl, "method": method, "learner": lrn,
                             "lo_sha256": lo, "hi_sha256": hi})
                for arm in lnr.ARMS:
                    base = ctx.sup & ctx.elig_mask & ls["arm_ok"][arm]
                    for pop_name, pop_mask in ctx.pops.items():
                        mask = base & pop_mask
                        if mask.sum() == 0:
                            continue
                        iv_m = lnr._subset_interval(iv, mask)
                        for s in ls["grid"]:
                            y_s = ls["wide"][arm][float(s)][mask]
                            if not np.all(np.isfinite(y_s)):
                                raise ValueError(f"non-finite regenerated label in arm {arm!r} at scale {s} — "
                                                 f"population masking is wrong")
                            c = coverage_with_ci(y_s, iv_m, seed=seed, n_boot=ctx.n_boot)
                            rows.append({"arm": arm, "population": pop_name, "method": method, "learner": lrn,
                                         "nominal": lvl, "scale": float(s), "seed": seed, **c})
    return pd.DataFrame(rows), pd.DataFrame(digs)


def aggregate(raw: pd.DataFrame) -> pd.DataFrame:
    """``run_e14`` lines 399-405, unchanged."""
    agg = (raw.groupby(["arm", "population", "method", "learner", "nominal", "scale"])
           .agg(coverage_mean=("coverage", "mean"), coverage_sd=("coverage", "std"),
                n=("n", "first"), cp_lo_mean=("cp_lo", "mean"), cp_hi_mean=("cp_hi", "mean"),
                boot_lo_mean=("boot_lo", "mean"), boot_hi_mean=("boot_hi", "mean"),
                median_width_mean=("median_width", "mean"), n_seeds=("seed", "nunique"))
           .reset_index())
    agg["gap_pp"] = 100.0 * (agg["coverage_mean"] - agg["nominal"])
    return agg


def anomaly_view(cov: pd.DataFrame, prim: float) -> pd.DataFrame:
    """Notebook 04, cell 23, unchanged."""
    anomaly = cov[(cov.nominal == prim) & (cov.population == "m7_high_risk") & (cov.scale == 1.0)
                  & (cov.method.isin(["E11_weighted_rule", "E12_cqr_weighted_rule"]))
                  ].sort_values(["method", "learner", "arm"])
    return anomaly[["arm", "method", "learner", "coverage_mean", "boot_lo_mean", "boot_hi_mean",
                    "cp_lo_mean", "cp_hi_mean", "n", "n_seeds"]].reset_index(drop=True)


def scaling_sensitivity(cov: pd.DataFrame) -> pd.DataFrame:
    """Notebook 04, cell 15, unchanged."""
    sens = cov[(cov.method == "E11_weighted_rule") & (cov.learner == "persistence")].copy()
    return sens[["arm", "population", "nominal", "scale", "coverage_mean", "coverage_sd",
                 "cp_lo_mean", "cp_hi_mean", "gap_pp", "n", "n_seeds"]].sort_values(
        ["arm", "population", "nominal", "scale"])


def label_shift(ctx, ls: dict) -> pd.DataFrame:
    """K8: median and 95th percentile of |y_s - y_1| per arm, high-risk stratum, each s."""
    rows = []
    for arm in lnr.ARMS:
        mask = ctx.sup & ctx.elig_mask & ls["arm_ok"][arm] & ctx.is_hr
        y1 = ls["wide"][arm][1.0][mask]
        for s in ls["grid"]:
            d = np.abs(ls["wide"][arm][float(s)][mask] - y1)
            rows.append({"arm": arm, "scale": float(s), "n": int(mask.sum()),
                         "median_abs_shift": float(np.median(d)), "p95_abs_shift": float(np.percentile(d, 95))})
    return pd.DataFrame(rows)


def convention_tables(cfg: Config, ctx, ls: dict, raw: pd.DataFrame, dig: pd.DataFrame) -> dict:
    """The E14 tables for one convention, built as ``run_e14`` and notebook 04 build them."""
    agg = aggregate(raw)
    elig = ls["elig"]
    rep = lnr.representativeness(elig, ctx.thr, ctx.floor)
    agree = rs.agreement_at_anchor(ls["labels"], elig)
    agree = agree[agree["event_uid"].isin(ctx.uids[ctx.elig_mask])]
    strata = lnr.anchor_agreement_by_stratum(agree, cfg.pc_spike.risk_strata_edges,
                                             cfg.pc_spike.tolerance.abs_log10_risk)
    arm_ok = ls["arm_ok"]
    sup, em, hr = ctx.sup, ctx.elig_mask, ctx.is_hr
    eligibility = pd.DataFrame([{
        "n_official_test": ctx.n_test, "n_m7_eligible": int(em.sum()), "frac_m7_eligible": float(em.mean()),
        "n_supported": int(sup.sum()),
        "n_analysis_direct": int((sup & em & arm_ok["direct"]).sum()),
        "n_analysis_anchored": int((sup & em & arm_ok["anchored"]).sum()),
        "n_analysis_direct_high_risk": int((sup & em & arm_ok["direct"] & hr).sum()),
        "n_analysis_anchored_high_risk": int((sup & em & arm_ok["anchored"] & hr).sum()),
        "n_label_exactly_at_threshold": ctx.n_threshold_ties}])
    return {"coverage": agg, "coverage_raw": raw, "trend": lnr.trend_statistics(agg), "representativeness": rep,
            "m7_representativeness": rep, "anchor_agreement": strata,
            "failure_check": lnr.failure_criterion_check(cfg, elig, rep, ctx.n_test), "eligibility": eligibility,
            "scaling_sensitivity": scaling_sensitivity(agg),
            "conditional_coverage_anomaly_ci": anomaly_view(agg, ctx.primary_level),
            "label_shift": label_shift(ctx, ls), "interval_digests": dig}


# --- checks ------------------------------------------------------------------------------------------------------
def check_cache(cfg: Config) -> dict:
    p = Path(cfg.path("artifacts_dir")) / "search_cache" / CACHE_NAME
    if not p.exists():
        return {"pass_": False, "reason": f"{p} missing"}
    raw = p.read_bytes()
    payload = json.loads(raw.decode("utf-8"))
    sha = sha256_bytes(raw)
    ok = (sha == CACHE_SHA256 and payload["best_params"] == BEST_PARAMS
          and repr(float(payload["best_objective_value"])) == repr(BEST_OBJECTIVE))
    return {"pass_": bool(ok), "sha256": sha, "best_params": payload["best_params"],
            "best_objective_value": repr(float(payload["best_objective_value"]))}


def check_e9(t0: dict) -> dict:
    got = {k: sha256_bytes(table_bytes(t0[k])) for k in COMMITTED_SHA256}
    return {"pass_": got == COMMITTED_SHA256, "observed": got, "expected": COMMITTED_SHA256}


def _labels_at_1(labels: pd.DataFrame) -> dict:
    at1 = labels[np.isclose(labels["scale"], 1.0)]
    return dict(zip(at1["event_uid"].astype(str), at1["log10_pc_unfloored"].astype(float), strict=True))


def check_k7(labels_c3a: pd.DataFrame, pcv_csv: str | Path, *, expected_sha256: str = PCV_CONVENTIONS_SHA256,
             n_expected: int = PCV_OFFICIAL_N) -> dict:
    """K7: the C3a unfloored label at s = 1 equals pcv_conventions.csv's C3a value for the official sampled rows."""
    p = Path(pcv_csv)
    raw = p.read_bytes()
    sha = sha256_bytes(raw)
    if sha != expected_sha256:
        return {"pass_": False, "reason": f"pcv_conventions.csv sha256 {sha} is not {expected_sha256}"}
    df = pd.read_csv(p, float_precision="round_trip", keep_default_na=False, na_values=[""])
    c = df[(df["set"] == "official") & (df["convention"] == "C3a")]
    if len(c) != n_expected or c["event_uid"].nunique() != n_expected:
        return {"pass_": False, "reason": f"{len(c)} official C3a rows, expected {n_expected}"}
    lab = _labels_at_1(labels_c3a)
    bad = [u for u, v in zip(c["event_uid"].astype(str), c["log10_pc_unfloored"].astype(float), strict=True)
           if u not in lab or not _same_float(v, lab[u])]
    return {"pass_": not bad, "n_compared": int(len(c)), "n_mismatch": len(bad), "mismatched_event_uids": bad[:50],
            "sha256": sha}


def check_link(labels_c3a: pd.DataFrame, hb_engine_csv: str | Path, hb_record: str | Path) -> dict:
    """Amendment 77ace8b: the unfloored C3a label at s = 1 equals H-b's engine value for every event, exactly."""
    rec = pd.read_csv(hb_record, dtype=str, keep_default_na=False)
    row = rec[rec["path"] == HB_ENGINE_REL]
    if len(row) != 1:
        return {"pass_": False, "reason": f"{len(row)} rows for {HB_ENGINE_REL} in {hb_record}"}
    want = row["sha256"].iloc[0]
    sha = sha256_bytes(Path(hb_engine_csv).read_bytes())
    if sha != want:
        return {"pass_": False, "reason": f"H-b engine table sha256 {sha} is not the recorded {want}"}
    eng = pd.read_csv(hb_engine_csv, float_precision="round_trip", keep_default_na=False, na_values=[""])
    hb = dict(zip(eng["event_uid"].astype(str), eng["engine_log10"].astype(float), strict=True))
    lab = _labels_at_1(labels_c3a)
    missing = sorted(set(lab) ^ set(hb))
    bad = [u for u in sorted(set(lab) & set(hb)) if not _same_float(lab[u], hb[u])]
    return {"pass_": not missing and not bad and len(hb) == len(eng), "n_compared": len(set(lab) & set(hb)),
            "n_missing_either_side": len(missing), "missing": missing[:50], "n_mismatch": len(bad),
            "mismatched_event_uids": bad[:50], "sha256": sha}


def e7_check(agg0: pd.DataFrame, agg3: pd.DataFrame, raw0: pd.DataFrame, raw3: pd.DataFrame) -> dict:
    w = np.array_equal(agg0["median_width_mean"].to_numpy(float), agg3["median_width_mean"].to_numpy(float),
                       equal_nan=True)
    f = np.array_equal(raw0["frac_infinite_width"].to_numpy(float), raw3["frac_infinite_width"].to_numpy(float),
                       equal_nan=True)
    return {"pass_": bool(w and f and len(agg0) == len(agg3) and len(raw0) == len(raw3)),
            "median_width_equal": bool(w), "frac_infinite_width_equal": bool(f)}


KEYS = ["arm", "population", "method", "learner", "nominal", "scale"]


def check_controls(*, ctx, cache_pre: dict, cache_post: dict, search: list, e3_start: dict, e3_end: dict,
                   ls0: dict, ls3: dict, t0: dict, t3: dict) -> dict:
    """Section E, E1-E8 (E9 is checked earlier, before any C3a label exists)."""
    out = {}
    out["E1"] = {"pass_": bool(cache_pre["pass_"] and cache_post.get("sha256") == cache_pre.get("sha256")
                               and all(s["best_params"] == BEST_PARAMS and s["from_cache"] for s in search)),
                 "cache_sha256_before": cache_pre.get("sha256"), "cache_sha256_after": cache_post.get("sha256"),
                 "search": search}
    d0, d3 = t0["interval_digests"], t3["interval_digests"]
    out["E2"] = {"pass_": bool(d0.equals(d3)), "n_intervals": int(len(d0))}
    out["E3"] = {"pass_": e3_start == e3_end, "digests": e3_start}
    e0, e3 = ls0["elig"], ls3["elig"]
    elig_eq = bool(e0.reset_index(drop=True).equals(e3.reset_index(drop=True)))
    arm_eq = all(np.array_equal(ls0["arm_ok"][a], ls3["arm_ok"][a]) for a in lnr.ARMS)
    n_eq = t0["eligibility"].equals(t3["eligibility"])
    out["E4"] = {"pass_": bool(elig_eq and arm_eq and n_eq and ls3["n_failed"] == 0 and ls0["n_failed"] == 0),
                 "eligibility_equal": elig_eq, "arm_masks_equal": bool(arm_eq), "counts_equal": bool(n_eq),
                 "n_failed_c0": ls0["n_failed"], "n_failed_c3a": ls3["n_failed"]}
    e5 = {k: table_bytes(t0[k]) == table_bytes(t3[k]) for k in ("representativeness", "failure_check", "eligibility")}
    out["E5"] = {"pass_": all(e5.values()), "byte_equal": e5}
    l0, l3 = ls0["labels"], ls3["labels"]
    a0 = l0[np.isclose(l0["scale"], 1.0)]["y_anchored"].to_numpy(float)
    a3 = l3[np.isclose(l3["scale"], 1.0)]["y_anchored"].to_numpy(float)
    lab_eq = bool(np.array_equal(a0, a3, equal_nan=True))
    c0, c3 = t0["coverage"], t3["coverage"]
    s0 = c0[(c0["arm"] == "anchored") & np.isclose(c0["scale"], 1.0)].reset_index(drop=True)
    s3 = c3[(c3["arm"] == "anchored") & np.isclose(c3["scale"], 1.0)].reset_index(drop=True)
    rows_eq = bool(s0.equals(s3))
    an = t3["conditional_coverage_anomaly_ci"]
    anch = an[an["arm"] == "anchored"]
    want = {("E11_weighted_rule", "gbm"): "0.467", ("E12_cqr_weighted_rule", "gbm"): "0.200",
            ("E11_weighted_rule", "persistence"): "0.967"}
    got = {f"{m}/{lrn}": f"{float(anch[(anch['method'] == m) & (anch['learner'] == lrn)]['coverage_mean'].iloc[0]):.3f}"
           for (m, lrn) in want}
    an_ok = all(got[f"{m}/{lrn}"] == v for (m, lrn), v in want.items())
    out["E6"] = {"pass_": bool(lab_eq and rows_eq and an_ok), "anchored_labels_equal": lab_eq,
                 "anchored_s1_coverage_rows_equal": rows_eq, "n_rows_compared": int(len(s0)),
                 "anomaly_anchored": got}
    keys_eq = bool(c0[KEYS].equals(c3[KEYS])) and bool(t0["coverage_raw"][KEYS + ["seed"]].equals(
        t3["coverage_raw"][KEYS + ["seed"]]))
    e7 = e7_check(c0, c3, t0["coverage_raw"], t3["coverage_raw"])
    out["E7"] = {**e7, "pass_": bool(e7["pass_"] and keys_eq), "row_keys_equal": keys_eq}
    n_hr = int(t0["eligibility"]["n_analysis_anchored_high_risk"].iloc[0])
    dg0 = bootstrap_index_digest(ctx.seeds[0], n_hr, ctx.n_boot)
    dg3 = bootstrap_index_digest(ctx.seeds[0], n_hr, ctx.n_boot)
    out["E8"] = {"pass_": dg0 == dg3, "seed": ctx.seeds[0], "n": n_hr, "n_boot": ctx.n_boot, "digest": dg0}
    return out


# --- the run ------------------------------------------------------------------------------------------------------
def _write_facts(out: Path, facts: dict) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    p = out / FACTS_NAME
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(facts, indent=1, default=str) + "\n", encoding="utf-8")
    tmp.replace(p)
    return p


def run_e14_conventions(cfg: Config, *, out_dir: str | Path, hb_engine_csv: str | Path,
                        prereg_commit: str | None, repo: str | Path = REPO_ROOT,
                        pcv_conventions_csv: str | Path | None = None, hb_record: str | Path | None = None) -> dict:
    """Stage 2. Returns the facts dict (status "complete", "stopped" or "error"); writes tables only if complete."""
    out = check_out_dir(out_dir, allowed=(NOTEBOOK_OUT, LOCK_NAME))
    guard = verify_prereg(prereg_commit, repo=repo)
    pcv, ysha = load_pcv_config()
    mu = float(pcv["constants"]["mu_earth_km3_s2"])
    pcv_csv = Path(pcv_conventions_csv) if pcv_conventions_csv else Path(cfg.path("tables_dir")) / "pcv_conventions.csv"
    hb_rec = Path(hb_record) if hb_record else Path(repo) / HB_RECORD_REL
    t_start = time.monotonic()
    facts: dict = {"stage": "E14 re-run under C3a, Stage 2", "guard": guard, "pc_validation_yaml_sha256": ysha,
                   "config_hash": cfg.config_hash, "python": sys.version, "out_dir": out.as_posix(),
                   "hb_engine_csv": Path(hb_engine_csv).as_posix(), "hb_record": hb_rec.as_posix(),
                   "pcv_conventions_csv": pcv_csv.as_posix(), "checks": {}, "phases": []}

    def phase(name: str) -> None:
        facts["phases"].append({"phase": name, "t_s": round(time.monotonic() - t_start, 1)})

    def stop(at: str) -> dict:
        facts.update(status="stopped", stopped_at=at, duration_s=round(time.monotonic() - t_start, 1))
        _write_facts(out, facts)
        return facts

    try:
        ctx = prepare(cfg)
        phase("prepared")
        facts["checks"]["E1_cache_before"] = cache_pre = check_cache(cfg)
        if not cache_pre["pass_"]:
            return stop("E1_cache_before")
        e3_start = e3_digests(ctx)
        ivs_all, search = fit_intervals(cfg, ctx)
        phase("fitted, intervals")
        ls0 = label_set(cfg, ctx, ctx.target)
        phase("C0 labels")
        raw0, dig0 = coverage_rows(cfg, ctx, ivs_all, ls0)
        t0 = convention_tables(cfg, ctx, ls0, raw0, dig0)
        phase("C0 coverage")
        facts["checks"]["E9"] = check_e9(t0)
        if not facts["checks"]["E9"]["pass_"]:
            return stop("E9")
        try:
            frame3 = c3a_target_frame(ctx.target, mu)
        except ValueError as exc:
            facts["checks"]["K4"] = {"pass_": False, "reason": str(exc)}
            return stop("K4")
        ls3 = label_set(cfg, ctx, frame3)
        phase("C3a labels")
        facts["checks"]["K7"] = check_k7(ls3["labels"], pcv_csv)
        if not facts["checks"]["K7"]["pass_"]:
            return stop("K7")
        facts["checks"]["LINK"] = check_link(ls3["labels"], hb_engine_csv, hb_rec)
        if not facts["checks"]["LINK"]["pass_"]:
            return stop("LINK")
        raw3, dig3 = coverage_rows(cfg, ctx, ivs_all, ls3)
        t3 = convention_tables(cfg, ctx, ls3, raw3, dig3)
        phase("C3a coverage")
        cache_post = check_cache(cfg)
        e3_end = e3_digests(ctx)
        controls = check_controls(ctx=ctx, cache_pre=cache_pre, cache_post=cache_post, search=search,
                                  e3_start=e3_start, e3_end=e3_end, ls0=ls0, ls3=ls3, t0=t0, t3=t3)
        facts["checks"]["controls"] = controls
        if not all(v["pass_"] for v in controls.values()):
            return stop("controls")
        written = {}
        for prefix, tables in (("e14c0", t0), ("e14c3a", t3)):
            for name, df in tables.items():
                p = write_table_atomic(df, out / f"{prefix}_{name}.csv")
                written[Path(p).name] = sha256_bytes(Path(p).read_bytes())
        facts.update(status="complete", tables=written, duration_s=round(time.monotonic() - t_start, 1))
        _write_facts(out, facts)
        return facts
    except Exception as exc:  # noqa: BLE001 - any failure: facts only, then re-raised
        facts.update(status="error", error=f"{type(exc).__name__}: {exc}",
                     duration_s=round(time.monotonic() - t_start, 1))
        _write_facts(out, facts)
        raise


def git_head(repo: Path = REPO_ROOT) -> str:
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()
