# figures/ — 论文图 1–5（由仓内归档结果生成）

全部图都由**已提交的 CSV/JSON** 生成，不重跑实验、不改任何输入文件。
生成脚本：[make_figures.py](make_figures.py)。输出 PNG（300 dpi）与 PDF。

```bash
make figures                 # 等价：.venv/bin/python figures/make_figures.py
make figures PY=python3      # 用系统解释器（需已装 requirements.lock）
```

## 图号 → 源文件 → 输出

| 图号 | 内容 | 源 CSV/JSON | 输出文件 |
|---|---|---|---|
| 图 1 | 三场景 FIM 奇异值（对数轴）与条件数，S2 第三奇异值 8.15e-10 | `results/phase3/identifiability/fim_svd.csv` | `fig1_fim_singular_values.{png,pdf}` |
| 图 2 | S2 剖面似然：固定 (f̂_R, Q̂) 后 25 点 k 网格上 ΔNLL 恒为 0 | `results/phase3/identifiability/replicates/S2_profile_ridge.csv` | `fig2_s2_profile_ridge.{png,pdf}` |
| 图 3 | n=200 合成恢复：S2 全参数偏差 >180% vs S1/S3 正对照全门通过 | `results/phase3/identifiability/scenario_summary.csv` | `fig3_scenario_recovery.{png,pdf}` |
| 图 4 | Q=(r_S+r_R)/k 的 CI 宽度比与覆盖率随浓度噪声（σ_log 0.15/0.30/0.50） | `results/phase3/identifiability/scenario_summary.csv` | `fig4_q_width_coverage.{png,pdf}` |
| 图 5 | SEQC2 各平台 VAF 分档合并灵敏度 + Wilson 95% CI（条件 Df25） | `data/processed/seqc2_bin_sensitivity_pooled.csv` | `fig5_seqc2_bin_sensitivity.{png,pdf}` |

## 口径与注意事项

- 图中数字与论文正文一致，均由 `generate_paper.py` 逐项复核（`make paper` 输出
  `build/paper_verify_manifest.json`）。
- 字体：中文依赖系统 Noto CJK（Debian `fonts-noto-cjk`）。缺字体时 matplotlib 会回退
  DejaVu Sans，中文显示为方框；图形结构不变。
- 图 5 只画 `condition_code == Df25`（与论文表 4 同口径），TFS 在该条件下没有三档数据，
  因此不出现。
- 本目录的 PNG/PDF 是**生成产物**，重跑 `make figures` 应得到相同图像；
  若源 CSV 变更，请同时更新本表与论文 MANIFEST。
