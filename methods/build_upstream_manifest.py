#!/usr/bin/env python3
"""读取 evidence/upstream_clones_raw.tsv（clone_upstreams.sh 产出），扫描各仓 LICENSE
文本做粗分类，并与阶段一报告 §4 记录的许可口径并列，输出正式清单
data/registry/upstream_clone_manifest.csv。

许可分类只做字符串特征匹配；法律意义上的许可以各仓 LICENSE 原文为准。
"""
from __future__ import annotations

import argparse
import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "evidence" / "upstream_clones_raw.tsv"
OUT = ROOT / "data" / "registry" / "upstream_clone_manifest.csv"
UP = ROOT / "external" / "upstream"

# 阶段一报告《立项盘点与总体评估》§4 表中由旧仓实读并经报告固定的许可口径。
REPORT_LICENSE = {
    "nf-core/oncoanalyser": "MIT",
    "nf-core/sarek": "MIT",
    "nf-core/methylseq": "MIT",
    "nf-core/tools": "MIT",
    "broadinstitute/ichorCNA": "GPL-3.0",
    "OpenOmics/fragmentomics": "MIT",
    "samtools/bcftools": "MIT/Expat 或 GPL（双许可；启用 GSL 时受 GPL 约束）",
    "stan-dev/cmdstanpy": "BSD-3-Clause",
    "span-ai-labs/oncotraj": "MIT（仓库自述 harmonized 数据 not redistributed）",
    "scverse/scanpy": "BSD-3-Clause",
    "scverse/anndata": "BSD-3-Clause",
    "scverse/scvi-tools": "BSD-3-Clause",
    "scverse/squidpy": "BSD-3-Clause",
    "scverse/pertpy": "MIT",
    "sanderlab/scPerturb": "MIT（代码；数据依 Zenodo/原文条款另计）",
    "MathCancer/PhysiCell": "BSD-3-Clause + licenses/ 下 BioFVM/MaBoSS/pugixml 等子组件许可",
    "CompuCell3D/CompuCell3D": "MIT（按阶段一报告；以 License.txt 原文为准）",
    "TRON-Bioinformatics/deepctmut": "MIT",
}

NOTES = {
    "broadinstitute/ichorCNA": "GPL-3.0：只能以独立进程/容器调用，不做静态链接",
    "samtools/bcftools": "双许可边界见阶段一报告 §4",
    "span-ai-labs/oncotraj": "代码公开；harmonized 数据仓库 README 明确 not redistributed",
    "sanderlab/scPerturb": "代码 MIT；数据依 Zenodo/原文条款，不随仓再分发",
    "MathCancer/PhysiCell": "子组件许可在 licenses/ 目录，需逐组件遵守",
    "nf-core/oncoanalyser": "nf-core 流程代码 MIT；运行时容器与参考基因组另有条款",
    "nf-core/sarek": "nf-core 流程代码 MIT；运行时容器与参考基因组另有条款",
    "nf-core/methylseq": "nf-core 流程代码 MIT；运行时容器与参考基因组另有条款",
    "nf-core/tools": "MIT",
}


def detect_license(repo_dir: pathlib.Path, license_file: str) -> str:
    candidates = []
    if license_file:
        p = repo_dir / license_file
        if p.is_file():
            candidates.append(p)
        elif p.is_dir():
            return "DIRECTORY:" + ",".join(sorted(x.name for x in p.iterdir())[:8])
    for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "License.txt", "LICENCE", "COPYING"):
        p = repo_dir / name
        if p.is_file():
            candidates.append(p)
    text = "\n".join(
        p.read_text(encoding="utf-8", errors="ignore")[:6000] for p in candidates[:2]
    )
    if not text:
        return "NO_LICENSE_FILE_DETECTED"
    marks = []
    if "GNU GENERAL PUBLIC LICENSE" in text and "Version 3" in text:
        marks.append("GPL-3.0-text")
    if "GNU AFFERO GENERAL PUBLIC LICENSE" in text:
        marks.append("AGPL-text")
    if "Apache License" in text and "Version 2.0" in text:
        marks.append("Apache-2.0-text")
    if "MIT License" in text or "Permission is hereby granted, free of charge" in text:
        marks.append("MIT-text")
    if "BSD 3-Clause" in text or (
        "Neither the name of" in text and "Redistribution and use" in text
    ):
        marks.append("BSD-3-Clause-text")
    if "Redistribution and use in source and binary forms" in text and not marks:
        marks.append("BSD-like-text")
    return "+".join(marks) if marks else "LICENSE-file-present-unclassified"


def main() -> None:
    global RAW, OUT, UP
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", type=pathlib.Path, default=RAW,
                    help="clone_upstreams.sh 产出的 TSV")
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    ap.add_argument("--upstream-dir", type=pathlib.Path, default=UP,
                    help="浅克隆输出目录（默认 external/upstream）")
    args = ap.parse_args()
    RAW, OUT, UP = args.raw, args.out, args.upstream_dir
    if not RAW.exists():
        raise SystemExit(
            f"missing {RAW}; 先运行 methods/clone_upstreams.sh 生成克隆台账，"
            f"或用 --raw 指定已有的 TSV"
        )
    rows = list(csv.DictReader(RAW.open(encoding="utf-8"), delimiter="\t"))
    out_rows = []
    for r in rows:
        repo = r["repo"]
        name = repo.split("/")[-1]
        repo_dir = UP / name
        detected = ""
        if r["status"] == "OK" and repo_dir.exists():
            detected = detect_license(repo_dir, r.get("license_file", ""))
        report_lic = REPORT_LICENSE.get(repo, "NOT_IN_PHASE1_REPORT")
        out_rows.append({
            "repo": repo,
            "url": r["url"],
            "clone_status": r["status"],
            "head_sha": r["head_sha"],
            "short_sha": r["head_sha"][:7] if r["head_sha"] else "",
            "commit_date": r["commit_date"],
            "size_mb_local_du": r["size_mb"],
            "license_file": r.get("license_file", ""),
            "license_detected_from_clone": detected,
            "license_per_phase1_report": report_lic,
            "notes": NOTES.get(repo, ""),
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)

    ok = sum(1 for r in out_rows if r["clone_status"] == "OK")
    print(f"wrote {OUT} rows={len(out_rows)} ok={ok}")
    for r in out_rows:
        print(f"  {r['clone_status']:<4} {r['repo']:<38} {r['short_sha']:<8} "
              f"{r['size_mb_local_du']:>4}MB {r['license_detected_from_clone']}")


if __name__ == "__main__":
    main()
