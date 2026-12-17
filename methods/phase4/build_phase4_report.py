#!/usr/bin/env python3
"""Build the Phase 4 compact-rerun HTML/TXT report from frozen CSV/JSON outputs.

The generator is read-only with respect to simulation outputs.  Every numeric
result in the report must come from run_manifest.json or one of the aggregate
CSV files produced by methods/run_sbc_validation.py.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import html
import json
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
PHASE_DIR = REPO_ROOT / "results" / "phase4" / "sbc_compact"
REPORT_STEM = "ctDNA_第四阶段报告_2026-12-17"
# 共享盘是可选外部备份，不写死在报告里；由 --shared-dir 传入。
SHARED_DIR_NOTE = "未配置（本仓默认不写仓外路径；如需外部备份请用 --shared-dir 指定）"


def read_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256_file(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fnum(x: Any, digits: int = 3, default: str = "NA") -> str:
    if x is None or x == "" or x == "None":
        return default
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    if v != v:  # NaN
        return default
    if abs(v) >= 10000:
        return f"{v:.0f}"
    return f"{v:.{digits}f}"


def fpct(x: Any, digits: int = 1) -> str:
    if x is None or x == "" or x == "None":
        return "NA"
    try:
        return f"{100.0 * float(x):.{digits}f}%"
    except (TypeError, ValueError):
        return str(x)


def table(rows: list[dict[str, str]], columns: list[tuple[str, str]],
          max_rows: int | None = None) -> str:
    if not rows:
        return "<p class='missing'>缺失：对应聚合 CSV 不存在或无记录。</p>"
    use = rows if max_rows is None else rows[:max_rows]
    head = "".join(f"<th>{html.escape(label)}</th>" for _, label in columns)
    body = []
    for r in use:
        tds = []
        for key, _ in columns:
            val = r.get(key, "")
            cls = ""
            if key in {"coverage", "coverage_wilson_lo", "coverage_wilson_hi",
                      "median_shrinkage", "quality_pass_frac", "bad_diagnostic_frac",
                      "ridge_strong_pair_frac", "delta_coverage", "delta_shrinkage"}:
                shown = fpct(val)
            elif key in {"median_abs_zbias", "max_core_rhat", "median_core_rhat",
                         "min_core_ess_bulk", "median_core_ess_bulk", "rhat",
                         "ess_bulk", "pearson", "spearman", "abs_pearson"}:
                shown = fnum(val, 3)
            else:
                shown = val if val not in (None, "None") else "NA"
            if key == "three_state_verdict":
                cls = " class='state'"
            tds.append(f"<td{cls}>{html.escape(str(shown))}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    more = ""
    if max_rows is not None and len(rows) > max_rows:
        more = f"<p class='note'>仅显示前 {max_rows} 行，完整数据见 CSV。</p>"
    return (
        "<div class='table-wrap'><table><thead><tr>" + head + "</tr></thead>"
        "<tbody>" + "".join(body) + "</tbody></table></div>" + more
    )


def text_table(rows: list[dict[str, str]], columns: list[tuple[str, str]],
               max_rows: int | None = None) -> str:
    if not rows:
        return "  [缺失：对应聚合 CSV 不存在或无记录]\n"
    use = rows if max_rows is None else rows[:max_rows]
    keys = [k for k, _ in columns]
    labels = [lab for _, lab in columns]
    data = [[str(r.get(k, "")) for k in keys] for r in use]
    widths = [len(x) for x in labels]
    for row in data:
        for i, v in enumerate(row):
            widths[i] = max(widths[i], min(len(v), 48))
    line = "  ".join(lab.ljust(widths[i]) for i, lab in enumerate(labels))
    sep = "  ".join("-" * widths[i] for i in range(len(keys)))
    out = [line, sep]
    for row in data:
        clipped = [v if len(v) <= 48 else v[:45] + "..." for v in row]
        out.append("  ".join(clipped[i].ljust(widths[i]) for i in range(len(keys))))
    if max_rows is not None and len(rows) > max_rows:
        out.append(f"... 仅显示前 {max_rows} 行，完整数据见 CSV")
    return "\n".join(out) + "\n"


def load_all() -> dict[str, Any]:
    names = [
        "grid_verdict", "target_verdict", "cell_diagnostics_summary",
        "correlations", "phase_transition_long", "phase_transition_events",
        "rank_histograms", "replicates_flat", "replicate_diagnostics",
        "shards_manifest",
    ]
    data = {name: read_csv(PHASE_DIR / f"{name}.csv") for name in names}
    data["manifest"] = read_json(PHASE_DIR / "run_manifest.json")
    data["config"] = read_json(PHASE_DIR / "run_config.json")
    error_shards = []
    for p in sorted((PHASE_DIR / "replicates").rglob("rep_*.json")) if (PHASE_DIR / "replicates").exists() else []:
        obj = read_json(p)
        if obj and obj.get("status") != "ok":
            error_shards.append({
                "job_key": obj.get("job", {}).get("job_key"),
                "status": obj.get("status"),
                "error": obj.get("error"),
            })
    data["error_shards"] = error_shards
    idx_path = PHASE_DIR / "error_console" / "INDEX.csv"
    data["error_console_index"] = read_csv(idx_path) if idx_path.exists() else []
    return data


def corr_summary_rows(data: dict[str, Any], top_n: int = 6) -> list[dict[str, str]]:
    """Median signed/absolute Pearson and strong-ridge fraction per batch×pair.

    The raw correlations.csv is one row per rep×pair; this compresses it to the
    strongest pairs in each cell so the joint-posterior audit is readable.
    Strong ridge threshold matches the frozen gate: |Pearson| >= 0.95.
    """
    groups: dict[tuple[str, str, str, str], list[dict[str, str]]] = {}
    for r in data.get("correlations", []):
        key = (r.get("batch_idx", ""), r.get("batch", ""), r.get("x", ""), r.get("y", ""))
        groups.setdefault(key, []).append(r)
    by_batch: dict[tuple[str, str], list[dict[str, str]]] = collections.defaultdict(list)
    for (bi, batch, x, y), rs in groups.items():
        vals = [float(r["pearson"]) for r in rs if r.get("pearson") not in (None, "", "NA")]
        if not vals:
            continue
        abs_vals = [abs(v) for v in vals]
        row = {
            "batch_idx": bi,
            "batch": batch,
            "x": x,
            "y": y,
            "n": str(len(vals)),
            "median_pearson": fnum(statistics.median(vals), 3),
            "median_abs_pearson": fnum(statistics.median(abs_vals), 3),
            "strong_frac_ge_0.95": fnum(sum(a >= 0.95 for a in abs_vals) / len(abs_vals), 3),
        }
        by_batch[(bi, batch)].append(row)
    out: list[dict[str, str]] = []
    for key, rows in by_batch.items():
        rows.sort(key=lambda r: float(r["median_abs_pearson"]), reverse=True)
        out.extend(rows[:top_n])
    return out


def error_category_rows(data: dict[str, Any]) -> list[dict[str, str]]:
    """Group retained error shards by batch and CmdStan retcode pattern."""
    per: dict[str, dict[str, str]] = collections.OrderedDict()
    for e in data.get("error_shards", []):
        key = e.get("job_key") or ""
        batch = key.split("/", 1)[0] if "/" in key else key
        m = re.search(r"retcodes=\[([0-9, ]+)\]", e.get("error") or "")
        codes = m.group(1).replace(" ", "") if m else "unknown"
        d = per.setdefault(batch, {
            "batch": batch, "error": "0", "both_chains_rc1": "0",
            "single_chain_rc1": "0", "other_or_unknown": "0",
        })
        d["error"] = str(int(d["error"]) + 1)
        if codes == "1,1":
            d["both_chains_rc1"] = str(int(d["both_chains_rc1"]) + 1)
        elif codes in ("1,0", "0,1"):
            d["single_chain_rc1"] = str(int(d["single_chain_rc1"]) + 1)
        else:
            d["other_or_unknown"] = str(int(d["other_or_unknown"]) + 1)
    return list(per.values())


def error_console_init_count(data: dict[str, Any]) -> int:
    return sum(
        1 for r in data.get("error_console_index", [])
        if str(r.get("init_failure_marker_in_console", "")).lower() == "true"
    )


def kpi_cards(data: dict[str, Any]) -> list[tuple[str, str]]:
    m = data.get("manifest") or {}
    c = m.get("counts", {}) if m else {}
    grid = data.get("grid_verdict", [])
    states: dict[str, int] = {}
    for r in grid:
        states[r.get("three_state_verdict", "NA")] = states.get(r.get("three_state_verdict", "NA"), 0) + 1
    diag_fail = sum(r.get("diagnostic_gate_pass") == "False" for r in data.get("cell_diagnostics_summary", []))
    return [
        ("正式拟合 job", f"{c.get('expected', 'NA')}"),
        ("JSON 落盘", f"{c.get('json', 'NA')}"),
        ("ok / error", f"{c.get('ok', 'NA')} / {c.get('error', 'NA')}"),
        ("剩余", f"{c.get('remaining', 'NA')}"),
        ("三态单元数", "；".join(f"{k}={v}" for k, v in sorted(states.items())) or "NA"),
        ("诊断门失败单元", str(diag_fail)),
        ("异常分片", str(len(data.get("error_shards", [])))),
    ]


def build_html(data: dict[str, Any]) -> str:
    m = data.get("manifest") or {}
    cfg = data.get("config") or {}
    cards = "".join(
        f"<section class='card'><div class='k'>{html.escape(k)}</div>"
        f"<div class='v'>{html.escape(v)}</div></section>"
        for k, v in kpi_cards(data)
    )
    sampling = (m.get("sampling") or cfg.get("sampling") or {})
    grid_cols = [
        ("batch", "批次"), ("model", "模型"), ("density", "密度"), ("depth", "深度"),
        ("prior_strength", "先验强度"), ("ok", "ok"), ("error", "error"),
        ("bad_diagnostic_frac", "坏诊断比例"), ("diagnostic_gate_pass", "诊断门"),
        ("three_state_verdict", "三态判定"), ("ratio_targets_ok", "比值目标通过"),
        ("ridge_strong_pair_frac", "强脊比例"), ("ridge_median_abs_product_corr", "|corr| β×TF_R"),
    ]
    diag_cols = [
        ("batch", "批次"), ("jobs_expected", "预期"), ("ok", "ok"), ("error", "error"),
        ("bad_diagnostic_reps", "坏诊断 rep"), ("bad_diagnostic_frac", "比例"),
        ("divergent_reps", "发散 rep"), ("treedepth_hit_reps", "触顶 rep"),
        ("total_divergent", "发散总数"), ("median_core_rhat", "中位核心 Rhat"),
        ("max_core_rhat", "最大核心 Rhat"), ("min_core_ess_bulk", "最小核心 ESS"),
    ]
    target_cols = [
        ("batch", "批次"), ("model", "模型"), ("target", "目标"), ("n", "n"),
        ("coverage", "覆盖率"), ("coverage_wilson_lo", "Wilson低"),
        ("coverage_wilson_hi", "Wilson高"), ("median_shrinkage", "中位收缩"),
        ("median_abs_zbias", "中位|z偏差|"), ("rhat_pass_frac", "Rhat通过率"),
        ("ess_pass_frac", "ESS通过率"), ("quality_pass_frac", "质量通过率"),
        ("rank_mean", "秩均值"), ("rank_decile_chi2", "十分位χ²"), ("verdict", "判定"),
    ]
    corr_cols = [
        ("batch", "批次"), ("rep", "rep"), ("x", "变量1"), ("y", "变量2"),
        ("pearson", "Pearson"), ("spearman", "Spearman"),
    ]
    event_cols = [
        ("event", "相变"), ("target", "目标"), ("left_batch", "左单元"),
        ("right_batch", "右单元"), ("coverage_left", "覆盖左"),
        ("coverage_right", "覆盖右"), ("delta_coverage", "Δ覆盖"),
        ("shrink_left", "收缩左"), ("shrink_right", "收缩右"),
        ("delta_shrinkage", "Δ收缩"), ("state_transition", "判定迁移"),
    ]
    error_cols = [("job_key", "job"), ("status", "状态"), ("error", "错误")]
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    code_hashes = m.get("code_hashes") or cfg.get("code_hashes") or {}
    corr_summary = corr_summary_rows(data)
    corr_summary_cols = [
        ("batch", "批次"), ("x", "变量1"), ("y", "变量2"), ("n", "n"),
        ("median_pearson", "中位 Pearson"), ("median_abs_pearson", "中位 |Pearson|"),
        ("strong_frac_ge_0.95", "强脊比例(|r|≥.95)"),
    ]
    err_cats = error_category_rows(data)
    err_cat_cols = [
        ("batch", "批次前缀"), ("error", "error 数"),
        ("both_chains_rc1", "双链 rc=1"), ("single_chain_rc1", "单链 rc=1"),
        ("other_or_unknown", "其他/未知"),
    ]
    n_init_console = error_console_init_count(data)
    corr_n_rows = len(data.get("correlations", []))
    ridge_row = next((r for r in data.get("grid_verdict", [])
                       if r.get("batch_idx") == "4"), {})
    ridge_med = ridge_row.get("ridge_median_abs_product_corr", "NA")
    ridge_strong = ridge_row.get("ridge_strong_pair_frac", "NA")
    ridge_bad = ridge_row.get("bad_diagnostic_frac", "NA")
    console_dir = PHASE_DIR / "error_console"
    n_console_files = len(list(console_dir.glob("*stdout.txt"))) if console_dir.exists() else 0

    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ctDNA 第四阶段报告（压缩完整重跑，2026-12-17）</title>
<style>
:root {{ color-scheme: light; }}
body {{ font-family: -apple-system, "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; margin: 0; background:#f6f7f9; color:#17202a; line-height:1.62; }}
main {{ max-width: 1180px; margin: 0 auto; padding: 34px 28px 70px; }}
h1 {{ font-size: 28px; margin: 0 0 8px; }} h2 {{ margin-top: 38px; border-left: 5px solid #2f6f9f; padding-left: 11px; }}
h3 {{ margin-top: 26px; }} .meta {{ color:#5b6773; font-size: 13px; }}
.cards {{ display:grid; grid-template-columns: repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin:22px 0; }}
.card {{ background:white; border:1px solid #dce2e8; border-radius:10px; padding:14px 16px; }}
.card .k {{ color:#5b6773; font-size:12px; }} .card .v {{ font-weight:700; font-size:18px; margin-top:4px; }}
.table-wrap {{ overflow-x:auto; background:white; border:1px solid #dce2e8; border-radius:10px; margin:12px 0 20px; }}
table {{ border-collapse:collapse; width:100%; font-size:13px; }} th,td {{ padding:7px 9px; border-bottom:1px solid #e8edf2; text-align:left; vertical-align:top; }}
th {{ background:#eef3f7; position:sticky; top:0; }} tr:last-child td {{ border-bottom:0; }}
.state {{ font-weight:700; }} .note,.missing {{ color:#697783; font-size:13px; }}
.callout {{ border:1px solid #d7b56d; background:#fff8e8; border-radius:10px; padding:13px 16px; margin:16px 0; }}
.danger {{ border-color:#d29494; background:#fff0f0; }}
code,pre {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
pre {{ background:#101820; color:#e8eef4; padding:14px; border-radius:10px; overflow-x:auto; font-size:12.5px; }}
ul {{ padding-left: 22px; }} .small {{ font-size:12.5px; color:#5b6773; }}
</style></head><body><main>
<h1>ctDNA 第四阶段报告：可辨识性 SBC 压缩网格（新完整重跑）</h1>
<div class="meta">报告文件日期：2026-12-17；生成时间：{html.escape(now)}；运行 ID：<code>{html.escape(str(m.get('run_id', cfg.get('run_id', 'MISSING'))))}</code></div>
<div class="callout danger"><b>运行性质：</b>本次是按用户 2026-12-17 新指令执行的<b>新的压缩网格完整重跑</b>，不是丢失的旧 480-replicate 工作区的断点续跑。旧沙箱中的 188 JSON/182 CSV 未能在重置后的文件系统、共享盘或附件中恢复；本报告不把新 180 网格与旧分片合并计数。</div>
<div class="cards">{cards}</div>

<h2>1. 冻结设计、网格与精度取舍</h2>
<p>正式网格总量为 <b>180 次 CmdStan <code>sample</code> 调用</b>：4 个密度×深度主单元×30、1 个脊探针单元×30、1 个 <code>prior_strength=1000</code> 敏感性单元×30。每个主单元为 12 个位点、固定前 4 个 R 克隆位点的受控合成设计。</p>
<ul>
<li>密度：dense <code>[0,2,4,8]h</code> 与 sparse <code>[0,336,672,1008]h</code>（0/14/28/42 天）。</li>
<li>深度：500 与 3000；对应左删失阈值 k=2 与 k=5，删失上界逐观测写入 <code>censor_upper[j,t]</code>。</li>
<li>采样：chains={sampling.get('chains','NA')}，warmup={sampling.get('iter_warmup','NA')}，sampling={sampling.get('iter_sampling','NA')}，adapt_delta={sampling.get('adapt_delta','NA')}，max_treedepth={sampling.get('max_treedepth','NA')}。</li>
<li>精度取舍：用 n_rep=30 换取单轮可完成性；覆盖率的 Wilson 区间较宽，Rhat/ESS 与坏诊断比例按 rep 保留，不得通过删 rep、改种子或放宽门限掩盖失败。2 条链与每链 500 采样比旧 4×1000 配置的尾部 ESS 精度低，结论仅适用于该合成网格。</li>
<li>种子公式：<code>{html.escape(str(m.get('seed_formula', cfg.get('seed_formula', 'MISSING'))))}</code>；seed_base={m.get('seed_base', cfg.get('seed_base', 'NA'))}。</li>
</ul>
<pre>代码 SHA256
driver     {html.escape(str(code_hashes.get('driver', 'NA')))}
ratio      {html.escape(str(code_hashes.get('ratio_stan', 'NA')))}
ridge      {html.escape(str(code_hashes.get('ridge_stan', 'NA')))}
launch_git {html.escape(str(m.get('code_commit_at_launch', cfg.get('code_commit_at_launch', 'NA'))))}</pre>

<h2>2. 三态判定与单元级诊断</h2>
{table(data['grid_verdict'], grid_cols)}
<h3>2.1 采样诊断汇总</h3>
{table(data['cell_diagnostics_summary'], diag_cols)}
<p class="note">诊断门：核心 q0/d_r 目标要求 Rhat≤1.01 且 ESS_bulk≥200；单元坏诊断 rep 比例阈值 10%。全参数 ESS/Rhat 仅作参考，因为派生轨迹列可能降低全局最小值。</p>

<h2>3. 收缩率、覆盖率、秩与目标级判定</h2>
{table(data['target_verdict'], target_cols, max_rows=120)}
<p class="note">收缩率定义为 <code>1 - 后验尺度方差/先验尺度方差</code>；正值参数在 log 尺度计算，速率差在原始尺度计算。覆盖率为 95% 中央后验区间覆盖已知合成真值的 rep 比例，并给 Wilson 95% 区间。</p>

<h2>4. 联合后验相关（脊与标签交换审计）</h2>
<h3>4.1 每批次最强联合后验相关对（跨 rep 中位数，每批 Top 6）</h3>
{table(corr_summary, corr_summary_cols, max_rows=40)}
<p class="note">该表由 <code>correlations.csv</code>（{corr_n_rows} 行逐 rep×参数对）机械聚合；强脊阈值与冻结门一致 |Pearson|≥0.95。脊探针重点审计 <code>beta_RS × TF0_R</code>：冻结网格中该对的跨 rep 中位 |Pearson|=<code>{html.escape(str(ridge_med))}</code>、强脊比例=<code>{html.escape(str(ridge_strong))}</code>（以 <code>grid_verdict.csv</code> 为准），但该单元坏诊断比例=<code>{html.escape(str(ridge_bad))}</code>，相关结构同样不能支撑“乘积分量可独立估计”的结论。</p>
<h3>4.2 逐 rep 相关明细（前 80 行，完整见 correlations.csv）</h3>
{table(data['correlations'], corr_cols, max_rows=80)}

<h2>5. 密度×深度相变与先验强度敏感性</h2>
{table(data['phase_transition_events'], event_cols)}
<h3>长表</h3>
{table(data['phase_transition_long'], [
    ("batch", "批次"), ("density", "密度"), ("depth", "深度"), ("target", "目标"),
    ("coverage", "覆盖"), ("median_shrinkage", "收缩"),
    ("median_abs_zbias", "|z偏差|"), ("quality_pass_frac", "质量"), ("verdict", "判定")
], max_rows=80)}

<h2>6. 异常与失败分片</h2>
<h3>6.1 按批次与 CmdStan 返回码分类</h3>
{table(err_cats, err_cat_cols)}
<p>归档的 <code>error_console/INDEX.csv</code> 显示：<b>{n_init_console}/{len(data['error_shards'])}</b> 个 error 分片的失败链控制台含 “Initialization between (-2, 2) failed after 100 attempts” 与 “Log probability evaluates to log(0)” 标记，即默认随机初始化在深深度+逐观测删失的极端参数区域反复得到 −∞ 对数概率（B3 稀疏长轴最密集）。这是冻结代码/冻结初始化下的真实执行失败，按规则不删分片、不改种子、不选择性补跑。原始控制台文本（{n_console_files} 个 <code>*-stdout.txt</code>）随 <code>error_console/</code> 入库并同步共享盘；CmdStan 逐迭代 CSV 仍按 <code>.gitignore</code> 排除。</p>
<h3>6.2 异常分片明细（error 字段为 CmdStanPy RuntimeError 摘要）</h3>
{table(data['error_shards'], error_cols)}
<p>当前异常分片数：<b>{len(data['error_shards'])}</b>。所有 error JSON 均保留，不删除、不选择性重跑；若发生中断，只能按共享盘与本地 JSON 的逐文件 SHA 校验恢复。</p>

<h2>7. 科学修正实现锚点</h2>
<ul>
<li><code>delta_S=1</code>：比值模型直接参数化 <code>A_S0</code> 与 <code>log_q0</code>，脱落/扩增权重吸收进 <code>A_S0</code>。</li>
<li>跨时间点恒定克隆身份：每个位点先累加全部 T 个时间点的 R/S 对数似然，再执行一次 <code>log_sum_exp(log(pi)+sum(ll_R), log1m(pi)+sum(ll_S))</code>。</li>
<li>删失：Stan 使用逐观测 <code>censor_upper[j,t]</code> 调用 <code>binomial_lcdf</code>；生成器按实际观测计数 <code>Y≤k</code> 打删失标记。</li>
<li>VAF：R/S 观测概率均使用 <code>fmin(0.5, 0.5*A_clone + eps_tech[j])</code>。</li>
<li>先验强度：技术误差 Beta 参数为 <code>alpha=max(0.5,0.002*S)</code>、<code>beta=max(1,0.998*S)</code>；B5 冻结 S=1000。</li>
<li>片段组学：<code>use_frag_lik</code> 默认且在正式网格中固定为 0；未接入 PhysiCell/CompuCell3D/scverse。</li>
</ul>

<h2>8. 复现、共享盘与证据边界</h2>
<pre>git clone https://github.com/yimeng2026/ctdna-modeling.git
cd ctdna-modeling
python3 methods/phase4/selftest_phase4.py --compile
python3 methods/run_sbc_validation.py --batch-index 0 --resume
# 可选：把分片额外备份到仓外目录（默认不写任何仓外路径）
python3 methods/run_sbc_validation.py --batch-index 0 --resume --shared-dir &lt;外部备份目录&gt;
# 或顺序执行 B0..B5；每 rep 后重建 CSV。
python3 methods/phase4/build_phase4_report.py</pre>
<ul>
<li>共享底本：<code>{SHARED_DIR_NOTE}</code>。</li>
<li>证据等级：全部数据为合成 SBC，最高只能声称 <code>machine_checked</code>；不是患者、临床、外部公开对照或跨平台验证。</li>
<li>固定前 4 个 R 位点是受控设计，因此 <code>pi</code> 不满足随机克隆标签下的严格 SBC 秩校准，只能报告恢复/诊断。</li>
<li>速率单位为每小时；稀疏轴 336/672/1008 小时。<code>d_r≥0</code> 是排序/标签约束，负率差、非单调轨迹和域外机制不在本模型适用域。</li>
<li>公开对照可行性审计与上下文噪声先验构建器不属于本次压缩重跑已重建产物；在重新获得并运行对应代码前，相关公开数据许可、窗口 GC/重复序列/可映射性连接均为 NOT_VERIFIED。</li>
</ul>
<p class="small">本报告由 build_phase4_report.py 从 results/phase4/sbc_compact 的 JSON/CSV 聚合生成；若表格显示缺失，表示对应聚合尚未完成或文件在重置后不可恢复。</p>
</main></body></html>
"""


def build_text(data: dict[str, Any]) -> str:
    m = data.get("manifest") or {}
    cfg = data.get("config") or {}
    lines = [
        "ctDNA 第四阶段报告：可辨识性 SBC 压缩网格（新完整重跑，2026-12-17）",
        "=" * 88,
        "运行性质：新的压缩网格完整重跑；不是丢失旧 480-replicate 网格的断点续跑。",
        f"run_id={m.get('run_id', cfg.get('run_id', 'MISSING'))}",
        f"generated_utc={datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        "",
        "KPI",
        "-" * 88,
    ]
    for k, v in kpi_cards(data):
        lines.append(f"{k}: {v}")
    sampling = m.get("sampling") or cfg.get("sampling") or {}
    lines += [
        "", "冻结采样配置", "-" * 88,
        f"chains={sampling.get('chains')} warmup={sampling.get('iter_warmup')} "
        f"sampling={sampling.get('iter_sampling')} adapt_delta={sampling.get('adapt_delta')} "
        f"max_treedepth={sampling.get('max_treedepth')}",
        f"seed_formula={m.get('seed_formula', cfg.get('seed_formula'))}",
        "", "三态判定 grid_verdict.csv", "-" * 88,
        text_table(data["grid_verdict"], [
            ("batch", "batch"), ("model", "model"), ("density", "density"),
            ("depth", "depth"), ("prior_strength", "S"), ("ok", "ok"),
            ("error", "error"), ("bad_diagnostic_frac", "bad_frac"),
            ("diagnostic_gate_pass", "diag_pass"),
            ("three_state_verdict", "three_state"),
            ("ridge_strong_pair_frac", "ridge_strong"),
        ]),
        "采样诊断 cell_diagnostics_summary.csv", "-" * 88,
        text_table(data["cell_diagnostics_summary"], [
            ("batch", "batch"), ("ok", "ok"), ("error", "error"),
            ("bad_diagnostic_reps", "bad"), ("divergent_reps", "div_rep"),
            ("treedepth_hit_reps", "td_rep"), ("max_core_rhat", "maxRhat"),
            ("min_core_ess_bulk", "minESS"),
        ]),
        "目标级判定 target_verdict.csv", "-" * 88,
        text_table(data["target_verdict"], [
            ("batch", "batch"), ("target", "target"), ("n", "n"),
            ("coverage", "coverage"), ("coverage_wilson_lo", "lo"),
            ("coverage_wilson_hi", "hi"), ("median_shrinkage", "shrink"),
            ("median_abs_zbias", "abs_z"), ("quality_pass_frac", "qpass"),
            ("verdict", "verdict"),
        ], max_rows=120),
        "联合后验相关聚合（每批 Top6 |Pearson|；完整见 correlations.csv）", "-" * 88,
        text_table(corr_summary_rows(data), [
            ("batch", "batch"), ("x", "x"), ("y", "y"), ("n", "n"),
            ("median_pearson", "med_r"), ("median_abs_pearson", "med|r|"),
            ("strong_frac_ge_0.95", "strong>=.95"),
        ], max_rows=40),
        "相变事件 phase_transition_events.csv", "-" * 88,
        text_table(data["phase_transition_events"], [
            ("event", "event"), ("target", "target"),
            ("coverage_left", "covL"), ("coverage_right", "covR"),
            ("delta_coverage", "dCov"), ("shrink_left", "shrL"),
            ("shrink_right", "shrR"), ("delta_shrinkage", "dShr"),
            ("state_transition", "transition"),
        ]),
        "异常分片分类（retcode）", "-" * 88,
        text_table(error_category_rows(data), [
            ("batch", "batch"), ("error", "error"),
            ("both_chains_rc1", "both_rc1"),
            ("single_chain_rc1", "single_rc1"),
            ("other_or_unknown", "other"),
        ]),
        f"控制台初始化失败标记：{error_console_init_count(data)}/{len(data['error_shards'])} "
        "（error_console/INDEX.csv；默认 (-2,2) 初始化 100 次失败，log prob=-inf）。",
        "异常分片明细", "-" * 88,
        text_table(data["error_shards"], [
            ("job_key", "job_key"), ("status", "status"), ("error", "error")
        ]),
        "", "证据边界", "-" * 88,
        "全部为合成 SBC；最高 machine_checked；无患者/临床/外部验证。",
        "pi 因固定前 4 个 R 位点不做严格 SBC 秩校准；d_r>=0 为标签/排序约束。",
        "片段组学似然默认关闭；未接 PhysiCell/CompuCell3D/scverse。",
        "公开对照审计与上下文先验构建器未在本次压缩重跑中重建，相关外部许可/连接 NOT_VERIFIED。",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    global PHASE_DIR, SHARED_DIR_NOTE
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase-dir", type=Path, default=PHASE_DIR)
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / "docs" / "reports")
    parser.add_argument("--shared-dir", type=Path, default=None,
                        help="可选：报告里记录的共享备份目录（默认不记录任何仓外路径）")
    args = parser.parse_args()
    PHASE_DIR = args.phase_dir
    if args.shared_dir is not None:
        SHARED_DIR_NOTE = f"{args.shared_dir}（由 --shared-dir 指定）"
    args.out_dir.mkdir(parents=True, exist_ok=True)
    data = load_all()
    html_path = args.out_dir / f"{REPORT_STEM}.html"
    txt_path = args.out_dir / f"{REPORT_STEM}.txt"
    html_path.write_text(build_html(data), encoding="utf-8")
    txt_path.write_text(build_text(data), encoding="utf-8")
    print(json.dumps({
        "html": str(html_path), "txt": str(txt_path),
        "html_sha256": sha256_file(html_path),
        "txt_sha256": sha256_file(txt_path),
        "manifest_present": (PHASE_DIR / "run_manifest.json").exists(),
        "grid_rows": len(data["grid_verdict"]),
        "target_rows": len(data["target_verdict"]),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
