#!/usr/bin/env python3
"""覆盖门限判据复算（v4 §3.2）

唯一判据（预先声明）：Wilson 95% CI 与 0.95 相交 → 视为与预注册门限 [0.85, 0.95] 一致。

输入：p_hat = 0.955（n = 200 replicate 中 191 次的 95% CI 覆盖真值）
公式：
    W_L = (p + z^2/(2n) - z*sqrt(p(1-p)/n + z^2/(4n^2))) / (1 + z^2/n)
    W_U = (p + z^2/(2n) + z*sqrt(p(1-p)/n + z^2/(4n^2))) / (1 + z^2/n)

用法：python3 scripts/coverage_wilson_check.py
"""
from __future__ import annotations

import math


def wilson_interval(p_hat: float, n: int, z: float = 1.96) -> tuple[float, float]:
    denom = 1 + z * z / n
    center = p_hat + z * z / (2 * n)
    spread = z * math.sqrt(p_hat * (1 - p_hat) / n + z * z / (4 * n * n))
    return (center - spread) / denom, (center + spread) / denom


p_hat = 0.955    # 191/200
n = 200
gate_hi = 0.95   # 预注册门限上界 [0.85, 0.95]

lo, hi = wilson_interval(p_hat, n)
contains_095 = lo <= gate_hi <= hi

print(f"p_hat = {p_hat}", f"n = {n}")
print(f"Wilson 95% CI = [{lo:.3f}, {hi:.3f}]")
print(f"contains_0.95 = {contains_095}")
print(f"verdict = {'一致（Wilson 区间与 0.95 相交）' if contains_095 else '不一致'}")
