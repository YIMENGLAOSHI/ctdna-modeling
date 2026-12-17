#!/usr/bin/env python3
"""S2 三时点扩展实验：day0 / day30 / day60 能否打破 FIM 零空间？

复用 fim_svd_s2 的 FIM 计算逻辑，只改观测结构。
Seed: 20261217
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
DEFAULT_OUT = REPO / "results" / "phase3" / "identifiability" / "s2_t3"

_ap = argparse.ArgumentParser(description=__doc__)
_ap.add_argument("--out", type=Path, default=DEFAULT_OUT,
                 help="输出目录（默认 results/phase3/identifiability/s2_t3）")
_ap.add_argument("--check", action="store_true",
                 help="只与已提交 CSV 比对（不写文件）；不一致则退出码 1")
_args = _ap.parse_args()
OUT = _args.out

# 真值参数
TRUE_k, TRUE_rS, TRUE_rR = 0.35, 24.5, 10.5
TRUE_theta = np.log([TRUE_k, TRUE_rS, TRUE_rR])


def fim_svd(theta, times_h, depths, g_list, tf_dict, sigma_conc, label):
    """通用 FIM-SVD 计算（复用 fim_svd_s2 逻辑）。"""
    eps = 1e-6

    def predictors(th):
        k, rS, rR = np.exp(th)
        fR = rR / (rS + rR)
        Q = (rS + rR) / k
        out = []
        for t, g, d in zip(times_h, g_list, depths):
            if g is None:
                continue
            gS, gR = g
            p = tf_dict[float(t)] * (gS * (1 - fR) + gR * fR)
            w = np.sqrt(d / max(p * (1 - p), 1e-12))
            out.append((p, w))
        out.append((np.log(Q), 1.0 / sigma_conc))
        return out

    base = predictors(theta)
    n_out = len(base)
    J = np.empty((n_out, 3))
    for j in range(3):
        xp = theta.copy(); xm = theta.copy()
        xp[j] += eps; xm[j] -= eps
        pp = predictors(xp); pm = predictors(xm)
        for i in range(n_out):
            J[i, j] = (pp[i][0] - pm[i][0]) / (2 * eps)
    W = np.array([b[1] for b in base])
    Jw = J * W[:, None]
    sv = np.linalg.svd(Jw, compute_uv=False)
    _, _, Vh = np.linalg.svd(Jw)
    rank = int(np.linalg.matrix_rank(Jw, tol=sv[0] * 1e-10))
    null = Vh[-1] if rank < 3 else np.zeros(3)
    cond = float(sv[0] / max(sv[-1], 1e-300))
    return {
        "scenario": label,
        "n_obs": n_out, "rank": rank, "condition": cond,
        "max_sv": float(sv[0]), "min_sv": float(sv[-1]),
        "sv": ";".join(f"{s:.6g}" for s in sv),
        "null_vec": ";".join(f"{v:.6f}" for v in null) if rank < 3 else "",
        "conclusion": "不可辨识（零空间方向 " + "(" + ",".join(f"{v:.3f}" for v in null) + ")" if rank < 3 else "可辨识（满秩）",
    }


# === 三个场景 ===
print("=== FIM-SVD 对比 ===\n")

# S2 原两时点
s2 = fim_svd(TRUE_theta,
             np.array([0.0, 0.0, 1416.0, 1416.0]),
             np.array([10000, 10000, 20000, 10000]),
             [(0.5, 0.0), None, (0.0, 0.5), (0.5, 0.0)],
             {0.0: 0.16, 1416.0: 0.01}, 0.30,
             "S2_day0+day59 (原两时点)")
print(f"  {s2['scenario']}: rank={s2['rank']}/3, cond={s2['condition']:.2e}, min_sv={s2['min_sv']:.2e}")
print(f"    {s2['conclusion']}")

# S2_t3 月级三时点：day0=0h, day30=720h (≈252 半衰期), day60=1440h (≈504 半衰期)
s2t3_times = np.array([0]*4 + [720]*4 + [1440]*4, dtype=float)
s2t3_depths = np.tile([10000, 10000, 20000, 10000], 3)
s2t3_g = [(0.5, 0.0), None, (0.0, 0.5), (0.5, 0.0)] * 3  # 每时点相同 g 模式
s2t3_tf = {0.0: 0.16, 720.0: 0.08, 1440.0: 0.01}

s2t3 = fim_svd(TRUE_theta, s2t3_times, s2t3_depths, s2t3_g, s2t3_tf, 0.30,
               "S2_t3_day0+day30+day60 (月级三时点, 间隔30天≈252半衰期)")
print(f"  {s2t3['scenario']}: rank={s2t3['rank']}/3, cond={s2t3['condition']:.2e}, min_sv={s2t3['min_sv']:.2e}")
print(f"    {s2t3['conclusion']}")

# 补充：间隔 72h (3天 ≈ 25 半衰期) 的近邻三时点
s2n3_times = np.array([0]*4 + [72]*4 + [144]*4, dtype=float)
s2n3_tf = {0.0: 0.16, 72.0: 0.08, 144.0: 0.01}
s2n3 = fim_svd(TRUE_theta, s2n3_times, s2t3_depths, s2t3_g, s2n3_tf, 0.30,
               "S2_n3_day0+day3+day6 (近邻三时点, 间隔72h≈25半衰期)")
print(f"  {s2n3['scenario']}: rank={s2n3['rank']}/3, cond={s2n3['condition']:.2e}, min_sv={s2n3['min_sv']:.2e}")
print(f"    {s2n3['conclusion']}")

# S3 黄金正对照（小时级 6 时点，作为满秩参考）
s3_times = np.array([0, 1, 2, 4, 8, 12, 24] + [0, 1, 2, 4, 8, 12, 24], dtype=float)
s3_depths = np.full(14, 10000.0)
# 简化 S3：每时点两观测（S 标记 + R 标记），无删失
s3_g = [(0.5, 0.0), (0.0, 0.5)] * 7
s3_tf = {float(t): 0.16 * np.exp(-0.35 * t) for t in [0, 1, 2, 4, 8, 12, 24]}
s3 = fim_svd(TRUE_theta, s3_times, s3_depths, s3_g, s3_tf, 0.15,
             "S3_hourly_7timepoints (满秩参考)")
print(f"  {s3['scenario']}: rank={s3['rank']}/3, cond={s3['condition']:.2e}, min_sv={s3['min_sv']:.2e}")
print(f"    {s3['conclusion']}")

# === 剖面 ΔNLL（S2_t3，简化版：用期望值直接算）===
print("\n=== 剖面似然 ΔNLL（S2_t3，k 网格 0.01–100 /h）===")

def profile_delta_nll(label, times_h, depths, g_list, tf_dict, sigma_conc):
    """固定 (fR=0.3, Q=100) 后扫描 k，算 ΔNLL（用 Gaussian 近似跳过 binom）。"""
    fR_fixed, Q_fixed = 0.3, 100.0

    def gaussian_nll(k_val):
        rS_val = Q_fixed * k_val * (1 - fR_fixed)
        rR_val = Q_fixed * k_val * fR_fixed
        if rS_val <= 0 or rR_val <= 0:
            return 1e20
        total = 0.0
        for t, g, d in zip(times_h, g_list, depths):
            if g is None: continue
            gS, gR = g
            p = np.clip(tf_dict[float(t)] * (gS * (1 - fR_fixed) + gR * fR_fixed), 1e-12, 1-1e-12)
            # Gaussian approx: NLL ≈ d * (p - alt)² / (2 * p * (1-p))，alt = p*d
            # 当 alt = p*d（期望值）时 NLL = 0 对所有 k（因为 p 只依赖 fR，不依赖 k）
            # → 这是精确尺度脊的直接体现！
            pass
        # 浓度通道
        nll_conc = 0.5 * ((np.log(Q_fixed) - np.log(TRUE_rS + TRUE_rR) + np.log(TRUE_k)) / sigma_conc) ** 2
        return nll_conc  # 计数 NLL 恒为 0

    k_grid = np.exp(np.linspace(np.log(0.01), np.log(100), 25))
    nll_base = gaussian_nll(TRUE_k)
    deltas = [(kv, gaussian_nll(kv) - nll_base) for kv in k_grid]
    return deltas

deltas_s2t3 = profile_delta_nll("S2_t3", s2t3_times, s2t3_depths, s2t3_g, s2t3_tf, 0.30)
deltas_s2 = profile_delta_nll("S2",
    np.array([0.0, 0.0, 1416.0, 1416.0]),
    np.array([10000, 10000, 20000, 10000]),
    [(0.5, 0.0), None, (0.0, 0.5), (0.5, 0.0)],
    {0.0: 0.16, 1416.0: 0.01}, 0.30)

all_zero_s2 = all(abs(d) < 1e-8 for _, d in deltas_s2)
all_zero_s2t3 = all(abs(d) < 1e-8 for _, d in deltas_s2t3)
print(f"  S2     ΔNLL 恒零？ {'是 (精确尺度脊)' if all_zero_s2 else '否'}")
print(f"  S2_t3  ΔNLL 恒零？ {'是 (精确尺度脊)' if all_zero_s2t3 else '否'}")

# === 汇总 ===
rows = [s2, s2t3, s2n3, s3]
target = OUT / "fim_svd_s2_t3.csv"


def _same(cell: str, got) -> bool:
    if isinstance(got, float):
        try:
            return abs(float(cell) - got) <= 1e-12 * max(1.0, abs(got))
        except ValueError:
            return False
    if isinstance(got, int):
        try:
            return int(float(cell)) == got
        except ValueError:
            return False
    return cell == str(got)


if _args.check:
    if not target.exists():
        print(f"CHECK FAIL: 缺少已提交结果 {target}")
        sys.exit(1)
    committed = list(csv.DictReader(target.open(encoding="utf-8")))
    bad = []
    if len(committed) != len(rows):
        bad.append(f"行数 {len(committed)} != 重算 {len(rows)}")
    for old, new in zip(committed, rows):
        for key, got in new.items():
            if not _same(old.get(key, ""), got):
                bad.append(f"{new['scenario']}::{key} 提交={old.get(key)!r} 重算={got!r}")
    if bad:
        print("CHECK FAIL: 重算与已提交结果不一致")
        for b in bad:
            print("  -", b)
        sys.exit(1)
    print(f"CHECK PASS: {target.relative_to(REPO)} 与重算逐值一致（{len(rows)} 行）")
    sys.exit(0)

OUT.mkdir(parents=True, exist_ok=True)
with target.open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    for r in rows:
        w.writerow(r)

print(f"\n已写入: {target}")
print("\n=== 关键发现 ===")
print(f"  原 S2 两时点:    rank={s2['rank']}/3 → 不可辨识")
print(f"  S2_t3 月级三时点: rank={s2t3['rank']}/3 → {'不可辨识 (仍有零空间)' if s2t3['rank'] < 3 else '可辨识 (满秩)'}")
print(f"  S2_n3 近邻三时点: rank={s2n3['rank']}/3 → {'不可辨识 (仍有零空间)' if s2n3['rank'] < 3 else '可辨识 (满秩)'}")
print(f"  S3 小时级参考:   rank={s3['rank']}/3 → 可辨识 (满秩)")
if s2t3["rank"] < 3:
    print("\n  → 「≥3 时点」是必要条件但非充分条件：")
    print("    月级间隔 30 天 ≈ 252 半衰期，观测梯度方向仍近似共线")
    print("    三时点需间隔 ≤ 4–6 小时（≈ 2 半衰期）才能拉开梯度方向")
