"""Tests for H-b: independent M1 and M3 on C3a-assembled official-test target CDMs at s = 1.

Pre-registered in DECISIONS.md, "PRE-REGISTRATION: H-b, independent M1 and M3 on C3a-assembled official-test
target CDMs at s = 1 (E14 re-run under C3a)" (2026-12-06), section J, tests 1-11, plus Sidh's decision 2.
SYNTHETIC rows only: the loader and the tables directory are replaced, so no real event is read.
"""

from __future__ import annotations

import math
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from kelvins_conformal.config import REPO_ROOT
from kelvins_conformal.labelnoise import pc_independent as pi
from kelvins_conformal.models import pc_validation_runner as pvr
from kelvins_conformal.models import pcv_c3a_hb as hb

MU = 398600.4418
EDGES = [-30.0, -15.0, -10.0, -6.0, 0.0]
C_KEYS = ("c_sigma_r", "c_sigma_t", "c_sigma_n", "c_ct_r", "c_cn_r", "c_cn_t")
YAML_REL = "config/experiments/pc_validation.yaml"
FLOOR = "floor (== -30)"


# --- synthetic rows -----------------------------------------------------------------------------------
def _row(**over) -> dict:
    """One synthetic target CDM with an offset chaser (nonzero relative position and velocity)."""
    d = {"relative_position_r": 120.0, "relative_position_t": 40.0, "relative_position_n": -60.0,
         "relative_velocity_r": 30.0, "relative_velocity_t": -900.0, "relative_velocity_n": 2500.0,
         "t_sigma_r": 40.0, "t_sigma_t": 300.0, "t_sigma_n": 30.0, "t_ct_r": 0.1, "t_cn_r": -0.2, "t_cn_t": 0.05,
         "c_sigma_r": 60.0, "c_sigma_t": 500.0, "c_sigma_n": 50.0, "c_ct_r": -0.3, "c_cn_r": 0.1, "c_cn_t": 0.2,
         "t_span": 5.0, "c_span": 3.0, "t_j2k_sma": 7000.0}
    d.update(over)
    return d


def _frame(n_per: int = 3, seed: int = 7) -> pd.DataFrame:
    """Synthetic official-test target CDMs, n_per per published band, as the loader returns them."""
    rng = np.random.default_rng(seed)
    reported = [-30.0] * n_per
    for lo, hi in ((-30, -15), (-15, -10), (-10, -6), (-6, 0)):
        reported += list(np.linspace(lo + 0.5, hi - 0.5, n_per))
    n = len(reported)
    rows = []
    for _ in range(n):
        rows.append(_row(relative_position_r=float(rng.normal(0, 300)), relative_position_t=float(rng.normal(0, 300)),
                         relative_position_n=float(rng.normal(0, 300)),
                         relative_velocity_r=float(rng.normal(0, 4000)), relative_velocity_t=float(rng.normal(0, 4000)),
                         relative_velocity_n=float(rng.normal(0, 4000)), t_j2k_sma=float(rng.uniform(6800, 7400))))
    df = pd.DataFrame(rows)
    df["target_log_risk"] = np.asarray(reported, float)
    df["event_uid"] = [f"test_{i}" for i in range(n)]
    df["max_risk_estimate"] = -20.0
    df["max_risk_scaling"] = 2.0
    return df


# --- 1. reuse, not copies ---------------------------------------------------------------------------------
def test_imported_functions_are_the_tagged_objects():
    for name in ("apply_convention", "engine_eval", "self_convergence_e_s", "tau_s", "m1_m3_gate",
                 "classify_stratum", "assign_strata", "load_pcv_config", "canonical_sha256", "_resolve_commit",
                 "_is_ancestor"):
        assert getattr(hb, name) is getattr(pvr, name), name
    for name in ("geometry_from_row", "log10_pc_m1", "log10_pc_m3"):
        assert getattr(hb, name) is getattr(pi, name), name


# --- 2. the C3a row ----------------------------------------------------------------------------------------
def test_c3a_row_differs_in_exactly_the_six_chaser_covariance_fields():
    row = _row()
    new = hb.c3a_row(row, MU)
    changed = {k for k in row if new[k] != row[k]}
    assert changed == set(C_KEYS)
    assert set(new) == set(row)


def test_c3a_row_refuses_a_transform_that_changes_other_fields(monkeypatch):
    def bad(row, conv_id, *, mu_km3_s2):
        new = dict(row)
        new["t_span"] = 99.0
        return new, 1.0
    monkeypatch.setattr(hb, "apply_convention", bad)
    with pytest.raises(AssertionError):
        hb.c3a_row(_row(), MU)


def test_c3a_row_refuses_a_scale_other_than_one(monkeypatch):
    monkeypatch.setattr(hb, "apply_convention", lambda row, conv_id, *, mu_km3_s2: (dict(row), 2.0))
    with pytest.raises(AssertionError):
        hb.c3a_row(_row(), MU)


# --- 3. independent assembly on the C3a row ---------------------------------------------------------------
def test_geometry_on_the_c3a_row_is_the_target_plus_rotated_chaser_covariance():
    row = _row()
    g0 = pi.geometry_from_row(row)
    g3 = pi.geometry_from_row(hb.c3a_row(row, MU))
    assert (g3.sx, g3.sy) != pytest.approx((g0.sx, g0.sy), rel=1e-6)
    rot = pvr.c3a_source_rotation(row, mu_km3_s2=MU)
    keys = ("sigma_r", "sigma_t", "sigma_n", "ct_r", "cn_r", "cn_t")
    ct = pi.rtn_position_covariance(*[row[f"t_{k}"] for k in keys])
    cc = pi.rtn_position_covariance(*[row[f"c_{k}"] for k in keys])
    cov = ct + rot @ cc @ rot.T
    r = np.array([row[f"relative_position_{a}"] for a in "rtn"])
    v = np.array([row[f"relative_velocity_{a}"] for a in "rtn"])
    basis = pi.encounter_basis(r, v)
    hand = pi.plane_geometry(basis @ r, basis @ cov @ basis.T, 0.5 * (row["t_span"] + row["c_span"]))
    for a, b in ((g3.mx, hand.mx), (g3.my, hand.my), (g3.sx, hand.sx), (g3.sy, hand.sy), (g3.hbr, hand.hbr)):
        assert a == pytest.approx(b, rel=1e-9, abs=1e-9)


# --- the steps on synthetic rows ----------------------------------------------------------------------------
def _git(repo, *args):
    out = subprocess.run(["git", "-c", "user.name=hb-test", "-c", "user.email=hb-test@example.invalid", *args],
                         cwd=repo, check=True, capture_output=True)
    return out.stdout.decode("ascii", "replace").strip()


def _decisions(lines):
    return "# Decisions (synthetic test repository)" + "".join("\n\n" + ln + "\ntext" for ln in lines) + "\n"


def make_repo(root: Path, yaml_bytes: bytes, decisions: str | None = None):
    root.mkdir(parents=True)
    _git(root, "init", "-q")
    (root / "DECISIONS.md").write_text(decisions if decisions is not None else _decisions([hb.HB_HEADING]),
                                       encoding="utf-8")
    yp = root / YAML_REL
    yp.parent.mkdir(parents=True)
    yp.write_bytes(yaml_bytes)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "pre-registration")
    return root, _git(root, "rev-parse", "HEAD"), yp


@pytest.fixture
def real_yaml_bytes():
    return (REPO_ROOT / YAML_REL).read_bytes()


@pytest.fixture
def synthetic(tmp_path, monkeypatch):
    """Synthetic loader and tables directory; a shrunk-budget copy of the YAML whose hash the module accepts."""
    import yaml

    from kelvins_conformal import data as data_mod
    from kelvins_conformal.config import load_config

    frame = _frame()
    tables = tmp_path / "tables"
    tables.mkdir()
    monkeypatch.setattr(data_mod, "official_test_target_cdms", lambda cfg: frame.copy())
    monkeypatch.setattr(hb, "_tables", lambda cfg: tables)
    monkeypatch.setattr(hb, "N_ROWS", len(frame))
    pcv, _ = pvr.load_pcv_config()
    pcv["m3"].update({"n_samples": 20_000, "n_escalated": 40_000, "chunk": 10_000})
    small = yaml.safe_dump(pcv).encode("utf-8")
    monkeypatch.setattr(hb, "YAML_SHA256", pvr.canonical_sha256(small))
    repo, sha, yp = make_repo(tmp_path / "repo", small)
    return load_config(), tables, repo, sha, yp, frame


def _run_all(synthetic):
    cfg, tables, repo, sha, yp, _ = synthetic
    for step in hb.STEPS:
        hb.run_step(cfg, step, prereg_commit=sha, pcv_path=yp, repo=repo)
    return tables


def _read(tables, name):
    return pd.read_csv(tables / f"pcvc3a_{name}.csv", float_precision="round_trip")


# --- 4. the engine value is engine_eval on the C3a row -----------------------------------------------------
def test_engine_values_equal_engine_eval_on_the_c3a_row_exactly(synthetic):
    cfg, tables, repo, sha, yp, frame = synthetic
    hb.run_step(cfg, "engine", prereg_commit=sha, pcv_path=yp, repo=repo)
    eng = _read(tables, "engine")
    assert len(eng) == len(frame)
    for rec, got, got2 in zip(frame.to_dict("records"), eng["engine_log10"], eng["engine2x_log10"], strict=True):
        new, scale = pvr.apply_convention(rec, "C3a", mu_km3_s2=MU)
        assert scale == 1.0
        want = pvr.engine_eval(new, n_radial=200, n_angular=360)["log10_pc_unfloored"]
        want2 = pvr.engine_eval(new, n_radial=400, n_angular=720)["log10_pc_unfloored"]
        assert got == want and got2 == want2


# --- 5. seeds ------------------------------------------------------------------------------------------------
def test_m3_seed_is_42_plus_loader_position_and_recorded(synthetic):
    tables = _run_all(synthetic)
    ind = _read(tables, "independent")
    assert ind["row_index"].tolist() == list(range(len(ind)))
    assert ind["m3_seed"].tolist() == [42 + i for i in range(len(ind))]
    pcv, _ = pvr.load_pcv_config()
    assert hb.m3_seed(pcv, 0) == 42 and hb.m3_seed(pcv, 2166) == 2208


# --- 6. the outcome flag ---------------------------------------------------------------------------------------
def _outcome(**over):
    args = {"n_engine_errors_1x": 0, "n_engine_errors_2x": 0, "gate_outcome": "pass",
            "classifications": {FLOOR: "not informative", "(-6, 0]": "agree"}, "floor_stop_rows": []}
    args.update(over)
    return hb.hb_outcome(**args)


def test_outcome_stops_on_engine_errors_gate_and_disagreement_only():
    assert _outcome()["outcome"] == "no stop"                        # "not informative" alone does not stop
    assert _outcome(n_engine_errors_1x=1)["outcome"] == "stop"
    assert _outcome(n_engine_errors_2x=1)["outcome"] == "stop"
    assert _outcome(gate_outcome="b'")["outcome"] == "stop"
    assert _outcome(classifications={"(-6, 0]": "disagree"})["outcome"] == "stop"
    assert len(_outcome(n_engine_errors_1x=1, gate_outcome="b'")["reasons"]) == 2


# --- 7. and 11. the floor rows that could reach an E14 label (descriptive counts; decision 2) -------------------
def _floor_df(rows):
    cols = ["event_uid", "stratum", "engine_log10", "m1_log10", "m1_valid", "m3_log10", "m3_valid"]
    return pd.DataFrame(rows, columns=cols)


FLOOR_ROWS = [
    # all below -30, large difference: cannot reach a label
    ("a", FLOOR, -80.0, -79.0, True, -79.0, True),
    # engine above -30, M1 differs by 0.2 > 0.1: a decision-2 stop row
    ("b", FLOOR, -29.0, -29.2, True, -29.0, True),
    # M3 above -30, engine below, difference 0.05: above, within 0.1 but over tau 0.01
    ("c", FLOOR, -30.03, -30.03, True, -29.98, True),
    # engine above -30, the only differing method is invalid: not compared
    ("d", FLOOR, -29.0, -27.0, False, -29.0, True),
    # not a floor row: ignored
    ("e", "(-6, 0]", -3.0, -1.0, True, -1.0, True),
]


def test_floor_descriptive_counts():
    got = hb.floor_descriptive(_floor_df(FLOOR_ROWS), floor_label=FLOOR, floor_value=-30.0, tau=0.01, max_abs=0.1)
    assert got["n_floor"] == 4
    assert got["n_above_floor"] == 3                                  # b, c, d
    assert got["n_above_gt_tau"] == 2                                 # b (0.2), c (0.05)
    assert got["n_above_gt_max_abs"] == 1                             # b only
    assert got["rows_above_gt_max_abs"] == ["b"]


def test_decision_2_floor_row_stops_whatever_the_classification():
    stop_rows = hb.floor_descriptive(_floor_df(FLOOR_ROWS), floor_label=FLOOR, floor_value=-30.0, tau=0.01,
                                     max_abs=0.1)["rows_above_gt_max_abs"]
    for cls in ("not informative", "agree"):
        out = _outcome(classifications={FLOOR: cls}, floor_stop_rows=stop_rows)
        assert out["outcome"] == "stop"
    below_only = hb.floor_descriptive(_floor_df(FLOOR_ROWS[:1] + FLOOR_ROWS[3:]), floor_label=FLOOR,
                                      floor_value=-30.0, tau=0.01, max_abs=0.1)
    assert below_only["rows_above_gt_max_abs"] == []                  # a: below -30; d: invalid M1 not compared
    assert _outcome(floor_stop_rows=below_only["rows_above_gt_max_abs"])["outcome"] == "no stop"


# --- 8. the guard -------------------------------------------------------------------------------------------------
def test_guard_passes_and_refuses(tmp_path, real_yaml_bytes):
    repo, sha, yp = make_repo(tmp_path / "ok", real_yaml_bytes)
    got = hb.verify_hb_prereg(sha, yaml_path=yp, repo=repo)
    assert got["prereg_commit"] == sha and got["pc_validation_yaml_sha256"] == hb.YAML_SHA256
    with pytest.raises(pvr.PreregGuardError, match="required"):
        hb.verify_hb_prereg(None, yaml_path=yp, repo=repo)
    # a non-ancestor
    _git(repo, "checkout", "-q", "-b", "side")
    (repo / "x.txt").write_text("side", encoding="utf-8")
    _git(repo, "add", "x.txt")
    _git(repo, "commit", "-q", "-m", "side")
    side = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", sha)
    with pytest.raises(pvr.PreregGuardError, match="not an ancestor"):
        hb.verify_hb_prereg(side, yaml_path=yp, repo=repo)
    # a changed YAML
    edited = tmp_path / "edited.yaml"
    edited.write_bytes(real_yaml_bytes.replace(b"rel_se_target: 0.005", b"rel_se_target: 0.01"))
    with pytest.raises(pvr.PreregGuardError, match="YAML"):
        hb.verify_hb_prereg(sha, yaml_path=edited, repo=repo)


def test_guard_refuses_a_missing_heading_and_a_mention(tmp_path, real_yaml_bytes):
    repo, sha, yp = make_repo(tmp_path / "missing", real_yaml_bytes, decisions=_decisions(["### some other entry"]))
    with pytest.raises(pvr.PreregGuardError, match="heading"):
        hb.verify_hb_prereg(sha, yaml_path=yp, repo=repo)
    mention = "# Decisions\n\nA sentence that quotes " + hb.HB_HEADING + " without being a heading.\n"
    repo, sha, yp = make_repo(tmp_path / "mention", real_yaml_bytes, decisions=mention)
    with pytest.raises(pvr.PreregGuardError, match="heading"):
        hb.verify_hb_prereg(sha, yaml_path=yp, repo=repo)


def test_run_step_refuses_before_writing_anything(synthetic):
    cfg, tables, repo, sha, yp, _ = synthetic
    with pytest.raises(pvr.PreregGuardError):
        hb.run_step(cfg, "engine", prereg_commit=None, pcv_path=yp, repo=repo)
    assert not list(tables.iterdir())


def test_cli_refuses_without_a_prereg_commit():
    from typer.testing import CliRunner

    from kelvins_conformal.cli import app
    res = CliRunner().invoke(app, ["pc-validate-c3a", "engine"])
    assert res.exit_code == 3


# --- 9. the files section J lists as unchanged -----------------------------------------------------------------
UNCHANGED = ("src/kelvins_conformal/labelnoise/pc_foster.py",
             "src/kelvins_conformal/models/pc_validation_runner.py", "src/kelvins_conformal/labelnoise/rescale.py",
             "src/kelvins_conformal/data.py", "config/experiments/pc_validation.yaml", "config/default.yaml")
# pc_independent.py left the list above by the H-b amendment of 2026-12-06 (DECISIONS.md, "AMENDMENT to the H-b
# pre-registration (5be8c03): one fix in pc_independent.py log10_pc_m1 (M1 non-convergence)"): exactly one line,
# a fourth quad output element read as non-convergence (ier = 1). Its blob hash is pinned instead.
PC_INDEPENDENT = "src/kelvins_conformal/labelnoise/pc_independent.py"
PC_INDEPENDENT_BLOB_TAG = "5db5898fabf2b12ced68cd281a1e6e88a7593c46"      # pcv-code-v3
PC_INDEPENDENT_BLOB_FIXED = "491e2a14419f5e02b1c7aa54032ffa7819d32d6a"    # after the one-line fix


def test_listed_files_are_unchanged_from_pcv_code_v3():
    tag = subprocess.run(["git", "rev-parse", "--verify", "-q", "pcv-code-v3^{commit}"], cwd=REPO_ROOT,
                         capture_output=True, text=True)
    if tag.returncode != 0:
        pytest.skip("tag pcv-code-v3 not available in this clone")
    r = subprocess.run(["git", "diff", "--quiet", "pcv-code-v3", "--", *UNCHANGED], cwd=REPO_ROOT)
    assert r.returncode == 0


def test_pc_independent_is_the_tag_file_plus_the_amended_line_only():
    tag = subprocess.run(["git", "rev-parse", "--verify", "-q", "pcv-code-v3^{commit}"], cwd=REPO_ROOT,
                         capture_output=True, text=True)
    if tag.returncode != 0:
        pytest.skip("tag pcv-code-v3 not available in this clone")
    at_tag = subprocess.run(["git", "rev-parse", f"pcv-code-v3:{PC_INDEPENDENT}"], cwd=REPO_ROOT,
                            capture_output=True, text=True).stdout.strip()
    assert at_tag == PC_INDEPENDENT_BLOB_TAG
    now = subprocess.run(["git", "hash-object", PC_INDEPENDENT], cwd=REPO_ROOT, capture_output=True,
                         text=True).stdout.strip()
    assert now == PC_INDEPENDENT_BLOB_FIXED
    diff = subprocess.run(["git", "diff", "--unified=0", "pcv-code-v3", "--", PC_INDEPENDENT], cwd=REPO_ROOT,
                          capture_output=True, text=True).stdout
    changed = [ln for ln in diff.splitlines() if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
    assert changed == ["-    val, abserr, ier = float(out[0]), float(out[1]), (int(out[3]) if len(out) > 3 else 0)",
                       "+    val, abserr, ier = float(out[0]), float(out[1]), (1 if len(out) > 3 else 0)"]


def test_validation_yaml_has_the_pre_registered_hash(real_yaml_bytes):
    assert pvr.canonical_sha256(real_yaml_bytes) == hb.YAML_SHA256 == (
        "7c59124f9934cb89934e81b4cc90a3223e14f7ba9d85c4c9b2ae966260977a72")


# --- 10. outputs ---------------------------------------------------------------------------------------------------
def test_steps_write_only_pcvc3a_tables_and_provenance(synthetic):
    tables = _run_all(synthetic)
    names = sorted(p.name for p in tables.iterdir())
    assert names and all(n.startswith("pcvc3a_") for n in names)
    for want in ("engine", "self_convergence", "independent", "gate", "agreement", "out_of_tolerance", "excluded",
                 "floor_descriptive"):
        assert f"pcvc3a_{want}.csv" in names
    for step in hb.STEPS:
        assert f"pcvc3a_provenance_{step}.json" in names


def test_module_never_names_the_conventions_table():
    src = Path(hb.__file__).read_text(encoding="utf-8")
    assert "pcv_conventions" not in src


def test_engine_table_carries_no_reported_label(synthetic):
    tables = _run_all(synthetic)
    for name in ("engine", "independent"):
        cols = set(_read(tables, name).columns)
        assert not cols & {"target_log_risk", "reported", "risk"}


def test_compare_records_the_outcome_and_strata(synthetic):
    import json

    tables = _run_all(synthetic)
    agr = _read(tables, "agreement")
    assert agr["stratum"].tolist() == pvr.stratum_labels(EDGES)
    prov = json.loads((tables / "pcvc3a_provenance_compare.json").read_text(encoding="utf-8"))
    assert prov["outcome"]["outcome"] in ("stop", "no stop")
    assert isinstance(prov["outcome"]["reasons"], list)
    sc = _read(tables, "self_convergence")
    for e, t in zip(sc["e_s"], sc["tau_s"], strict=True):
        assert math.isfinite(e) and t == max(0.01, 3.0 * e)


def test_steps_are_deterministic_on_synthetic_rows(synthetic, tmp_path, monkeypatch):
    tables = _run_all(synthetic)
    first = {p.name: p.read_bytes() for p in tables.glob("pcvc3a_*.csv")}
    second_dir = tmp_path / "second"
    second_dir.mkdir()
    monkeypatch.setattr(hb, "_tables", lambda cfg: second_dir)
    _run_all(synthetic)
    second = {p.name: p.read_bytes() for p in second_dir.glob("pcvc3a_*.csv")}
    assert first == second
