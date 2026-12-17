#!/usr/bin/env python3
"""Fast deterministic self-checks for the compact Phase 4 rerun.

The default mode does not run Stan MCMC.  It validates the frozen grid, seed
uniqueness, synthetic-data censoring/VAF constraints, Stan source corrections,
and aggregation over an empty temporary directory.  Use --compile to compile
both Stan models without sampling.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DRIVER = REPO_ROOT / "methods" / "run_sbc_validation.py"


def load_driver():
    spec = importlib.util.spec_from_file_location("phase4_sbc_driver", DRIVER)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load driver: {DRIVER}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--compile", action="store_true", help="compile both Stan models")
    parser.add_argument("--write-report", type=Path,
                        default=REPO_ROOT / "results/phase4/selftest/selftest_report.json")
    args = parser.parse_args()

    sbc = load_driver()
    checks: list[dict[str, object]] = []

    def check(name: str, ok: bool, detail: object = None) -> None:
        if not ok:
            raise AssertionError(f"self-test failed: {name} :: {detail}")
        checks.append({"name": name, "ok": True, "detail": detail})

    expected = sbc.all_expected_jobs()
    check("formal_job_count_180", len(expected) == 180, {"n": len(expected)})
    seeds = [sbc.seed_for(spec, rep) for spec in sbc.BATCHES for rep in range(spec.n_rep)]
    check("seed_unique", len(set(seeds)) == len(seeds), {"n": len(seeds)})
    check("six_batches", len(sbc.BATCHES) == 6, {"batches": [b.name for b in sbc.BATCHES]})
    check("four_primary_ratio_cells",
          sum(b.role == "primary" for b in sbc.BATCHES) == 4)
    check("one_ridge_probe", sum(b.role == "ridge_probe" for b in sbc.BATCHES) == 1)
    check("one_prior_sensitivity",
          sum(b.role == "prior_sensitivity" for b in sbc.BATCHES) == 1)
    check("sampling_frozen", sbc.SAMPLING == {
        "chains": 2, "iter_warmup": 500, "iter_sampling": 500,
        "adapt_delta": 0.95, "max_treedepth": 10, "parallel_chains": 2,
    }, sbc.SAMPLING)

    for spec in sbc.BATCHES:
        for rep in (0, spec.n_rep - 1):
            truth, data, diag = sbc.simulate_truth_and_data(spec, sbc.seed_for(spec, rep))
            T = len(spec.hours)
            check(f"{spec.name}_shape_rep{rep}",
                  len(data["Y"]) == sbc.J_N_LOCI and len(data["Y"][0]) == T
                  and len(data["hours"]) == T)
            check(f"{spec.name}_depth_constant_rep{rep}",
                  all(all(d == spec.depth for d in row) for row in data["D"]))
            check(f"{spec.name}_count_bounds_rep{rep}",
                  all(0 <= y <= spec.depth for row in data["Y"] for y in row))
            check(f"{spec.name}_censor_rule_rep{rep}",
                  all((c == 1 and y <= spec.censor_k and u == spec.censor_k)
                      or (c == 0 and y > spec.censor_k)
                      for yrow, crow, urow in zip(data["Y"], data["cens"], data["censor_upper"])
                      for y, c, u in zip(yrow, crow, urow)))
            check(f"{spec.name}_fragment_lik_off_rep{rep}", data["use_frag_lik"] == 0)
            check(f"{spec.name}_fixed_r_loci_rep{rep}", truth["z_R_loci"] == [0, 1, 2, 3])
            expected_alpha, expected_beta = sbc.beta_tech_params(spec.prior_strength)
            check(f"{spec.name}_tech_prior_strength_rep{rep}",
                  abs(truth["alpha_tech"] - expected_alpha) < 1e-12
                  and abs(truth["beta_tech"] - expected_beta) < 1e-12)

    ratio_stan = sbc.STAN_DIR / "ctdna_joint_kinetics_ratio.stan"
    ridge_stan = sbc.STAN_DIR / "ctdna_joint_kinetics_ridge.stan"
    for path in (ratio_stan, ridge_stan):
        text = path.read_text(encoding="utf-8")
        check(f"{path.name}_single_locus_joint_logsumexp",
              "target += log_sum_exp(log(pi) + sum(ll_R)" in text
              and "log1m(pi) + sum(ll_S)" in text)
        check(f"{path.name}_per_observation_censor_upper",
              "binomial_lcdf(censor_upper[j, t]" in text)
        check(f"{path.name}_vaf_cap_0_5", "fmin(0.5, 0.5 *" in text)
        check(f"{path.name}_fragment_switch", "use_frag_lik == 1" in text)
    ratio_text = ratio_stan.read_text(encoding="utf-8")
    check("ratio_delta_S_fixed", "real<lower=0, upper=1> A_S0;" in ratio_text)
    check("ratio_direct_q0", "real log_q0;" in ratio_text and "real q0 = exp(log_q0);" in ratio_text)
    ridge_text = ridge_stan.read_text(encoding="utf-8")
    check("ridge_retains_product_degeneracy",
          "real<lower=0, upper=1> TF0_R;" in ridge_text
          and "real<lower=0> beta_RS;" in ridge_text
          and "real A_R0 = beta_RS * TF0_R;" in ridge_text)

    with tempfile.TemporaryDirectory(prefix="phase4_selftest_") as td:
        outdir = Path(td)
        tables = sbc.aggregate(outdir)
        check("empty_aggregate_eight_tables", len(tables) == 8, sorted(tables))
        grid = tables["grid_verdict"]
        check("empty_grid_has_six_rows", len(grid) == 6, {"rows": len(grid)})
        check("empty_grid_expected_jobs", int(grid["jobs_expected"].sum()) == 180)
        sbc.write_shard_manifest(outdir, None)
        manifest = sbc.build_run_manifest(outdir, None, "SELFTEST", None)
        check("empty_manifest_expected_180", manifest["counts"]["expected"] == 180)
        check("empty_manifest_zero_json", manifest["counts"]["json"] == 0)

    if args.compile:
        from cmdstanpy import CmdStanModel
        for path in (ratio_stan, ridge_stan):
            model = CmdStanModel(stan_file=str(path))
            check(f"compile_{path.name}", model is not None,
                  {"exe": str(path.with_suffix(""))})

    report = {
        "schema_version": "ctdna_phase4_selftest_report_v1",
        "ok": True,
        "n_checks": len(checks),
        "checks": checks,
        "file_sha256": {
            "driver": file_sha(DRIVER),
            "ratio_stan": file_sha(ratio_stan),
            "ridge_stan": file_sha(ridge_stan),
        },
        "formal_grid": {
            "n_batches": len(sbc.BATCHES),
            "n_jobs": len(expected),
            "seed_base": sbc.SEED_BASE,
            "sampling": sbc.SAMPLING,
        },
    }
    args.write_report.parent.mkdir(parents=True, exist_ok=True)
    args.write_report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"ok": True, "n_checks": len(checks),
                      "report": str(args.write_report)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
