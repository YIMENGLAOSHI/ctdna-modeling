#!/usr/bin/env python3
"""论文数字核对与打包清单（替代旧沙箱丢失的 generate_paper.py 模板）。

做什么
------
1. 读 `docs/papers/2026-12-17/数字对照表.csv` 的每一行；
2. 对每行**从仓内已提交的 CSV/JSON 重新计算**该数字（不是搜索文本），
   并与论文里的写法比对；
3. 输出一份 manifest（默认 `build/paper_verify_manifest.json`）：
   逐行 pass/fail、实算值、论文值、核对方式，以及论文三件套的 SHA-256；
4. 有任何一行 fail 就退出码 1。

不做什么
--------
不重排论文、不生成 docx/pdf、不改动任何输入文件。

用法：
    python3 generate_paper.py                 # 校验并写 manifest 到 build/
    python3 generate_paper.py --out-json x.json
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import pathlib
from datetime import datetime, timezone

REPO = pathlib.Path(__file__).resolve().parent
PAPER_DIR = REPO / "docs" / "papers" / "2026-12-17"
ID = REPO / "results" / "phase3" / "identifiability"
STAN = REPO / "results" / "phase3" / "stan"
P4 = REPO / "results" / "phase4" / "sbc_compact"


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(p: pathlib.Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_json(p: pathlib.Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def close(a: float, b: float, rel: float = 5e-3) -> bool:
    if a == b:
        return True
    if b == 0:
        return abs(a) < rel
    return abs(a - b) / abs(b) <= rel


# ---------------------------------------------------------------- 数据源
FIM = {r["scenario"]: r for r in read_csv(ID / "fim_svd.csv")}
SUM = {(r["scenario"], r["parameter"]): r for r in
       read_csv(ID / "scenario_summary.csv")}
PROFILE = read_csv(ID / "replicates" / "S2_profile_ridge.csv")
S2T3 = read_csv(ID / "s2_t3" / "fim_svd_s2_t3.csv")
REAL = load_json(ID / "real_data_fit.json")
D4 = load_json(STAN / "D4_diagnostics.json")
D5 = load_json(STAN / "D5_diagnostics.json")
D5REC = {r["parameter"]: r for r in read_csv(STAN / "D5_v2_recovery.csv")}
GRID = read_csv(P4 / "cell_diagnostics_summary.csv")


def fim_row(scenario: str) -> dict:
    r = FIM[scenario]
    sv = [float(x) for x in r["singular_values"].split(";")]
    nul = [float(x) for x in r["null_vector_log_params"].split(";")] if r[
        "null_vector_log_params"] else []
    return {"rank": int(r["rank"]), "n": int(r["n_parameters"]),
            "cond": float(r["condition"]), "sv": sv, "null": nul}


def sum_row(scenario: str, param: str) -> dict:
    return SUM[(scenario, param)]


def med_bias(scenario: str, param: str) -> float:
    """论文口径「相对偏差中位数」= (中位估计 − 真值)/真值。

    注意 scenario_summary.csv 的 rel_bias 列是对全部 replicate 的**均值**，
    与论文用的中位数口径不同（k: mean 2.095 vs median 1.857），故在此重算。
    """
    r = SUM[(scenario, param)]
    return (float(r["median_estimate"]) - float(r["truth"])) / float(r["truth"])


def wilson(p: float, n: int, z: float = 1.96) -> tuple[float, float]:
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - s) / den, (c + s) / den


# ---------------------------------------------------------------- 逐行核对
def check(key: str) -> tuple[str, str]:
    """返回 (实算值描述, 是否通过)。无法自动核对的行返回 narrative。"""
    f2 = fim_row("S2_real4_full3")
    if key.startswith("秩 2/3"):
        return f"S2 rank={f2['rank']}/{f2['n']}", f2["rank"] == 2 and f2["n"] == 3
    if key.startswith("cond 1.47e10"):
        return f"cond={f2['cond']:.4g}", close(f2["cond"], 1.47e10, 2e-2)
    if key.startswith("最小奇异值 8.15e-10"):
        return f"min_sv={f2['sv'][-1]:.3g}", close(f2["sv"][-1], 8.15e-10, 1e-2)
    if key.startswith("零空间"):
        v = f2["null"]
        return f"null={[round(x, 4) for x in v]}", bool(v) and all(
            abs(abs(x) - 0.57735) < 2e-3 for x in v)
    if key.startswith("k 相对偏差中位数"):
        v = med_bias("S2_real4_full3", "k_per_h")
        return f"median_rel_bias={v:.4f}", close(round(v, 3), 1.858, 1e-3)
    if key.startswith("r_S 相对偏差中位数"):
        v = med_bias("S2_real4_full3", "rS")
        return f"median_rel_bias={v:.4f}", close(round(v, 3), 1.957, 1e-3)
    if key.startswith("r_R 相对偏差中位数"):
        v = med_bias("S2_real4_full3", "rR")
        return f"median_rel_bias={v:.4f}", close(round(v, 3), 1.997, 1e-3)
    if key.startswith("剖面 ΔNLL"):
        mx = max(abs(float(r["delta_nll_vs_min"])) for r in PROFILE)
        return f"max|ΔNLL|={mx:g}（{len(PROFILE)} 行）", mx == 0.0
    if key.startswith("f_R 相对偏差"):
        v = med_bias("S2_reduced2_sig0.15", "fR_clone_fraction")
        return f"median_rel_bias={v:.4f}", close(round(v, 3), -0.011, 2e-3)
    if key.startswith("f_R 覆盖"):
        v = float(sum_row("S2_reduced2_sig0.15", "fR_clone_fraction")["coverage_95"])
        return f"coverage={v:.3f}", close(v, 0.955, 1e-3)
    if key.startswith("Q sig"):
        sig = key.split("sig")[1][:4].strip()
        v = float(sum_row(f"S2_reduced2_sig{sig}", "Q_release_over_k")[
            "median_ci_width_ratio"])
        claim = {"0.15": 1.800, "0.30": 3.241, "0.50": 7.099}[sig]
        return f"width_ratio={v:.3f}", close(round(v, 3), claim, 1e-3)
    if key.startswith("S3 cond 9.65"):
        v = fim_row("S3_golden_two_clone")["cond"]
        return f"cond={v:.4f}", close(round(v, 2), 9.65, 1e-3)
    if key.startswith("D4 491/500"):
        d = D4.get("divergent_transitions")
        n = D4.get("n_draws") or D4.get("iterations")
        return f"divergent={d}, n_draws={n}", int(d) == 491
    if key.startswith("D4 Rhat"):
        v = float(D4["rhat_max"])
        return f"rhat_max={v}", close(round(v, 2), 3.61, 1e-3)
    if key.startswith("D4 ESS"):
        v = float(D4["ess_bulk_min"])
        return f"ess_bulk_min={v}", close(round(v, 2), 2.34, 1e-3)
    if key.startswith("D4 sig_dR"):
        v = float(D4["scale_extremes"]["sig_dR"]["max_abs"])
        return f"max_abs={v:.3g}", close(v, 1.78e308, 5e-2)
    if key.startswith("D5 0 发散"):
        v = D5.get("divergent_transitions")
        return f"divergent={v}", int(v) == 0
    if key.startswith("D5 Rhat"):
        v = float(D5["rhat_max"])
        return f"rhat_max={v}", close(round(v, 3), 1.003, 1e-3)
    if key.startswith("D5 ESS"):
        v = float(D5["ess_bulk_min"])
        return f"ess_bulk_min={v:.0f}", close(round(v), 1764, 1e-3)
    if key.startswith("D5 偏差"):
        got = [float(D5REC[p]["rel_bias_median"]) * 100 for p in ("k", "rS", "rR")]
        claim = [-0.20, -1.45, -6.55]
        ok = all(close(round(g, 2), c, 2e-2) for g, c in zip(got, claim))
        return f"bias%={[round(g, 2) for g in got]}", ok
    if key.startswith("Phase 4 180"):
        tot = sum(int(r["json_total"]) for r in GRID)
        return f"json_total_sum={tot}, cells={len(GRID)}", tot == 180
    if key.startswith("Phase 4 22 error"):
        err = sum(int(r["error"]) for r in GRID)
        return f"error_sum={err}", err == 22
    if key.startswith("sparse 500× 发散"):
        cell = next(r for r in GRID
                    if r["depth"] == "500" and "ridge" not in r["batch"]
                    and r["density"].startswith("sparse"))
        v = int(cell["total_divergent"])
        return f"{cell['batch']}_total_divergent={v}", v == 5048
    if key.startswith("dense 3000× 先验1000 Rhat"):
        v = max(float(r["max_core_rhat"]) for r in GRID)
        return f"max_core_rhat={v:.3f}", close(round(v, 3), 2.234, 1e-3)
    if key.startswith("dense 3000× 先验1000 ESS"):
        v = min(float(r["min_core_ess_bulk"]) for r in GRID)
        return f"min_core_ess_bulk={v:.3f}", close(round(v, 3), 2.551, 1e-3)
    if key.startswith("真实数据 P"):
        v = float(REAL["consistency_check"]["P_observed_or_less_alt"])
        return f"P={v:.3g}", f"{v:.1e}" == "9.6e-102"
    if key.startswith("FIM S2_t3"):
        row = next(r for r in S2T3 if "S2_t3" in r["scenario"])
        return f"rank={row['rank']}/3", int(row["rank"]) == 2
    if key.startswith("覆盖门限 0.955"):
        lo, hi = wilson(0.955, 200)
        return f"Wilson=[{lo:.3f}, {hi:.3f}]", (round(lo, 3) == 0.917
                                                and round(hi, 3) == 0.976)
    if "研究定位" in key:
        return "narrative：正文定性描述，无对应数字", True
    return "未实现自动核对（登记为 NOT_VERIFIED）", False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", type=pathlib.Path,
                    default=PAPER_DIR / "数字对照表.csv")
    ap.add_argument("--out-json", type=pathlib.Path,
                    default=REPO / "build" / "paper_verify_manifest.json")
    args = ap.parse_args()

    rows = read_csv(args.csv)
    results = []
    n_pass = n_fail = n_narr = 0
    for r in rows:
        key = r["关键数字"].strip()
        actual, ok = check(key)
        narrative = actual.startswith("narrative")
        status = "narrative" if narrative else ("pass" if ok else "fail")
        if status == "pass":
            n_pass += 1
        elif status == "fail":
            n_fail += 1
        else:
            n_narr += 1
        results.append({
            "key_number": key,
            "section": r.get("出现位置", ""),
            "source": r.get("来源文件", ""),
            "recomputed": actual,
            "claim": r.get("机器可检模式", ""),
            "status": status,
            "method": "recompute_from_committed_csv_json",
        })

    artifacts = ["纵向ctDNA定量可解释性_2026-12-17.md",
                 "纵向ctDNA定量可解释性_2026-12-17.docx",
                 "纵向ctDNA定量可解释性_2026-12-17.pdf",
                 "数字对照表.csv", "引用核验表.csv"]
    digests = {}
    for name in artifacts:
        p = PAPER_DIR / name
        digests[name] = {"bytes": p.stat().st_size, "sha256": sha256(p)} if p.exists() else None

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "generator": "generate_paper.py",
        "scope": "核对论文数字来源并记录论文包哈希；不重排论文、不生成 docx/pdf",
        "crosswalk_csv": str(args.csv.relative_to(REPO)),
        "counts": {"rows": len(results), "pass": n_pass, "fail": n_fail,
                   "narrative": n_narr},
        "results": results,
        "paper_artifacts": digests,
        "figures": sorted(str(p.relative_to(REPO)) for p in
                          (REPO / "figures").glob("*.png")),
    }
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                            encoding="utf-8")

    for r in results:
        mark = {"pass": "PASS", "fail": "FAIL", "narrative": "NARR"}[r["status"]]
        print(f"[{mark}] {r['key_number'][:34]:<34} {r['recomputed']}")
    print(f"\nrows={len(results)} pass={n_pass} fail={n_fail} narrative={n_narr}")
    print(f"manifest -> {args.out_json}")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
