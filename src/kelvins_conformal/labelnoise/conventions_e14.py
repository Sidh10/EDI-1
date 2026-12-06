"""The C3a frame for Stage 2 of the E14 re-run under C3a (DECISIONS.md, ae2cb9a sections D and I).

``c3a_target_frame`` passes every target-defining CDM row through the tagged
``pc_validation_runner.apply_convention(row, "C3a", mu_km3_s2=mu)`` -- imported and called, not rewritten -- and
writes back the six chaser covariance fields it returns: those of R C_chaser R^T, with R the chaser's RTN axes in the
target frame. Nothing else in the frame changes; the returned covariance scale must be 1.0. A row on which C3a is
undefined (the call raises, or a rotated field is non-finite) is a loud failure (K4), never patched or dropped.
"""

from __future__ import annotations

import math

import pandas as pd

from ..models.pc_validation_runner import apply_convention
from .pc_foster import REQUIRED_FIELDS

C_KEYS: tuple[str, ...] = ("c_sigma_r", "c_sigma_t", "c_sigma_n", "c_ct_r", "c_cn_r", "c_cn_t")
# The only fields the transform, the engine and the independent assembly read (as in Stage 0 and H-b).
INPUT_COLS: tuple[str, ...] = (*REQUIRED_FIELDS, "t_j2k_sma")


def c3a_target_frame(target: pd.DataFrame, mu: float) -> pd.DataFrame:
    """A copy of ``target`` with the six chaser covariance fields replaced by their C3a values, row by row."""
    out = target.copy()
    new_vals = {k: [] for k in C_KEYS}
    for i, rec in enumerate(target[list(INPUT_COLS)].to_dict("records")):
        row = {k: float(rec[k]) for k in INPUT_COLS}
        try:
            new, scale = apply_convention(row, "C3a", mu_km3_s2=mu)
        except Exception as exc:  # noqa: BLE001 - any failure of the transform is a loud K4 failure
            raise ValueError(f"C3a undefined on row {i} ({target['event_uid'].iloc[i]!r}): "
                             f"{type(exc).__name__}: {exc}") from exc
        if scale != 1.0:
            raise ValueError(f"C3a returned covariance scale {scale} on row {i}")
        changed = {k for k in INPUT_COLS if new[k] != row[k] and not (math.isnan(new[k]) and math.isnan(row[k]))}
        if not changed <= set(C_KEYS):
            raise ValueError(f"C3a changed fields other than the chaser covariance on row {i}: "
                             f"{sorted(changed - set(C_KEYS))}")
        for k in C_KEYS:
            v = float(new[k])
            if not math.isfinite(v):
                raise ValueError(f"C3a undefined on row {i} ({target['event_uid'].iloc[i]!r}): {k} = {v}")
            new_vals[k].append(v)
    for k in C_KEYS:
        out[k] = pd.Series(new_vals[k], index=out.index, dtype=float)
    return out
