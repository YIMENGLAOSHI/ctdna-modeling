"""pandas 3 StringDtype 回归测试（第三阶段新增）。

在未打 0001 补丁的原版 ctdna_pipeline/step678.py 上，本测试确定性失败：
    TypeError: Cannot interpret '<StringDtype(na_value=...)>' as a data type
触发点是 align_time() 里的 np.issubdtype(series.dtype, np.datetime64)。

在打补丁后的版本上，本测试通过，并断言：
  - 两条显式 StringDtype 的采样日期被正确解析为 day=[0, 7]；
  - 同一条 day=1 的影像分别与 day0/day7 采样配对，gap_days={1, 6}；
  - sld_sum 原样透传为 42.0；
  - 第二段用例：sample_date 已是 datetime、imaging_date 为 StringDtype，
    覆盖补丁的第二个判定点（imaging 分支）。

运行方式见同目录 scripts/apply_and_test.sh（会把本文件复制进原件副本的
code/tests/ 后用 pytest 收集），也可手动：
    cp 本文件 <M1>/code/tests/ && cd <M1>/code && python3 -m pytest -q
"""
import sys
from pathlib import Path

import pandas as pd

# 导入路径兼容两种位置：
#  1) apply_and_test.sh 会把本文件复制到 <M1>/code/tests/，此时 parents[1]=<code>；
#  2) 直接在仓内 repro/m1_prototype/tests/ 运行时，回退到仓内 data/raw 附件原件。
_HERE = Path(__file__).resolve()
for _cand in (
    _HERE.parents[1],
    _HERE.parents[3] / "data" / "raw" / "attachments" / "M1"
    / "ctdna_cancer_project" / "code",
):
    if (_cand / "ctdna_pipeline").is_dir():
        sys.path.insert(0, str(_cand))
        break

from ctdna_pipeline.step678 import align_time  # noqa: E402


def test_string_dtype_alignment_pandas3():
    # 显式 StringDtype：不依赖 pandas 版本对 read_csv 默认推断的差异，
    # 保证在任何带 StringDtype 的 pandas（含 3.x）上都走到缺陷代码路径。
    variants = pd.DataFrame([
        {"pat_id": "P1", "sample_date": "2026-01-01", "mutation_norm": "EGFR:L858R"},
        {"pat_id": "P1", "sample_date": "2026-01-08", "mutation_norm": "EGFR:C797S"},
    ])
    variants["sample_date"] = variants["sample_date"].astype(pd.StringDtype())

    samples = pd.DataFrame([
        {"pat_id": "P1", "sample_date": "2026-01-01", "wbc_count": 6.0},
        {"pat_id": "P1", "sample_date": "2026-01-08", "wbc_count": 6.1},
    ])
    samples["sample_date"] = samples["sample_date"].astype(pd.StringDtype())

    imaging = pd.DataFrame([
        {"pat_id": "P1", "imaging_date": "2026-01-02",
         "sld_sum": 42.0, "tumor_volume": None, "recist": "SD"},
    ])
    imaging["imaging_date"] = imaging["imaging_date"].astype(pd.StringDtype())

    tx0 = {"P1": pd.Timestamp("2026-01-01")}
    v_out, s_out = align_time(variants, samples, imaging, tx0, window_days=7)

    # 采样日相对 tx0：2026-01-01 -> day0，2026-01-08 -> day7
    assert v_out["day"].tolist() == [0, 7]

    # 同一天影像（2026-01-02 = day1）与两条采样分别配对，间隔 1 与 6 天
    merged = s_out.dropna(subset=["gap_days"]).sort_values("sample_date")
    assert sorted(int(x) for x in merged["gap_days"].tolist()) == [1, 6]
    assert merged["sld_sum"].tolist() == [42.0, 42.0]

    # 第二个补丁点：variants/samples 日期已是 datetime，仅 imaging_date 是 StringDtype
    variants2 = variants.copy()
    variants2["sample_date"] = pd.to_datetime(variants2["sample_date"])
    samples2 = samples.copy()
    samples2["sample_date"] = pd.to_datetime(samples2["sample_date"])
    v2, s2 = align_time(variants2, samples2, imaging, tx0, window_days=7)
    assert v2["day"].tolist() == [0, 7]
    assert sorted(int(x) for x in s2.dropna(subset=["gap_days"])["gap_days"]) == [1, 6]
