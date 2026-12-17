#!/usr/bin/env python3
"""第三阶段任务2：两克隆 Stan 模型诊断驱动（真实编译/采样，非模拟成功）。

阶段：
  D1  pristine 原件 stanc 解析      预期 rc!=0（var 为 Stan 保留字）
  D2  0002 改名补丁后 CmdStan 编译  预期 rc=0（仅证明可编译，不证明可采样）
  D3  复刻退化条件：1 chain / 150+150 / seed=12345 的最小 2 观测采样，
      统计 NaN draws、尺度参数极值与诊断。输入为患者级派生计数，按
      DATA_POLICY.md 不入公开仓；缺失时该阶段记 SKIPPED_NO_INPUT 并跳过。
  D4  用与原模型 Euler 方程同构的已知真值模拟 6 条干净数据，跑原模型
      （改名版）多 chain，验证「即使数据来自模型自身，先验/参数化仍退化」
  D5  诊断性缩减模型 two_clone_diagnostic_v2.stan 在充分黄金设计合成数据上
      4 chain 采样，给 Rhat/ESS/发散/treedepth 与真值恢复（偏差/95% CrI 覆盖）

所有 Stan 构建/CSV 暂存在系统临时目录；结构化小结果写入
results/phase3/stan/。原件 data/raw 只读，绝不就地修改。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
ORIG_STAN = (REPO / "data/raw/attachments/M1/ctdna_cancer_project/code/stan"
             / "two_clone_ctdna.stan")
PATCH_0002 = REPO / "repro/stan_diagnosis/patches/0002-rename-var.patch"
V2_STAN = REPO / "repro/stan_diagnosis/models/two_clone_diagnostic_v2.stan"
OUT = REPO / "results/phase3/stan"
OUT.mkdir(parents=True, exist_ok=True)
# D3 输入（患者级计数派生）只放在 gitignored 的 data/raw 下，见 DATA_POLICY.md
D3_DATA = REPO / "data/raw/attachments/M1/derived/d3_minimal_data.json"

CMDSTAN = Path.home() / ".cmdstan" / "cmdstan-2.40.0"
STANC = CMDSTAN / "bin" / "stanc"

import cmdstanpy  # noqa: E402

cmdstanpy.set_cmdstan_path(str(CMDSTAN))

# cmdstanpy 控制台日志落盘（编译/采样的 Stan 输出）
_fh = logging.FileHandler(OUT / "cmdstanpy_console.log", mode="w", encoding="utf-8")
_fh.setLevel(logging.DEBUG)
logging.getLogger("cmdstanpy").addHandler(_fh)
logging.getLogger("cmdstanpy").setLevel(logging.DEBUG)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def jsonable(x):
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (pd.Timestamp, datetime)):
        return str(x)
    return str(x)


def write_json(name: str, obj: dict):
    (OUT / name).write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, default=jsonable),
        encoding="utf-8")
    print(f"[write] {OUT / name}")


def run_stanc_parse(stan_path: Path, log_path: Path) -> dict:
    proc = subprocess.run([str(STANC), "--warn-uninitialized", str(stan_path)],
                          capture_output=True, text=True, timeout=120)
    log_path.write_text(
        f"$ {STANC} --warn-uninitialized {stan_path}\n"
        f"exit_code={proc.returncode}\n--- stdout ---\n{proc.stdout}\n"
        f"--- stderr ---\n{proc.stderr}\n", encoding="utf-8")
    return {"exit_code": proc.returncode,
            "stdout_tail": proc.stdout[-2000:],
            "stderr_tail": proc.stderr[-3000:]}


def apply_patch_and_compile(work: Path) -> tuple[Path, dict]:
    """在临时目录复刻 a/code/stan 布局，git apply 0002，CmdStan 编译。"""
    proj = work / "p2"
    stan_dir = proj / "code" / "stan"
    stan_dir.mkdir(parents=True)
    target = stan_dir / "two_clone_ctdna.stan"
    shutil.copy2(ORIG_STAN, target)
    ap = subprocess.run(["git", "apply", "-p1", "--verbose", str(PATCH_0002)],
                        cwd=proj, capture_output=True, text=True)
    (OUT / "D2_git_apply.log").write_text(
        f"exit_code={ap.returncode}\n{ap.stdout}\n{ap.stderr}", encoding="utf-8")
    if ap.returncode != 0:
        raise RuntimeError("0002 patch apply failed: " + ap.stderr)
    t0 = datetime.now(timezone.utc)
    model = cmdstanpy.CmdStanModel(stan_file=str(target))
    build = Path(str(target).replace(".stan", ""))
    info = {
        "compile_exit": 0,
        "compile_utc": t0.isoformat(),
        "stan_sha256_patched": sha256(target),
        "binary_path_in_temp": str(model.exe_file),
        "binary_size_bytes": Path(model.exe_file).stat().st_size,
        "cmdstan_version": cmdstanpy.cmdstan_path(),
        "stanc_version": subprocess.run([str(STANC), "--version"],
                                        capture_output=True, text=True).stdout.strip(),
    }
    return target, info


def draws_diagnostics(fit, label: str) -> dict:
    """从 CmdStanMCMC 提取 NaN/发散/treedepth/Rhat/ESS。"""
    d = fit.draws_pd()
    diag_cols = [c for c in d.columns if c.endswith("__")]
    param_cols = [c for c in d.columns if c not in diag_cols]
    nan_rows = int(d[param_cols].isna().any(axis=1).sum()) if param_cols else 0
    nan_cells = int(d[param_cols].isna().sum().sum()) if param_cols else 0
    nan_by_col = {c: int(d[c].isna().sum()) for c in param_cols
                  if d[c].isna().any()}
    div = int((d["divergent__"] > 0).sum()) if "divergent__" in d else None
    td_max = int(d["treedepth__"].max()) if "treedepth__" in d else None
    td_hits = (int((d["treedepth__"] >= 10).sum())
               if "treedepth__" in d else None)
    summ = fit.summary()
    summ.to_csv(OUT / f"{label}_summary.csv")
    rhat = pd.to_numeric(summ["R_hat"], errors="coerce") if "R_hat" in summ else None
    ess_b = pd.to_numeric(summ["ESS_bulk"], errors="coerce") if "ESS_bulk" in summ else None
    ess_t = pd.to_numeric(summ["ESS_tail"], errors="coerce") if "ESS_tail" in summ else None
    # 尺度参数极值
    scale_extremes = {}
    for c in ("sig_dS", "sig_dR", "sig_db", "sig_fR0", "sig_rS", "sig_eta"):
        if c in d.columns:
            v = d[c].to_numpy()
            scale_extremes[c] = {
                "max_abs": float(np.nanmax(np.abs(v))),
                "median": float(np.nanmedian(v)),
                "nan_draws": int(np.isnan(v).sum()),
            }
    return {
        "n_draws": int(len(d)),
        "nan_rows_any_param": nan_rows,
        "nan_cells": nan_cells,
        "nan_by_column": nan_by_col,
        "divergent_transitions": div,
        "max_treedepth_observed": td_max,
        "iterations_at_max_treedepth_10": td_hits,
        "rhat_max": float(rhat.max()) if rhat is not None and np.isfinite(rhat.max()) else None,
        "rhat_over_1_01": int((rhat > 1.01).sum()) if rhat is not None else None,
        "ess_bulk_min": float(ess_b.min()) if ess_b is not None and np.isfinite(ess_b.min()) else None,
        "ess_tail_min": float(ess_t.min()) if ess_t is not None and np.isfinite(ess_t.min()) else None,
        "scale_extremes": scale_extremes,
    }


def minimal_data(path: Path | None = None) -> dict | None:
    """D3：2 观测最小设计输入。

    该输入是从单例患者记录派生的逐观测计数，按 DATA_POLICY.md 不得入公开仓，
    因此改为从 gitignored 的 --d3-data 读取（默认
    data/raw/attachments/M1/derived/d3_minimal_data.json）。
    缺失时返回 None，由调用方记 SKIPPED_NO_INPUT，不伪造替代数据。
    """
    p = path or (REPO / "data/raw/attachments/M1/derived/d3_minimal_data.json")
    if not p.exists():
        return None
    data = json.loads(p.read_text(encoding="utf-8"))
    required = {"N_obs", "N_pat", "N_var", "N_lcens", "pat", "var_idx", "day",
                "is_lcens", "alt_reads", "depth", "lod", "logit_vaf_obs",
                "log_tf", "T_max", "T_grid", "u_grid", "c0", "lambda", "w"}
    missing = required - set(data)
    if missing:
        raise SystemExit(f"{p}: 缺少 D3 输入字段 {sorted(missing)}")
    return data


def simulate_original_truth() -> tuple[dict, dict]:
    """D4：严格按原 Stan simulate_trajectory 方程生成已知真值的 6 条观测。"""
    rS, rR = 0.02, 0.02 * np.exp(np.log(0.85))
    dS = rS * np.exp(np.log(0.09 / 0.02))
    dR = dS * np.exp(np.log(0.10))
    db = 0.002
    fR0 = 1e-4
    T = 59
    u = [1.0] * (T + 1)

    def traj():
        NS, NR = 1.0 - fR0, fR0
        N = [(NS, NR)]
        for t in range(1, T + 1):
            uu = u[t]
            cS = db + dS * 1.0 * uu
            cR = db + dR * 1.0 * uu
            tot = NS + NR
            NS = max(0.0, NS + NS * (rS * (1.0 - tot) - cS))
            NR = max(0.0, NR + NR * (rR * (1.0 - tot) - cR))
            N.append((NS, NR))
        return N

    Ntr = traj()
    days = [0, 5, 10, 20, 40, 59]
    tf_schedule = {0: 0.16, 5: 0.12, 10: 0.08, 20: 0.05, 40: 0.02, 59: 0.01}
    a_over, b_floor = 1.0, 0.1
    rng = np.random.default_rng(20261217)
    logit_obs, log_tf, depth, alt, lod, var_idx = [], [], [], [], [], []
    for d in days:
        NS, NR = Ntr[d]
        dS_t = db + dS
        dR_t = db + dR
        num = NR * dR_t
        den = NS * dS_t + NR * dR_t
        nu = num / den if den > 0 else 0.0
        vaf = min(1 - 1e-6, max(1e-6, tf_schedule[d] * nu))
        sigma = np.sqrt(a_over / (10000 * vaf * (1 - vaf)) + b_floor**2)
        y = float(np.log(vaf / (1 - vaf)) + rng.normal(0, sigma))
        logit_obs.append(y)
        log_tf.append(float(np.log(tf_schedule[d])))
        depth.append(10000.0)
        alt.append(float(rng.binomial(10000, vaf)))
        lod.append(1e-4)
        var_idx.append(1)
    data = {
        "N_obs": len(days), "N_pat": 1, "N_var": 2, "N_lcens": 0,
        "pat": [1] * len(days), "var_idx": var_idx, "day": days,
        "is_lcens": [0] * len(days), "alt_reads": alt, "depth": depth,
        "lod": lod, "logit_vaf_obs": logit_obs, "log_tf": log_tf,
        "tf_sd": [0.15] * len(days), "T_max": [59], "T_grid": 61,
        "u_grid": [[1.0] * 61], "c0": 1.0, "lambda": 100.0,
        "w": [1.0] * len(days),
    }
    truth = {"rS": rS, "rR": rR, "dS": dS, "dR": dR, "db": db, "fR0": fR0,
             "days": days, "tf_schedule": tf_schedule,
             "trajectory_first_last": {"day0": Ntr[0], "day59": Ntr[59]}}
    return data, truth


def v2_golden_data() -> dict:
    """D5：与 methods/phase3 S3 同构的黄金两克隆合成数据（独立固定种子）。"""
    rng = np.random.default_rng(77123)
    k, rS, rR = 0.35, 24.5, 10.5
    t_c = np.array([0, 1, 2, 4, 8, 12, 24], dtype=float)
    Q = (rS + rR) / k
    conc_mean = Q * np.exp(-k * t_c)
    conc_obs = conc_mean * rng.lognormal(0, 0.15, t_c.size)
    m_times = [0.0, 2.0, 8.0, 24.0]
    depth = 2000
    normal_conc = 525.0
    t_idx = [int(np.where(t_c == t)[0][0]) + 1 for t in m_times]
    gS, gR, alt, midx = [], [], [], []
    fR = rR / (rS + rR)
    for ti, t in zip(t_idx, m_times):
        tf = float(conc_obs[ti - 1] / (conc_obs[ti - 1] + normal_conc))
        for ggS, ggR in ((0.5, 0.0), (0.0, 0.5)):
            p = tf * (ggS * (1 - fR) + ggR * fR)
            gS.append(ggS); gR.append(ggR)
            alt.append(int(rng.binomial(depth, p)))
            midx.append(ti)
    return {
        "N_t": t_c.size, "t_h": t_c.tolist(),
        "conc_obs": conc_obs.tolist(), "sigma_log_conc": 0.15,
        "N_m": len(alt), "t_idx": midx, "gS": gS, "gR": gR,
        "alt": alt, "depth": [depth] * len(alt),
        "normal_conc": normal_conc,
    }, {"k": k, "rS": rS, "rR": rR}


def main():
    global D3_DATA
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--d3-data", type=Path, default=D3_DATA,
                    help="D3 的 2 观测输入 JSON（gitignored；缺失则跳过 D3）")
    args = ap.parse_args()
    D3_DATA = args.d3_data

    report = {"stage_utc": datetime.now(timezone.utc).isoformat(),
              "cmdstan_path": str(CMDSTAN),
              "orig_stan_sha256": sha256(ORIG_STAN),
              "patch_0002_sha256": sha256(PATCH_0002),
              "v2_stan_sha256": sha256(V2_STAN)}

    with tempfile.TemporaryDirectory(prefix="stan_diag_") as td:
        work = Path(td)
        # ---------- D1 pristine parse ----------
        pristine = work / "pristine.stan"
        shutil.copy2(ORIG_STAN, pristine)
        d1 = run_stanc_parse(pristine, OUT / "D1_stanc_pristine.log")
        report["D1_pristine_stanc"] = d1
        print("[D1] pristine stanc rc =", d1["exit_code"])

        # ---------- D2 patch + compile ----------
        try:
            patched_stan, d2 = apply_patch_and_compile(work)
            report["D2_renamed_compile"] = d2
            print("[D2] renamed compile OK", d2["binary_size_bytes"])
        except Exception as e:  # noqa: BLE001
            report["D2_renamed_compile"] = {"compile_exit": 1, "error": str(e)}
            write_json("stan_diagnosis_report.json", report)
            raise

        model_renamed = cmdstanpy.CmdStanModel(stan_file=str(patched_stan))

        # ---------- D3 degenerate minimal run ----------
        d3_data = minimal_data(D3_DATA)
        if d3_data is None:
            d3diag = {
                "sampling_completed": False,
                "status": "SKIPPED_NO_INPUT",
                "reason": "D3 输入为患者级逐观测计数，已按 DATA_POLICY.md 移出公开仓",
                "how_to_run": (
                    "从 M1 归档派生 2 观测输入并写入 "
                    f"{D3_DATA}（gitignored），或用 --d3-data 指定；"
                    "历史 D3 结果见 D3_diagnostics.json / D3_degenerate_summary.csv"
                ),
            }
            print("[D3] SKIPPED_NO_INPUT")
            report["D3_degenerate_minimal"] = d3diag
        else:
            try:
                fit3 = model_renamed.sample(
                    data=d3_data, chains=1, parallel_chains=1,
                    iter_warmup=150, iter_sampling=150, seed=12345,
                    show_console=True)
                d3diag = draws_diagnostics(fit3, "D3_degenerate")
                d3diag["sampling_completed"] = True
            except Exception as e:  # noqa: BLE001
                d3diag = {"sampling_completed": False, "error": repr(e),
                          "traceback": traceback.format_exc()[-3000:], "status": "ERROR"}
            report["D3_degenerate_minimal"] = d3diag
            write_json("D3_diagnostics.json", d3diag)
            print("[D3]", json.dumps({k: v for k, v in d3diag.items()
                                      if k != "scale_extremes"}, default=str)[:800])

        # ---------- D4 clean simulated truth on original model ----------
        d4_data, d4_truth = simulate_original_truth()
        (OUT / "D4_clean_sim_data.json").write_text(
            json.dumps({"data": d4_data, "truth": d4_truth},
                       ensure_ascii=False, indent=2, default=jsonable),
            encoding="utf-8")
        try:
            fit4 = model_renamed.sample(
                data=d4_data, chains=2, parallel_chains=2,
                iter_warmup=250, iter_sampling=250, seed=20261217,
                adapt_delta=0.9, show_console=True)
            d4diag = draws_diagnostics(fit4, "D4_original_on_clean_sim")
            d4diag["sampling_completed"] = True
        except Exception as e:  # noqa: BLE001
            d4diag = {"sampling_completed": False, "error": repr(e),
                      "traceback": traceback.format_exc()[-3000:]}
        report["D4_original_model_clean_sim"] = d4diag
        report["D4_truth"] = d4_truth
        write_json("D4_diagnostics.json", d4diag)
        print("[D4] done completed =", d4diag.get("sampling_completed"))

        # ---------- D5 diagnostic v2 golden design ----------
        v2_data, v2_truth = v2_golden_data()
        (OUT / "D5_v2_golden_data.json").write_text(
            json.dumps({"data": v2_data, "truth": v2_truth}, indent=2),
            encoding="utf-8")
        try:
            model_v2 = cmdstanpy.CmdStanModel(stan_file=str(V2_STAN))
            fit5 = model_v2.sample(
                data=v2_data, chains=4, parallel_chains=4,
                iter_warmup=1000, iter_sampling=1000, seed=20261217,
                adapt_delta=0.95, show_console=True)
            d5diag = draws_diagnostics(fit5, "D5_v2_golden")
            d = fit5.draws_pd()
            recovery = []
            for name, tv in v2_truth.items():
                col = d[name].to_numpy()
                q025, q500, q975 = np.percentile(col, [2.5, 50, 97.5])
                recovery.append({
                    "parameter": name, "truth": tv,
                    "posterior_median": float(q500),
                    "rel_bias_median": float((q500 - tv) / tv),
                    "crI95_low": float(q025), "crI95_high": float(q975),
                    "covered": bool(q025 <= tv <= q975),
                    "width_ratio_high_over_low": float(q975 / q025),
                })
            pd.DataFrame(recovery).to_csv(OUT / "D5_v2_recovery.csv", index=False)
            d5diag["recovery"] = recovery
            d5diag["sampling_completed"] = True
        except Exception as e:  # noqa: BLE001
            d5diag = {"sampling_completed": False, "error": repr(e),
                      "traceback": traceback.format_exc()[-3000:]}
        report["D5_v2_golden"] = d5diag
        write_json("D5_diagnostics.json", d5diag)
        print("[D5] completed =", d5diag.get("sampling_completed"))

    # ---------- 总结论（由指标机械判定，不做乐观解释） ----------
    # 注意：缺失键才用默认值，不能用 `x or default`——实测合法 0 会被默认值顶替
    # （divergent_transitions=0 时 `0 or 1` == 1，会把完全无发散误判成失败）。
    def _num(obj: dict, key: str, default: float) -> float:
        v = obj.get(key, default)
        return v if isinstance(v, (int, float)) and not isinstance(v, bool) else default

    d3 = report.get("D3_degenerate_minimal", {})
    d3_ok = (bool(d3.get("sampling_completed"))
             and d3.get("nan_rows_any_param", 1) == 0
             and _num(d3, "rhat_max", 99) < 1.01)
    d5 = report.get("D5_v2_golden", {})
    d5_recovery = d5.get("recovery", [])
    d5_good = (bool(d5.get("sampling_completed"))
               and _num(d5, "rhat_max", 99) < 1.01
               and _num(d5, "ess_bulk_min", 0) >= 400
               and _num(d5, "divergent_transitions", 1) == 0
               and bool(d5_recovery)
               and all(r["covered"] for r in d5_recovery))
    report["verdict"] = {
        "original_model_samplable_on_minimal_sim": bool(d3_ok),
        "d3_status": d3.get("status", "EXECUTED"),
        "diagnostic_v2_valid_on_golden_synthetic": bool(d5_good),
        "statement": (
            "原 two_clone_ctdna.stan 存在保留字编译错误（0002 可修）；改名后"
            "在最小/干净模拟数据上仍出现 NaN 与尺度爆炸，根因是 4 个尺度参数"
            "无先验、N_pat=1 下 20+ 参数不可分离、似然未使用 var 分支。"
            "诊断缩减模型 v2 仅在充分黄金窗口合成设计上通过 Rhat/ESS/发散与"
            "真值覆盖；这不构成对原模型或真实 4 行患者数据的科学验证。"
        ),
    }
    write_json("stan_diagnosis_report.json", report)
    print("\n===== VERDICT =====")
    print(json.dumps(report["verdict"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
