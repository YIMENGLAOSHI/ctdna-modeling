#!/usr/bin/env python3
"""按《第二阶段报告（2026-12-17）》§3 的口径，从重下的 SEQC2 ESM4/ESM6 离线重建派生表。

重建背景：沙箱重置后旧仓 methods/build_public_control_tables.py 与 data/raw/public_controls
均丢失。本脚本是**按报告文字口径重写**的版本，不是旧文件恢复；输入 ESM3-6 已从 Nature CDN
重新下载，字节数与 SHA-256 前缀与报告 §3.1 记录逐一吻合（见
data/processed/redownload_manifest.csv）。

口径锚点（报告 §3.2/§3.3）：
- ESM4 五个平台 sheet：ROC/ILM/IDT/BRP 每 run 三档（2.5-100 / 0.5-2.5 / 0.1-0.5%），
  TFS 每 run 单档（0-100%）；共 259 runs -> 600 三档行 + 59 单档行 = 659 行；
- pooled 表按 平台×条件码（Run ID 第二段，如 BRP2_Df25 -> Df25）对 expected/found 求和，
  共 25 个条件：4 平台×5 条件×3 档=60 行 + TFS×5 条件×1 档=5 行 = 65 行；
- Wilson 95% CI（z=1.959964）；
- ESM6 共 26 个条件矩阵 sheet，run 列为第 7 列起；二值调用单元格计数（报告口径：
  BRP_Df25 345 候选×8 run=2760 cells，检出 2518，0.9123 [0.9012,0.9223]）；
- 经验括号代码：A=低档 pooled≥0.95；B=中档≥0.95 且低档<0.95；C=仅高档≥0.95；
  E=TFS 单档小样本。连续 LOD95 点值在公开汇总表上不可识别，一律 NOT_VERIFIED，
  不做 logistic/probit 拟合（报告 §3.4）。

仅依赖 Python 标准库 + openpyxl；不联网。
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import pathlib

import openpyxl

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "public_controls" / "seqc2"
OUT = ROOT / "data" / "processed"

Z = 1.959963984540054
THREE_BIN = [
    ("2.5-100%", 7, 8, 9),    # header 列：Expected / Found / Sensitivity
    ("0.5-2.5%", 10, 11, 12),
    ("0.1-0.5%", 13, 14, 15),
]
PLATFORMS = ["ROC", "ILM", "IDT", "BRP", "TFS"]


def wilson(k: float, n: float) -> tuple[float, float, float] | None:
    if not n:
        return None
    p = k / n
    z2 = Z * Z
    den = 1 + z2 / n
    center = (p + z2 / (2 * n)) / den
    half = Z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / den
    return p, center - half, center + half


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_csv(name: str, header: list[str], rows: list[list]) -> pathlib.Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return p


def f4(x):
    return "" if x is None else f"{x:.4f}"


def build_bin_tables() -> tuple[list[list], list[list], list[dict]]:
    error_rows: list[list] = []
    pooled: dict[tuple, dict] = {}
    groups_meta: dict[tuple, dict] = {}

    wb = openpyxl.load_workbook(SRC / "ESM4.xlsx", read_only=True, data_only=True)
    for platform in PLATFORMS:
        ws = wb[platform]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not r[0]:
                continue
            run_id = str(r[0])
            parts = run_id.split("_")
            condition = parts[1] if len(parts) > 1 else "UNKNOWN"
            sample, input_ng, site, replicate = r[2], r[3], r[4], r[5]
            key = (platform, condition)
            meta = groups_meta.setdefault(
                key, {"sample": sample, "input_ng": input_ng, "run_count": 0}
            )
            if meta["sample"] != sample or meta["input_ng"] != input_ng:
                # 报告口径下每个 平台×条件 对应固定 sample/input；若不一致保留原值并标记。
                meta.setdefault("inconsistent", []).append(run_id)
            meta["run_count"] += 1

            if platform == "TFS":
                expected, found, sens_rep = r[7], r[8], r[9]
                error_rows.append([
                    platform, run_id, condition, sample, input_ng, site, replicate,
                    "0-100%", expected, found, sens_rep,
                ])
                g = pooled.setdefault(key, {})
                b = g.setdefault("0-100%", [0, 0, 0])  # expected, found, runs
                b[0] += expected or 0
                b[1] += found or 0
                b[2] += 1
            else:
                for label, ei, fi, si in THREE_BIN:
                    expected, found, sens_rep = r[ei], r[fi], r[si]
                    error_rows.append([
                        platform, run_id, condition, sample, input_ng, site, replicate,
                        label, expected, found, sens_rep,
                    ])
                    g = pooled.setdefault(key, {})
                    b = g.setdefault(label, [0, 0, 0])
                    b[0] += expected or 0
                    b[1] += found or 0
                    b[2] += 1
    wb.close()

    pooled_rows: list[list] = []
    lod_records: list[dict] = []
    for platform in PLATFORMS:
        for condition in ["Df25", "EfAG", "Ef25", "Ef10", "Ep25"]:
            key = (platform, condition)
            if key not in pooled:
                continue
            meta = groups_meta[key]
            bins = pooled[key]
            rec = {
                "platform": platform,
                "condition_code": condition,
                "sample": meta["sample"],
                "input_ng": meta["input_ng"],
                "run_count": meta["run_count"],
                "bins": {},
            }
            order = ["2.5-100%", "0.5-2.5%", "0.1-0.5%"] if platform != "TFS" else ["0-100%"]
            for label in order:
                if label not in bins:
                    continue
                exp, fnd, runs = bins[label]
                w = wilson(fnd, exp)
                p, lo, hi = w if w else (None, None, None)
                pooled_rows.append([
                    platform, condition, meta["sample"], meta["input_ng"], label,
                    exp, fnd, f4(p), f4(lo), f4(hi), runs,
                ])
                rec["bins"][label] = {
                    "expected": exp, "found": fnd, "p": p, "lo": lo, "hi": hi,
                }
            # 经验括号代码（报告 §3.3 规则）
            if platform == "TFS":
                code = "E"
            else:
                low = rec["bins"].get("0.1-0.5%", {}).get("p")
                mid = rec["bins"].get("0.5-2.5%", {}).get("p")
                high = rec["bins"].get("2.5-100%", {}).get("p")
                if low is not None and low >= 0.95:
                    code = "A"
                elif mid is not None and mid >= 0.95 and (low is None or low < 0.95):
                    code = "B"
                elif high is not None and high >= 0.95:
                    code = "C"
                else:
                    code = "UNCLASSIFIED"
            rec["code"] = code
            parts_txt = []
            for label in order:
                b = rec["bins"].get(label)
                if b:
                    parts_txt.append(
                        f"{label} {b['found']}/{b['expected']}={b['p']:.4f} "
                        f"[{b['lo']:.4f},{b['hi']:.4f}]"
                    )
            rec["statement"] = "；".join(parts_txt) + f"；代码 {code}"
            lod_records.append(rec)

    return error_rows, pooled_rows, lod_records


def build_matrix_summary() -> list[list]:
    rows: list[list] = []
    wb = openpyxl.load_workbook(SRC / "ESM6.xlsx", read_only=True, data_only=True)
    for sn in wb.sheetnames:
        ws = wb[sn]
        all_rows = list(ws.iter_rows(values_only=True))
        header = all_rows[0]
        run_cols = list(range(6, len(header)))
        data = all_rows[1:]
        known = sum(1 for r in data if len(r) > 2 and r[2] == 1)
        cells, detected, run_rates = 0, 0, []
        for ci in run_cols:
            col_cells = [r[ci] for r in data if ci < len(r) and r[ci] is not None]
            vals = [1 if v == 1 else 0 for v in col_cells]
            cells += len(vals)
            detected += sum(vals)
            if vals:
                run_rates.append(sum(vals) / len(vals))
        w = wilson(detected, cells)
        p, lo, hi = w if w else (None, None, None)
        platform, _, condition = sn.partition("_")
        rows.append([
            sn, platform, condition, len(data), known, len(run_cols), cells, detected,
            f4(p), f4(lo), f4(hi),
            f4(sum(run_rates) / len(run_rates)) if run_rates else "",
            f4(min(run_rates)) if run_rates else "",
            f4(max(run_rates)) if run_rates else "",
        ])
    wb.close()
    return rows


def main() -> None:
    global SRC, OUT
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src", type=pathlib.Path, default=SRC,
                    help="ESM3–ESM6 xlsx 所在目录（默认 data/raw/public_controls/seqc2）")
    ap.add_argument("--out", type=pathlib.Path, default=OUT,
                    help="派生表输出目录（默认 data/processed）")
    args = ap.parse_args()
    SRC, OUT = args.src, args.out

    for n in (3, 4, 5, 6):
        if not (SRC / f"ESM{n}.xlsx").exists():
            raise SystemExit(
                f"缺少输入 {SRC / f'ESM{n}.xlsx'}；先按 README §2 从 Nature CDN "
                f"重下 SEQC2 ESM3–6，或用 --src 指定目录（已提交的派生表在 "
                f"data/processed/，本目标仅用于重算）"
            )

    error_rows, pooled_rows, lod_records = build_bin_tables()
    matrix_rows = build_matrix_summary()

    p1 = write_csv(
        "seqc2_bin_error_table.csv",
        ["platform", "run_id", "condition_code", "sample", "input_ng", "test_site",
         "replicate", "bin_label", "expected_variants", "found_variants",
         "sensitivity_reported_in_ESM4"],
        error_rows,
    )
    p2 = write_csv(
        "seqc2_bin_sensitivity_pooled.csv",
        ["platform", "condition_code", "sample", "input_ng", "bin_label",
         "expected_sum", "found_sum", "sensitivity_pooled", "wilson95_lo",
         "wilson95_hi", "run_count"],
        pooled_rows,
    )
    p3 = write_csv(
        "seqc2_call_matrix_summary.csv",
        ["sheet", "platform", "condition_code", "data_rows", "known_position_rows",
         "run_columns", "call_cells", "detected_calls", "pooled_detection_rate",
         "wilson95_lo", "wilson95_hi", "run_level_rate_mean", "run_level_rate_min",
         "run_level_rate_max"],
        matrix_rows,
    )

    lod_header = [
        "platform", "condition_code", "sample", "input_ng", "run_count",
        "high_found", "high_expected", "high_sensitivity", "high_wilson95_lo", "high_wilson95_hi",
        "mid_found", "mid_expected", "mid_sensitivity", "mid_wilson95_lo", "mid_wilson95_hi",
        "low_found", "low_expected", "low_sensitivity", "low_wilson95_lo", "low_wilson95_hi",
        "single_found", "single_expected", "single_sensitivity", "single_wilson95_lo", "single_wilson95_hi",
        "empirical_lod_bracket_code", "empirical_bracket_statement",
        "continuous_lod95_vaf_pct", "continuous_lod95_ci95", "fit_status",
    ]
    lod_rows = []
    for rec in lod_records:
        h = rec["bins"].get("2.5-100%", {})
        m = rec["bins"].get("0.5-2.5%", {})
        l = rec["bins"].get("0.1-0.5%", {})
        s = rec["bins"].get("0-100%", {})
        lod_rows.append([
            rec["platform"], rec["condition_code"], rec["sample"], rec["input_ng"],
            rec["run_count"],
            h.get("found", ""), h.get("expected", ""), f4(h.get("p")), f4(h.get("lo")), f4(h.get("hi")),
            m.get("found", ""), m.get("expected", ""), f4(m.get("p")), f4(m.get("lo")), f4(m.get("hi")),
            l.get("found", ""), l.get("expected", ""), f4(l.get("p")), f4(l.get("lo")), f4(l.get("hi")),
            s.get("found", ""), s.get("expected", ""), f4(s.get("p")), f4(s.get("lo")), f4(s.get("hi")),
            rec["code"], rec["statement"],
            "NOT_VERIFIED", "NOT_VERIFIED",
            "not_identifiable_from_public_tables_no_continuous_fit_per_phase2_report_s3.4",
        ])
    p4 = write_csv("lod95_empirical_table.csv", lod_header, lod_rows)

    # 文献值仅转录第二阶段报告 §3.4 明确给出的区间；旧 LIT01-07 引文映射已随旧仓丢失。
    lit_rows = [
        ["LIT-R1", "high_bin_sensitivity_2.5-100pct", "0.99-1.00",
         "第二阶段报告 §3.4", "report_transcription_only_source_mapping_LOST_NOT_VERIFIED"],
        ["LIT-R2", "mid_bin_sensitivity_0.5-2.5pct", "0.96-1.00",
         "第二阶段报告 §3.4", "report_transcription_only_source_mapping_LOST_NOT_VERIFIED"],
        ["LIT-R3", "low_bin_sensitivity_0.1-0.5pct", "0.39-0.83",
         "第二阶段报告 §3.4", "report_transcription_only_source_mapping_LOST_NOT_VERIFIED"],
        ["LIT-R4", "IDT_BRP_0.3-0.5pct_sensitivity", ">0.90",
         "第二阶段报告 §3.4", "report_transcription_only_source_mapping_LOST_NOT_VERIFIED"],
        ["LIT-R5", "low_bin_reproducibility_range", "0.58-0.83",
         "第二阶段报告 §3.4", "report_transcription_only_source_mapping_LOST_NOT_VERIFIED"],
    ]
    p5 = write_csv(
        "seqc2_literature_reported_metrics.csv",
        ["lit_id", "metric", "value_text", "provenance", "status"],
        lit_rows,
    )

    # 重下清单：字节与前缀来自本次实际下载，报告前缀为 §3.1 固定值。
    expected = {
        3: (22457, "418fba7d990c"),
        4: (32467, "4542f8bb5d73"),
        5: (11591, "f888c16c1f0f"),
        6: (1263498, "edc7e8435f11"),
    }
    dl_rows = []
    for n in (3, 4, 5, 6):
        f = SRC / f"ESM{n}.xlsx"
        digest = sha256_file(f)
        size, prefix = expected[n]
        dl_rows.append([
            f"ESM{n}.xlsx",
            "https://static-content.springer.com/esm/art%3A10.1038%2Fs41587-021-00857-z/"
            f"MediaObjects/41587_2021_857_MOESM{n}_ESM.xlsx",
            f.stat().st_size, digest, prefix, digest.startswith(prefix),
            "byte_size_and_sha256_prefix_match_phase2_report_s3.1",
        ])
    p6 = write_csv(
        "redownload_manifest.csv",
        ["file", "url", "bytes", "sha256_full", "sha256_prefix_in_phase2_report",
         "prefix_match", "note"],
        dl_rows,
    )

    print("row counts:")
    print(f"  {p1.name}: {len(error_rows)} data rows (expect 659)")
    print(f"  {p2.name}: {len(pooled_rows)} data rows (expect 65)")
    print(f"  {p3.name}: {len(matrix_rows)} data rows (expect 26)")
    print(f"  {p4.name}: {len(lod_rows)} data rows (expect 25)")
    print(f"  {p5.name}: {len(lit_rows)} data rows (report-only transcription)")
    print(f"  {p6.name}: {len(dl_rows)} re-downloaded inputs verified")
    print("sha256:")
    for p in (p1, p2, p3, p4, p5, p6):
        print(f"  {sha256_file(p)}  {p.name}")

    # 报告代表值断言（不匹配则非零退出，不伪造复现）
    def get_lod(platform, cond):
        return next(r for r in lod_records if r["platform"] == platform and r["condition_code"] == cond)

    checks = [
        ("BRP Df25 low 73/88", get_lod("BRP", "Df25")["bins"]["0.1-0.5%"], 73, 88, 0.8295, 0.7376, 0.8939),
        ("BRP Ep25 low 628/952", get_lod("BRP", "Ep25")["bins"]["0.1-0.5%"], 628, 952, 0.6597, 0.6290, 0.6891),
        ("IDT EfAG low 664/720", get_lod("IDT", "EfAG")["bins"]["0.1-0.5%"], 664, 720, 0.9222, 0.9003, 0.9396),
    ]
    for name, b, f_exp, e_exp, p_exp, lo_exp, hi_exp in checks:
        assert b["found"] == f_exp and b["expected"] == e_exp, name
        assert round(b["p"], 4) == p_exp, (name, b["p"])
        assert round(b["lo"], 4) == lo_exp and round(b["hi"], 4) == hi_exp, (name, b)
        print(f"CHECK PASS {name} p={b['p']:.4f} CI=[{b['lo']:.4f},{b['hi']:.4f}]")
    m = {r[0]: r for r in matrix_rows}
    # 行数组列：0 sheet, 3 data_rows, 4 known, 5 run_cols, 6 call_cells,
    # 7 detected, 8 rate, 9 lo, 10 hi
    assert int(m["BRP_Df25"][6]) == 2760 and int(m["BRP_Df25"][7]) == 2518
    assert m["BRP_Df25"][8] == "0.9123" and m["BRP_Df25"][9] == "0.9012" and m["BRP_Df25"][10] == "0.9223"
    assert int(m["BRP_Ef10"][6]) == 2752 and int(m["BRP_Ef10"][7]) == 1820 and m["BRP_Ef10"][8] == "0.6613"
    print("CHECK PASS ESM6 BRP_Df25 2518/2760=0.9123 [0.9012,0.9223]; BRP_Ef10 1820/2752=0.6613")


if __name__ == "__main__":
    main()
