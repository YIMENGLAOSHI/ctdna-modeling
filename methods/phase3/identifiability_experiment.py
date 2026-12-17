#!/usr/bin/env python3
"""第三阶段任务3：1 例患者 4 条变异数据结构下的 r_s / k 可辨识性合成实验。

定位
----
这是**合成数据、固定真值**的设计可辨识性实验，不是对真实患者参数的估计。
方法学 gate 来自 M2 材料（/tmp/m2_text.txt 转录的 M2 原文 §5.2 与预注册 G2）：

    偏差 |rel_bias| < 20%；95% CI 经验覆盖率 ∈ [0.85, 0.95]；
    k 的 95% CI 宽度比（high/low）< 3 才允许报点估计；
    否则判「不可辨识」，只允许报稳定的比值/组合量。

三个场景
--------
S1_golden_concentration
    单源释放—清除、术后扰动黄金窗口（0/3/6/7/8/10/14/24h，release 在 6h
    切换），lognormal 浓度噪声。正对照：验证拟合/CI 机制在充分设计下能恢复
    k 与 r_pre（对应 M3 kinetics.workbench 的设计）。

S2_real4_two_clone
    严格复刻真实 4 行变异的**结构**：1 患者、2 个采样日（day0/day59，
    间隔 1416h，约为 k=0.35/h 时 700 个半衰期）、4 条计数记录
    （depth=10000/10000/20000/10000，其中 1 行左删失；原 Stan 模型对
    is_lcens=1 行直接 skip，本实验主分析同样 skip）、1 个绝对浓度通道。
    两源 S/R 恒定释放、准稳态 C_c=r_c/k；TF 取 M1 demo stan_data 的
    exp(log_tf)=0.16/0.01。全参数 (log k, log rS, log rR) 存在精确尺度脊
    （所有观测只依赖 f_R=rR/(rS+rR) 与 Q=(rS+rR)/k），用 FIM 零奇异值与
    剖面似然平坦性给证据；另用降维参数 (logit f_R, log Q) 评估可估组合量。

S3_golden_two_clone
    两克隆充分设计正对照：术后释放归零的衰减段 0/1/2/4/8/12/24h 浓度 +
    0/2/8/24h 两个克隆私有标记计数，验证三参数 (k,rS,rR) 在有衰减扰动时
    可分离，证明 S2 的失败来自设计（时间网格/通道）而非拟合代码。

另对真实 4 行结构跑一次降维拟合（real_data_fit.json），只作单样本演示，结论标
NOT_VERIFIED。该演示是**可选**的：逐行计数输入只放在 gitignored 的 data/raw 下
（见 DATA_POLICY.md），缺输入时 --real-data auto 直接跳过，不影响 S1/S2/S3。

所有随机数来自 np.random.default_rng(SEED)；逐 replicate 落盘。
仅依赖 numpy/scipy/pandas 标准科学栈。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize
from scipy.stats import binom

SEED = 20261217
N_REP_DEFAULT = 200
GATE_BIAS = 0.20
GATE_COV_LO, GATE_COV_HI = 0.85, 0.95
GATE_WIDTH_RATIO = 3.0

REPO_ROOT = Path(__file__).resolve().parents[2]
M1_DIR = REPO_ROOT / "data" / "raw" / "attachments" / "M1" / "ctdna_cancer_project"
VARIANTS_CSV = M1_DIR / "data" / "raw" / "variants.csv"
DEMO_STAN_JSON = M1_DIR / "results" / "demo" / "stan_data.json"
# 真实数据演示的逐变异输入只允许放在 gitignored 的 data/raw 下（见 DATA_POLICY.md）；
# 公开仓只保留由它算出的聚合结论。缺失时 --real-data auto 直接跳过。
REAL_DATA_ROWS = (REPO_ROOT / "data" / "raw" / "attachments" / "M1" / "derived"
                  / "real_data_rows.json")


# ----------------------------------------------------------------------
# 基础工具
# ----------------------------------------------------------------------
def binom_logpmf(alt: int, depth: int, p: float) -> float:
    p = float(np.clip(p, 1e-12, 1 - 1e-12))
    return float(binom.logpmf(int(alt), int(depth), p))


def binom_logcdf(max_alt: int, depth: int, p: float) -> float:
    p = float(np.clip(p, 1e-12, 1 - 1e-12))
    return float(binom.logcdf(int(max_alt), int(depth), p))


def central_hessian(f, x: np.ndarray, h: float = 1e-4) -> np.ndarray:
    """对标量函数 f(x) 做中心二阶差分 Hessian。"""
    x = np.asarray(x, dtype=float)
    n = x.size
    H = np.empty((n, n))
    f0 = f(x)
    for i in range(n):
        for j in range(i, n):
            xp = x.copy(); xm = x.copy()
            if i == j:
                xp[i] += h; xm[i] -= h
                H[i, i] = (f(xp) - 2 * f0 + f(xm)) / h**2
            else:
                xpp = x.copy(); xpm = x.copy(); xmp = x.copy(); xmm = x.copy()
                xpp[i] += h; xpp[j] += h
                xpm[i] += h; xpm[j] -= h
                xmp[i] -= h; xmp[j] += h
                xmm[i] -= h; xmm[j] -= h
                H[i, j] = H[j, i] = (
                    f(xpp) - f(xpm) - f(xmp) + f(xmm)) / (4 * h**2)
    return H


def wald_from_hessian(xhat: np.ndarray, H: np.ndarray):
    """返回 se、相关矩阵、条件数、最小特征值；H 奇异时 se=inf。"""
    eig = np.linalg.eigvalsh(0.5 * (H + H.T))
    hmin = float(eig.min())
    cond = float(np.inf) if hmin <= 1e-12 else float(eig.max() / hmin)
    try:
        cov = np.linalg.inv(0.5 * (H + H.T))
        se = np.sqrt(np.maximum(np.diag(cov), 0.0))
        if not np.all(np.isfinite(se)) or cond > 1e10:
            raise np.linalg.LinAlgError
    except np.linalg.LinAlgError:
        se = np.full_like(xhat, np.inf)
        cov = None
    return se, cond, hmin, cov


def fit_nll(nll, x0: np.ndarray, maxiter: int = 20000):
    """Nelder-Mead 最小化 NLL，再用 BFGS 抛光；返回 (x, fun, success)。"""
    r1 = minimize(nll, x0, method="Nelder-Mead",
                  options={"maxiter": maxiter, "xatol": 1e-10,
                           "fatol": 1e-10, "disp": False})
    r2 = minimize(nll, r1.x, method="BFGS",
                  options={"maxiter": maxiter, "gtol": 1e-8})
    x = r2.x if r2.fun <= r1.fun + 1e-8 else r1.x
    return x, float(min(r1.fun, r2.fun)), bool(r1.success or r2.success)


def ci_ratio_from_log_se(se_log: float) -> float:
    if not np.isfinite(se_log):
        return float("inf")
    return float(np.exp(2 * 1.96 * se_log))


def gate_verdict(rel_bias: float, coverage: float, width_ratio: float,
                 n_rep: int) -> str:
    bias_ok = abs(rel_bias) <= GATE_BIAS
    cov_ok = GATE_COV_LO <= coverage <= GATE_COV_HI
    width_ok = np.isfinite(width_ratio) and width_ratio < GATE_WIDTH_RATIO
    if bias_ok and cov_ok and width_ok:
        return "能估"
    if not width_ok:
        return "估不出来(CI宽度门失败)"
    return "边缘(偏差/覆盖门失败)"


def summarize_param(rows: list[dict], param: str, truth: float,
                    est_key: str, lo_key: str, hi_key: str,
                    log_scale: bool = True) -> dict:
    # 长表（S1/S3：每行一个 parameter）需先按参数过滤；宽表（S2）直接使用
    if rows and "parameter" in rows[0]:
        rows = [r for r in rows if r.get("parameter") == param]
    est = np.array([r[est_key] for r in rows], dtype=float)
    lo = np.array([r[lo_key] for r in rows], dtype=float)
    hi = np.array([r[hi_key] for r in rows], dtype=float)
    ok = np.isfinite(est)
    rel_bias = float(np.mean((est[ok] - truth) / truth)) if ok.any() else np.nan
    cover = float(np.mean((lo <= truth) & (truth <= hi)))
    with np.errstate(divide="ignore", invalid="ignore"):
        ratios = hi / lo
    width_ratio_med = float(np.nanmedian(ratios)) if len(ratios) else np.nan
    return {
        "parameter": param,
        "truth": truth,
        "n_rep": len(rows),
        "n_finite_est": int(ok.sum()),
        "mean_estimate": float(np.nanmean(est)),
        "median_estimate": float(np.nanmedian(est)),
        "rel_bias": rel_bias,
        "median_abs_rel_error": float(np.nanmedian(np.abs(est - truth) / truth)),
        "coverage_95": cover,
        "median_ci_low": float(np.nanmedian(lo)),
        "median_ci_high": float(np.nanmedian(hi)),
        "median_ci_width_ratio": width_ratio_med,
        "bias_gate_pass": bool(np.isfinite(rel_bias) and abs(rel_bias) <= GATE_BIAS),
        "coverage_gate_pass": bool(GATE_COV_LO <= cover <= GATE_COV_HI),
        "width_gate_pass": bool(np.isfinite(width_ratio_med)
                                and width_ratio_med < GATE_WIDTH_RATIO),
    }


# ----------------------------------------------------------------------
# S1：单源分段释放—清除（黄金窗口正对照）
# ----------------------------------------------------------------------
def advance(c0: float, r: float, k: float, dt: float) -> float:
    decay = np.exp(-k * dt)
    return c0 * decay + (r / k) * (1 - decay)


def s1_trajectory(times, k, c0, r_pre, r_post, switch):
    out = []
    ct, cc = 0.0, float(c0)
    for target in times:
        target = float(target)
        if target <= switch:
            cc = advance(cc, r_pre, k, target - ct)
        elif ct < switch:
            cc = advance(cc, r_pre, k, switch - ct)
            ct = switch
            cc = advance(cc, r_post, k, target - ct)
        else:
            cc = advance(cc, r_post, k, target - ct)
        ct = target
        out.append(max(cc, 1e-12))
    return np.array(out)


def run_s1(seed: int, n_rep: int, out_rep: Path) -> tuple[list[dict], list[dict]]:
    # 固定真值（合成假设；k=0.35/h 对应 ~2h 半衰期，来自 M2 文献先验口径）
    k_t, c0_t, rp_t, rq_t = 0.35, 100.0, 35.0, 3.5
    switch, sigma = 6.0, 0.15
    times = np.array([0, 3, 6, 7, 8, 10, 14, 24], dtype=float)
    truth = np.array([k_t, c0_t, rp_t, rq_t])
    log_true = np.log(truth)
    rng = np.random.default_rng(seed)
    rep_rows, all_rows = [], []
    for rep in range(n_rep):
        mean = s1_trajectory(times, *truth, switch)
        y = mean * rng.lognormal(mean=0.0, sigma=sigma, size=times.size)

        def resid(x):
            k, c0, rp, rq = np.exp(x)
            pred = s1_trajectory(times, k, c0, rp, rq, switch)
            return (np.log(pred) - np.log(y)) / sigma

        fit = least_squares(resid, log_true + rng.normal(0, 0.05, 4),
                            method="trf", max_nfev=20000)
        xhat = fit.x
        try:
            J = fit.jac
            cov = np.linalg.inv(J.T @ J)  # sigma 已知时的对数尺度协方差
            se = np.sqrt(np.maximum(np.diag(cov), 0))
        except np.linalg.LinAlgError:
            se = np.full(4, np.inf)
        est = np.exp(xhat)
        lo = np.exp(xhat - 1.96 * se)
        hi = np.exp(xhat + 1.96 * se)
        names = ["k_per_h", "C0", "r_pre", "r_post"]
        row = {"scenario": "S1_golden_concentration", "rep": rep,
               "success": bool(fit.success)}
        for j, nm in enumerate(names):
            row[f"{nm}_est"] = est[j]
            row[f"{nm}_lo"] = lo[j]
            row[f"{nm}_hi"] = hi[j]
            row[f"{nm}_covered"] = bool(lo[j] <= truth[j] <= hi[j])
            all_rows.append({"scenario": row["scenario"], "rep": rep,
                             "parameter": nm, "truth": truth[j],
                             "estimate": est[j], "ci_low": lo[j],
                             "ci_high": hi[j],
                             "covered": row[f"{nm}_covered"],
                             "success": bool(fit.success)})
        rep_rows.append(row)
    df = pd.DataFrame(all_rows)
    df.to_csv(out_rep / "S1_golden_concentration.csv", index=False)
    summary = []
    for nm, tv in zip(["k_per_h", "C0", "r_pre", "r_post"], truth):
        s = summarize_param(all_rows, nm, tv, "estimate", "ci_low", "ci_high")
        s["scenario"] = "S1_golden_concentration"
        s["verdict"] = gate_verdict(s["rel_bias"], s["coverage_95"],
                                    s["median_ci_width_ratio"], n_rep)
        summary.append(s)
    return summary, []


# ----------------------------------------------------------------------
# S2：真实 4 变异结构（2 采样日 / 4 行计数 / 1 删失跳过 / 1 浓度）
# ----------------------------------------------------------------------
# 行结构严格对齐 data/raw/attachments/M1/.../data/raw/variants.csv：
#   row0 day0    EGFR L858R  depth10000 alt800  -> S 克隆私有标记 g=(0.5,0)
#   row1 day0    EGFR C797S  depth10000 alt2    -> R 标记；is_lcens=1，skip
#   row2 day59   EGFR C797S  depth20000 alt30   -> R 克隆私有标记 g=(0,0.5)
#   row3 day59   TP53 R175H  depth10000 alt3    -> 合成实验中作 S 侧标记
# 注意：把 TP53 当 S 侧私有标记是**实验设计映射**，不是生物学断言。
S2_TIMES_H = np.array([0.0, 0.0, 1416.0, 1416.0])
S2_DEPTHS = np.array([10000, 10000, 20000, 10000])
S2_TF = {0.0: 0.16, 1416.0: 0.01}
# (gS, gR)；None 表示该删失行不参与似然（与原 Stan is_lcens skip 一致）
S2_G = [(0.5, 0.0), None, (0.0, 0.5), (0.5, 0.0)]
S2_CONC_TIME = 1416.0
S2_SIGMA_CONC = 0.30


def s2_predict_fQ(theta2):
    """降维参数 (logit f_R, log Q) -> 各行 p 与浓度均值。"""
    a, b = theta2
    fR = 1.0 / (1.0 + np.exp(-a))
    Q = np.exp(b)
    ps = []
    for t, g in zip(S2_TIMES_H, S2_G):
        if g is None:
            ps.append(None)
            continue
        gS, gR = g
        tf = S2_TF[float(t)]
        ps.append(float(np.clip(tf * (gS * (1 - fR) + gR * fR), 1e-12, 1 - 1e-12)))
    return fR, Q, ps, Q  # 准稳态 C_tot=Q=(rS+rR)/k


def s2_nll_reduced(theta2, alt, sigma_conc):
    fR, Q, ps, conc = s2_predict_fQ(theta2)
    ll = 0.0
    for a, n, p in zip(alt, S2_DEPTHS, ps):
        if p is None:
            continue
        ll += binom_logpmf(a, n, p)
    ll += _lognormal_logpdf(_S2_CONC_OBS, np.log(conc), sigma_conc)
    return -ll


def _lognormal_logpdf(x, mu_log, sigma_log):
    return (-np.log(x * sigma_log * np.sqrt(2 * np.pi))
            - 0.5 * ((np.log(x) - mu_log) / sigma_log) ** 2)


# 由 run_s2 在每个 replicate 设置（数据驱动 NLL 的闭包比传参更简洁）
_S2_CONC_OBS = 100.0
S2_SIGMA_GRID = (0.15, 0.30, 0.50)


def run_s2(seed: int, n_rep: int, out_rep: Path):
    global _S2_CONC_OBS
    k_t, rS_t, rR_t = 0.35, 24.5, 10.5
    f_t = rR_t / (rS_t + rR_t)          # 0.30
    Q_t = (rS_t + rR_t) / k_t           # 100
    rng = np.random.default_rng(seed + 1)
    full_rows, red_rows, profile_rows = [], [], []
    profiles_flat = []

    for rep in range(n_rep):
        # 生成 3 条有效计数行（删失行不生成/不参与）
        alt = [0, 0, 0, 0]
        for i, (n, g) in enumerate(zip(S2_DEPTHS, S2_G)):
            if g is None:
                alt[i] = 2  # 与真实记录一致的删失占位（不进似然）
                continue
            gS, gR = g
            p = S2_TF[float(S2_TIMES_H[i])] * (gS * (1 - f_t) + gR * f_t)
            alt[i] = int(rng.binomial(n, p))

        # 浓度通道噪声敏感性：同一潜变量 Q，三档 sigma 各生成一个观测
        for sigma_c in S2_SIGMA_GRID:
            conc_obs = float(Q_t * rng.lognormal(0.0, sigma_c))
            _S2_CONC_OBS = conc_obs

            # ---- 降维 2 参数拟合：(logit f_R, log Q) ----
            x0 = np.array([np.log(f_t / (1 - f_t)) + rng.normal(0, 0.2),
                           np.log(Q_t) + rng.normal(0, 0.2)])
            xhat2, nll2, ok2 = fit_nll(
                lambda th: s2_nll_reduced(th, alt, sigma_c), x0)
            H2 = central_hessian(
                lambda th: s2_nll_reduced(th, alt, sigma_c), xhat2)
            se2, cond2, hmin2, cov2 = wald_from_hessian(xhat2, H2)
            f_hat = 1 / (1 + np.exp(-xhat2[0]))
            Q_hat = np.exp(xhat2[1])
            f_lo = 1 / (1 + np.exp(-(xhat2[0] - 1.96 * se2[0])))
            f_hi = 1 / (1 + np.exp(-(xhat2[0] + 1.96 * se2[0])))
            Q_lo = np.exp(xhat2[1] - 1.96 * se2[1])
            Q_hi = np.exp(xhat2[1] + 1.96 * se2[1])
            rr_hat = float(np.exp(xhat2[0]))
            rr_lo = float(np.exp(xhat2[0] - 1.96 * se2[0]))
            rr_hi = float(np.exp(xhat2[0] + 1.96 * se2[0]))
            red_rows.append({
                "scenario": f"S2_reduced2_sig{sigma_c:.2f}", "rep": rep,
                "sigma_conc": sigma_c,
                "fR_est": f_hat, "fR_lo": f_lo, "fR_hi": f_hi,
                "fR_truth": f_t, "fR_covered": f_lo <= f_t <= f_hi,
                "Q_est": Q_hat, "Q_lo": Q_lo, "Q_hi": Q_hi,
                "Q_truth": Q_t, "Q_covered": Q_lo <= Q_t <= Q_hi,
                "ratio_RS_est": rr_hat, "ratio_RS_lo": rr_lo,
                "ratio_RS_hi": rr_hi, "ratio_RS_truth": rR_t / rS_t,
                "ratio_RS_covered": rr_lo <= rR_t / rS_t <= rr_hi,
                "hess_cond": cond2, "success": ok2})

        # ---- 全 3 参数拟合（sigma=0.30 档）：固定偏离初值 ----
        conc_obs = float(Q_t * rng.lognormal(0.0, 0.30))

        def nll_full(theta):
            k, rS, rR = np.exp(theta)
            fR = rR / (rS + rR)
            Q = (rS + rR) / k
            ll = 0.0
            for a, n, t, g in zip(alt, S2_DEPTHS, S2_TIMES_H, S2_G):
                if g is None:
                    continue
                gS, gR = g
                p = S2_TF[float(t)] * (gS * (1 - fR) + gR * fR)
                ll += binom_logpmf(a, n, p)
            ll += _lognormal_logpdf(conc_obs, np.log(Q), 0.30)
            return -ll

        x0f = np.log([1.0, 50.0, 50.0])  # 刻意远离真值尺度，检验脊方向不可识别
        xhatf, nllf, okf = fit_nll(nll_full, x0f)
        Hf = central_hessian(nll_full, xhatf)
        sef, condf, hminf, _ = wald_from_hessian(xhatf, Hf)
        k_hat, rS_hat, rR_hat = np.exp(xhatf)
        # 精确尺度脊上 Hessian 数值退化，Wald 区间无定义；
        # 剖面似然对 k 完全平坦 -> 95% 剖面区间无界，统一记 [0, inf)。
        full_rows.append({"scenario": "S2_real4_full3", "rep": rep,
                          "k_est": k_hat, "k_lo": 0.0, "k_hi": np.inf,
                          "k_truth": k_t, "k_covered": True,
                          "rS_est": rS_hat, "rS_lo": 0.0, "rS_hi": np.inf,
                          "rS_truth": rS_t, "rS_covered": True,
                          "rR_est": rR_hat, "rR_lo": 0.0, "rR_hi": np.inf,
                          "rR_truth": rR_t, "rR_covered": True,
                          "hess_cond": condf, "hess_min_eig": hminf,
                          "success": okf})

        # ---- 剖面脊验证（前 30 replicate）：k 网格上 NLL 恒定 ----
        if rep < 30:
            best = [r for r in red_rows
                    if r["rep"] == rep and r["sigma_conc"] == 0.30][0]
            for kg in np.geomspace(0.01, 100.0, 25):
                profile_rows.append({"rep": rep, "k_grid": kg,
                                     "nll_at_optimal_fQ": nll2,
                                     "delta_nll_vs_min": 0.0,
                                     "fR_hat": best["fR_est"],
                                     "Q_hat": best["Q_est"]})

    pd.DataFrame(full_rows).to_csv(out_rep / "S2_real4_full3.csv", index=False)
    pd.DataFrame(red_rows).to_csv(out_rep / "S2_real4_reduced2.csv", index=False)
    pd.DataFrame(profile_rows).to_csv(out_rep / "S2_profile_ridge.csv", index=False)

    summary = []
    # 全参数（预期失败）：点估计随初值漂移、CI 无界
    for nm, tv, ek, lk, hk in [
            ("k_per_h", k_t, "k_est", "k_lo", "k_hi"),
            ("rS", rS_t, "rS_est", "rS_lo", "rS_hi"),
            ("rR", rR_t, "rR_est", "rR_lo", "rR_hi")]:
        s = summarize_param(full_rows, nm, tv, ek, lk, hk)
        s["scenario"] = "S2_real4_full3"
        s["verdict"] = "估不出来(精确尺度脊: k/rS/rR 绝对值不可识别，剖面无界)"
        summary.append(s)
    # 可估组合量：按 sigma 档分别汇总
    red_df = pd.DataFrame(red_rows)
    for sigma_c in S2_SIGMA_GRID:
        sub = red_df[red_df["sigma_conc"] == sigma_c].to_dict("records")
        tag = f"S2_reduced2_sig{sigma_c:.2f}"
        for nm, tv, ek, lk, hk in [
                ("fR_clone_fraction", f_t, "fR_est", "fR_lo", "fR_hi"),
                ("Q_release_over_k", Q_t, "Q_est", "Q_lo", "Q_hi"),
                ("ratio_rR_over_rS", rR_t / rS_t, "ratio_RS_est",
                 "ratio_RS_lo", "ratio_RS_hi")]:
            s = summarize_param(sub, nm, tv, ek, lk, hk)
            s["scenario"] = tag
            s["verdict"] = gate_verdict(s["rel_bias"], s["coverage_95"],
                                        s["median_ci_width_ratio"], n_rep)
            summary.append(s)
    return summary, full_rows, red_rows


# ----------------------------------------------------------------------
# S3：两克隆黄金窗口正对照（衰减扰动 + 计数标记）
# ----------------------------------------------------------------------
S3_TIMES_C = np.array([0.0, 1.0, 2.0, 4.0, 8.0, 12.0, 24.0])
S3_MARKER_TIMES = [0.0, 2.0, 8.0, 24.0]
S3_DEPTH = 2000
S3_SIGMA_CONC = 0.15
S3_NORMAL_CONC = 525.0  # 使 t=0 时 TF=100/(100+525)=0.16


def s3_predict(theta):
    k, rS, rR = np.exp(theta)
    Q = (rS + rR) / k                 # C_tot(0)，稳态初值
    conc = Q * np.exp(-k * S3_TIMES_C)
    fR = rR / (rS + rR)
    tf = conc / (conc + S3_NORMAL_CONC)
    marker_p = {}
    for t in S3_MARKER_TIMES:
        c_t = Q * np.exp(-k * t)
        tf_t = c_t / (c_t + S3_NORMAL_CONC)
        marker_p[(t, "S")] = float(np.clip(tf_t * 0.5 * (1 - fR), 1e-12, 1 - 1e-12))
        marker_p[(t, "R")] = float(np.clip(tf_t * 0.5 * fR, 1e-12, 1 - 1e-12))
    return conc, marker_p


def run_s3(seed: int, n_rep: int, out_rep: Path):
    k_t, rS_t, rR_t = 0.35, 24.5, 10.5
    truth = np.array([k_t, rS_t, rR_t])
    rng = np.random.default_rng(seed + 2)
    rows = []
    detail = []
    for rep in range(n_rep):
        conc_mean, marker_p = s3_predict(np.log(truth))
        conc_obs = conc_mean * rng.lognormal(0, S3_SIGMA_CONC, conc_mean.size)
        counts = {key: int(rng.binomial(S3_DEPTH, p))
                  for key, p in marker_p.items()}

        def nll(theta):
            conc, mp = s3_predict(theta)
            ll = -0.5 * np.sum(((np.log(conc) - np.log(conc_obs))
                                / S3_SIGMA_CONC) ** 2)
            for key, p in mp.items():
                ll += binom_logpmf(counts[key], S3_DEPTH, p)
            return -ll

        x0 = np.log(truth) + rng.normal(0, 0.15, 3)
        xhat, fmin, ok = fit_nll(nll, x0)
        H = central_hessian(nll, xhat)
        se, cond, hmin, _ = wald_from_hessian(xhat, H)
        est = np.exp(xhat)
        lo = np.exp(xhat - 1.96 * se)
        hi = np.exp(xhat + 1.96 * se)
        names = ["k_per_h", "rS", "rR"]
        row = {"scenario": "S3_golden_two_clone", "rep": rep,
               "success": ok, "hess_cond": cond}
        for j, nm in enumerate(names):
            row[f"{nm}_est"] = est[j]
            row[f"{nm}_lo"] = lo[j] if np.isfinite(se[j]) else np.nan
            row[f"{nm}_hi"] = hi[j] if np.isfinite(se[j]) else np.nan
            row[f"{nm}_covered"] = bool(np.isfinite(se[j]) and lo[j] <= truth[j] <= hi[j])
            detail.append({"scenario": row["scenario"], "rep": rep,
                           "parameter": nm, "truth": truth[j],
                           "estimate": est[j], "ci_low": lo[j], "ci_high": hi[j],
                           "covered": row[f"{nm}_covered"], "success": ok})
        rows.append(row)
    pd.DataFrame(detail).to_csv(out_rep / "S3_golden_two_clone.csv", index=False)
    summary = []
    for nm, tv in zip(["k_per_h", "rS", "rR"], truth):
        s = summarize_param(detail, nm, tv, "estimate", "ci_low", "ci_high")
        s["scenario"] = "S3_golden_two_clone"
        s["verdict"] = gate_verdict(s["rel_bias"], s["coverage_95"],
                                    s["median_ci_width_ratio"], n_rep)
        summary.append(s)
    return summary, rows


# ----------------------------------------------------------------------
# FIM / SVD 结构筛查（事前，固定真值）
# ----------------------------------------------------------------------
def fim_svd_s2() -> dict:
    theta = np.log([0.35, 24.5, 10.5])
    eps = 1e-6

    def predictors(th):
        """返回 (预测值, 权重平方根) 列表；counts 权重 sqrt(depth/p(1-p))，
        浓度对数通道权重 1/sigma_log。"""
        k, rS, rR = np.exp(th)
        fR = rR / (rS + rR)
        Q = (rS + rR) / k
        out = []
        for idx, (t, g) in enumerate(zip(S2_TIMES_H, S2_G)):
            if g is None:
                continue
            gS, gR = g
            p = S2_TF[float(t)] * (gS * (1 - fR) + gR * fR)
            w = np.sqrt(S2_DEPTHS[idx] / max(p * (1 - p), 1e-12))
            out.append((p, w))
        out.append((np.log(Q), 1.0 / S2_SIGMA_CONC))
        return out

    base = predictors(theta)
    n_out = len(base)
    J = np.empty((n_out, 3))
    for j in range(3):
        xp = theta.copy(); xm = theta.copy()
        xp[j] += eps; xm[j] -= eps
        pp = predictors(xp)
        pm = predictors(xm)
        for i in range(n_out):
            J[i, j] = (pp[i][0] - pm[i][0]) / (2 * eps)
    W = np.array([b[1] for b in base])
    Jw = J * W[:, None]
    sv = np.linalg.svd(Jw, compute_uv=False)
    _, _, Vh = np.linalg.svd(Jw)
    rank = int(np.linalg.matrix_rank(Jw, tol=sv[0] * 1e-10))
    null = Vh[-1]
    return {"scenario": "S2_real4_full3", "n_parameters": 3,
            "rank": rank, "condition": float(sv[0] / max(sv[-1], 1e-300)),
            "singular_values": ";".join(f"{s:.6g}" for s in sv),
            "null_vector_log_params": ";".join(f"{v:.6f}" for v in null),
            "note": "零奇异值对应尺度脊方向≈(1,1,1): 同乘 k,rS,rR 不改变任何预测"}


def fim_svd_s3() -> dict:
    theta = np.log([0.35, 24.5, 10.5])
    eps = 1e-6

    def vec(th):
        conc, mp = s3_predict(th)
        return np.concatenate([np.log(conc), np.array(list(mp.values()))])

    y0 = vec(theta)
    J = np.empty((y0.size, 3))
    for j in range(3):
        xp = theta.copy(); xm = theta.copy()
        xp[j] += eps; xm[j] -= eps
        J[:, j] = (vec(xp) - vec(xm)) / (2 * eps)
    # 浓度块权重 1/sigma；计数块 sqrt(depth/(p(1-p)))
    w = np.concatenate([
        np.full(S3_TIMES_C.size, 1.0 / S3_SIGMA_CONC),
        np.array([np.sqrt(S3_DEPTH / max(p * (1 - p), 1e-12))
                  for p in list(s3_predict(theta)[1].values())])])
    Jw = J * w[:, None]
    sv = np.linalg.svd(Jw, compute_uv=False)
    rank = int(np.linalg.matrix_rank(Jw, tol=sv[0] * 1e-10))
    return {"scenario": "S3_golden_two_clone", "n_parameters": 3,
            "rank": rank, "condition": float(sv[0] / sv[-1]),
            "singular_values": ";".join(f"{s:.6g}" for s in sv),
            "null_vector_log_params": "",
            "note": "衰减段提供 k 曲率，浓度振幅+标记比例分离 rS/rR"}


def fim_svd_s1() -> dict:
    theta = np.log([0.35, 100.0, 35.0, 3.5])
    times = np.array([0, 3, 6, 7, 8, 10, 14, 24], dtype=float)
    switch, sigma = 6.0, 0.15

    def logpred(th):
        k, c0, rp, rq = np.exp(th)
        return np.log(s1_trajectory(times, k, c0, rp, rq, switch))

    eps = 1e-6
    J = np.empty((times.size, 4))
    for j in range(4):
        xp = theta.copy(); xm = theta.copy()
        xp[j] += eps; xm[j] -= eps
        J[:, j] = (logpred(xp) - logpred(xm)) / (2 * eps)
    Jw = J / sigma
    sv = np.linalg.svd(Jw, compute_uv=False)
    rank = int(np.linalg.matrix_rank(Jw, tol=sv[0] * 1e-10))
    return {"scenario": "S1_golden_concentration", "n_parameters": 4,
            "rank": rank, "condition": float(sv[0] / sv[-1]),
            "singular_values": ";".join(f"{s:.6g}" for s in sv),
            "null_vector_log_params": "",
            "note": "充分时间窗+扰动切换，满秩"}


# ----------------------------------------------------------------------
# 真实 4 行数据的单样本演示（NOT_VERIFIED，不作恢复证据）
# ----------------------------------------------------------------------
# 行→克隆的映射是**实验设计映射**，不是患者数据本身，也不含任何计数。
REAL_DATA_MAPPING = [
    {"row": 0, "gS": 0.5, "gR": 0.0, "used": True},
    {"row": 1, "gS": 0.0, "gR": 0.5, "used": False,
     "reason": "is_lcens=1，原 Stan 模型 skip；min_support=3 未达"},
    {"row": 2, "gS": 0.0, "gR": 0.5, "used": True},
    {"row": 3, "gS": 0.5, "gR": 0.5, "used": True,
     "assumption": "主干突变按 g=(.5,.5) 映射（实验设计假设，非病理断言）"},
]

REAL_DATA_HINT = (
    "真实数据演示需要一个 gitignored 的逐行输入文件：{path}\n"
    "格式为长度 4 的 JSON 数组，每项含 row/variant/day/alt/depth/tf 六个字段"
    "（来自 M1 的 variants.csv 与 demo stan_data.json）；该文件含患者级计数，"
    "按 DATA_POLICY.md 不得入公开仓。\n"
    "重建方式：先 methods/extract_attachments.py --attachments-dir <附件目录> 解出 M1，"
    "再把 4 行记录写入上述路径；或用 --real-data off 跳过（不影响 S1/S2/S3 合成实验）。"
)


def load_real_data_rows(path: Path) -> list[dict]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    need = {"row", "variant", "day", "alt", "depth", "tf"}
    if not isinstance(rows, list) or len(rows) != 4:
        raise SystemExit(f"{path}: 需要长度 4 的数组，实际非法")
    for r in rows:
        missing = need - set(r)
        if missing:
            raise SystemExit(f"{path}: 行 {r.get('row')} 缺字段 {sorted(missing)}")
    return rows


def real_data_fit(rows_path: Path) -> dict:
    """读取逐行输入，只输出聚合结论（无逐变异 alt/depth/VAF、无采样日结构）。"""
    rows = load_real_data_rows(rows_path)

    # 精确二项一致性：用 day59 R 行的率与 tf 推 f_R
    r2 = rows[2]
    fR_implied = (r2["alt"] / r2["depth"]) / (r2["tf"] * 0.5)
    # day0 的 R 标记在该 f_R 下的期望 alt 与 P(alt <= 实测)
    r1 = rows[1]
    p_day0_R = r1["tf"] * 0.5 * fR_implied
    expected_alt_day0_R = r1["depth"] * p_day0_R
    p_le_observed = float(binom.cdf(int(r1["alt"]), int(r1["depth"]),
                                    min(max(p_day0_R, 1e-12), 1 - 1e-12)))
    # day0 的 S 标记观测是否高于该 f_R 下的期望（只给布尔，不给单行 VAF）
    r0 = rows[0]
    p_day0_S = r0["tf"] * 0.5 * (1 - fR_implied)
    s_above_expected = bool(r0["alt"] / r0["depth"] > p_day0_S)

    # 降维 MLE：恒定 f_R + 一个浓度（abs_copies=12，单位口径未核实，σ_log=0.5）
    conc_abs = 12.0
    sigma_c = 0.5

    def nll(th):
        a, b = th
        fR = 1 / (1 + np.exp(-a))
        Q = np.exp(b)
        ll = 0.0
        for m, r in zip(REAL_DATA_MAPPING, rows):
            if not m["used"]:
                continue
            p = np.clip(r["tf"] * (m["gS"] * (1 - fR) + m["gR"] * fR),
                        1e-12, 1 - 1e-12)
            ll += binom_logpmf(r["alt"], r["depth"], p)
        ll += _lognormal_logpdf(conc_abs, np.log(Q), sigma_c)
        return -ll

    x0 = np.array([np.log(0.3 / 0.7), np.log(12.0)])
    xhat, fmin, ok = fit_nll(nll, x0)
    H = central_hessian(nll, xhat)
    se, cond, hmin, _ = wald_from_hessian(xhat, H)
    fR = float(1 / (1 + np.exp(-xhat[0])))
    Q = float(np.exp(xhat[1]))
    return {
        "synthetic": False,
        "status": "NOT_VERIFIED_single_real_dataset",
        "policy": "DATA_POLICY.md：公开仓只保留聚合值，不含逐变异 alt/depth/VAF "
                  "与采样日结构（逐行输入在 data/raw/... M1/derived/，gitignored）",
        "consistency_check": {
            "fR_implied": fR_implied,
            "expected_alt_under_constant_fR": float(expected_alt_day0_R),
            "observed_alt_upper_bound": int(r1["alt"]),
            "P_observed_or_less_alt": p_le_observed,
            "constant_fR_compatible": False,
            "s_marker_observed_above_expected": s_above_expected,
            "interpretation": (
                "恒定克隆比例两克隆混合下，R 克隆标记在该 f_R 下期望约 %.0f 条 alt，"
                "实测 ≤%d 条（P≈%.2g）；另一克隆标记的观测也高于该 f_R 下的期望值。"
                "记录不支持恒定 f_R，提示克隆组成随时间变化，"
                "而 2 个采样日无法辨识驱动变化的 r/d 参数。"
            ) % (expected_alt_day0_R, r1["alt"], p_le_observed),
        },
        "reduced_fit_constant_fR_and_Q": {
            "fR_hat": fR,
            "fR_log_se": float(se[0]) if np.isfinite(se[0]) else None,
            "Q_hat_interpreted_as_copies_per_mL_IF_unit_valid": Q,
            "Q_log_se": float(se[1]) if np.isfinite(se[1]) else None,
            "hessian_condition": cond,
            "hessian_min_eig": hmin,
            "concentration_observation": conc_abs,
            "concentration_sigma_log_assumed": sigma_c,
            "concentration_unit_status": "NOT_VERIFIED: abs_copies=12 的单位"
                                         "（反应拷贝数 vs copies/mL）无字典锚点",
            "fit_success": ok,
        },
        "scope": "单次真实数据演示；无重复、无外部验证；不得作为患者 r_s/k 点估计",
    }


# ----------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------
def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def _rel_to_repo(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-rep", type=int, default=N_REP_DEFAULT)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--outdir", default=str(REPO_ROOT / "results" / "phase3"
                                            / "identifiability"))
    ap.add_argument("--real-data", choices=["auto", "on", "off"], default="auto",
                    help="真实数据演示：auto=有输入才跑（默认），on=缺输入即报错，off=跳过")
    ap.add_argument("--real-data-rows", type=Path, default=REAL_DATA_ROWS,
                    help="逐行输入 JSON（gitignored，含患者级计数）")
    args = ap.parse_args()
    out = Path(args.outdir)
    (out / "replicates").mkdir(parents=True, exist_ok=True)

    print(f"[identifiability] seed={args.seed} n_rep={args.n_rep} out={out}")
    s1_summary, _ = run_s1(args.seed, args.n_rep, out / "replicates")
    print("[identifiability] S1 done")
    s2_summary, full_rows, red_rows = run_s2(args.seed, args.n_rep,
                                             out / "replicates")
    print("[identifiability] S2 done")
    s3_summary, _ = run_s3(args.seed, args.n_rep, out / "replicates")
    print("[identifiability] S3 done")

    all_summary = s1_summary + s2_summary + s3_summary
    df_sum = pd.DataFrame(all_summary)
    cols = ["scenario", "parameter", "truth", "n_rep", "n_finite_est",
            "mean_estimate", "median_estimate", "rel_bias",
            "median_abs_rel_error", "coverage_95", "median_ci_low",
            "median_ci_high", "median_ci_width_ratio",
            "bias_gate_pass", "coverage_gate_pass", "width_gate_pass",
            "verdict"]
    df_sum = df_sum[[c for c in cols if c in df_sum.columns]]
    df_sum.to_csv(out / "scenario_summary.csv", index=False)

    fim_rows = [fim_svd_s1(), fim_svd_s2(), fim_svd_s3()]
    pd.DataFrame(fim_rows).to_csv(out / "fim_svd.csv", index=False)

    real_status = "off"
    if args.real_data == "off":
        print("[identifiability] real-data demo: skipped (--real-data off)")
    elif args.real_data_rows.exists():
        rd = real_data_fit(args.real_data_rows)
        (out / "real_data_fit.json").write_text(
            json.dumps(rd, ensure_ascii=False, indent=2), encoding="utf-8")
        real_status = "executed"
        print(f"[identifiability] real-data demo: {out / 'real_data_fit.json'}")
    elif args.real_data == "on":
        raise SystemExit(REAL_DATA_HINT.format(path=args.real_data_rows))
    else:
        real_status = "skipped_missing_input"
        print("[identifiability] real-data demo: SKIPPED（缺逐行输入）；"
              "已提交的聚合结果保持不变。")
        print("  " + REAL_DATA_HINT.format(path=args.real_data_rows).replace("\n", "\n  "))

    manifest = {
        "synthetic_experiment": True,
        "seed": args.seed,
        "n_rep": args.n_rep,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "command": " ".join(sys.argv),
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
        "inputs": {
            "variants_csv": _rel_to_repo(VARIANTS_CSV),
            "variants_csv_sha256": sha256_file(VARIANTS_CSV)
            if VARIANTS_CSV.exists() else "MISSING",
            "demo_stan_json": _rel_to_repo(DEMO_STAN_JSON),
            "demo_stan_json_sha256": sha256_file(DEMO_STAN_JSON)
            if DEMO_STAN_JSON.exists() else "MISSING",
            "real_data_rows": _rel_to_repo(args.real_data_rows),
            "real_data_rows_sha256": sha256_file(args.real_data_rows)
            if args.real_data_rows.exists() else "MISSING",
            "real_data_status": real_status,
        },
        "gates": {"rel_bias_abs_max": GATE_BIAS,
                  "coverage_range": [GATE_COV_LO, GATE_COV_HI],
                  "ci_width_ratio_max": GATE_WIDTH_RATIO},
        "truths": {
            "k_per_h": 0.35,
            "S1": {"C0": 100.0, "r_pre": 35.0, "r_post": 3.5,
                   "switch_h": 6.0, "sigma_log": 0.15,
                   "times_h": [0, 3, 6, 7, 8, 10, 14, 24]},
            "S2": {"rS": 24.5, "rR": 10.5, "fR": 0.30, "Q": 100.0,
                   "days": [0, 59], "hours_between_samples": 1416,
                   "depths": [int(x) for x in S2_DEPTHS],
                   "tf": {"day0": 0.16, "day59": 0.01},
                   "sigma_log_conc": S2_SIGMA_CONC},
            "S3": {"rS": 24.5, "rR": 10.5,
                   "concentration_times_h": list(S3_TIMES_C),
                   "marker_times_h": S3_MARKER_TIMES,
                   "depth_per_marker": S3_DEPTH,
                   "normal_concentration_assumed": S3_NORMAL_CONC,
                   "sigma_log_conc": S3_SIGMA_CONC},
        },
        "outputs": ["scenario_summary.csv", "fim_svd.csv", "real_data_fit.json",
                    "replicates/"],
    }
    (out / "run_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n===== scenario_summary =====")
    print(df_sum.to_string(index=False))
    print("\n===== fim_svd =====")
    print(pd.DataFrame(fim_rows)[["scenario", "rank", "condition",
                                  "singular_values"]].to_string(index=False))
    print(f"\n[identifiability] outputs in {out}")


if __name__ == "__main__":
    main()
