"""H-b: independent M1 and M3 on C3a-assembled official-test target CDMs at s = 1 (E14 re-run under C3a).

Pre-registered in DECISIONS.md, "PRE-REGISTRATION: H-b, independent M1 and M3 on C3a-assembled official-test
target CDMs at s = 1 (E14 re-run under C3a)" (2026-12-06), with Sidh's decisions written in. Scope fixed in section
H (K9) of the E14 re-run pre-registration: all 2,167 official-test target CDMs, s = 1, M1 and M3, item 9's
agreement rule.

Everything that decides a number is imported from the tagged code (``pcv-code-v3``), not rewritten: the C3a
transform (``apply_convention``), the engine call (``engine_eval``), e_s and tau_s, the M1/M3 gate, the per-stratum
classification, the strata, the independent assembly and M1/M3. This module adds only the H-b scope (every row,
s = 1), the floor rows that could reach an E14 label (Sidh's decision 2), the outcome flag, the guard and the tables.

Steps, in order (each needs the previous step's tables):
  engine       C3a transform; engine at 1x and 2x for every row; per-stratum e_s and tau_s
  independent  M1 and M3 for every row (M3 seed = seed + m3.seed_offset + loader position)
  compare      gate, per-stratum classification, out-of-tolerance and excluded lists, the floor rows above the
               floor, and the H-b outcome ("stop" / "no stop") with its reasons, in the compare provenance
Writes ``pcvc3a_*`` tables and ``pcvc3a_provenance_<step>.json`` to the tables directory. Never reads the
conventions-step tables and never writes the reported label into its tables.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .. import data as data_mod
from ..config import REPO_ROOT, Config
from ..labelnoise.pc_foster import REQUIRED_FIELDS
from ..labelnoise.pc_independent import geometry_from_row, log10_pc_m1, log10_pc_m3
from ..reporting import write_table_atomic
from .pc_validation_runner import (
    PCV_CONFIG_REPO_PATH,
    PreregGuardError,
    _git,
    _is_ancestor,
    _resolve_commit,
    apply_convention,
    assign_strata,
    canonical_sha256,
    classify_stratum,
    engine_eval,
    load_pcv_config,
    m1_m3_gate,
    self_convergence_e_s,
    stratum_labels,
    tau_s,
)

HB_HEADING = ("### 2026-12-06 — PRE-REGISTRATION: H-b, independent M1 and M3 on C3a-assembled official-test target "
              "CDMs at s = 1 (E14 re-run under C3a)")
YAML_SHA256 = "7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72"
STEPS: tuple[str, ...] = ("engine", "independent", "compare")
N_ROWS = 2167
PREFIX = "pcvc3a_"
C_KEYS = ("c_sigma_r", "c_sigma_t", "c_sigma_n", "c_ct_r", "c_cn_r", "c_cn_t")
PRIVATE_REL = "data/raw/kelvins_competition_data/test_data_private.csv"
# The only fields the transform, the engine and the independent assembly read (as in Stage 0).
INPUT_COLS: tuple[str, ...] = (*REQUIRED_FIELDS, "t_j2k_sma")


# --- the C3a row ----------------------------------------------------------------------------------------
def c3a_row(row: dict, mu: float) -> dict:
    """The tagged C3a transform of one row; only the six chaser covariance fields may change; scale must be 1."""
    new, scale = apply_convention(row, "C3a", mu_km3_s2=mu)
    assert scale == 1.0, f"C3a returned covariance scale {scale}"
    changed = {k for k in row if new.get(k) != row.get(k) and not (_isnan(new.get(k)) and _isnan(row.get(k)))}
    assert changed <= set(C_KEYS) and set(new) == set(row), f"C3a changed {sorted(changed - set(C_KEYS))}"
    return new


def _isnan(v) -> bool:
    return isinstance(v, float) and math.isnan(v)


def m3_seed(pcv: dict, row_index: int) -> int:
    """seed + m3.seed_offset + loader position (YAML lines 76-77, with the position as the index)."""
    return int(pcv["seed"]) + int(pcv["m3"]["seed_offset"]) + int(row_index)


# --- the floor rows that could reach an E14 label, and the outcome --------------------------------------
def floor_descriptive(df: pd.DataFrame, *, floor_label: str, floor_value: float, tau: float, max_abs: float) -> dict:
    """Floor-stratum rows where the engine or a valid M1/M3 value lies above ``floor_value``, and among them
    those whose engine value differs from a valid M1 or M3 value by more than ``tau`` / ``max_abs``.

    ``df`` columns: event_uid, stratum, engine_log10 (unfloored), m1_log10, m1_valid, m3_log10, m3_valid. An
    invalid M1/M3 value is never compared. Rows beyond ``max_abs`` are Sidh's decision-2 stop rows.
    """
    f = df[df["stratum"] == floor_label]
    e = f["engine_log10"].to_numpy(float)
    m1, m3 = f["m1_log10"].to_numpy(float), f["m3_log10"].to_numpy(float)
    v1 = f["m1_valid"].to_numpy(bool) & np.isfinite(m1)
    v3 = f["m3_valid"].to_numpy(bool) & np.isfinite(m3)
    with np.errstate(invalid="ignore"):
        above = (e > floor_value) | (v1 & (m1 > floor_value)) | (v3 & (m3 > floor_value))
        d1 = np.where(v1 & np.isfinite(e), np.abs(e - m1), 0.0)
        d3 = np.where(v3 & np.isfinite(e), np.abs(e - m3), 0.0)
    gt_tau = above & ((d1 > tau) | (d3 > tau))
    gt_max = above & ((d1 > max_abs) | (d3 > max_abs))
    uids = f["event_uid"].to_numpy()
    return {"n_floor": int(len(f)), "n_above_floor": int(above.sum()), "n_above_gt_tau": int(gt_tau.sum()),
            "n_above_gt_max_abs": int(gt_max.sum()), "tau": float(tau), "max_abs": float(max_abs),
            "floor_value": float(floor_value), "rows_above_gt_max_abs": [str(u) for u in uids[gt_max]]}


def hb_outcome(*, n_engine_errors_1x: int, n_engine_errors_2x: int, gate_outcome: str, classifications: dict,
               floor_stop_rows: list) -> dict:
    """Question 4, option (a), plus decision 2: any engine error (1x or 2x), gate b', any stratum "disagree", or any
    decision-2 floor row is a stop. "not informative" alone is not."""
    reasons = []
    if n_engine_errors_1x:
        reasons.append(f"{n_engine_errors_1x} engine evaluation error(s) at 1x")
    if n_engine_errors_2x:
        reasons.append(f"{n_engine_errors_2x} engine evaluation error(s) at 2x")
    if gate_outcome != "pass":
        reasons.append(f"gate outcome {gate_outcome}")
    for stratum, cls in classifications.items():
        if cls == "disagree":
            reasons.append(f"stratum {stratum} classified disagree")
    if floor_stop_rows:
        reasons.append(f"{len(floor_stop_rows)} floor row(s) above the floor with |engine - valid M1 or M3| > "
                       f"max_abs (decision 2): {', '.join(floor_stop_rows)}")
    return {"outcome": "stop" if reasons else "no stop", "reasons": reasons}


# --- rows and tables -------------------------------------------------------------------------------------
def _tables(cfg: Config) -> Path:
    return cfg.path("tables_dir")


def _rows(cfg: Config) -> pd.DataFrame:
    df = data_mod.official_test_target_cdms(cfg).reset_index(drop=True)
    if len(df) != N_ROWS or df["event_uid"].nunique() != N_ROWS:
        raise ValueError(f"expected {N_ROWS} rows and distinct event_uid, got {len(df)} / {df['event_uid'].nunique()}")
    df["row_index"] = np.arange(len(df))
    df["stratum"] = assign_strata(df["target_log_risk"].to_numpy(float), cfg.pc_spike.risk_strata_edges)
    return df


def _require(cfg: Config, *names: str) -> list[pd.DataFrame]:
    out = []
    for n in names:
        p = _tables(cfg) / f"{PREFIX}{n}.csv"
        if not p.exists():
            raise FileNotFoundError(f"{p} missing: run the earlier H-b step first")
        out.append(pd.read_csv(p, float_precision="round_trip", keep_default_na=False, na_values=[""]))
    return out


def _write(cfg: Config, name: str, df: pd.DataFrame) -> str:
    return str(write_table_atomic(df, _tables(cfg) / f"{PREFIX}{name}.csv", index=False))


# --- steps -----------------------------------------------------------------------------------------------
def step_engine(cfg: Config, pcv: dict) -> tuple[list[str], dict]:
    eng = pcv["engine"]
    nr, na, f = int(eng["n_radial"]), int(eng["n_angular"]), int(eng["refined_factor"])
    mu = float(pcv["constants"]["mu_earth_km3_s2"])
    rows = _rows(cfg)
    recs = []
    for rec in rows.to_dict("records"):
        new = c3a_row({k: float(rec[k]) for k in INPUT_COLS}, mu)
        one = engine_eval(new, n_radial=nr, n_angular=na)
        two = engine_eval(new, n_radial=f * nr, n_angular=f * na)
        recs.append({"row_index": int(rec["row_index"]), "event_uid": rec["event_uid"], "stratum": rec["stratum"],
                     "engine_log10": one["log10_pc_unfloored"], "engine_log10_floored": one["log10_pc"],
                     "engine_error": one["error"], "engine2x_log10": two["log10_pc_unfloored"],
                     "engine2x_error": two["error"]})
    engine = pd.DataFrame(recs)
    sc = []
    for stratum in stratum_labels(cfg.pc_spike.risk_strata_edges):
        g = engine[engine["stratum"] == stratum]
        e_s = self_convergence_e_s(g["engine_log10"], g["engine2x_log10"])
        sc.append({"stratum": stratum, "n": int(len(g)),
                   "n_nonfinite_pairs": int((~np.isfinite(g["engine_log10"] - g["engine2x_log10"])).sum()),
                   "e_s": e_s, "tau_s": tau_s(e_s, pcv["agreement"]) if math.isfinite(e_s) else math.nan})
    return [_write(cfg, "engine", engine), _write(cfg, "self_convergence", pd.DataFrame(sc))], {}


def step_independent(cfg: Config, pcv: dict) -> tuple[list[str], dict]:
    _require(cfg, "engine")
    m1c, m3c = pcv["m1"], pcv["m3"]
    mu = float(pcv["constants"]["mu_earth_km3_s2"])
    rows = _rows(cfg)
    recs = []
    for rec in rows.to_dict("records"):
        seed = m3_seed(pcv, rec["row_index"])
        base = {"row_index": int(rec["row_index"]), "event_uid": rec["event_uid"], "stratum": rec["stratum"],
                "m3_seed": seed}
        try:
            g = geometry_from_row(c3a_row({k: float(rec[k]) for k in INPUT_COLS}, mu))
        except (KeyError, TypeError, ValueError) as exc:
            recs.append({**base, "assembly_error": str(exc), "m1_log10": math.nan, "m1_converged": False,
                         "m1_ier": -2, "m3_log10": math.nan, "m3_rel_se": math.nan, "m3_n_used": 0,
                         "m3_escalated": False, "m3_informative": False})
            continue
        m1 = log10_pc_m1(g, epsrel=float(m1c["epsrel"]), limit=int(m1c["limit"]),
                         peak_grid_points=int(m1c["peak_grid_points"]))
        m3 = log10_pc_m3(g, seed=seed, n_samples=int(m3c["n_samples"]), n_escalated=int(m3c["n_escalated"]),
                         rel_se_target=float(m3c["rel_se_target"]), chunk=int(m3c["chunk"]))
        recs.append({**base, "assembly_error": "", "m1_log10": m1.log10_pc if m1.converged else math.nan,
                     "m1_converged": m1.converged, "m1_ier": m1.ier,
                     "m3_log10": m3.log10_pc if m3.informative else math.nan, "m3_rel_se": m3.rel_se,
                     "m3_n_used": m3.n_used, "m3_escalated": m3.escalated, "m3_informative": m3.informative})
    return [_write(cfg, "independent", pd.DataFrame(recs))], {}


def step_compare(cfg: Config, pcv: dict) -> tuple[list[str], dict]:
    agreement = pcv["agreement"]
    policy = agreement.get("missing_independent_value_policy")
    engine, sc, ind = _require(cfg, "engine", "self_convergence", "independent")
    df = engine.merge(ind, on=["row_index", "event_uid", "stratum"], validate="one_to_one")
    for c in ("engine_error", "engine2x_error", "assembly_error"):
        df[c] = df[c].fillna("").astype(str)
    df["d_m1"] = df["engine_log10"] - df["m1_log10"]
    df["d_m3"] = df["engine_log10"] - df["m3_log10"]
    gate = m1_m3_gate(df["m1_log10"], df["m3_log10"], float(pcv["gate_m1_m3"]["max_median_abs_dlog10"]))
    rows, oot, excl, cls = [], [], [], {}
    for stratum in stratum_labels(cfg.pc_spike.risk_strata_edges):
        g = df[df["stratum"] == stratum]
        tau = float(sc.loc[sc["stratum"] == stratum, "tau_s"].iloc[0])
        res = classify_stratum(g["d_m1"].to_numpy(float), g["d_m3"].to_numpy(float),
                               (g["engine_error"] != "").to_numpy(bool), tau=tau, agreement=agreement,
                               missing_policy=policy, m1_lacks=~np.isfinite(g["m1_log10"].to_numpy(float)),
                               m3_lacks=~np.isfinite(g["m3_log10"].to_numpy(float)))
        cls[stratum] = res["classification"]
        rows.append({"stratum": stratum, "gate_outcome": gate["outcome"],
                     **{k: (len(v) if isinstance(v, list) else v) for k, v in res.items()
                        if not k.startswith("out_of_tolerance")}})
        for tag in ("m1", "m3"):
            for i in res[f"out_of_tolerance_{tag}"]:
                r = g.iloc[i]
                oot.append({"stratum": stratum, "method": tag.upper(), "event_uid": r["event_uid"],
                            "row_index": int(r["row_index"]), "engine_log10": r["engine_log10"],
                            "engine_error": r["engine_error"], "method_log10": r[f"{tag}_log10"],
                            "dlog10": r[f"d_{tag}"]})
            for i in res[f"excluded_{tag}"]:
                r = g.iloc[i]
                if r["assembly_error"]:
                    reason = f"input assembly error: {r['assembly_error']}"
                elif tag == "m1":
                    reason = f"M1 non-convergence (quad ier {int(r['m1_ier'])})"
                else:
                    reason = f"M3 not informative (rel SE {r['m3_rel_se']:.4g} at n {int(r['m3_n_used'])})"
                excl.append({"stratum": stratum, "method": tag.upper(), "event_uid": r["event_uid"],
                             "row_index": int(r["row_index"]), "reason": reason})
    floor_label = stratum_labels(cfg.pc_spike.risk_strata_edges)[0]
    fdf = df.assign(m1_valid=df["m1_converged"].astype(bool) & np.isfinite(df["m1_log10"].to_numpy(float)),
                    m3_valid=df["m3_informative"].astype(bool) & np.isfinite(df["m3_log10"].to_numpy(float)))
    floor = floor_descriptive(fdf, floor_label=floor_label, floor_value=float(cfg.target.floor_sentinel_value),
                              tau=float(sc.loc[sc["stratum"] == floor_label, "tau_s"].iloc[0]),
                              max_abs=float(agreement["max_abs_any"]))
    outcome = hb_outcome(n_engine_errors_1x=int((df["engine_error"] != "").sum()),
                         n_engine_errors_2x=int((df["engine2x_error"] != "").sum()),
                         gate_outcome=gate["outcome"], classifications=cls,
                         floor_stop_rows=floor["rows_above_gt_max_abs"])
    floor_tab = pd.DataFrame([{k: (";".join(v) if isinstance(v, list) else v) for k, v in floor.items()}])
    excl_cols = ["stratum", "method", "event_uid", "row_index", "reason"]
    oot_cols = ["stratum", "method", "event_uid", "row_index", "engine_log10", "engine_error", "method_log10",
                "dlog10"]
    written = [_write(cfg, "gate", pd.DataFrame([gate])), _write(cfg, "agreement", pd.DataFrame(rows)),
               _write(cfg, "out_of_tolerance", pd.DataFrame(oot, columns=oot_cols)),
               _write(cfg, "excluded", pd.DataFrame(excl, columns=excl_cols)),
               _write(cfg, "floor_descriptive", floor_tab)]
    return written, {"outcome": outcome}


_STEP_FUNCS = {"engine": step_engine, "independent": step_independent, "compare": step_compare}


# --- guard and provenance ---------------------------------------------------------------------------------
def verify_hb_prereg(prereg_commit: str | None, *, yaml_path: str | Path | None = None,
                     repo: str | Path = REPO_ROOT) -> dict:
    """Refuse unless (1) ``prereg_commit`` is given and a commit, (2) an ancestor of HEAD, (3) its DECISIONS.md holds
    the H-b pre-registration heading as a whole heading line, and (4) the validation YAML in use has the canonical
    SHA-256 recorded at that commit, which must be the pre-registered ``YAML_SHA256``."""
    repo = Path(repo)
    if not prereg_commit:
        raise PreregGuardError("every H-b step reads real data or its products: --prereg-commit <sha> is required")
    sha = _resolve_commit(repo, prereg_commit)
    if not _is_ancestor(repo, sha):
        raise PreregGuardError(f"pre-registration commit {sha[:12]} is not an ancestor of HEAD")
    dec = _git(repo, "show", f"{sha}:DECISIONS.md")
    headings = {ln.rstrip() for ln in dec.stdout.decode("utf-8", "replace").splitlines()} if dec.returncode == 0 else set()
    if HB_HEADING not in headings:
        raise PreregGuardError(f"DECISIONS.md at {sha[:12]} does not hold the H-b heading line {HB_HEADING!r}")
    blob = _git(repo, "show", f"{sha}:{PCV_CONFIG_REPO_PATH}")
    if blob.returncode != 0:
        raise PreregGuardError(f"{PCV_CONFIG_REPO_PATH} does not exist at {sha[:12]}")
    recorded = canonical_sha256(blob.stdout)
    in_use = canonical_sha256(Path(yaml_path or repo / PCV_CONFIG_REPO_PATH).read_bytes())
    if recorded != YAML_SHA256 or in_use != recorded:
        raise PreregGuardError(f"validation YAML sha256 in use {in_use[:16]}..., at {sha[:12]} {recorded[:16]}...; "
                               f"pre-registered {YAML_SHA256[:16]}...")
    head = _git(repo, "rev-parse", "HEAD").stdout.decode("ascii", "replace").strip()
    return {"prereg_commit": sha, "head": head, "pc_validation_yaml_sha256": recorded}


def _input_sha256(cfg: Config) -> str | None:
    p = REPO_ROOT / PRIVATE_REL
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def run_step(cfg: Config, step: str, *, prereg_commit: str | None, pcv_path: str | Path | None = None,
             repo: str | Path = REPO_ROOT) -> list[str]:
    """Run one H-b step behind the guard; write its tables and ``pcvc3a_provenance_<step>.json``."""
    if step not in _STEP_FUNCS:
        raise ValueError(f"unknown step {step!r}; expected one of {STEPS}")
    yaml_path = Path(pcv_path) if pcv_path else Path(repo) / PCV_CONFIG_REPO_PATH
    guard = verify_hb_prereg(prereg_commit, yaml_path=yaml_path, repo=repo)
    pcv, digest = load_pcv_config(yaml_path)
    if digest != guard["pc_validation_yaml_sha256"]:
        raise PreregGuardError("the validation YAML changed between the guard and the load")
    written, extra = _STEP_FUNCS[step](cfg, pcv)
    rec = {"step": step, "pc_validation_yaml_sha256": digest, "base_config_hash": cfg.config_hash,
           "git_commit": guard["head"], "prereg_commit": guard["prereg_commit"],
           "input_test_data_private_sha256": _input_sha256(cfg), "python": sys.version,
           "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tables": written, **extra}
    path = _tables(cfg) / f"{PREFIX}provenance_{step}.json"
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    tmp.replace(path)
    return written
