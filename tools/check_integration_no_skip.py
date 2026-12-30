#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools/check_integration_no_skip.py — 双仓集成测试**不得静默跳过**（G1 门禁）。

背景（方案 §3.2 实测核实）：`tests/test_locus_context_consumer.py` 整模块挂着

    pytestmark = pytest.mark.skipif(not (GEP/integration/ctdna_modeling/ctdna_bridge.py).is_file(), ...)

单仓本地开发这样合理；但在集成 CI 里，"上游没检出"会让 pytest 输出 `3 skipped` 并以
绿色通过——集成从未发生，门禁却是绿的。本脚本把这条负向行为变成可断言：

  1. 上游根目录缺 ctdna_bridge.py          -> 红
  2. 该文件收集到 0 条用例                 -> 红
  3. 汇总里出现任何 skipped                -> 红
  4. 既无 passed 又无 skipped（没真跑）    -> 红
  5. 集成测试本身失败 / pytest 退出码非 0  -> 红

原则：宁可红，不可绿着跳过。
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARGET = os.path.join("tests", "test_locus_context_consumer.py")
REQUIRED = os.path.join("integration", "ctdna_modeling", "ctdna_bridge.py")
COUNTS = re.compile(r"(\d+)\s+(passed|failed|errors?|skipped|xfailed|xfail)")


def run_pytest(args, env):
    r = subprocess.run([sys.executable, "-m", "pytest", TARGET] + args,
                       cwd=ROOT, capture_output=True, text=True, env=env)
    return r, (r.stdout or "") + (r.stderr or "")


def main() -> int:
    gep = os.environ.get("GENOME_EVOLUTION_ROOT") or os.path.join(
        os.path.dirname(ROOT), "genome-evolution-platform")
    problems = []
    print("[G1] 上游根目录: %s" % gep)
    if not os.path.isfile(os.path.join(gep, REQUIRED)):
        problems.append("上游缺 %s：整组测试会被 skipif 静默跳过" % REQUIRED)
        print("  !! " + problems[-1])

    env = dict(os.environ)
    env["GENOME_EVOLUTION_ROOT"] = gep

    # 收集数单独取：`-q` 运行末尾只有 "3 passed in 1.56s"，没有 "N collected"，
    # 若去解析 collected 会恒得 0，把正例误判成失败（假红）。
    proc_c, c_out = run_pytest(["--collect-only", "-q"], env)
    m = re.search(r"(\d+)\s+tests? collected", c_out)
    n_items = int(m.group(1)) if m else len(re.findall(r"::", c_out))
    print("[G1] collect-only 条目数 = %d" % n_items)

    proc, out = run_pytest(["-rs", "-q"], env)
    rc = proc.returncode
    print("[G1] pytest 退出码 = %d，输出尾部：" % rc)
    for line in out.strip().splitlines()[-5:]:
        print("      " + line[:130])

    counts = {}
    for v, k in COUNTS.findall(out):
        counts[k] = int(v)

    if n_items == 0:
        problems.append("收集用例数为 0（目标文件未收集到任何测试）")
    if counts.get("skipped"):
        problems.append("出现 %d 个 skipped——上游未就位，集成没有真正发生" % counts["skipped"])
    if not counts.get("passed") and not counts.get("skipped"):
        problems.append("既无 passed 也无 skipped：无法确认测试真的执行过")
    if counts.get("failed") or counts.get("errors") or counts.get("error"):
        problems.append("集成测试本身失败")
    if rc != 0 and not counts.get("skipped"):
        problems.append("pytest 退出码 %d" % rc)

    if problems:
        print("\n[G1] 不通过：%d 项" % len(problems))
        for p in problems:
            print("   - " + p)
        print("[G1] 结论：宁可红，不可绿着跳过。")
        return 1
    print("\n[G1] 通过：%d 条用例真实执行，0 跳过" % counts.get("passed", 0))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
