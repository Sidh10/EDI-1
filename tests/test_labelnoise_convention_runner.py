"""Tests for Stage 2 of the E14 re-run under C3a (DECISIONS.md, ae2cb9a section I, tests 1-12, and the H-b linking
amendment 77ace8b). SYNTHETIC data only: no real event, label or table is read.
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from kelvins_conformal.config import REPO_ROOT
from kelvins_conformal.labelnoise import conventions_e14 as conv
from kelvins_conformal.labelnoise import rescale as rs
from kelvins_conformal.models import labelnoise_convention_runner as lcr
from kelvins_conformal.models import pc_validation_runner as pvr

MU = 398600.4418
C_KEYS = ("c_sigma_r", "c_sigma_t", "c_sigma_n", "c_ct_r", "c_cn_r", "c_cn_t")
YAML_REL = "config/experiments/pc_validation.yaml"


def _row(**over) -> dict:
    d = {"relative_position_r": 120.0, "relative_position_t": 40.0, "relative_position_n": -60.0,
         "relative_velocity_r": 30.0, "relative_velocity_t": -900.0, "relative_velocity_n": 2500.0,
         "t_sigma_r": 40.0, "t_sigma_t": 300.0, "t_sigma_n": 30.0, "t_ct_r": 0.1, "t_cn_r": -0.2, "t_cn_t": 0.05,
         "c_sigma_r": 60.0, "c_sigma_t": 500.0, "c_sigma_n": 50.0, "c_ct_r": -0.3, "c_cn_r": 0.1, "c_cn_t": 0.2,
         "t_span": 5.0, "c_span": 3.0, "t_j2k_sma": 7000.0}
    d.update(over)
    return d


def _frame(n: int = 6, seed: int = 3) -> pd.DataFrame:
    """Synthetic target CDMs as the loader returns them (extra non-input columns included)."""
    rng = np.random.default_rng(seed)
    rows = [_row(relative_position_r=float(rng.normal(0, 300)), relative_position_t=float(rng.normal(0, 300)),
                 relative_position_n=float(rng.normal(0, 300)), relative_velocity_r=float(rng.normal(0, 4000)),
                 relative_velocity_t=float(rng.normal(0, 4000)), relative_velocity_n=float(rng.normal(0, 4000)),
                 t_j2k_sma=float(rng.uniform(6800, 7400))) for _ in range(n)]
    df = pd.DataFrame(rows)
    df["event_uid"] = [f"test_{i}" for i in range(n)]
    df["target_log_risk"] = np.linspace(-29.0, -1.0, n)
    df.loc[0, "target_log_risk"] = -30.0                     # one floor event (anchored arm undefined)
    df["mission_id"] = pd.array(["a"] * n, dtype="string")    # a text column, as the real loader has
    return df


# --- 1. reuse, not copy ---------------------------------------------------------------------------------
def test_conventions_module_reuses_the_tagged_transform():
    assert conv.apply_convention is pvr.apply_convention


# --- 2. the C3a frame ----------------------------------------------------------------------------------------
def test_c3a_frame_differs_from_c0_in_exactly_the_six_chaser_covariance_fields():
    f = _frame()
    g = conv.c3a_target_frame(f, MU)
    assert list(g.columns) == list(f.columns) and len(g) == len(f)
    changed = {c for c in f.columns if not f[c].equals(g[c])}
    assert changed == set(C_KEYS)
    for c in C_KEYS:
        assert (f[c].to_numpy(float) != g[c].to_numpy(float)).all()


# --- 3. the C3a label at s = 1 is the engine on the C3a row -----------------------------------------------------
def test_c3a_label_at_s1_equals_engine_eval_on_the_c3a_row():
    f = _frame()
    labels = lcr.compute_labels(conv.c3a_target_frame(f, MU), [0.8, 1.0, 1.2], floor=-30.0, n_radial=200,
                                n_angular=360)
    at1 = labels[np.isclose(labels["scale"], 1.0)].set_index("event_uid")["log10_pc_unfloored"]
    for rec in f.to_dict("records"):
        new, scale = pvr.apply_convention(rec, "C3a", mu_km3_s2=MU)
        assert scale == 1.0
        want = pvr.engine_eval(new, n_radial=200, n_angular=360)["log10_pc_unfloored"]
        assert at1[rec["event_uid"]] == want


# --- 4. the C0 path is rescale.regenerate_labels --------------------------------------------------------------------
def test_c0_labels_are_regenerate_labels_exactly():
    f = _frame()
    got = lcr.compute_labels(f, [0.8, 1.0, 1.2], floor=-30.0, n_radial=200, n_angular=360)
    want = rs.regenerate_labels(f, [0.8, 1.0, 1.2], floor_sentinel=-30.0, n_radial=200, n_angular=360)
    pd.testing.assert_frame_equal(got, want, check_exact=True)


# --- 5. E6: the anchored arm at s = 1 is identical across conventions ------------------------------------------------
def test_anchored_arm_at_s1_is_identical_across_conventions():
    f = _frame()
    l0 = lcr.compute_labels(f, [0.8, 1.0, 1.2], floor=-30.0, n_radial=200, n_angular=360)
    l3 = lcr.compute_labels(conv.c3a_target_frame(f, MU), [0.8, 1.0, 1.2], floor=-30.0, n_radial=200, n_angular=360)
    a0 = l0[np.isclose(l0["scale"], 1.0)]["y_anchored"].to_numpy(float)
    a3 = l3[np.isclose(l3["scale"], 1.0)]["y_anchored"].to_numpy(float)
    assert np.array_equal(a0, a3, equal_nan=True)
    d0 = l0[np.isclose(l0["scale"], 1.0)]["y_direct"].to_numpy(float)
    d3 = l3[np.isclose(l3["scale"], 1.0)]["y_direct"].to_numpy(float)
    assert not np.array_equal(d0, d3)                        # the direct arm does change


# --- 8. a C3a-undefined row is a loud failure (K4) -------------------------------------------------------------------
@pytest.mark.parametrize("over", [{"t_j2k_sma": 0.0}, {"t_j2k_sma": float("nan")},
                                  {"relative_position_r": 0.0, "relative_position_t": 0.0, "relative_position_n": 0.0,
                                   "relative_velocity_r": 0.0, "relative_velocity_t": 0.0,
                                   "relative_velocity_n": math.sqrt(MU / 7000.0) * 1000.0, "c_cn_t": 5.0}])
def test_c3a_undefined_row_is_a_loud_failure(over):
    f = _frame(3)
    for k, v in over.items():
        f.loc[1, k] = v
    with pytest.raises(ValueError, match="C3a"):
        conv.c3a_target_frame(f, MU)


# --- interval digests (E2 support) ------------------------------------------------------------------------------------
def test_interval_digest_is_the_sha256_of_float64_bytes():
    from kelvins_conformal.conformal.split import Interval
    iv = Interval(lo=np.array([1.0, 2.0]), hi=np.array([3.0, np.inf]))
    lo, hi = lcr.interval_digest(iv)
    assert lo == hashlib.sha256(np.asarray([1.0, 2.0], dtype=np.float64).tobytes()).hexdigest()
    assert hi == hashlib.sha256(np.asarray([3.0, np.inf], dtype=np.float64).tobytes()).hexdigest()


# --- the H-b linking check (amendment 77ace8b) --------------------------------------------------------------------------
def _labels_s1(values: dict) -> pd.DataFrame:
    rows = [{"event_uid": u, "scale": s, "log10_pc_unfloored": v if s == 1.0 else -99.0}
            for u, v in values.items() for s in (0.8, 1.0)]
    return pd.DataFrame(rows)


def _hb_files(tmp_path, values: dict, *, record_sha: str | None = None):
    eng = tmp_path / "pcvc3a_engine.csv"
    pd.DataFrame({"row_index": range(len(values)), "event_uid": list(values), "stratum": "x",
                  "engine_log10": list(values.values())}).to_csv(eng, index=False)
    sha = record_sha or hashlib.sha256(eng.read_bytes()).hexdigest()
    rec = tmp_path / "PCVC3A-hb-v2.sha256.csv"
    pd.DataFrame([{"experiment": "PCVC3A-hb", "path": "reports/tables/pcvc3a_engine.csv", "sha256": sha}]).to_csv(
        rec, index=False)
    return eng, rec


VALS = {"test_0": -35.25, "test_1": -12.5, "test_2": -float("inf"), "test_3": -4.0}


def test_link_check_passes_on_exact_equality(tmp_path):
    eng, rec = _hb_files(tmp_path, VALS)
    assert lcr.check_link(_labels_s1(VALS), eng, rec)["pass_"]


@pytest.mark.parametrize("change", ["value", "nan", "missing", "sha"])
def test_link_check_fails(tmp_path, change):
    hb_vals, lab_vals = dict(VALS), dict(VALS)
    record_sha = None
    if change == "value":
        lab_vals["test_1"] = float(np.nextafter(-12.5, 0.0))
    elif change == "nan":
        hb_vals["test_3"] = float("nan")
    elif change == "missing":
        del hb_vals["test_0"]
    elif change == "sha":
        record_sha = "0" * 64
    eng, rec = _hb_files(tmp_path, hb_vals, record_sha=record_sha)
    assert not lcr.check_link(_labels_s1(lab_vals), eng, rec)["pass_"]


# --- the K7 cross-check --------------------------------------------------------------------------------------------------
def _pcv_file(tmp_path, values: dict, sha_ok=True):
    rows = []
    for u, v in values.items():
        for cid in ("C0", "C3a"):
            rows.append({"set": "official", "sample_index": 0, "event_uid": u, "stratum": "x", "convention": cid,
                         "anchor": "reported", "anchor_value": -5.0, "excluded_k_nonpositive": False,
                         "log10_pc": max(v, -30.0) if cid == "C3a" else 1.0,
                         "log10_pc_unfloored": v if cid == "C3a" else 1.0, "error": "", "within_tol": True})
    rows.append({"set": "e3", "sample_index": 0, "event_uid": "train_1", "stratum": "x", "convention": "C3a",
                 "anchor": "reported", "anchor_value": -5.0, "excluded_k_nonpositive": False, "log10_pc": 0.0,
                 "log10_pc_unfloored": 0.0, "error": "", "within_tol": True})
    p = tmp_path / "pcv_conventions.csv"
    pd.DataFrame(rows).to_csv(p, index=False)
    return p, hashlib.sha256(p.read_bytes()).hexdigest() if sha_ok else "0" * 64


def test_k7_check_passes_and_fails(tmp_path):
    p, sha = _pcv_file(tmp_path, {"test_1": -12.5, "test_3": -4.0})
    labs = _labels_s1(VALS)
    assert lcr.check_k7(labs, p, expected_sha256=sha, n_expected=2)["pass_"]
    bad = _labels_s1({**VALS, "test_3": -4.000000001})
    assert not lcr.check_k7(bad, p, expected_sha256=sha, n_expected=2)["pass_"]
    assert not lcr.check_k7(labs, p, expected_sha256="0" * 64, n_expected=2)["pass_"]
    assert not lcr.check_k7(labs, p, expected_sha256=sha, n_expected=270)["pass_"]


# --- 6, 7, 12: the order of the run, the same intervals, and what a stop writes ---------------------------------------
@pytest.fixture
def fake_run(tmp_path, monkeypatch):
    """Replace every data-touching step of run_e14_conventions with a synthetic fake; record calls."""
    calls = {"coverage": [], "k7": 0, "link": 0}
    ivs_all = {"sentinel": object()}
    monkeypatch.setattr(lcr, "verify_prereg", lambda c, **k: {"prereg_commit": "x", "head": "y",
                                                               "pc_validation_yaml_sha256": lcr.YAML_SHA256})
    monkeypatch.setattr(lcr, "prepare", lambda cfg: SimpleNamespace(target=_frame(3)))
    monkeypatch.setattr(lcr, "check_cache", lambda cfg: {"pass_": True, "sha256": "c"})
    monkeypatch.setattr(lcr, "e3_digests", lambda ctx: {"a": "1"})
    monkeypatch.setattr(lcr, "fit_intervals", lambda cfg, ctx: (ivs_all, [{"p": 1}]))
    monkeypatch.setattr(lcr, "label_set", lambda cfg, ctx, frame: {"labels": pd.DataFrame(), "frame": frame})

    def cov(cfg, ctx, ivs, ls):
        calls["coverage"].append(ivs)
        return pd.DataFrame({"a": [1]}), pd.DataFrame({"d": [1]})
    monkeypatch.setattr(lcr, "coverage_rows", cov)
    monkeypatch.setattr(lcr, "convention_tables", lambda cfg, ctx, ls, raw, dig: {"coverage": pd.DataFrame({"x": [1]}),
                                                                                  "coverage_raw": raw})
    monkeypatch.setattr(lcr, "check_e9", lambda t: {"pass_": True})
    monkeypatch.setattr(lcr, "c3a_target_frame", lambda frame, mu: frame)

    def k7(*a, **k):
        calls["k7"] += 1
        return {"pass_": state["k7"]}

    def link(*a, **k):
        calls["link"] += 1
        return {"pass_": state["link"]}
    monkeypatch.setattr(lcr, "check_k7", k7)
    monkeypatch.setattr(lcr, "check_link", link)
    monkeypatch.setattr(lcr, "check_controls", lambda **k: {"E1": {"pass_": state["controls"]}})
    state = {"k7": True, "link": True, "controls": True}
    out = tmp_path / "out"
    hb = tmp_path / "hb.csv"
    hb.write_text("x", encoding="utf-8")

    def run():
        from kelvins_conformal.config import load_config
        return lcr.run_e14_conventions(load_config(), out_dir=out, hb_engine_csv=hb, prereg_commit="x",
                                       pcv_conventions_csv=tmp_path / "pcv.csv", hb_record=tmp_path / "rec.csv")
    return SimpleNamespace(run=run, calls=calls, state=state, out=out, ivs_all=ivs_all)


def _written(out: Path) -> list[str]:
    return sorted(p.name for p in out.iterdir()) if out.exists() else []


def test_same_interval_objects_feed_both_conventions(fake_run):
    res = fake_run.run()
    assert res["status"] == "complete"
    assert len(fake_run.calls["coverage"]) == 2
    assert all(c is fake_run.ivs_all for c in fake_run.calls["coverage"])
    names = _written(fake_run.out)
    assert "e14c3a_coverage.csv" in names and "e14c0_coverage.csv" in names


def test_k7_mismatch_stops_before_any_c3a_coverage(fake_run):
    fake_run.state["k7"] = False
    res = fake_run.run()
    assert res["status"] == "stopped" and res["stopped_at"] == "K7"
    assert len(fake_run.calls["coverage"]) == 1                     # C0 only
    assert _written(fake_run.out) == ["e14c3a_stage2_facts.json"]


def test_link_mismatch_stops_before_any_c3a_coverage(fake_run):
    fake_run.state["link"] = False
    res = fake_run.run()
    assert res["status"] == "stopped" and res["stopped_at"] == "LINK"
    assert len(fake_run.calls["coverage"]) == 1
    assert _written(fake_run.out) == ["e14c3a_stage2_facts.json"]


def test_failing_negative_control_writes_no_c3a_coverage_table(fake_run):
    fake_run.state["controls"] = False
    res = fake_run.run()
    assert res["status"] == "stopped" and res["stopped_at"] == "controls"
    assert _written(fake_run.out) == ["e14c3a_stage2_facts.json"]
    facts = json.loads((fake_run.out / "e14c3a_stage2_facts.json").read_text(encoding="utf-8"))
    assert facts["checks"]["controls"]["E1"]["pass_"] is False


# --- 9. the guard ----------------------------------------------------------------------------------------------------------
def _git(repo, *args):
    out = subprocess.run(["git", "-c", "user.name=s2-test", "-c", "user.email=s2-test@example.invalid", *args],
                         cwd=repo, check=True, capture_output=True)
    return out.stdout.decode("ascii", "replace").strip()


def _make_repo(root: Path, decisions: str, yaml_bytes: bytes):
    root.mkdir(parents=True)
    _git(root, "init", "-q")
    (root / "DECISIONS.md").write_text(decisions, encoding="utf-8")
    yp = root / YAML_REL
    yp.parent.mkdir(parents=True)
    yp.write_bytes(yaml_bytes)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "pre-registration")
    return root, _git(root, "rev-parse", "HEAD"), yp


def _dec(lines):
    return "# Decisions" + "".join("\n\n" + ln + "\ntext" for ln in lines) + "\n"


def test_guard_passes_and_refuses(tmp_path):
    yb = (REPO_ROOT / YAML_REL).read_bytes()
    both = _dec([lcr.PREREG_HEADING, lcr.LINK_HEADING])
    repo, sha, yp = _make_repo(tmp_path / "ok", both, yb)
    assert lcr.verify_prereg(sha, yaml_path=yp, repo=repo)["prereg_commit"] == sha
    with pytest.raises(pvr.PreregGuardError, match="required"):
        lcr.verify_prereg(None, yaml_path=yp, repo=repo)
    _git(repo, "checkout", "-q", "-b", "side")
    (repo / "x.txt").write_text("x", encoding="utf-8")
    _git(repo, "add", "x.txt")
    _git(repo, "commit", "-q", "-m", "side")
    side = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", sha)
    with pytest.raises(pvr.PreregGuardError, match="not an ancestor"):
        lcr.verify_prereg(side, yaml_path=yp, repo=repo)
    edited = tmp_path / "edited.yaml"
    edited.write_bytes(yb.replace(b"rel_se_target: 0.005", b"rel_se_target: 0.01"))
    with pytest.raises(pvr.PreregGuardError, match="YAML"):
        lcr.verify_prereg(sha, yaml_path=edited, repo=repo)


@pytest.mark.parametrize("which", ["prereg", "link"])
def test_guard_refuses_a_missing_heading_and_a_mention(tmp_path, which):
    yb = (REPO_ROOT / YAML_REL).read_bytes()
    keep = lcr.LINK_HEADING if which == "prereg" else lcr.PREREG_HEADING
    drop = lcr.PREREG_HEADING if which == "prereg" else lcr.LINK_HEADING
    repo, sha, yp = _make_repo(tmp_path / "missing", _dec([keep]), yb)
    with pytest.raises(pvr.PreregGuardError, match="heading"):
        lcr.verify_prereg(sha, yaml_path=yp, repo=repo)
    mention = _dec([keep]) + "A line that quotes " + drop + " inside a sentence.\n"
    repo, sha, yp = _make_repo(tmp_path / "mention", mention, yb)
    with pytest.raises(pvr.PreregGuardError, match="heading"):
        lcr.verify_prereg(sha, yaml_path=yp, repo=repo)


# --- 10. the output folder ----------------------------------------------------------------------------------------------------
def test_out_dir_inside_the_repository_is_refused(tmp_path):
    with pytest.raises(ValueError, match="inside the repository"):
        lcr.check_out_dir(REPO_ROOT / "reports" / "e14_c3a")
    full = tmp_path / "full"
    full.mkdir()
    (full / "x").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="not empty"):
        lcr.check_out_dir(full)
    assert lcr.check_out_dir(tmp_path / "new") == (tmp_path / "new").resolve()


# --- 11. the files the pre-registration lists as unchanged ----------------------------------------------------------------
UNCHANGED = ("src/kelvins_conformal/labelnoise/rescale.py", "src/kelvins_conformal/labelnoise/pc_foster.py",
             "src/kelvins_conformal/models/labelnoise_runner.py", "src/kelvins_conformal/models/conformal_runner.py",
             "notebooks/04_labelnoise.ipynb", "config/default.yaml", "config/experiments/pc_validation.yaml")


def test_listed_files_are_unchanged_from_pcv_code_v3():
    tag = subprocess.run(["git", "rev-parse", "--verify", "-q", "pcv-code-v3^{commit}"], cwd=REPO_ROOT,
                         capture_output=True, text=True)
    if tag.returncode != 0:
        pytest.skip("tag pcv-code-v3 not available in this clone")
    r = subprocess.run(["git", "diff", "--quiet", "pcv-code-v3", "--", *UNCHANGED], cwd=REPO_ROOT)
    assert r.returncode == 0


# --- the serialisation used for E5 and E9 is write_table_atomic's ------------------------------------------------------------
def test_table_bytes_match_write_table_atomic(tmp_path):
    from kelvins_conformal.reporting import write_table_atomic
    df = pd.DataFrame({"a": [1.0, 2.5, float("nan")], "b": ["x", "y", "z"]})
    write_table_atomic(df, tmp_path / "t.csv")
    assert lcr.table_bytes(df) == (tmp_path / "t.csv").read_bytes()


# --- the negative controls on synthetic tables -----------------------------------------------------------------------------------
def _cov_tables(width=10.0, frac=0.0, anch=0.4666666666666667):
    agg = pd.DataFrame({"arm": ["anchored", "direct"], "population": ["m7_all"] * 2, "method": ["E11_weighted_rule"] * 2,
                        "learner": ["gbm"] * 2, "nominal": [0.9, 0.9], "scale": [1.0, 1.0],
                        "coverage_mean": [anch, 0.5], "median_width_mean": [width, width]})
    raw = pd.DataFrame({"arm": ["anchored", "direct"], "frac_infinite_width": [frac, frac]})
    return agg, raw


def test_e7_width_controls():
    a0, r0 = _cov_tables()
    a3, r3 = _cov_tables()
    assert lcr.e7_check(a0, a3, r0, r3)["pass_"]
    a3b, r3b = _cov_tables(width=10.000000001)
    assert not lcr.e7_check(a0, a3b, r0, r3)["pass_"]
    assert not lcr.e7_check(a0, a3, r0, _cov_tables(frac=0.5)[1])["pass_"]


def test_e8_bootstrap_index_digest_depends_on_seed_and_n_only():
    assert lcr.bootstrap_index_digest(42, 150, 2000) == lcr.bootstrap_index_digest(42, 150, 2000)
    assert lcr.bootstrap_index_digest(42, 150, 2000) != lcr.bootstrap_index_digest(43, 150, 2000)
