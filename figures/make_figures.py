#!/usr/bin/env python3
"""由仓内已归档的 CSV/JSON 生成论文图 1–5（PNG + PDF）。

只读取已提交的结果文件，不重跑实验、不改任何 CSV。所有路径相对仓库根。
图号 → 源文件 → 命令见 figures/README.md。

用法：
    python figures/make_figures.py                 # 写到 figures/
    python figures/make_figures.py --outdir build/figures
"""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[1]
ID = REPO / "results" / "phase3" / "identifiability"
P4 = REPO / "results" / "phase4" / "sbc_compact"
PROC = REPO / "data" / "processed"

plt.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "font.size": 9,
    # 中文字形：容器内用 Noto CJK；缺字体时回退 DejaVu Sans（西文仍可读）
    "font.family": ["Noto Serif CJK SC", "Noto Sans CJK SC", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def read_csv(path: pathlib.Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def save(fig, outdir: pathlib.Path, name: str) -> list[str]:
    outdir.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext in ("png", "pdf"):
        p = outdir / f"{name}.{ext}"
        fig.savefig(p, bbox_inches="tight")
        paths.append(str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p))
    plt.close(fig)
    return paths


def fig1_fim(outdir: pathlib.Path) -> list[str]:
    """图 1：三场景 FIM 奇异值（对数轴）与条件数。源：fim_svd.csv"""
    rows = read_csv(ID / "fim_svd.csv")
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    colors = {"S1_golden_concentration": "#4C78A8",
              "S2_real4_full3": "#E45756",
              "S3_golden_two_clone": "#54A24B"}
    for r in rows:
        sv = [float(x) for x in r["singular_values"].split(";")]
        xs = range(1, len(sv) + 1)
        ax.plot(xs, sv, "o-", color=colors.get(r["scenario"], "gray"),
                label=f"{r['scenario']}（rank {r['rank']}/{r['n_parameters']}, "
                      f"cond {float(r['condition']):.3g}）")
    ax.set_yscale("log")
    ax.set_xlabel("奇异值序号")
    ax.set_ylabel("奇异值（对数）")
    ax.set_title("图 1  三场景 Fisher 信息矩阵奇异值（S2 第三奇异值 8.15e-10 ≈ 尺度脊）")
    ax.legend(fontsize=7, frameon=False, loc="lower left")
    return save(fig, outdir, "fig1_fim_singular_values")


def fig2_profile(outdir: pathlib.Path) -> list[str]:
    """图 2：S2 剖面似然尺度脊（ΔNLL 对 k 网格恒为 0）。源：replicates/S2_profile_ridge.csv"""
    rows = read_csv(ID / "replicates" / "S2_profile_ridge.csv")
    by_rep = defaultdict(list)
    for r in rows:
        by_rep[int(r["rep"])].append((float(r["k_grid"]), float(r["delta_nll_vs_min"])))
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    for rep, pts in sorted(by_rep.items())[:5]:
        pts.sort()
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-",
                lw=1.2, alpha=0.8, label=f"replicate {rep}" if rep < 3 else None)
    ax.set_xscale("log")
    ax.set_xlabel("血液清除速率 k（/h，25 点几何网格 0.01–100）")
    ax.set_ylabel("ΔNLL（相对最小）")
    ax.set_ylim(-0.5, 0.5)
    ax.set_title("图 2  S2 剖面似然：固定 (f̂_R, Q̂) 后 ΔNLL 恒为 0（精确尺度脊）")
    ax.legend(fontsize=7, frameon=False)
    return save(fig, outdir, "fig2_s2_profile_ridge")


def fig3_recovery(outdir: pathlib.Path) -> list[str]:
    """图 3：S2 全参数不可辨识 vs S1/S3 正对照可恢复。源：scenario_summary.csv"""
    rows = read_csv(ID / "scenario_summary.csv")
    s2 = [r for r in rows if r["scenario"] == "S2_real4_full3"]
    pos = [r for r in rows if r["scenario"] in
           ("S1_golden_concentration", "S3_golden_two_clone")]
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.3))
    ax = axes[0]
    names = [r["parameter"] for r in s2]
    bias = [float(r["rel_bias"]) * 100 for r in s2]
    ax.bar(names, bias, color="#E45756")
    ax.axhline(20, ls="--", lw=1, color="gray")
    ax.axhline(-20, ls="--", lw=1, color="gray")
    ax.set_ylabel("相对偏差中位数（%）")
    ax.set_title("S2 真实 4 行结构（CI 宽度比 ∞）", fontsize=9)
    ax.text(0.03, 0.9, "超出 ±20% 门限\n绝对值不可识别", transform=ax.transAxes,
            fontsize=7, va="top", color="#E45756")
    ax = axes[1]
    labels = [f"{r['scenario'].split('_')[0]}\n{r['parameter']}" for r in pos]
    ax.bar(labels, [float(r["rel_bias"]) * 100 for r in pos], color="#54A24B")
    ax.axhline(20, ls="--", lw=1, color="gray")
    ax.axhline(-20, ls="--", lw=1, color="gray")
    ax.set_ylabel("相对偏差中位数（%）")
    ax.set_title("S1 / S3 正对照（全门通过）", fontsize=9)
    ax.tick_params(axis="x", labelsize=6)
    fig.suptitle("图 3  n=200 合成恢复：设计不足导致 S2 失败，同一拟合器在充分设计下恢复真值",
                 fontsize=9)
    fig.tight_layout()
    return save(fig, outdir, "fig3_scenario_recovery")


def fig4_q(outdir: pathlib.Path) -> list[str]:
    """图 4：Q=(r_S+r_R)/k 的 CI 宽度比与覆盖率随浓度噪声。源：scenario_summary.csv"""
    rows = [r for r in read_csv(ID / "scenario_summary.csv")
            if r["scenario"].startswith("S2_reduced2_sig")
            and r["parameter"] == "Q_release_over_k"]
    rows.sort(key=lambda r: float(r["scenario"].split("sig")[1]))
    sigma = [float(r["scenario"].split("sig")[1]) for r in rows]
    width = [float(r["median_ci_width_ratio"]) for r in rows]
    cover = [float(r["coverage_95"]) for r in rows]

    fig, ax = plt.subplots(figsize=(5.4, 3.2))
    ax.bar([f"σ_log={s:.2f}" for s in sigma], width, color="#72B7B2",
           width=0.55, label="CI 宽度比（中位）")
    ax.axhline(3.0, ls="--", lw=1, color="#E45756", label="宽度门 3.0")
    ax.set_ylabel("CI 宽度比")
    ax2 = ax.twinx()
    ax2.plot([f"σ_log={s:.2f}" for s in sigma], cover, "o-", color="#4C78A8",
             label="95% 覆盖率")
    ax2.axhspan(0.85, 0.95, color="#4C78A8", alpha=0.12)
    ax2.set_ylim(0.8, 1.02)
    ax2.set_ylabel("95% 覆盖率")
    ax2.grid(False)
    ax.set_title("图 4  Q 仅在 σ_log≈0.15 时通过宽度门（0.30/0.50 失败）")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7, frameon=False, loc="upper left")
    return save(fig, outdir, "fig4_q_width_coverage")


def fig5_seqc2(outdir: pathlib.Path) -> list[str]:
    """图 5：SEQC2 各平台 VAF 分档灵敏度 + Wilson 95% CI（条件 Df25）。源：seqc2_bin_sensitivity_pooled.csv"""
    rows = [r for r in read_csv(PROC / "seqc2_bin_sensitivity_pooled.csv")
            if r["condition_code"] == "Df25"]
    bins = ["2.5-100%", "0.5-2.5%", "0.1-0.5%"]
    colors = {"2.5-100%": "#4C78A8", "0.5-2.5%": "#F58518", "0.1-0.5%": "#E45756"}
    platforms = [p for p in ["ROC", "ILM", "IDT", "BRP", "TFS"]
                 if any(r["platform"] == p and r["bin_label"] in bins for r in rows)]
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    width = 0.26
    for i, b in enumerate(bins):
        xs, ys, errs = [], [], []
        for j, p in enumerate(platforms):
            hit = [r for r in rows if r["platform"] == p and r["bin_label"] == b]
            if not hit:
                continue
            r = hit[0]
            y = float(r["sensitivity_pooled"])
            xs.append(j + (i - 1) * width)
            ys.append(y)
            errs.append([y - float(r["wilson95_lo"]), float(r["wilson95_hi"]) - y])
        ax.bar(xs, ys, width=width, color=colors[b], label=f"VAF {b}")
        ax.errorbar(xs, ys, yerr=list(zip(*errs)), fmt="none", ecolor="black",
                    elinewidth=0.8, capsize=2)
    ax.set_xticks(range(len(platforms)))
    ax.set_xticklabels(platforms)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("合并灵敏度（Wilson 95% CI）")
    ax.set_title("图 5  SEQC2 各平台分档灵敏度（条件 Df25，Wilson 95% CI）")
    ax.legend(fontsize=7, frameon=False, loc="lower left")
    return save(fig, outdir, "fig5_seqc2_bin_sensitivity")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--outdir", type=pathlib.Path, default=REPO / "figures")
    args = ap.parse_args()
    out = args.outdir
    written: list[str] = []
    for fn in (fig1_fim, fig2_profile, fig3_recovery, fig4_q, fig5_seqc2):
        paths = fn(out)
        written += paths
        print(f"[ok] {fn.__name__}: {', '.join(paths)}")
    print(f"\n{len(written)} files → {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
