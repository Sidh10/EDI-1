"""Command-line entry points for Phases 0-1 (E0-E5).

Exposed stages: ``kc ingest`` (E0), ``kc audit`` (E1/E2/E3), ``kc baselines`` (E5)
and ``kc power`` (E4). Later phases add ``train``, ``conformal``, ``evaluate`` and
``reproduce-all`` (SOFTWARE_ARCHITECTURE.md §2). Keeping the surface minimal is
deliberate — no command exists ahead of the experiment that needs it
(CLAUDE.md §2, §7).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import typer

from .config import REPO_ROOT, load_config

app = typer.Typer(
    add_completion=False,
    help="Kelvins-conformal research pipeline (Phase 0: ingest + audit).",
    no_args_is_help=True,
)


@app.command()
def ingest(
    source_zip: Path | None = typer.Option(
        None,
        "--source-zip",
        help="Use a pre-downloaded dataset zip instead of fetching from Zenodo "
        "(still checksum-verified). Enables offline/deterministic re-ingest.",
    ),
    force: bool = typer.Option(
        False, "--force", help="Overwrite an existing (immutable) raw store. Record why in DECISIONS.md."
    ),
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
) -> None:
    """E0: download, checksum-verify, unpack, freeze read-only, record provenance."""
    from . import ingest as ingest_mod

    cfg = load_config(config)
    typer.echo(f"[ingest] target md5 = {cfg.dataset.md5}")
    raw = ingest_mod.run_ingest(cfg, source_zip=source_zip, force=force)
    typer.echo(f"[ingest] raw store frozen at: {raw}")
    typer.echo(f"[ingest] provenance: {raw / ingest_mod.MANIFEST_NAME}")


# --- notebook execution helpers (audit) -------------------------------------
def _ensure_kernel(name: str = "python3") -> None:
    """Register an ipykernel spec in the current environment if absent."""
    try:
        from jupyter_client.kernelspec import KernelSpecManager

        if name in KernelSpecManager().find_kernel_specs():
            return
    except Exception:  # noqa: BLE001 - fall through to install attempt
        pass
    subprocess.run(
        [sys.executable, "-m", "ipykernel", "install", "--sys-prefix", "--name", name],
        check=True,
        capture_output=True,
    )


def _run_notebook(
    nb_in: Path, html_out: Path, kernel: str = "python3", parameters: dict | None = None
) -> None:
    """Execute a notebook headlessly (papermill) then export to HTML (nbconvert).

    ``parameters`` are injected after the notebook's ``parameters``-tagged cell (used,
    e.g., to render the expanded E15 analysis in its smoke configuration).
    """
    import nbformat
    import papermill as pm
    from nbconvert import HTMLExporter

    html_out.parent.mkdir(parents=True, exist_ok=True)
    executed = nb_in.with_suffix(".executed.ipynb")
    typer.echo(f"[audit] executing {nb_in.name} …")
    pm.execute_notebook(
        str(nb_in),
        str(executed),
        kernel_name=kernel,
        cwd=str(REPO_ROOT),
        progress_bar=False,
        parameters=parameters or {},
    )
    nb = nbformat.read(str(executed), as_version=4)
    body, _ = HTMLExporter(exclude_input=False).from_notebook_node(nb)
    html_out.write_text(body, encoding="utf-8")
    executed.unlink(missing_ok=True)
    typer.echo(f"[audit] wrote {html_out}")


@app.command()
def audit(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
    skip_pc: bool = typer.Option(False, "--skip-pc", help="Skip the E3 Pc-spike notebook."),
) -> None:
    """E1/E2/E3: build the events table and render the Phase 0 audit reports.

    Renders ``reports/00_data_audit.html`` (E1 + E2 tally) and
    ``reports/00b_pc_spike.html`` (E3). The notebooks build
    ``data/processed/events.parquet`` from the frozen raw store on first run.
    """
    cfg = load_config(config)
    _ensure_kernel()
    nb_dir = REPO_ROOT / "notebooks"
    reports = cfg.path("reports_dir")

    _run_notebook(nb_dir / "00_data_audit.ipynb", reports / "00_data_audit.html")
    if not skip_pc:
        _run_notebook(nb_dir / "00b_pc_spike.ipynb", reports / "00b_pc_spike.html")
    typer.echo("[audit] Phase 0 reports rendered. Review, then Sidh records the checkpoint.")


@app.command()
def baselines(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
) -> None:
    """E5: validate the challenge metric against the published baseline scores.

    Renders ``reports/01b_baseline_validation.html``. This is the credibility gate
    for every later number — if it fails, nothing downstream is trustworthy.
    """
    cfg = load_config(config)
    _ensure_kernel()
    _run_notebook(
        REPO_ROOT / "notebooks" / "01b_baseline_validation.ipynb",
        cfg.path("reports_dir") / "01b_baseline_validation.html",
    )


@app.command()
def power(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
) -> None:
    """E4: statistical power analysis — produces the Gate 1 decision table.

    Renders ``reports/01_power_analysis.html``. Claude Code produces the table and
    stops; the GO/PIVOT/NO-GO call is the project owner's (CLAUDE.md §3).
    """
    cfg = load_config(config)
    _ensure_kernel()
    _run_notebook(
        REPO_ROOT / "notebooks" / "01_power_analysis.ipynb",
        cfg.path("reports_dir") / "01_power_analysis.html",
    )
    typer.echo("[power] Gate 1 table rendered. Review, then Sidh records the gate decision.")


@app.command()
def baselines_phase2(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
) -> None:
    """E6/E7/E8: train the Phase-2 baselines and audit MC-dropout coverage.

    Renders ``reports/02_baselines.html``. Slow by design — three hyperparameter
    searches plus multi-seed training on CPU (EXPERIMENT_PLAN estimates hours).
    """
    import time as _time

    from .reporting import OutputLockError, output_lock

    cfg = load_config(config)
    _ensure_kernel()
    # Run-id guard: two concurrent runs must not write reports/tables/ at once
    # (the concurrent-write hazard logged at the Phase-2 checkpoint). A unique id
    # per invocation; the lock auto-reclaims if a prior run was killed.
    run_id = f"phase2-{cfg.config_hash[:12]}-{int(_time.time())}"
    try:
        with output_lock(cfg.path("tables_dir"), run_id):
            _run_notebook(
                REPO_ROOT / "notebooks" / "02_baselines.ipynb",
                cfg.path("reports_dir") / "02_baselines.html",
            )
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    typer.echo("[phase2] E6/E7/E8 report rendered. Review, then Sidh records the checkpoint.")


@app.command()
def conformal(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
    only: str = typer.Option(
        "all", "--only",
        help="Which notebook(s): 'gate2' (03, E9-E11), 'cqr' (03b, E12), or 'all'.",
    ),
) -> None:
    """Phase 3 conformal experiments.

    ``--only gate2`` renders ``reports/03_conformal.html`` (E9-E11, the Gate 2 batch);
    ``--only cqr`` renders ``reports/03b_cqr.html`` (E12, post-Gate-2); ``all`` renders
    both (the reproduce-all path). Stops at each batch boundary; gate calls are Sidh's
    (CLAUDE.md §3, §13). Slow by design — multi-seed CPU training.
    """
    import time as _time

    from .reporting import OutputLockError, output_lock

    if only not in ("all", "gate2", "cqr"):
        raise typer.BadParameter("--only must be one of: all, gate2, cqr")
    cfg = load_config(config)
    _ensure_kernel()
    nb_dir = REPO_ROOT / "notebooks"
    reports = cfg.path("reports_dir")
    run_id = f"phase3-{cfg.config_hash[:12]}-{int(_time.time())}"
    try:
        with output_lock(cfg.path("tables_dir"), run_id):
            if only in ("all", "gate2"):
                _run_notebook(nb_dir / "03_conformal.ipynb", reports / "03_conformal.html")
            if only in ("all", "cqr"):
                _run_notebook(nb_dir / "03b_cqr.ipynb", reports / "03b_cqr.html")
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    typer.echo("[phase3] conformal report(s) rendered. Gate calls are Sidh's (CLAUDE.md §13).")


@app.command()
def labelnoise(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
) -> None:
    """E14: label-noise sensitivity — Contribution 2, the Gate 3 input.

    Renders ``reports/04_labelnoise.html``. Re-evaluates the already-fit conformal
    machinery against official-test labels regenerated across the covariance-
    scaling grid (Q-LBL-02/03; SCOPED M7 per the Assumption-A4 resolution). The
    Gate 3 venue-tier call is Sidh's (CLAUDE.md §10, §13.7).
    """
    import time as _time

    from .reporting import OutputLockError, output_lock

    cfg = load_config(config)
    _ensure_kernel()
    run_id = f"phase4-{cfg.config_hash[:12]}-{int(_time.time())}"
    try:
        with output_lock(cfg.path("tables_dir"), run_id):
            _run_notebook(
                REPO_ROOT / "notebooks" / "04_labelnoise.ipynb",
                cfg.path("reports_dir") / "04_labelnoise.html",
            )
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    typer.echo("[phase4] E14 report rendered. Gate 3 is Sidh's call (CLAUDE.md §13).")


@app.command()
def decision(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
    only: str = typer.Option(
        "e15", "--only",
        help="Which notebook(s): 'e15' (05, the matched-budget run), 'rank-audit' "
             "(05b, the rank-invariance classification), 'threshold' (05c, the expanded "
             "threshold-based analysis), or 'all'.",
    ),
    smoke: bool = typer.Option(
        False, "--smoke",
        help="With --only threshold: render the reduced smoke configuration (pipeline "
             "validation and timing only; its numbers are not findings).",
    ),
    from_tables: bool = typer.Option(
        False, "--from-tables",
        help="With --only threshold: re-render from the computed tables of a completed full run, "
             "recomputing nothing and leaving those tables untouched (E18).",
    ),
) -> None:
    """E15: decision-cost evaluation under a matched alert budget (Phase 5).

    ``--only e15`` renders ``reports/05_decision_cost.html``: point predictions and
    one-sided upper bounds turned into maneuver alerts at matched alert budgets,
    missed high-risk events first (the 2026-09-18 E15 design review, D1-D4).
    ``--only rank-audit`` renders ``reports/05b_rank_invariance.html``: the formal
    rank-invariance result and its per-method empirical confirmation. Both refit all
    four base learners for three seeds (slow by design). Progress is written to
    ``artifacts/e15_progress.log`` / ``artifacts/e15_rank_audit_progress.log``.
    """
    import time as _time

    from .reporting import OutputLockError, output_lock

    if only not in ("e15", "rank-audit", "threshold", "all"):
        raise typer.BadParameter("--only must be one of: e15, rank-audit, threshold, all")
    if smoke and only != "threshold":
        raise typer.BadParameter("--smoke applies to --only threshold only")
    if from_tables and only != "threshold":
        raise typer.BadParameter("--from-tables applies to --only threshold only")
    if from_tables and smoke:
        raise typer.BadParameter("--from-tables re-renders the full run; it cannot be combined with --smoke")
    cfg = load_config(config)
    _ensure_kernel()
    nb_dir = REPO_ROOT / "notebooks"
    reports = cfg.path("reports_dir")
    run_id = f"phase5-{cfg.config_hash[:12]}-{int(_time.time())}"
    try:
        with output_lock(cfg.path("tables_dir"), run_id):
            if only in ("e15", "all"):
                _run_notebook(nb_dir / "05_decision_cost.ipynb", reports / "05_decision_cost.html")
            if only in ("rank-audit", "all"):
                _run_notebook(nb_dir / "05b_rank_invariance.ipynb", reports / "05b_rank_invariance.html")
            if only in ("threshold", "all"):
                html = "05c_threshold_analysis_smoke.html" if smoke else "05c_threshold_analysis.html"
                _run_notebook(nb_dir / "05c_threshold_analysis.ipynb", reports / html,
                              parameters={"SMOKE": smoke, "RECOMPUTE": not from_tables})
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    typer.echo("[phase5] E15 report rendered. The checkpoint review is Sidh's (CLAUDE.md §13).")


@app.command()
def robustness(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
    from_tables: bool = typer.Option(
        False, "--from-tables",
        help="Re-render from the tables a completed E17 run already wrote, re-deriving only "
             "the verdicts. Recomputes nothing and leaves the computed tables untouched.",
    ),
) -> None:
    """E17: robustness, consistency and gap-closure consolidation (Phase 5).

    Renders ``reports/06_robustness.html``. Three parts, per the revised E17 spec:
    H1 re-examines the headline results under a mission-level cluster bootstrap
    (Q-STAT-03c), a stricter weight-clipping trigger (Q-SEL-03) and the declared
    multiple-comparison policy (Q-STAT-04); H2 fills the one-sided CQR cell of the
    {split, CQR} x {two-sided, one-sided} coverage-restoration matrix — the only new
    scientific quantity here; H3 searches for a shared per-event mechanism behind the
    five manifestations of the train/test high-risk imbalance, and reports an honest
    null if there is none. The base learners and quantile heads are refit for three
    seeds from CACHED hyperparameters (no search). Progress is written to
    ``artifacts/e17_robustness_progress.log``.
    """
    import time as _time

    from .reporting import OutputLockError, output_lock

    cfg = load_config(config)
    _ensure_kernel()
    run_id = f"e17-{cfg.config_hash[:12]}-{int(_time.time())}"
    try:
        with output_lock(cfg.path("tables_dir"), run_id):
            _run_notebook(REPO_ROOT / "notebooks" / "06_robustness.ipynb",
                          cfg.path("reports_dir") / "06_robustness.html",
                          parameters={"RECOMPUTE": not from_tables})
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    typer.echo("[phase5] E17 report rendered. The checkpoint review is Sidh's (CLAUDE.md §13).")


@app.command()
def manuscript(
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
) -> None:
    """E18: build every manuscript figure and table from the experiments' committed tables.

    Writes ``reports/manuscript_figures/`` (PNG + PDF), ``reports/manuscript_tables/``
    (CSV + Markdown), ``reports/manuscript_captions.md`` and
    ``reports/manuscript_manifest.json`` (per-artifact source-table SHA-256 and the commit
    that computed each experiment). Recomputes no experiment; fails loud on any
    untraceable artifact. Holds the tables-directory lock so no run can rewrite a source
    table mid-build.
    """
    import time as _time

    from .manuscript import build_all
    from .reporting import OutputLockError, output_lock

    cfg = load_config(config)
    run_id = f"e18-{cfg.config_hash[:12]}-{int(_time.time())}"
    try:
        with output_lock(cfg.path("tables_dir"), run_id):
            artifacts = build_all(cfg)
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    n_fig = sum(a.kind == "figure" for a in artifacts)
    typer.echo(f"[E18] {n_fig} figures and {len(artifacts) - n_fig} tables built; captions in "
               "reports/manuscript_captions.md, provenance in reports/manuscript_manifest.json.")


@app.command()
def pc_validate(
    step: str = typer.Argument(
        ..., help="One of: sample, self-convergence, gate, compare, m2, conventions (in that order)."),
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
    pcv_config: Path | None = typer.Option(
        None, "--pcv-config", help="Path to the validation YAML (default config/experiments/pc_validation.yaml)."),
    prereg_commit: str | None = typer.Option(
        None, "--prereg-commit",
        help="Commit holding the confirmed pre-registration: must be an ancestor of HEAD, its DECISIONS.md "
             "must contain the confirmation heading, both C3a amendment headings (2026-10-26, 2026-10-27), the "
             "m2 stop entry and the m2 amendment headings (2026-10-30, 2026-10-31), and the YAML in use must "
             "match the one committed there."),
) -> None:
    """Pc engine independent validation (REVIEWER_CHECKLIST RP4), one pre-registered step at a time.

    Writes ``pcv_*`` tables plus a ``pcv_provenance_<step>.json`` sidecar (the validation YAML's
    SHA-256 and the commit) to the tables directory. Each step requires the previous step's tables.
    The engine (``labelnoise.pc_foster``) and the pipeline are unchanged. ``compare`` refuses if
    ``agreement.missing_independent_value_policy`` is null (set to ``exclude`` by Sidh, 2026-10-25).
    Every step reads real data or its products, so every step refuses unless ``--prereg-commit`` passes
    the pre-registration guard (Sidh, 2026-10-25); the guard runs before the output lock is taken.
    """
    import time as _time

    from .models import pc_validation_runner as pvr
    from .reporting import OutputLockError, output_lock

    if step not in pvr.STEPS:
        raise typer.BadParameter(f"step must be one of: {', '.join(pvr.STEPS)}")
    try:
        pvr.verify_prereg(prereg_commit, yaml_path=pcv_config)
    except pvr.PreregGuardError as exc:
        typer.echo(f"[pc-validate] refused: {exc}", err=True)
        raise typer.Exit(code=3) from exc
    cfg = load_config(config)
    run_id = f"pcv-{step}-{cfg.config_hash[:12]}-{int(_time.time())}"
    try:
        with output_lock(cfg.path("tables_dir"), run_id):
            written = pvr.run_step(cfg, step, pcv_config, prereg_commit=prereg_commit)
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    except pvr.PreregGuardError as exc:
        typer.echo(f"[pc-validate] refused: {exc}", err=True)
        raise typer.Exit(code=3) from exc
    except pvr.OpenDecisionError as exc:
        typer.echo(f"[pc-validate] refused: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(f"[pc-validate] {step}: wrote {len(written)} table(s). Interpretation is Sidh's (CLAUDE.md §13).")


@app.command("pc-validate-c3a")
def pc_validate_c3a(
    step: str = typer.Argument(..., help="One of: engine, independent, compare (in that order)."),
    config: Path | None = typer.Option(None, "--config", help="Path to a config YAML."),
    prereg_commit: str | None = typer.Option(
        None, "--prereg-commit",
        help="Commit holding the H-b pre-registration: must be an ancestor of HEAD, its DECISIONS.md must hold "
             "the H-b heading line, and the validation YAML in use must match the one committed there "
             "(canonical SHA-256 7c59124f...)."),
) -> None:
    """H-b: independent M1 and M3 on C3a-assembled official-test target CDMs at s = 1 (E14 re-run under C3a).

    Writes ``pcvc3a_*`` tables and ``pcvc3a_provenance_<step>.json`` to the tables directory; ``compare`` records
    the outcome ("stop" / "no stop") and its reasons in its provenance. The guard runs before the output lock.
    """
    import time as _time

    from .models import pc_validation_runner as pvr
    from .models import pcv_c3a_hb as hb
    from .reporting import OutputLockError, output_lock

    if step not in hb.STEPS:
        raise typer.BadParameter(f"step must be one of: {', '.join(hb.STEPS)}")
    try:
        hb.verify_hb_prereg(prereg_commit)
    except pvr.PreregGuardError as exc:
        typer.echo(f"[pc-validate-c3a] refused: {exc}", err=True)
        raise typer.Exit(code=3) from exc
    cfg = load_config(config)
    run_id = f"pcvc3a-{step}-{cfg.config_hash[:12]}-{int(_time.time())}"
    try:
        with output_lock(cfg.path("tables_dir"), run_id):
            written = hb.run_step(cfg, step, prereg_commit=prereg_commit)
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    except pvr.PreregGuardError as exc:
        typer.echo(f"[pc-validate-c3a] refused: {exc}", err=True)
        raise typer.Exit(code=3) from exc
    typer.echo(f"[pc-validate-c3a] {step}: wrote {len(written)} table(s). Interpretation is Sidh's (CLAUDE.md §13).")


@app.command("labelnoise-convention")
def labelnoise_convention(
    convention: str = typer.Option("C3a", "--convention", help="Only C3a; other conventions are refused."),
    out_dir: Path = typer.Option(..., "--out-dir", help="Output folder OUTSIDE the repository (absent or empty)."),
    prereg_commit: str | None = typer.Option(
        None, "--prereg-commit",
        help="Commit holding the E14 C3a pre-registration and the H-b linking amendment as heading lines; an "
             "ancestor of HEAD. The validation YAML in use must have canonical SHA-256 7c59124f..."),
    hb_engine: Path = typer.Option(..., "--hb-engine",
                                   help="H-b run 1 pcvc3a_engine.csv; its SHA-256 is checked against "
                                        "reports/hashes/PCVC3A-hb-v2.sha256.csv before use."),
) -> None:
    """Stage 2 of the E14 re-run under C3a: E14 under C0 and C3a against identical intervals (ae2cb9a, D to J).

    Runs ``notebooks/04b_labelnoise_c3a.ipynb`` with papermill parameters OUT_DIR, PREREG_COMMIT and HB_ENGINE. Every
    table, the facts file, the executed notebook and its HTML go to ``--out-dir``; nothing is written under
    ``reports/``. Exit 0 only if the run completed with every check holding; 4 if it stopped or failed (the facts
    file says where); 3 if the guard refused; 2 if the output folder was refused.
    """
    import json as _json
    import time as _time

    import nbformat
    import papermill as pm
    from nbconvert import HTMLExporter

    from .models import labelnoise_convention_runner as lcr
    from .models import pc_validation_runner as pvr
    from .reporting import OutputLockError, output_lock

    if convention != "C3a":
        raise typer.BadParameter("only --convention C3a is pre-registered")
    try:
        lcr.verify_prereg(prereg_commit)
    except pvr.PreregGuardError as exc:
        typer.echo(f"[labelnoise-convention] refused: {exc}", err=True)
        raise typer.Exit(code=3) from exc
    try:
        out = lcr.check_out_dir(out_dir)
    except ValueError as exc:
        typer.echo(f"[labelnoise-convention] refused: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    out.mkdir(parents=True, exist_ok=True)
    _ensure_kernel()
    executed = out / lcr.NOTEBOOK_OUT
    run_id = f"e14c3a-stage2-{int(_time.time())}"
    try:
        with output_lock(out, run_id):
            try:
                pm.execute_notebook(str(REPO_ROOT / "notebooks" / "04b_labelnoise_c3a.ipynb"), str(executed),
                                    kernel_name="python3", cwd=str(REPO_ROOT), progress_bar=False,
                                    parameters={"OUT_DIR": str(out), "PREREG_COMMIT": prereg_commit,
                                                "HB_ENGINE": str(hb_engine)})
            finally:
                if executed.exists():
                    nb = nbformat.read(str(executed), as_version=4)
                    body, _ = HTMLExporter(exclude_input=False).from_notebook_node(nb)
                    (out / "04b_labelnoise_c3a.html").write_text(body, encoding="utf-8")
    except OutputLockError as exc:
        raise typer.Exit(code=1) from exc
    except Exception as exc:  # noqa: BLE001 - the facts file records the failure
        typer.echo(f"[labelnoise-convention] the run raised: {type(exc).__name__}", err=True)
        raise typer.Exit(code=4) from exc
    facts_path = out / lcr.FACTS_NAME
    status = _json.loads(facts_path.read_text(encoding="utf-8")).get("status") if facts_path.exists() else None
    typer.echo(f"[labelnoise-convention] status: {status}. Interpretation is Sidh's (CLAUDE.md §13).")
    if status != "complete":
        raise typer.Exit(code=4)


if __name__ == "__main__":
    app()
