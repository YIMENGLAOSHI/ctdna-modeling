# DATA_POLICY — 公开仓数据边界

本仓（`yimeng2026/ctdna-modeling`）是**公开**仓。本文件规定什么可以入库、什么必须留在
本地（gitignored）目录，以及出现违规时的处理方式。所有脚本与提交都按此执行。

## 1. 可以入库的内容

- 方法与流水线代码、Stan 模型、配置与门限（含预注册 gate）。
- 公开参考品的派生表：SEQC2 ESM4/ESM6 的分档灵敏度、Wilson 区间、调用矩阵摘要等。
- **合成**数据与其逐 replicate 结果（必须带 `synthetic: true` 或 `S*` 场景名标注）。
- 聚合统计与判定：中位估计、相对偏差、覆盖率、CI 宽度比、FIM 奇异值/秩/条件数、
  Rhat/ESS/发散计数、`P` 值等。
- 报告、登记册、证据台账、SHA-256 清单。

## 2. 禁止入库的内容

- 患者级数据：逐变异/逐观测的 `alt`、`depth`、`VAF`、`tf`、采样日（`day`）、`pat`/`var_idx` 等。
- 原始测序读数（FASTQ/BAM/CRAM/VCF）与任何可直接或间接标识个体的字段。
- 受访问控制的数据本体（dbGaP / EGA / TRACERx）；本仓只允许其**申请文书与可行性评估**。
- 本机绝对路径、内部共享盘路径、访问令牌与凭据。

## 3. 真实数据演示的特别规定（`real_data_fit.json`）

真实数据演示的输入（4 行逐变异计数）只允许放在：

```
data/raw/attachments/M1/derived/real_data_rows.json   # gitignored
```

仓库内只保留该演示的**聚合结论**，即 `results/phase3/identifiability/real_data_fit.json`
中的以下量：

- 隐含克隆比例 `fR_implied`；
- 恒定 `f_R` 下的期望 alt（`expected_alt_under_constant_fR`）与实测上界
  （`observed_alt_upper_bound`，以「≤N」形式报告）；
- 二项尾部概率 `P_observed_or_less_alt`；
- 降维拟合的 `fR_hat` / `Q_hat` 及其 log 尺度标准误、Hessian 条件数；
- 单位与结论边界（`NOT_VERIFIED` 状态、适用域）。

不得写入：逐行 `alt`/`depth`/`VAF`/`tf`、采样日、变异名称与患者的对应表。
`--real-data auto`（默认）在缺输入时跳过该演示并保留既有聚合文件，不报错、不覆盖。

## 4. 本地（不入库）目录

| 路径 | 内容 | 状态 |
|---|---|---|
| `data/raw/` | 三份原始附件解压产物、SEQC2 ESM 原件、派生输入 | `.gitignore` 排除 |
| `external/` | 18 个上游仓浅克隆 | `.gitignore` 排除 |
| `build/` | `make` 的临时输出（如 `build/phase3/`、`build/reports/`） | `.gitignore` 排除 |

原始附件通过 `methods/extract_attachments.py --attachments-dir <目录>`
（或环境变量 `CTDNA_ATTACHMENTS_DIR`）读取；附件不在公开仓内。

## 5. 检查方法

```bash
# 逐变异计数关键字（应只命中代码注释、合成数据与政策文本）
grep -rn -E '"(alt|alt_reads|depth)"|VAF' --include='*.json' --include='*.csv' results/ data/
# 政策自检（含已提交聚合文件的字段白名单、D3 输入脱敏标记）
make check
```

判据：任何**非合成**的 `alt`/`depth`/`VAF` 逐观测值出现在 `results/`、`data/`、
`docs/` 的入库文件中，即视为违规。

## 6. 2026-12-17 脱敏记录

| 文件 | 处理 | 保留内容 |
|---|---|---|
| `results/phase3/identifiability/real_data_fit.json` | 重建为聚合值 | f_R≈0.30、期望 240、实测 ≤2、P≈9.6e-102、降维 MLE 汇总量 |
| `results/phase3/stan/D3_minimal_data.json` | 原地脱敏（值置为结构元数据） | `N_obs/N_pat/N_var/N_lcens` 与字段清单 |
| `methods/phase3/identifiability_experiment.py` | 逐行计数移出代码，改从 gitignored 输入读取 | 聚合计算逻辑不变 |
| `repro/stan_diagnosis/scripts/run_stan_diagnosis.py` | D3 输入改从 `--d3-data` 读取，缺失即跳过 | D1/D2/D4/D5 逻辑不变 |
| `docs/reports/ctDNA_第三阶段报告_2026-12-17.{html,txt}` | §3.5 逐观测计数改为聚合表述 | 240 / ≤2 / P / f_R 结论不变 |

结论与数字未改：本次只移除可反推到单例患者的逐观测计数与采样日结构。

## 7. 历史与修订

本仓**不改写 git 历史**：旧提交中仍可能包含上述字段，历史清理另行评估与执行。
如需引用历史版本中的数值，请走内部归档，不要在公开 PR/issue 中粘贴。
发现新的患者级数据入库时：先在本分支内脱敏并补一条第 6 节记录，同时登记到
`docs/NOT_VERIFIED_REGISTER.md` 的对应条目，再提交。
