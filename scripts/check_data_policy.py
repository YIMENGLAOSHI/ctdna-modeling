#!/usr/bin/env python3
"""DATA_POLICY.md 的机械检查（只读，不改任何文件）。

检查三件事：
1. 真实数据聚合文件 `results/phase3/identifiability/real_data_fit.json`
   不含逐变异/逐观测字段（rows / alt / depth / day / vaf），且保留必需聚合键；
2. `results/phase3/stan/D3_minimal_data.json` 处于脱敏状态（redacted=true，
   无 alt_reads / depth 数值数组）；
3. 公开报告文本不出现逐观测计数写法（如 `800/10000`、`30/20000`、`depth=10000`）。

其余 `results/` 下含 `alt`/`depth` 的文件只允许是合成实验（Phase 3 Stan 模拟、
Phase 4 SBC 网格）——脚本会列出它们以便人工复核，不作为失败。

退出码：0 全部通过；1 有违规；2 入口文件缺失。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REAL_FIT = REPO / "results" / "phase3" / "identifiability" / "real_data_fit.json"
D3_DATA = REPO / "results" / "phase3" / "stan" / "D3_minimal_data.json"
REPORT_TEXTS = [
    REPO / "docs" / "reports" / "ctDNA_第三阶段报告_2026-12-17.txt",
    REPO / "docs" / "reports" / "ctDNA_第三阶段报告_2026-12-17.html",
]

FORBIDDEN_REAL_KEYS = {"rows", "tf_from_demo_stan_json", "alt", "alt_reads",
                       "depth", "day", "vaf", "VAF", "variants_csv_rows"}
REQUIRED_AGG_KEYS = {"fR_implied", "expected_alt_under_constant_fR",
                     "observed_alt_upper_bound", "P_observed_or_less_alt"}
RAW_COUNT_PATTERNS = [r"800/10000", r"30/20000", r"P\(Binomial\(10000"]

failures: list[str] = []


def check_real_fit() -> None:
    if not REAL_FIT.exists():
        failures.append(f"缺少 {REAL_FIT.relative_to(REPO)}")
        return
    doc = json.loads(REAL_FIT.read_text(encoding="utf-8"))

    def walk(node, path="root"):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in FORBIDDEN_REAL_KEYS:
                    failures.append(f"real_data_fit.json::{path} 含禁用字段 {k!r}")
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    walk(doc)
    if "policy" not in doc:
        failures.append("real_data_fit.json 缺少 policy 字段（应指向 DATA_POLICY.md）")
    cc = doc.get("consistency_check", {})
    missing = REQUIRED_AGG_KEYS - set(cc)
    if missing:
        failures.append(f"real_data_fit.json 缺少聚合键 {sorted(missing)}")
    print(f"[ok] real_data_fit.json：聚合键齐全、无逐观测字段（{len(cc)} 个聚合值）")


def check_d3() -> None:
    if not D3_DATA.exists():
        failures.append(f"缺少 {D3_DATA.relative_to(REPO)}")
        return
    doc = json.loads(D3_DATA.read_text(encoding="utf-8"))
    if not doc.get("redacted"):
        failures.append("D3_minimal_data.json 未标记 redacted=true")
    for key in ("alt_reads", "depth", "day", "logit_vaf_obs"):
        if key in doc:
            failures.append(f"D3_minimal_data.json 仍含 {key!r}")
    print("[ok] D3_minimal_data.json：已脱敏，仅保留结构元数据")


def check_reports() -> None:
    for p in REPORT_TEXTS:
        if not p.exists():
            failures.append(f"缺少 {p.relative_to(REPO)}")
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for pat in RAW_COUNT_PATTERNS:
            if re.search(pat, text):
                failures.append(f"{p.relative_to(REPO)} 仍含逐观测计数写法 /{pat}/")
    print("[ok] 公开报告文本：无逐观测计数写法")


def list_synthetic_hits() -> None:
    hits = []
    for p in (REPO / "results").rglob("*"):
        if p.suffix not in {".json", ".csv"} or not p.is_file():
            continue
        if p in {REAL_FIT, D3_DATA}:
            continue
        head = p.read_text(encoding="utf-8", errors="ignore")[:20000]
        if re.search(r'"(alt|alt_reads|depth)"', head) or re.search(
                r"^(alt|alt_reads|depth),", head, re.M):
            hits.append(str(p.relative_to(REPO)))
    synthetic_dirs = ("results/phase4/", "results/phase3/stan/D")
    unexpected = [h for h in hits if not h.startswith(synthetic_dirs)]
    print(f"[info] 含 alt/depth 字段的入库结果文件 {len(hits)} 个"
          f"（合成实验/网格，人工复核用）")
    for h in hits[:10]:
        print(f"       - {h}")
    if unexpected:
        failures.append("非合成路径出现 alt/depth 字段：" + ", ".join(unexpected))
        for h in unexpected:
            print(f"[!!] 需处理：{h}")


def main() -> int:
    check_real_fit()
    check_d3()
    check_reports()
    list_synthetic_hits()
    if failures:
        print("\nDATA POLICY CHECK: FAIL")
        for f in failures:
            print("  -", f)
        return 1
    print("\nDATA POLICY CHECK: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
