#!/usr/bin/env python3
"""Compact Phase 4 SBC/identifiability grid for the two-clone ctDNA models.

This is a NEW complete rerun under the 2026-12-17 compressed-grid instruction.
It is explicitly not a resume of the lost 480-replicate workspace.  The frozen
formal design has 180 CmdStan sample calls:

* B0-B3: ratio model, 2 densities x 2 depths x 30 reps = 120;
* B4: ridge/probe model on sparse/depth-500 x 30;
* B5: ratio model, dense/depth-3000, prior_strength=1000 x 30.

Every completed replicate JSON is the local source record; if an external shared
directory is configured it is also copied there.  Flat CSV tables are rebuilt
from all JSON records after every replicate, avoiding append/duplicate drift.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import traceback
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTDIR = REPO_ROOT / "results" / "phase4" / "sbc_compact"
# 共享盘是可选的外部备份，不属于本仓产物；默认不写任何仓外路径。
# 需要时用 --shared-dir 显式指定，或设 CTDNA_SHARED_DIR。
DEFAULT_SHARED_DIR = (
    Path(os.environ["CTDNA_SHARED_DIR"]) if os.environ.get("CTDNA_SHARED_DIR") else None
)
STAN_DIR = REPO_ROOT / "models" / "stan"

SCHEMA_VERSION = "ctdna_phase4_compact_replicate_v1"
RUN_ID = "phase4_compact_180_20261217"
RUN_KIND = "new_complete_compact_rerun_not_resume_of_lost_480"
SEED_BASE = 20261217
J_N_LOCI = 12
J_N_R_CLONE = 4
TECH_ERROR_RATE = 0.002
DEFAULT_PRIOR_STRENGTH = 100

# Frozen formal sampler configuration.  Do not alter after the first formal
# replicate is written; a mismatch is treated as parameter drift.
SAMPLING: dict[str, Any] = {
    "chains": 2,
    "iter_warmup": 500,
    "iter_sampling": 500,
    "adapt_delta": 0.95,
    "max_treedepth": 10,
    "parallel_chains": 2,
}

GATE = {
    "max_rhat": 1.01,
    "core_target_min_ess_bulk": 200.0,
    "coverage_lo": 0.80,
    "coverage_hi": 1.00,
    "shrink_estimable": 0.50,
    "shrink_uninformative": 0.20,
    "max_bad_diag_rep_frac": 0.10,
    "ridge_abs_corr": 0.95,
    "ridge_strong_rep_frac": 0.50,
}

DENSE_HOURS = [0.0, 2.0, 4.0, 8.0]
SPARSE_HOURS = [0.0, 336.0, 672.0, 1008.0]  # 0, 14, 28, 42 days in hours


@dataclass(frozen=True)
class BatchSpec:
    idx: int
    name: str
    model: str
    density: str
    hours: tuple[float, ...]
    depth: int
    prior_strength: int
    n_rep: int
    censor_k: int
    role: str


BATCHES: tuple[BatchSpec, ...] = (
    BatchSpec(0, "dense_d500_ratio", "ratio", "dense_0_2_4_8h",
              tuple(DENSE_HOURS), 500, 100, 30, 2, "primary"),
    BatchSpec(1, "dense_d3000_ratio", "ratio", "dense_0_2_4_8h",
              tuple(DENSE_HOURS), 3000, 100, 30, 5, "primary"),
    BatchSpec(2, "sparse_d500_ratio", "ratio", "sparse_0_14_28_42d",
              tuple(SPARSE_HOURS), 500, 100, 30, 2, "primary"),
    BatchSpec(3, "sparse_d3000_ratio", "ratio", "sparse_0_14_28_42d",
              tuple(SPARSE_HOURS), 3000, 100, 30, 5, "primary"),
    BatchSpec(4, "sparse_d500_ridge_probe", "ridge", "sparse_0_14_28_42d",
              tuple(SPARSE_HOURS), 500, 100, 30, 2, "ridge_probe"),
    BatchSpec(5, "dense_d3000_ratio_strength1000", "ratio", "dense_0_2_4_8h",
              tuple(DENSE_HOURS), 3000, 1000, 30, 5, "prior_sensitivity"),
)

TARGETS_BY_MODEL = {
    "ratio": ["q0", "d_r", "r_S", "r_R", "A_S0", "A_R0"],
    "ridge": ["q0", "d_r", "r_S", "r_R", "TF0_S", "TF0_R", "beta_RS"],
}
CORE_TARGETS = ("q0", "d_r")

FLAT_COLUMNS = [
    "run_id", "batch_idx", "batch", "role", "rep", "job_key", "status", "model",
    "density", "hours", "depth", "prior_strength", "seed", "n_draws",
    "n_divergent", "n_max_treedepth", "bad_diagnostic_rep", "bad_reasons",
    "q0_truth", "q0_median", "q0_coverage", "q0_rank", "q0_shrinkage",
    "q0_rhat", "q0_ess_bulk", "d_r_truth", "d_r_median", "d_r_coverage",
    "d_r_rank", "d_r_shrinkage", "d_r_rhat", "d_r_ess_bulk",
    "max_abs_pair_corr", "max_abs_pair_name", "duration_sec", "error",
]

DIAG_COLUMNS = [
    "run_id", "batch_idx", "batch", "rep", "job_key", "status", "model",
    "density", "depth", "prior_strength", "seed", "chains",
    "iter_warmup", "iter_sampling", "adapt_delta", "max_treedepth",
    "n_draws", "n_divergent", "divergent_frac", "n_max_treedepth",
    "max_summary_rhat_all_params", "min_summary_ess_bulk_all_params",
    "q0_rhat", "q0_ess_bulk", "q0_ess_tail", "d_r_rhat", "d_r_ess_bulk",
    "d_r_ess_tail", "bad_diagnostic_rep", "bad_reasons", "duration_sec",
]


class DriftError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


CODE_HASHES = {
    "driver": sha256_file(Path(__file__).resolve()),
    "ratio_stan": sha256_file(STAN_DIR / "ctdna_joint_kinetics_ratio.stan"),
    "ridge_stan": sha256_file(STAN_DIR / "ctdna_joint_kinetics_ridge.stan"),
}


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def git_head() -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
            stderr=subprocess.DEVNULL, text=True, timeout=10,
        ).strip()
        return out or None
    except Exception:
        return None


def batch_by_idx(idx: int) -> BatchSpec:
    for spec in BATCHES:
        if spec.idx == idx:
            return spec
    raise KeyError(f"unknown batch index {idx}")


def job_key(spec: BatchSpec, rep: int) -> str:
    return f"B{spec.idx}_{spec.name}/{spec.model}_s{spec.prior_strength}/rep_{rep:03d}"


def replicate_relpath(spec: BatchSpec, rep: int) -> Path:
    return Path("replicates") / f"B{spec.idx}_{spec.name}" / (
        f"{spec.model}_s{spec.prior_strength}"
    ) / f"rep_{rep:03d}.json"


def seed_for(spec: BatchSpec, rep: int) -> int:
    # Frozen formula from the Phase 4 design; the compact batch index is stable.
    return SEED_BASE + rep * 1_000_000 + spec.idx * 1000 + int(spec.prior_strength)


def all_expected_jobs() -> dict[str, tuple[BatchSpec, int]]:
    expected: dict[str, tuple[BatchSpec, int]] = {}
    for spec in BATCHES:
        for rep in range(spec.n_rep):
            expected[job_key(spec, rep)] = (spec, rep)
    if len(expected) != 180:
        raise AssertionError(f"formal grid must contain 180 jobs, got {len(expected)}")
    return expected


def to_native(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): to_native(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_native(v) for v in obj]
    if isinstance(obj, np.generic):
        return to_native(obj.item())
    if isinstance(obj, np.ndarray):
        return [to_native(v) for v in obj.tolist()]
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    return obj


def write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(to_native(payload), fh, ensure_ascii=False, indent=2,
                  allow_nan=False, sort_keys=False)
        fh.write("\n")
    os.replace(tmp, path)


def write_csv_atomic(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    df.to_csv(tmp, index=False, lineterminator="\n")
    os.replace(tmp, path)


def beta_tech_params(strength: int) -> tuple[float, float]:
    alpha = max(0.5, TECH_ERROR_RATE * strength)
    beta = max(1.0, (1.0 - TECH_ERROR_RATE) * strength)
    return alpha, beta


def safe_clone_tf(a0: float, rate: float, hours: float) -> float:
    log_a = math.log(max(a0, 1e-12)) + rate * hours
    log_a = min(math.log(1.0 - 1e-12), max(math.log(1e-12), log_a))
    return math.exp(log_a)


_PRIOR_SCALES_CACHE: dict[str, float] | None = None


def prior_scales() -> dict[str, float]:
    """Prior variance on the scale used for shrinkage (log for positive scales)."""
    global _PRIOR_SCALES_CACHE
    if _PRIOR_SCALES_CACHE is not None:
        return _PRIOR_SCALES_CACHE
    rng = np.random.default_rng(2026121701)
    n = 120_000
    a_s0 = rng.beta(1.5, 20.0, n)
    log_q0 = rng.normal(0.0, 0.75, n)
    a_r0 = a_s0 * np.exp(log_q0)
    r_s = rng.normal(-0.05, 0.10, n)
    # Rejection sample for the lower-truncated Normal prior.
    d_r = rng.normal(0.10, 0.1414213562373095, n)
    bad = d_r < 0.0
    while np.any(bad):
        d_r[bad] = rng.normal(0.10, 0.1414213562373095, int(np.sum(bad)))
        bad = d_r < 0.0
    r_r = r_s + d_r
    eps = rng.beta(0.5, 99.8, n)  # representative S=100; not used for core shrink

    tf_s = rng.beta(1.5, 20.0, n)
    tf_r = rng.beta(1.0, 50.0, n)
    beta_rs = rng.lognormal(0.0, 0.75, n)
    ridge_q0 = beta_rs * tf_r / tf_s

    def logvar(x: np.ndarray) -> float:
        return float(np.var(np.log(np.asarray(x, dtype=float))))

    scales = {
        "ratio__q0_log": logvar(np.exp(log_q0)),
        "ratio__d_r_identity": float(np.var(d_r)),
        "ratio__r_S_identity": float(np.var(r_s)),
        "ratio__r_R_identity": float(np.var(r_r)),
        "ratio__A_S0_log": logvar(a_s0),
        "ratio__A_R0_log": logvar(a_r0),
        "ridge__q0_log": logvar(ridge_q0),
        "ridge__d_r_identity": float(np.var(d_r)),
        "ridge__r_S_identity": float(np.var(r_s)),
        "ridge__r_R_identity": float(np.var(r_r)),
        "ridge__TF0_S_log": logvar(tf_s),
        "ridge__TF0_R_log": logvar(tf_r),
        "ridge__beta_RS_log": logvar(beta_rs),
        "eps_tech_identity": float(np.var(eps)),
    }
    _PRIOR_SCALES_CACHE = scales
    return scales


def simulate_truth_and_data(spec: BatchSpec, seed: int) -> tuple[dict, dict, dict]:
    rng = np.random.default_rng(seed)
    alpha_tech, beta_tech = beta_tech_params(spec.prior_strength)

    r_s = float(rng.normal(-0.05, 0.10))
    d_r = float(rng.normal(0.10, 0.1414213562373095))
    while d_r < 0.0:
        d_r = float(rng.normal(0.10, 0.1414213562373095))
    r_r = r_s + d_r
    pi = float(rng.beta(1.0, 1.0))
    eps_tech = rng.beta(alpha_tech, beta_tech, J_N_LOCI)

    if spec.model == "ratio":
        a_s0 = float(rng.beta(1.5, 20.0))
        log_q0 = float(rng.normal(0.0, 0.75))
        q0 = math.exp(log_q0)
        a_r0 = a_s0 * q0
        truth = {
            "A_S0": a_s0, "log_q0": log_q0, "q0": q0, "A_R0": a_r0,
            "r_S": r_s, "d_r": d_r, "r_R": r_r, "pi": pi,
            "eps_tech": eps_tech.tolist(),
            "alpha_tech": alpha_tech, "beta_tech": beta_tech,
            "z_R_loci": list(range(J_N_R_CLONE)),
            "fixed_design_note": "First four loci are R by design; pi is not the clone-label draw.",
        }
    else:
        tf_s0 = float(rng.beta(1.5, 20.0))
        tf_r0 = float(rng.beta(1.0, 50.0))
        beta_rs = float(rng.lognormal(0.0, 0.75))
        a_r0 = beta_rs * tf_r0
        q0 = a_r0 / tf_s0
        truth = {
            "TF0_S": tf_s0, "TF0_R": tf_r0, "beta_RS": beta_rs,
            "q0": q0, "log_q0": math.log(q0), "A_R0": a_r0,
            "r_S": r_s, "d_r": d_r, "r_R": r_r, "pi": pi,
            "eps_tech": eps_tech.tolist(),
            "alpha_tech": alpha_tech, "beta_tech": beta_tech,
            "z_R_loci": list(range(J_N_R_CLONE)),
            "fixed_design_note": "First four loci are R by design; pi is not the clone-label draw.",
        }

    T = len(spec.hours)
    D = np.full((J_N_LOCI, T), spec.depth, dtype=int)
    Y = np.zeros((J_N_LOCI, T), dtype=int)
    cens = np.zeros((J_N_LOCI, T), dtype=int)
    censor_upper = np.full((J_N_LOCI, T), spec.censor_k, dtype=int)
    p_used = np.zeros((J_N_LOCI, T), dtype=float)
    clone = np.zeros((J_N_LOCI, T), dtype=float)

    for j in range(J_N_LOCI):
        is_r = j < J_N_R_CLONE
        for t, h in enumerate(spec.hours):
            a_s = safe_clone_tf(truth.get("A_S0", truth.get("TF0_S")), r_s, h)
            a_r = safe_clone_tf(a_r0, r_r, h)
            a_clone = a_r if is_r else a_s
            p = min(0.5, 0.5 * a_clone + float(eps_tech[j]))
            y = int(rng.binomial(spec.depth, p))
            Y[j, t] = y
            p_used[j, t] = p
            clone[j, t] = a_clone
            if y <= spec.censor_k:
                cens[j, t] = 1

    stan_data = {
        "T": T,
        "hours": [float(x) for x in spec.hours],
        "J": J_N_LOCI,
        "D": D.tolist(),
        "Y": Y.tolist(),
        "cens": cens.tolist(),
        "censor_upper": censor_upper.tolist(),
        "alpha_tech": [alpha_tech] * J_N_LOCI,
        "beta_tech": [beta_tech] * J_N_LOCI,
        "use_frag_lik": 0,
        "tf_frag_obs": [0.0] * T,
        "tf_frag_se": [1.0] * T,
    }
    sim_diag = {
        "n_censored_obs": int(cens.sum()),
        "frac_censored_obs": float(cens.mean()),
        "n_zero_obs": int(np.sum(Y == 0)),
        "y_min": int(Y.min()),
        "y_max": int(Y.max()),
        "p_min": float(p_used.min()),
        "p_max": float(p_used.max()),
        "clone_tf_min": float(clone.min()),
        "clone_tf_max": float(clone.max()),
        "depth_constant": spec.depth,
        "censor_rule": f"cens=1 iff Y <= k={spec.censor_k}; censor_upper=k per observation",
    }
    return truth, stan_data, sim_diag


def _normalize_col(name: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")


def extract_fit_result(fit: Any, spec: BatchSpec, rep: int,
                       truth: dict, duration_sec: float) -> dict[str, Any]:
    draws_df = fit.draws_pd()
    n_draws = int(len(draws_df))
    summary_df = fit.summary()
    param_summary: dict[str, dict[str, float]] = {}
    for pname, row in summary_df.iterrows():
        vals: dict[str, float] = {}
        for col, val in row.items():
            try:
                fv = float(val)
                if math.isfinite(fv):
                    vals[_normalize_col(col)] = fv
            except (TypeError, ValueError):
                continue
        param_summary[str(pname)] = vals

    def row_for(target: str) -> dict[str, float]:
        if target in param_summary:
            return param_summary[target]
        norm_target = _normalize_col(target)
        for name, row in param_summary.items():
            if _normalize_col(name) == norm_target:
                return row
        # CmdStan array indexing fallback.
        prefix = norm_target.rstrip("0123456789_")
        for name, row in param_summary.items():
            nn = _normalize_col(name)
            if nn.startswith(prefix + "_"):
                return row
        return {}

    def metric(target: str, *keys: str) -> float | None:
        row = row_for(target)
        for key in keys:
            nk = _normalize_col(key)
            if nk in row:
                return row[nk]
        aliases = {
            "rhat": ("r_hat", "rhat"),
            "ess_bulk": ("ess_bulk", "n_eff", "ess"),
            "ess_tail": ("ess_tail", "n_eff", "ess"),
        }
        for key in keys:
            for alias in aliases.get(key, ()):  # type: ignore[arg-type]
                if alias in row:
                    return row[alias]
        return None

    method_vars = fit.method_variables()
    divergent = np.asarray(method_vars.get("divergent__", []), dtype=float).reshape(-1)
    treedepth = np.asarray(method_vars.get("treedepth__", []), dtype=float).reshape(-1)
    n_div = int(np.sum(divergent > 0.5)) if divergent.size else 0
    n_td_hit = int(np.sum(treedepth >= SAMPLING["max_treedepth"])) if treedepth.size else 0

    all_rhats = [v.get("r_hat", v.get("rhat")) for v in param_summary.values()]
    all_rhats = [x for x in all_rhats if x is not None and math.isfinite(x)]
    all_ess = [v.get("ess_bulk", v.get("n_eff")) for v in param_summary.values()]
    all_ess = [x for x in all_ess if x is not None and math.isfinite(x)]

    posterior: dict[str, dict[str, Any]] = {}
    target_quality: dict[str, dict[str, Any]] = {}
    scales = prior_scales()
    scale_prefix = spec.model

    for target in TARGETS_BY_MODEL[spec.model]:
        if target not in draws_df.columns:
            continue
        vals = draws_df[target].to_numpy(dtype=float)
        vals = vals[np.isfinite(vals)]
        if vals.size == 0:
            continue
        truth_val = truth.get(target)
        q025, q50, q975 = np.percentile(vals, [2.5, 50.0, 97.5])
        post_var = float(np.var(vals))
        scale_key = f"{scale_prefix}__{target}_identity"
        if target in {"q0", "A_S0", "A_R0", "TF0_S", "TF0_R", "beta_RS"}:
            scale_key = f"{scale_prefix}__{target}_log"
            prior_var = scales.get(scale_key)
            post_scale_var = float(np.var(np.log(np.maximum(vals, 1e-12))))
        else:
            prior_var = scales.get(scale_key)
            post_scale_var = post_var
        shrinkage = None
        if prior_var and prior_var > 0:
            shrinkage = 1.0 - post_scale_var / prior_var
        rank = None
        covered = None
        zbias = None
        if isinstance(truth_val, (int, float)) and math.isfinite(float(truth_val)):
            tv = float(truth_val)
            rank = int(np.sum(vals < tv))
            covered = bool(q025 <= tv <= q975)
            sd = float(np.std(vals))
            zbias = float((float(q50) - tv) / sd) if sd > 0 else None
        rhat = metric(target, "rhat")
        ess_bulk = metric(target, "ess_bulk")
        ess_tail = metric(target, "ess_tail")
        quality_ok = bool(
            rhat is not None and rhat <= GATE["max_rhat"]
            and ess_bulk is not None and ess_bulk >= GATE["core_target_min_ess_bulk"]
        )
        posterior[target] = {
            "mean": float(np.mean(vals)),
            "median": float(q50),
            "sd": float(np.std(vals)),
            "q025": float(q025),
            "q975": float(q975),
            "rank": rank,
            "covered": covered,
            "zbias": zbias,
            "posterior_variance": post_var,
            "posterior_scale_variance": post_scale_var,
            "prior_scale_variance": prior_var,
            "shrinkage": shrinkage,
            "n_draws": int(vals.size),
        }
        target_quality[target] = {
            "rhat": rhat,
            "ess_bulk": ess_bulk,
            "ess_tail": ess_tail,
            "rhat_ok": rhat is not None and rhat <= GATE["max_rhat"],
            "ess_bulk_ok": ess_bulk is not None
            and ess_bulk >= GATE["core_target_min_ess_bulk"],
            "quality_ok": quality_ok,
        }

    corr_cols = [c for c in TARGETS_BY_MODEL[spec.model] if c in draws_df.columns]
    corr_records: list[dict[str, Any]] = []
    if len(corr_cols) >= 2:
        sub = draws_df[corr_cols].apply(pd.to_numeric, errors="coerce")
        pearson = sub.corr(method="pearson")
        spearman = sub.corr(method="spearman")
        for i, x in enumerate(corr_cols):
            for y in corr_cols[i + 1:]:
                cp = pearson.loc[x, y]
                cs = spearman.loc[x, y]
                if pd.notna(cp):
                    corr_records.append({
                        "x": x, "y": y,
                        "pearson": float(cp),
                        "spearman": float(cs) if pd.notna(cs) else None,
                        "abs_pearson": float(abs(cp)),
                    })

    core_bad = [
        t for t in CORE_TARGETS
        if t in target_quality and not target_quality[t]["quality_ok"]
    ]
    bad_reasons: list[str] = []
    if n_div > 0:
        bad_reasons.append(f"divergent_transitions={n_div}")
    if n_td_hit > 0:
        bad_reasons.append(f"max_treedepth_hits={n_td_hit}")
    if core_bad:
        bad_reasons.append("core_quality_failure=" + ",".join(core_bad))
    bad_diag = bool(bad_reasons)

    max_corr = max(corr_records, key=lambda r: r["abs_pearson"], default=None)
    result = {
        "schema_version": SCHEMA_VERSION,
        "run_id": RUN_ID,
        "run_kind": RUN_KIND,
        "status": "ok",
        "created_utc": utc_now(),
        "duration_sec": duration_sec,
        "job": {
            "batch_idx": spec.idx,
            "batch": spec.name,
            "role": spec.role,
            "rep": rep,
            "job_key": job_key(spec, rep),
            "relpath": str(replicate_relpath(spec, rep)),
            "model": spec.model,
            "density": spec.density,
            "hours": list(spec.hours),
            "depth": spec.depth,
            "prior_strength": spec.prior_strength,
            "n_rep": spec.n_rep,
            "censor_k": spec.censor_k,
            "seed": seed_for(spec, rep),
        },
        "config": dict(SAMPLING),
        "gate": dict(GATE),
        "code_hashes": dict(CODE_HASHES),
        "truth": truth,
        "sim_diagnostics": None,
        "stan_data": None,
        "sampling": {
            "n_draws": n_draws,
            "n_divergent": n_div,
            # draws_pd()/method_variables() already stack all chains, so
            # n_draws == chains * iter_sampling and is the correct denominator.
            "divergent_frac": float(n_div / max(n_draws, 1)),
            "n_max_treedepth": n_td_hit,
            "max_summary_rhat_all_params": max(all_rhats) if all_rhats else None,
            "min_summary_ess_bulk_all_params": min(all_ess) if all_ess else None,
            "target_quality": target_quality,
            "bad_diagnostic_rep": bad_diag,
            "bad_reasons": bad_reasons,
        },
        "posterior": posterior,
        "correlations": corr_records,
        "max_abs_pair_corr": max_corr["abs_pearson"] if max_corr else None,
        "max_abs_pair_name": (
            f"{max_corr['x']}|{max_corr['y']}" if max_corr else None
        ),
    }
    return result


def make_error_record(spec: BatchSpec, rep: int, exc: BaseException,
                      started: float) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": RUN_ID,
        "run_kind": RUN_KIND,
        "status": "error",
        "created_utc": utc_now(),
        "duration_sec": time.time() - started,
        "job": {
            "batch_idx": spec.idx,
            "batch": spec.name,
            "role": spec.role,
            "rep": rep,
            "job_key": job_key(spec, rep),
            "relpath": str(replicate_relpath(spec, rep)),
            "model": spec.model,
            "density": spec.density,
            "hours": list(spec.hours),
            "depth": spec.depth,
            "prior_strength": spec.prior_strength,
            "n_rep": spec.n_rep,
            "censor_k": spec.censor_k,
            "seed": seed_for(spec, rep),
        },
        "config": dict(SAMPLING),
        "gate": dict(GATE),
        "code_hashes": dict(CODE_HASHES),
        "error": repr(exc),
        "traceback": traceback.format_exc(),
    }


_MODEL_CACHE: dict[str, Any] = {}


def get_cmdstan_model(model_name: str) -> Any:
    if model_name not in _MODEL_CACHE:
        from cmdstanpy import CmdStanModel
        filename = {
            "ratio": "ctdna_joint_kinetics_ratio.stan",
            "ridge": "ctdna_joint_kinetics_ridge.stan",
        }[model_name]
        _MODEL_CACHE[model_name] = CmdStanModel(stan_file=str(STAN_DIR / filename))
    return _MODEL_CACHE[model_name]


def execute_job(spec: BatchSpec, rep: int, outdir: Path) -> dict[str, Any]:
    started = time.time()
    seed = seed_for(spec, rep)
    truth, stan_data, sim_diag = simulate_truth_and_data(spec, seed)
    model = get_cmdstan_model(spec.model)
    csv_dir = outdir / "cmdstan_csv" / f"B{spec.idx}_{spec.name}" / (
        f"{spec.model}_s{spec.prior_strength}"
    ) / f"rep_{rep:03d}"
    csv_dir.mkdir(parents=True, exist_ok=True)
    try:
        fit = model.sample(
            data=stan_data,
            seed=seed,
            chains=SAMPLING["chains"],
            parallel_chains=SAMPLING["parallel_chains"],
            iter_warmup=SAMPLING["iter_warmup"],
            iter_sampling=SAMPLING["iter_sampling"],
            adapt_delta=SAMPLING["adapt_delta"],
            max_treedepth=SAMPLING["max_treedepth"],
            show_progress=False,
            show_console=False,
            refresh=1000,
            output_dir=str(csv_dir),
        )
        result = extract_fit_result(fit, spec, rep, truth, time.time() - started)
        result["sim_diagnostics"] = sim_diag
        result["stan_data"] = stan_data
        return result
    except Exception as exc:  # Preserve every failed replicate as an explicit JSON.
        err = make_error_record(spec, rep, exc, started)
        err["truth"] = truth
        err["sim_diagnostics"] = sim_diag
        err["stan_data"] = stan_data
        return err


def validate_existing(outdir: Path, allow_driver_drift: bool = False) -> dict[str, dict[str, Any]]:
    """严格校验既有分片。

    allow_driver_drift 仅供「代码改动后清点旧分片」使用：只放行 driver_hash
    一项不一致（分片本身与其参数/种子/Stan 哈希仍逐项校验），默认关闭。
    """
    expected = all_expected_jobs()
    found: dict[str, dict[str, Any]] = {}
    driver_drift = 0
    rep_root = outdir / "replicates"
    if not rep_root.exists():
        return found
    for path in sorted(rep_root.rglob("rep_*.json")):
        with path.open("r", encoding="utf-8") as fh:
            obj = json.load(fh)
        key = obj.get("job", {}).get("job_key")
        rel = str(path.relative_to(outdir))
        if key not in expected:
            raise DriftError(f"unexpected replicate JSON outside frozen grid: {rel}")
        spec, rep = expected[key]
        expected_rel = str(replicate_relpath(spec, rep))
        if rel != expected_rel:
            raise DriftError(f"path/key mismatch for {key}: {rel} != {expected_rel}")
        if key in found:
            raise DriftError(f"duplicate job_key shard: {key}")
        job = obj["job"]
        expected_seed = seed_for(spec, rep)
        checks = {
            "run_id": obj.get("run_id") == RUN_ID,
            "schema": obj.get("schema_version") == SCHEMA_VERSION,
            "seed": job.get("seed") == expected_seed,
            "model": job.get("model") == spec.model,
            "density": job.get("density") == spec.density,
            "hours": [float(x) for x in job.get("hours", [])] == list(spec.hours),
            "depth": job.get("depth") == spec.depth,
            "strength": job.get("prior_strength") == spec.prior_strength,
            "censor_k": job.get("censor_k") == spec.censor_k,
            "n_rep": job.get("n_rep") == spec.n_rep,
            "config": obj.get("config") == SAMPLING,
            "driver_hash": obj.get("code_hashes", {}).get("driver") == CODE_HASHES["driver"],
            "stan_hash": obj.get("code_hashes", {}).get(
                "ratio_stan" if spec.model == "ratio" else "ridge_stan"
            ) == (CODE_HASHES["ratio_stan"] if spec.model == "ratio"
                  else CODE_HASHES["ridge_stan"]),
        }
        failed = [k for k, ok in checks.items() if not ok]
        if failed and not (allow_driver_drift and failed == ["driver_hash"]):
            raise DriftError(f"parameter/code drift in existing shard {key}: {failed}")
        if failed:
            driver_drift += 1
        found[key] = obj
    if driver_drift:
        print(f"WARN: {driver_drift} 个分片的 driver_hash 与当前脚本不一致"
              f"（--allow-code-drift 放行；其余字段逐项一致）", file=sys.stderr)
    return found


def restore_from_shared(outdir: Path, shared_dir: Path) -> int:
    shared_rep = shared_dir / "replicates"
    if not shared_rep.exists():
        return 0
    restored = 0
    for sp in sorted(shared_rep.rglob("rep_*.json")):
        rel = sp.relative_to(shared_dir)
        lp = outdir / rel
        if lp.exists():
            if sha256_file(lp) != sha256_file(sp):
                raise DriftError(
                    f"local/shared shard content mismatch for {rel}; refusing to overwrite"
                )
            continue
        lp.parent.mkdir(parents=True, exist_ok=True)
        tmp = lp.with_name(f".{lp.name}.restore.tmp")
        shutil.copy2(sp, tmp)
        os.replace(tmp, lp)
        restored += 1
    return restored


def sync_file_to_shared(local: Path, outdir: Path, shared_dir: Path) -> None:
    rel = local.relative_to(outdir)
    dest = shared_dir / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    shutil.copy2(local, tmp)
    os.replace(tmp, dest)


def load_result_objects(outdir: Path) -> list[dict[str, Any]]:
    objects: list[dict[str, Any]] = []
    rep_root = outdir / "replicates"
    if not rep_root.exists():
        return objects
    for path in sorted(rep_root.rglob("rep_*.json")):
        with path.open("r", encoding="utf-8") as fh:
            objects.append(json.load(fh))
    return objects


def make_flat_row(obj: dict[str, Any]) -> dict[str, Any]:
    job = obj.get("job", {})
    sampling = obj.get("sampling", {}) or {}
    posterior = obj.get("posterior", {}) or {}
    q0 = posterior.get("q0", {}) or {}
    dr = posterior.get("d_r", {}) or {}
    return {
        "run_id": obj.get("run_id"),
        "batch_idx": job.get("batch_idx"),
        "batch": job.get("batch"),
        "role": job.get("role"),
        "rep": job.get("rep"),
        "job_key": job.get("job_key"),
        "status": obj.get("status"),
        "model": job.get("model"),
        "density": job.get("density"),
        "hours": json.dumps(job.get("hours", []), separators=(",", ":")),
        "depth": job.get("depth"),
        "prior_strength": job.get("prior_strength"),
        "seed": job.get("seed"),
        "n_draws": sampling.get("n_draws"),
        "n_divergent": sampling.get("n_divergent"),
        "n_max_treedepth": sampling.get("n_max_treedepth"),
        "bad_diagnostic_rep": sampling.get("bad_diagnostic_rep"),
        "bad_reasons": ";".join(sampling.get("bad_reasons", []) or []),
        "q0_truth": (obj.get("truth") or {}).get("q0"),
        "q0_median": q0.get("median"),
        "q0_coverage": q0.get("covered"),
        "q0_rank": q0.get("rank"),
        "q0_shrinkage": q0.get("shrinkage"),
        "q0_rhat": (sampling.get("target_quality", {}).get("q0", {}) or {}).get("rhat"),
        "q0_ess_bulk": (sampling.get("target_quality", {}).get("q0", {}) or {}).get("ess_bulk"),
        "d_r_truth": (obj.get("truth") or {}).get("d_r"),
        "d_r_median": dr.get("median"),
        "d_r_coverage": dr.get("covered"),
        "d_r_rank": dr.get("rank"),
        "d_r_shrinkage": dr.get("shrinkage"),
        "d_r_rhat": (sampling.get("target_quality", {}).get("d_r", {}) or {}).get("rhat"),
        "d_r_ess_bulk": (sampling.get("target_quality", {}).get("d_r", {}) or {}).get("ess_bulk"),
        "max_abs_pair_corr": obj.get("max_abs_pair_corr"),
        "max_abs_pair_name": obj.get("max_abs_pair_name"),
        "duration_sec": obj.get("duration_sec"),
        "error": obj.get("error"),
    }


def make_diag_row(obj: dict[str, Any]) -> dict[str, Any]:
    job = obj.get("job", {})
    cfg = obj.get("config", {}) or {}
    sampling = obj.get("sampling", {}) or {}
    tq = sampling.get("target_quality", {}) or {}
    q0 = tq.get("q0", {}) or {}
    dr = tq.get("d_r", {}) or {}
    return {
        "run_id": obj.get("run_id"),
        "batch_idx": job.get("batch_idx"),
        "batch": job.get("batch"),
        "rep": job.get("rep"),
        "job_key": job.get("job_key"),
        "status": obj.get("status"),
        "model": job.get("model"),
        "density": job.get("density"),
        "depth": job.get("depth"),
        "prior_strength": job.get("prior_strength"),
        "seed": job.get("seed"),
        "chains": cfg.get("chains"),
        "iter_warmup": cfg.get("iter_warmup"),
        "iter_sampling": cfg.get("iter_sampling"),
        "adapt_delta": cfg.get("adapt_delta"),
        "max_treedepth": cfg.get("max_treedepth"),
        "n_draws": sampling.get("n_draws"),
        "n_divergent": sampling.get("n_divergent"),
        "divergent_frac": sampling.get("divergent_frac"),
        "n_max_treedepth": sampling.get("n_max_treedepth"),
        "max_summary_rhat_all_params": sampling.get("max_summary_rhat_all_params"),
        "min_summary_ess_bulk_all_params": sampling.get("min_summary_ess_bulk_all_params"),
        "q0_rhat": q0.get("rhat"),
        "q0_ess_bulk": q0.get("ess_bulk"),
        "q0_ess_tail": q0.get("ess_tail"),
        "d_r_rhat": dr.get("rhat"),
        "d_r_ess_bulk": dr.get("ess_bulk"),
        "d_r_ess_tail": dr.get("ess_tail"),
        "bad_diagnostic_rep": sampling.get("bad_diagnostic_rep"),
        "bad_reasons": ";".join(sampling.get("bad_reasons", []) or []),
        "duration_sec": obj.get("duration_sec"),
    }


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float | None, float | None]:
    if n <= 0:
        return None, None
    phat = k / n
    denom = 1.0 + z * z / n
    center = (phat + z * z / (2 * n)) / denom
    half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def target_verdict_for(verdict_row: dict[str, Any]) -> str:
    n = verdict_row.get("n") or 0
    if n == 0:
        return "no_data"
    if (verdict_row.get("quality_pass_frac") or 0.0) < 0.90:
        return "sampling_failure"
    coverage = verdict_row.get("coverage")
    shrink = verdict_row.get("median_shrinkage")
    if coverage is None or coverage < GATE["coverage_lo"] or coverage > GATE["coverage_hi"]:
        return "coverage_outside_gate"
    if shrink is None or shrink < GATE["shrink_estimable"]:
        return "weak_shrinkage"
    return "estimable"


def aggregate(outdir: Path) -> dict[str, pd.DataFrame]:
    objects = load_result_objects(outdir)
    ok_objects = [o for o in objects if o.get("status") == "ok"]

    flat = pd.DataFrame([make_flat_row(o) for o in objects], columns=FLAT_COLUMNS)
    diag = pd.DataFrame([make_diag_row(o) for o in objects], columns=DIAG_COLUMNS)
    write_csv_atomic(flat, outdir / "replicates_flat.csv")
    write_csv_atomic(diag, outdir / "replicate_diagnostics.csv")

    target_rows: list[dict[str, Any]] = []
    grid_rows: list[dict[str, Any]] = []
    diag_rows: list[dict[str, Any]] = []
    corr_rows: list[dict[str, Any]] = []
    rank_rows: list[dict[str, Any]] = []

    for spec in BATCHES:
        batch_objs = [
            o for o in objects
            if o.get("job", {}).get("batch_idx") == spec.idx
        ]
        ok = [o for o in batch_objs if o.get("status") == "ok"]
        errored = [o for o in batch_objs if o.get("status") == "error"]
        bad = [o for o in ok if (o.get("sampling") or {}).get("bad_diagnostic_rep")]
        div_reps = [o for o in ok if (o.get("sampling") or {}).get("n_divergent", 0) > 0]
        td_reps = [o for o in ok if (o.get("sampling") or {}).get("n_max_treedepth", 0) > 0]
        rhats: list[float] = []
        ess: list[float] = []
        for o in ok:
            for t in CORE_TARGETS:
                q = ((o.get("sampling") or {}).get("target_quality", {}) or {}).get(t, {})
                if q.get("rhat") is not None:
                    rhats.append(float(q["rhat"]))
                if q.get("ess_bulk") is not None:
                    ess.append(float(q["ess_bulk"]))
        diag_rows.append({
            "batch_idx": spec.idx,
            "batch": spec.name,
            "model": spec.model,
            "density": spec.density,
            "depth": spec.depth,
            "prior_strength": spec.prior_strength,
            "jobs_expected": spec.n_rep,
            "json_total": len(batch_objs),
            "ok": len(ok),
            "error": len(errored),
            "bad_diagnostic_reps": len(bad),
            "bad_diagnostic_frac": len(bad) / max(len(ok), 1),
            "diagnostic_gate_pass": len(bad) / max(len(ok), 1) <= GATE["max_bad_diag_rep_frac"],
            "divergent_reps": len(div_reps),
            "treedepth_hit_reps": len(td_reps),
            "total_divergent": int(sum((o.get("sampling") or {}).get("n_divergent", 0) for o in ok)),
            "median_core_rhat": float(np.median(rhats)) if rhats else None,
            "max_core_rhat": float(np.max(rhats)) if rhats else None,
            "min_core_ess_bulk": float(np.min(ess)) if ess else None,
            "median_core_ess_bulk": float(np.median(ess)) if ess else None,
        })

        targets = TARGETS_BY_MODEL[spec.model]
        estimable_targets: list[str] = []
        for target in targets:
            vals = []
            cover = []
            ranks = []
            zbias = []
            shrink = []
            rhat_pass = []
            ess_pass = []
            quality_pass = []
            for o in ok:
                p = (o.get("posterior") or {}).get(target)
                if not p:
                    continue
                vals.append(p.get("median"))
                if p.get("covered") is not None:
                    cover.append(int(bool(p["covered"])))
                if p.get("rank") is not None:
                    ranks.append(int(p["rank"]))
                if p.get("zbias") is not None:
                    zbias.append(abs(float(p["zbias"])))
                if p.get("shrinkage") is not None:
                    shrink.append(float(p["shrinkage"]))
                q = ((o.get("sampling") or {}).get("target_quality", {}) or {}).get(target, {})
                if q:
                    rhat_pass.append(bool(q.get("rhat_ok")))
                    ess_pass.append(bool(q.get("ess_bulk_ok")))
                    quality_pass.append(bool(q.get("quality_ok")))
            n = len(ok)
            cov = sum(cover) / len(cover) if cover else None
            lo, hi = wilson_interval(sum(cover), len(cover)) if cover else (None, None)
            row = {
                "batch_idx": spec.idx,
                "batch": spec.name,
                "model": spec.model,
                "density": spec.density,
                "depth": spec.depth,
                "prior_strength": spec.prior_strength,
                "target": target,
                "n": n,
                "n_with_posterior": len(vals),
                "coverage": cov,
                "coverage_wilson_lo": lo,
                "coverage_wilson_hi": hi,
                "median_abs_zbias": float(np.median(zbias)) if zbias else None,
                "median_shrinkage": float(np.median(shrink)) if shrink else None,
                "q025_shrinkage": float(np.quantile(shrink, 0.25)) if shrink else None,
                "q975_shrinkage": float(np.quantile(shrink, 0.75)) if shrink else None,
                "rhat_pass_frac": sum(rhat_pass) / len(rhat_pass) if rhat_pass else None,
                "ess_pass_frac": sum(ess_pass) / len(ess_pass) if ess_pass else None,
                "quality_pass_frac": sum(quality_pass) / len(quality_pass) if quality_pass else None,
                "rank_mean": float(np.mean(ranks)) if ranks else None,
                "rank_sd": float(np.std(ranks)) if ranks else None,
            }
            # Decile rank histogram.
            if ranks:
                n_draws = int(ok[0].get("sampling", {}).get("n_draws", 1000))
                bins = [0] * 10
                width = max(n_draws // 10, 1)
                for r in ranks:
                    b = min(9, max(0, int(r // width)))
                    bins[b] += 1
                expected = len(ranks) / 10.0
                row["rank_decile_chi2"] = float(sum((x - expected) ** 2 / expected for x in bins))
                for b, count in enumerate(bins):
                    rank_rows.append({
                        "batch_idx": spec.idx, "batch": spec.name,
                        "target": target, "decile": b, "count": count,
                        "expected_per_decile": expected,
                    })
            row["verdict"] = target_verdict_for(row)
            if row["verdict"] == "estimable":
                estimable_targets.append(target)
            target_rows.append(row)

        # Correlation table.
        for o in ok:
            for cr in o.get("correlations", []) or []:
                corr_rows.append({
                    "batch_idx": spec.idx,
                    "batch": spec.name,
                    "rep": o["job"]["rep"],
                    "job_key": o["job"]["job_key"],
                    **cr,
                })

        diag_pass = len(bad) / max(len(ok), 1) <= GATE["max_bad_diag_rep_frac"]
        tby = {r["target"]: r for r in target_rows if r["batch_idx"] == spec.idx}
        if spec.model == "ratio":
            q0_ok = tby.get("q0", {}).get("verdict") == "estimable"
            dr_ok = tby.get("d_r", {}).get("verdict") == "estimable"
            if not diag_pass:
                state = "not_interpretable_sampling_failure"
                ratio_ok = False
            elif q0_ok and dr_ok:
                state = "estimable_ratio_targets"
                ratio_ok = True
            elif len(estimable_targets) >= 2:
                state = "partial_some_components"
                ratio_ok = False
            else:
                state = "not_estimable"
                ratio_ok = False
            extra = {
                "ridge_strong_pair_frac": None,
                "ridge_median_abs_product_corr": None,
            }
        else:
            pair_vals = []
            for o in ok:
                for cr in o.get("correlations", []) or []:
                    if {cr["x"], cr["y"]} == {"beta_RS", "TF0_R"}:
                        pair_vals.append(cr["abs_pearson"])
            strong_frac = (
                sum(x >= GATE["ridge_abs_corr"] for x in pair_vals) / len(pair_vals)
                if pair_vals else None
            )
            comps = ["TF0_S", "TF0_R", "beta_RS"]
            comps_ok = all(tby.get(t, {}).get("verdict") == "estimable" for t in comps)
            q0_ok = tby.get("q0", {}).get("verdict") == "estimable"
            dr_ok = tby.get("d_r", {}).get("verdict") == "estimable"
            if not diag_pass:
                state = "not_interpretable_sampling_failure"
            elif comps_ok and (strong_frac is None or strong_frac < GATE["ridge_strong_rep_frac"]):
                state = "estimable_explicit_components"
            elif q0_ok and dr_ok:
                state = "ratio_only"
            else:
                state = "not_estimable"
            ratio_ok = q0_ok and dr_ok and diag_pass
            extra = {
                "ridge_strong_pair_frac": strong_frac,
                "ridge_median_abs_product_corr": float(np.median(pair_vals)) if pair_vals else None,
            }

        grid_rows.append({
            "batch_idx": spec.idx,
            "batch": spec.name,
            "role": spec.role,
            "model": spec.model,
            "density": spec.density,
            "hours": json.dumps(list(spec.hours), separators=(",", ":")),
            "depth": spec.depth,
            "prior_strength": spec.prior_strength,
            "jobs_expected": spec.n_rep,
            "json_total": len(batch_objs),
            "ok": len(ok),
            "error": len(errored),
            "diagnostic_gate_pass": diag_pass,
            "bad_diagnostic_frac": len(bad) / max(len(ok), 1),
            "estimable_targets": ";".join(estimable_targets),
            "three_state_verdict": state,
            "ratio_targets_ok": ratio_ok,
            **extra,
        })

    target_df = pd.DataFrame(target_rows)
    grid_df = pd.DataFrame(grid_rows)
    diag_summary_df = pd.DataFrame(diag_rows)
    corr_df = pd.DataFrame(corr_rows)
    rank_df = pd.DataFrame(rank_rows)

    # Phase-transition long table for the four primary ratio cells.
    phase_rows: list[dict[str, Any]] = []
    primary = [s for s in BATCHES if s.role == "primary"]
    for spec in primary:
        for target in ("q0", "d_r", "r_S", "r_R", "A_S0", "A_R0"):
            tr = next((r for r in target_rows
                       if r["batch_idx"] == spec.idx and r["target"] == target), None)
            if tr:
                phase_rows.append({
                    "batch_idx": spec.idx,
                    "density": spec.density,
                    "depth": spec.depth,
                    "prior_strength": spec.prior_strength,
                    "target": target,
                    "coverage": tr["coverage"],
                    "median_shrinkage": tr["median_shrinkage"],
                    "median_abs_zbias": tr["median_abs_zbias"],
                    "quality_pass_frac": tr["quality_pass_frac"],
                    "verdict": tr["verdict"],
                })
    phase_df = pd.DataFrame(phase_rows)

    event_rows: list[dict[str, Any]] = []
    tindex = {(r["batch_idx"], r["target"]): r for r in target_rows}

    def add_event(name: str, left_idx: int, right_idx: int, vary: str) -> None:
        for target in ("q0", "d_r"):
            a = tindex.get((left_idx, target))
            b = tindex.get((right_idx, target))
            if not a or not b:
                continue
            event_rows.append({
                "event": name,
                "varying_factor": vary,
                "target": target,
                "left_batch": BATCHES[left_idx].name,
                "right_batch": BATCHES[right_idx].name,
                "coverage_left": a["coverage"],
                "coverage_right": b["coverage"],
                "delta_coverage": (
                    b["coverage"] - a["coverage"]
                    if a["coverage"] is not None and b["coverage"] is not None else None
                ),
                "shrink_left": a["median_shrinkage"],
                "shrink_right": b["median_shrinkage"],
                "delta_shrinkage": (
                    b["median_shrinkage"] - a["median_shrinkage"]
                    if a["median_shrinkage"] is not None and b["median_shrinkage"] is not None
                    else None
                ),
                "verdict_left": a["verdict"],
                "verdict_right": b["verdict"],
                "state_transition": f"{a['verdict']} -> {b['verdict']}",
            })

    add_event("density_500_depth", 0, 2, "dense_to_sparse")
    add_event("density_3000_depth", 1, 3, "dense_to_sparse")
    add_event("depth_dense", 0, 1, "500_to_3000")
    add_event("depth_sparse", 2, 3, "500_to_3000")
    add_event("prior_strength_dense_3000", 1, 5, "100_to_1000")
    events_df = pd.DataFrame(event_rows)

    tables = {
        "grid_target_summary": target_df,
        "target_verdict": target_df,
        "grid_verdict": grid_df,
        "cell_diagnostics_summary": diag_summary_df,
        "correlations": corr_df,
        "rank_histograms": rank_df,
        "phase_transition_long": phase_df,
        "phase_transition_events": events_df,
    }
    for filename, df in tables.items():
        write_csv_atomic(df, outdir / f"{filename}.csv")
    return tables


def write_shard_manifest(outdir: Path, shared_dir: Path | None) -> None:
    rows = []
    for path in sorted((outdir / "replicates").rglob("rep_*.json")):
        obj = json.loads(path.read_text(encoding="utf-8"))
        rows.append({
            "job_key": obj.get("job", {}).get("job_key"),
            "status": obj.get("status"),
            "seed": obj.get("job", {}).get("seed"),
            "relative_path": str(path.relative_to(outdir)),
            "sha256": sha256_file(path),
            "shared_path": str(shared_dir / path.relative_to(outdir)) if shared_dir else "",
        })
    df = pd.DataFrame(rows, columns=[
        "job_key", "status", "seed", "relative_path", "sha256", "shared_path"
    ])
    write_csv_atomic(df, outdir / "shards_manifest.csv")


def build_run_manifest(outdir: Path, shared_dir: Path | None,
                       code_commit: str | None, started_at: str | None) -> dict[str, Any]:
    objects = load_result_objects(outdir)
    expected = all_expected_jobs()
    by_status: dict[str, int] = {}
    batch_counts = []
    for spec in BATCHES:
        objs = [o for o in objects if o.get("job", {}).get("batch_idx") == spec.idx]
        for o in objs:
            by_status[o.get("status", "unknown")] = by_status.get(o.get("status", "unknown"), 0) + 1
        batch_counts.append({
            "batch_idx": spec.idx,
            "batch": spec.name,
            "model": spec.model,
            "density": spec.density,
            "depth": spec.depth,
            "prior_strength": spec.prior_strength,
            "expected": spec.n_rep,
            "json": len(objs),
            "ok": sum(o.get("status") == "ok" for o in objs),
            "error": sum(o.get("status") == "error" for o in objs),
        })
    manifest = {
        "schema_version": "ctdna_phase4_compact_run_manifest_v1",
        "run_id": RUN_ID,
        "run_kind": RUN_KIND,
        "created_utc": started_at or utc_now(),
        "updated_utc": utc_now(),
        "seed_base": SEED_BASE,
        "seed_formula": "SEED_BASE + rep*1_000_000 + batch_idx*1000 + prior_strength",
        "sampling": SAMPLING,
        "gate": GATE,
        "grid": {
            "n_batches": len(BATCHES),
            "n_formal_sample_calls": len(expected),
            "primary_ratio_cells": 4,
            "ridge_probe_cells": 1,
            "prior_sensitivity_cells": 1,
            "replicates_per_cell": 30,
            "j_loci": J_N_LOCI,
            "j_r_clone_fixed": J_N_R_CLONE,
        },
        "code_commit_at_launch": code_commit or git_head(),
        "code_hashes": CODE_HASHES,
        "shared_dir": str(shared_dir) if shared_dir else None,
        "shared_role": "shared shards are the reset-resistant bottom copy",
        "counts": {
            "expected": len(expected),
            "json": len(objects),
            "ok": by_status.get("ok", 0),
            "error": by_status.get("error", 0),
            "remaining": len(expected) - len(objects),
        },
        "batches": batch_counts,
        "completion_complete": len(objects) == len(expected),
    }
    write_json_atomic(outdir / "run_manifest.json", manifest)
    return manifest


def checkpoint(outdir: Path, shared_dir: Path | None,
               code_commit: str | None, started_at: str | None) -> None:
    aggregate(outdir)
    write_shard_manifest(outdir, shared_dir)
    manifest = build_run_manifest(outdir, shared_dir, code_commit, started_at)
    if shared_dir is not None:
        shared_dir.mkdir(parents=True, exist_ok=True)
        for name in [
            "replicates_flat.csv", "replicate_diagnostics.csv",
            "grid_target_summary.csv", "target_verdict.csv", "grid_verdict.csv",
            "cell_diagnostics_summary.csv", "correlations.csv",
            "rank_histograms.csv", "phase_transition_long.csv",
            "phase_transition_events.csv", "shards_manifest.csv",
            "run_manifest.json", "run_config.json",
        ]:
            p = outdir / name
            if p.exists():
                sync_file_to_shared(p, outdir, shared_dir)
        for jp in (outdir / "replicates").rglob("rep_*.json"):
            sync_file_to_shared(jp, outdir, shared_dir)
    return manifest


def check_shared_writable(shared_dir: Path) -> None:
    shared_dir.mkdir(parents=True, exist_ok=True)
    test = shared_dir / ".write_test"
    test.write_text(f"{utc_now()}\n", encoding="utf-8")
    test.unlink()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=DEFAULT_OUTDIR)
    parser.add_argument("--shared-dir", type=Path, default=DEFAULT_SHARED_DIR,
                        help="可选：额外备份分片的外部目录（默认 None，不写仓外路径）")
    parser.add_argument("--batch-index", type=int, choices=[s.idx for s in BATCHES])
    parser.add_argument("--all", action="store_true", help="run all six batches in one process")
    parser.add_argument("--resume", action="store_true",
                        help="skip existing valid JSON shards after strict drift validation")
    parser.add_argument("--aggregate-only", action="store_true")
    parser.add_argument("--verify-only", action="store_true",
                        help="只校验既有分片数/哈希，不采样、不写共享盘、不改任何文件")
    parser.add_argument("--allow-code-drift", action="store_true",
                        help="配合 --verify-only：仅放行 driver_hash 一项不一致（代码改动后清点旧分片），"
                             "分片的参数/种子/Stan 哈希仍逐项校验")
    parser.add_argument("--code-commit", default=None)
    parser.add_argument("--no-shared", action="store_true",
                        help="强制不写共享盘（与默认行为等价，保留兼容）")
    args = parser.parse_args(argv)

    outdir: Path = args.outdir
    shared_dir = None if (args.no_shared or args.verify_only) else args.shared_dir

    if args.verify_only:
        existing = validate_existing(outdir, allow_driver_drift=args.allow_code_drift)
        ok_all = len(existing) == len(all_expected_jobs())
        print(json.dumps({
            "valid_existing_shards": len(existing),
            "expected": len(all_expected_jobs()),
            "outdir": str(outdir),
            "shared_dir": None,
            "allow_code_drift": args.allow_code_drift,
            "wrote_files": False,
        }, ensure_ascii=False, indent=2))
        return 0 if ok_all else 1

    outdir.mkdir(parents=True, exist_ok=True)

    if args.aggregate_only:
        aggregate(outdir)
        write_shard_manifest(outdir, shared_dir)
        build_run_manifest(outdir, shared_dir, args.code_commit, None)
        print(json.dumps({"aggregated": str(outdir)}, ensure_ascii=False))
        return 0

    if shared_dir is not None:
        check_shared_writable(shared_dir)
        restored = restore_from_shared(outdir, shared_dir)
        if restored:
            print(f"RESTORED_FROM_SHARED={restored}")

    existing = validate_existing(outdir)

    if args.batch_index is None and not args.all:
        parser.error("choose --batch-index N or --all")

    selected = list(BATCHES) if args.all else [batch_by_idx(args.batch_index)]
    run_config = {
        "schema_version": "ctdna_phase4_compact_run_config_v1",
        "run_id": RUN_ID,
        "run_kind": RUN_KIND,
        "created_utc": utc_now(),
        "seed_base": SEED_BASE,
        "seed_formula": "SEED_BASE + rep*1_000_000 + batch_idx*1000 + prior_strength",
        "sampling": SAMPLING,
        "gate": GATE,
        "batches": [asdict(s) for s in BATCHES],
        "code_hashes": CODE_HASHES,
        "code_commit_at_launch": args.code_commit or git_head(),
        "shared_dir": str(shared_dir) if shared_dir else None,
    }
    write_json_atomic(outdir / "run_config.json", run_config)
    started_at = utc_now()
    checkpoint(outdir, shared_dir, args.code_commit, started_at)

    for spec in selected:
        for rep in range(spec.n_rep):
            key = job_key(spec, rep)
            if key in existing:
                print(f"SKIP_VALID_SHARD {key}")
                continue
            print(f"RUN {key} seed={seed_for(spec, rep)} config={SAMPLING}", flush=True)
            result = execute_job(spec, rep, outdir)
            target_path = outdir / replicate_relpath(spec, rep)
            write_json_atomic(target_path, result)
            if shared_dir is not None:
                sync_file_to_shared(target_path, outdir, shared_dir)
            manifest = checkpoint(outdir, shared_dir, args.code_commit, started_at)
            print(
                f"DONE {key} status={result['status']} "
                f"counts={manifest['counts']['json']}/{manifest['counts']['expected']} "
                f"ok={manifest['counts']['ok']} error={manifest['counts']['error']}",
                flush=True,
            )
            if result["status"] == "error":
                # Keep the error visible in console but continue the frozen grid;
                # aggregation/report must retain it rather than deleting the shard.
                print(f"ERROR_SHARD {key}: {result.get('error')}", file=sys.stderr, flush=True)

    manifest = checkpoint(outdir, shared_dir, args.code_commit, started_at)
    print("FINAL_CHECKPOINT " + json.dumps(manifest["counts"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
