# ctdna-modeling

> [!NOTE]
> **📌 仓库状态** · 🟢 活跃 · `Python` · 最近推送 2026-12-24 · 提交历史见 [commits](https://github.com/YIMENGLAOSHI/ctdna-modeling/commits/main) · **医学与生命科学**
> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

ctDNA 癌症建模方向的预注册、公开对照测量学表、可复现原型与证据分级仓。方法论遵循
「预注册 → 实验 → 零模型/对照 → 证据分级 → 追加式审计留痕」，证据等级沿用
`YIMENGLAOSHI/evidence-schema` 五级量表：
`generated → executed → machine_checked → numerically_reproduced → externally_validated`。

> **重建声明（2026-12-17）：本文档由阶段报告重建，原提交
> 84ff645/012474c/2b880ee 已随沙箱丢失。** 本仓是沙箱重置后在
> `/workspace/ctdna-modeling` 就地重建的**新 git 历史**；丢失提交中的可执行产物只有
> 部分已按报告口径重跑恢复，详见 [docs/RECONSTRUCTION_2026-12-17.md](docs/RECONSTRUCTION_2026-12-17.md)。

> **第三阶段更新（2026-12-17 晚）**：M1 复现补回、Stan 五阶段诊断、4 行结构可辨识性
> 合成实验（n=200）均已在本仓真实重跑并提交，结论与精确数字见
> [docs/reports/ctDNA_第三阶段报告_2026-12-17.html](docs/reports/ctDNA_第三阶段报告_2026-12-17.html)
> （[去标签 TXT](docs/reports/ctDNA_第三阶段报告_2026-12-17.txt)）。一句话：M1 原套件
> 6/6、加确定性回归 7/7；原 Stan 模型在本设计下采样无效/不可辨识（D4 用模型自身方程的
> 干净模拟仍 491/500 发散），缩减模型 v2 仅在合成黄金设计有效；真实 4 行/2 采样日结构下
> `k` 与 `rS/rR` 绝对值估不出来，仅克隆比值（和可靠浓度通道下的组合 Q）可估。

> **第四阶段更新（2026-12-17 compact 180 完整重跑）**：按审阅修正重建 SBC driver、
> 两个联合 Stan 模型、自检（109 项）、报告生成器与网格包装器，**代码先提交推送
> （`ccb63bb`）后开跑**；6 批×30 replicate=180 次采样调用全部完成（158 ok / 22 个
> Stan 默认初始化 error，原样保留未补跑）。六格诊断门**全部失败**，三态判定均为
> `not_interpretable_sampling_failure`：不能报告「SBC 通过/模型已校准」，表面覆盖率
> （多在 0.83–1.00）因低 ESS/高 Rhat 与强后验相关脊而不可解释。详见
> [第四阶段 HTML 报告](docs/reports/ctDNA_第四阶段报告_2026-12-17.html)
> （[去标签 TXT](docs/reports/ctDNA_第四阶段报告_2026-12-17.txt)）与本文 §9；
> 等级上限 `machine_checked`，边界见 NV-46–NV-53。

## 相关仓库

- [YIMENGLAOSHI/genome-evolution-platform](https://github.com/YIMENGLAOSHI/genome-evolution-platform)：跨物种演化平台，消费本仓的基因清单与符号化规范（不读取本仓 `results/`）；本仓通过 `methods/phase3/locus_context_consumer.py` 以只读方式消费其 `locus_context`。
- 原始数据调查、接入与申报材料保留在私有归档，不对外分发，故不提供链接。

## 1. 当前状态（2026-12-17 重建日）

| 板块 | 状态 | 可声称等级 | 锚点 |
|---|---|---|---|
| 三份附件哈希复核与重新解压 | 3/3 哈希与报告固定值一致；M1 42 条目、M3 145 条目 | machine_checked | `evidence/attachments/attachment_manifest.csv` |
| 18 个上游仓重新浅克隆 | 18/18 OK；短 SHA 与阶段一报告 §4 逐一相同；许可已扫描 | executed（克隆事实）/ 许可为文本粗分类 | `data/registry/upstream_clone_manifest.csv` |
| SEQC2 ESM3–6 重下 | 字节数 + SHA-256 前缀与阶段二报告 §3.1 全吻合 | machine_checked | `data/processed/redownload_manifest.csv` |
| 误差表 / pooled / 矩阵摘要 / LOD 括号 | 659 / 65 / 26 / 25 行；报告代表数值断言全过；两次运行哈希一致 | 建表确定性 machine_checked；**非**外部验证 | `methods/build_public_control_tables.py`、`data/processed/` |
| 连续 LOD95 点值 | 公开汇总表不可识别，未拟合 | NOT_VERIFIED | `lod95_empirical_table.csv` 的 `NOT_VERIFIED` 列 |
| GitHub 远端仓 | 集成建仓两次 403；用户手建空仓后，2026-12-17 07:19(+0800) 已推送 `main`（首次推送 SHA `e0019fa`）并回读一致 | executed（推送+回读留痕） | `evidence/github/recreate_attempts_2026-12-17.log`、<https://github.com/YIMENGLAOSHI/ctdna-modeling> |
| M1 pandas3 兼容复现 | **第三阶段已重跑**：pristine 5 passed/1 failed → 0001 补丁后原 6 测试 6/6 → 加新回归 7/7；回归在原版确定性 TypeError 失败；提交 `37a38e2` | `machine_checked`（限 Python 3.13.5/pandas 3.0.5/numpy 2.5.3/pytest 9.1.1；跨版本未测） | `repro/m1_prototype/logs/05_summary.txt` |
| Stan 两克隆模型诊断 | **第三阶段已实跑 D1–D5**：原件保留字 rc=1（0002 可修，编译 rc=0）；D3 115/150、D4 491/500 发散，Rhat 2.05/3.61、ESS_bulk 低至 1.41/2.34、4 个无先验尺度参数爆炸至 1e308；判原模型在本设计下采样无效/不可辨识。诊断 v2 仅在合成黄金设计 0 发散、Rhat 1.003、ESS≥1764、真值全覆盖 | 诊断事实 `machine_checked`；D5 为**合成**恢复，非原模型/真实数据验证，非外部验证 | `results/phase3/stan/stan_diagnosis_report.json`；`repro/stan_diagnosis/` |
| 4 行结构可辨识性实验 | **第三阶段 n=200 已跑完**（seed 20261217）：S2 全参数 FIM 秩 2/3、零空间 ≈(1,1,1) 尺度脊，k/rS/rR 绝对值估不出来；仅 fR/rR:rS 可估（偏差<1%，覆盖 0.955 被双侧 gate 机械判边缘）；Q 在 σlog=.15 可估、.30/.50 宽度门失败；S1/S3 正对照能估；真实数据单次拟合 NOT_VERIFIED（P≈9.6e-102 不相容诊断） | 合成实验 `machine_checked`；真实患者参数与 `abs_copies` 单位 `NOT_VERIFIED` | `results/phase3/identifiability/scenario_summary.csv`；`methods/phase3/identifiability_experiment.py` |
| 第四阶段 compact SBC 完整重跑 | **180/180 分片完成（158 ok / 22 error 保留）**；六格诊断门全失败、三态全 `not_interpretable_sampling_failure`（坏诊断 rep 比例 .643–1.0；max Rhat 至 2.234；min ESS 至 2.55；37 target 与 10 相变事件全 sampling_failure）；覆盖率/收缩率/相关仅作描述；22 个默认初始化失败未补跑；本地/共享 180 分片 SHA 全一致 | 执行+聚合 `machine_checked`；SBC 通过/校准结论 `NOT_VERIFIED`；非外部验证（NV-46–53） | `results/phase4/sbc_compact/run_manifest.json`、`grid_verdict.csv`；§9；R09/E09 |
| EGA 99 提及审计 | 旧脚本/台账随沙箱丢失，第三阶段未重扫；冲突明细仍为第二阶段报告转录 | NOT_VERIFIED（不得用报告转述冒充本次复跑） | `docs/reports/ctDNA_第二阶段报告_2026-12-17.html` |
| 任何参数估计 / 临床性能 / 伦理批准 | 无数据、无 IRB/DUA；不伪造 | NOT_VERIFIED | `docs/NOT_VERIFIED_REGISTER.md` |

## 2. 原始材料（只读，哈希固定）

| ID | 文件 | 字节 | SHA-256 | 结构（报告口径） |
|---|---|---:|---|---|
| M1 | `ctDNA癌症建模项目包.zip` | 52,810 | `01b2c45874571fcb44d38bedb77802c87cd9fe09b53e8dfceb5cc0e3edcf3121` | 4 篇 docs + 8 步流水线 + Stan 模型 + 4 张 CSV + demo 输出；本次实解压 42 条目 |
| M2 | `新建 DOCX 文档.docx` | 117,789 | `93124fa42e1fcb30f2a0a1666df3d6566f0311047cf6d3f2d7218a7198e987a4` | 90 页讨论原件：2,629 段、正文 160,909 字符、0 个 URL（阶段一报告 §1） |
| M3 | `ctDNA_全面推进_可复现研究全量交付包_2026-12-17.zip` | 2,910,109 | `fb050306dac59569bdf37498d9388de27a32964c3d69ba4a6b336da3dd625790` | 145 条目：审计 + 修复副本 + 工作台 + catalogs + 2 份报告；内嵌 M1/M2 归档副本 |

附件源在父仓 `.attachments/`（本仓只读引用），重新解压输出在
`data/raw/attachments/`（gitignored）。M3 的 `original_uploads/` 内嵌 M1/M2，
材料实际是「原始 M1/M2 + 汇总 M3」两级结构，不是三个独立证据源。

## 3. 目录

```
README.md
docs/
  RECONSTRUCTION_2026-12-17.md     # 重建声明、恢复/丢失清单
  NOT_VERIFIED_REGISTER.md         # 两份报告中可确认的 NOT_VERIFIED 条目摘录
  reports/                          # 两份幸存 HTML 原件 + 去标签 txt（结论唯一来源）
prereg/PREREGISTRATION.md          # 主张、估计目标、G1/G2/G3 门与 kill criteria
risks/RISK_REGISTER.md             # 8 项主要风险 + 缓解
plans/THREE_PHASE_PLAN.md          # 三阶段计划与串行 gate（80/15/5）
methods/
  extract_attachments.py           # 附件哈希校验 + UTF-8 文件名修复解压
  clone_upstreams.sh               # 18 仓浅克隆（产物 external/，gitignored）
  build_upstream_manifest.py       # commit/license 清单
  build_public_control_tables.py   # SEQC2 ESM4/6 -> 6 张派生表（离线确定性）
  run_sbc_validation.py            # 第四阶段：compact SBC 驱动（6 批/断点续跑/严格校验/共享同步）
  phase3/identifiability_experiment.py  # 第三阶段：S1/S2/S3 可辨识性合成实验 + 真实数据单次演示
  phase4/                          # 第四阶段：selftest_phase4.py(109 项)、run_compact_grid.sh、build_phase4_report.py
models/stan/
  ctdna_joint_kinetics_ratio.stan  # 第四阶段联合比率模型（delta_S=1、跨时间 z_j、逐观测删失、VAF≤.5）
  ctdna_joint_kinetics_ridge.stan  # 第四阶段 ridge 探针模型（TF×beta 收缩相关）
repro/
  m1_prototype/                    # 任务1：0001 pandas3 补丁、确定性回归、一键脚本与 5 段实跑日志
  stan_diagnosis/                  # 任务2：0002 改名补丁、v2 诊断模型、D1–D5 驱动与运行日志
    patches/ models/ scripts/ logs/
data/
  raw/                             # 附件解压、ESM 原始 xlsx（gitignored，不备份进 tar）
  processed/                       # 仓内分发的派生 CSV 与重下清单
  registry/upstream_clone_manifest.csv
evidence/
  attachments/                     # 附件与 zip 条目清单
  github/                          # 建仓失败脱敏留痕
  reproduction_log.csv             # 重建后新台账 R01+（9 列，QUOTE_ALL；第三阶段 R05–R08、第四阶段 R09）
  evidence_ledger.csv              # 重建后新台账 E01+（6 列；第三阶段 E06–E08、第四阶段 E09）
results/
  phase3/stan/                     # D1–D5 结构化诊断 JSON/CSV + cmdstanpy 控制台日志
  phase3/identifiability/          # 汇总/FIM/真实拟合/manifest + replicates/ 逐 replicate 长表
  phase4/sbc_compact/              # 180 分片、聚合 CSV、run_manifest/config、shards_manifest、error_console/
  phase4/selftest/                 # 109 项自检报告
external/upstream/                 # 18 个浅克隆（gitignored，约 1.3 GB，不进备份 tar）
```

## 4. 复现命令

### 4.1 一键入口（推荐）

```bash
git clone https://github.com/YIMENGLAOSHI/ctdna-modeling.git && cd ctdna-modeling
make setup      # 建 .venv 并按 requirements.lock 装锁定版本（numpy 2.5.3 等）
make check      # verify + selftest + DATA_POLICY 检查（提交前跑这个）
make phase3     # 第三阶段 S1/S2/S3 可辨识性实验（n=200，约 2 分钟）
make figures    # 论文图 1–5（PNG+PDF）→ figures/
make paper      # 重算论文数字并写校验 manifest → build/
make report     # 从 results/phase4 聚合重建第四阶段报告 → build/reports/
```

| 目标 | 作用 | 依赖 |
|---|---|---|
| `make setup` | 建 venv、按 `requirements.lock` 安装 | Python ≥3.11 |
| `make tables` | 由 SEQC2 ESM3–6 重算 `data/processed/` 六张表 | `data/raw/public_controls/seqc2/`（不入库） |
| `make phase3` | 可辨识性实验；`N_REP=` / `OUTDIR=` / `REAL_DATA=` 可覆盖 | numpy/scipy/pandas |
| `make selftest` | Phase 4 网格自检 109 项（不跑 MCMC） | numpy/pandas |
| `make verify` | Wilson 复算 + S2 三时点复算比对 + 180 分片校验 + 数据政策 | 无 CmdStan |
| `make figures` | 由仓内 CSV 生成论文图 1–5（PNG+PDF）到 `figures/` | matplotlib + 中文字体 |
| `make paper` | 重算论文 31 行数字并输出校验 manifest（`generate_paper.py`） | 无 |
| `make report` | 第四阶段 HTML/TXT 重建（输出到 `build/`，不改已提交报告） | 无 |
| `make check` | = `verify` + `paper` + `selftest` | 无 |

`make verify` 中分片校验默认带 `--allow-code-drift`：分片里记录了产出它时的 driver
sha256，本仓代码一旦改动该字段必然不一致（参数/种子/Stan 哈希仍逐项严格校验）。
要逐位严格，用 `make verify VERIFY_SBC_FLAGS=`。

### 4.2 分步命令（等价于上表，含需要外部工具的步骤）

```bash
# 0) 环境（若不用 make）
python3 -m venv .venv && .venv/bin/pip install -r requirements.lock
PY=.venv/bin/python

# 1) 附件：哈希校验 + 解压到 data/raw/attachments（附件不入库，见 DATA_POLICY.md）
$PY methods/extract_attachments.py --attachments-dir <放三份原始材料的目录>

# 2) 18 个上游仓浅克隆（可选；约 1.3 GB，输出在 external/upstream）
bash methods/clone_upstreams.sh
$PY methods/build_upstream_manifest.py

# 3) SEQC2 公开对照表：需要 data/raw/public_controls/seqc2/ESM{3,4,5,6}.xlsx
#    （重下 URL 与哈希见 data/processed/redownload_manifest.csv）
$PY methods/build_public_control_tables.py

# 4) 第三阶段任务1：M1 pandas3 补丁 + 原 6 测试 + 确定性回归（临时副本，不动 data/raw）
bash repro/m1_prototype/scripts/apply_and_test.sh   # 预期 ALL_CHECKS_PASS；6/6 与 7/7

# 5) 第三阶段任务2：Stan D1–D5 诊断（需 g++/make；沙箱重置后先装 CmdStan）
#    D3 的 2 观测输入是患者级派生数据，默认不在仓内：缺 --d3-data 时 D3 记 SKIPPED_NO_INPUT
python3 -m cmdstanpy.install_cmdstan --version 2.40.0 --cores 4
$PY repro/stan_diagnosis/scripts/run_stan_diagnosis.py \
  2>&1 | tee repro/stan_diagnosis/logs/run_stan_diagnosis.log

# 6) 第三阶段任务3：可辨识性合成实验（n=200，约 2 分钟，纯 numpy/scipy/pandas）
$PY methods/phase3/identifiability_experiment.py --n-rep 200 --seed 20261217 \
  --outdir results/phase3/identifiability
#    真实数据演示是可选步骤：缺 data/raw/.../M1/derived/real_data_rows.json 时
#    自动跳过（--real-data auto），不影响 S1/S2/S3，也不覆盖已提交的聚合结果

# 7) 第四阶段 compact SBC 完整重跑（180 次采样调用；需 CmdStan 2.40.0 + g++/make）
# 7a) 开跑前自检：109 项静态/数值检查 + 两个 Stan 模型编译
$PY methods/phase4/selftest_phase4.py
# 7b) 代码必须先冻结提交；按批次顺序执行（每批 30 rep，断点校验）
#     --shared-dir 是可选的仓外备份，默认不写任何仓外路径
PHASE4_CODE_COMMIT=<40hex> bash methods/phase4/run_compact_grid.sh 0 1 2 3 4 5
# 7c) 只读校验（种子/代码哈希/配置/路径；期望 valid_existing_shards=180/180）
$PY methods/run_sbc_validation.py --verify-only --allow-code-drift
# 7d) 由冻结聚合 CSV 重新生成 HTML/TXT 报告（不重跑采样；输出到 build/reports）
$PY methods/phase4/build_phase4_report.py --out-dir build/reports
```

数据边界见 [DATA_POLICY.md](DATA_POLICY.md)：公开仓只放 schema、代码、聚合结果与
公开参考品；患者级逐观测计数、原始读数与本地路径不入库。

重建日环境：Python 3.13.5、openpyxl 3.1.5（表格脚本仅需标准库 + openpyxl）。
第三阶段复跑环境：pandas 3.0.5 / numpy 2.5.3 / scipy 1.18.0 / pytest 9.1.1 /
cmdstanpy 1.3.0 / CmdStan 2.40.0（stanc3 v2.40.0）/ g++ 14.2.0 / GNU Make 4.4.1。
第四阶段 compact 网格在同一 Python/CmdStan 环境完成（5 CPU/9 GB 沙箱）；
采样配置固定 2 chains×(500 warmup+500 sampling)、adapt_delta=.95、max_treedepth=10。
M1 补丁与 7/7 结果已在本仓重跑（提交 `37a38e2`，日志 `repro/m1_prototype/logs/`）；
该结论仅在上述固定版本下验证，pandas 2.x 等跨版本矩阵未实测。
第四阶段 180 分片的复现必须使用开跑前冻结代码 `ccb63bb` 与同一 seed 公式；
在更新代码上重跑属于**新运行**，不得与本分片集合混算（见 §9 与 NV-51/NV-53）。

## 5. 公开对照数据的口径边界

- 已复跑：逐 run×分档误差长表（659 行）、跨 run pooled 灵敏度 + Wilson 95% CI
  （65 行）、ESM6 的 26 个二值调用矩阵摘要、25 个平台×条件经验括号（A/B/C/E 代码）。
- 报告锚点数值在本次重写脚本下逐项复现，例如：
  BRP ct-high 25 ng 低档 `73/88=0.8295 [0.7376,0.8939]`；
  BRP ct-low-plasma 25 ng 低档 `628/952=0.6597 [0.6290,0.6891]`；
  IDT ct-low 50 ng 低档 `664/720=0.9222 [0.9003,0.9396]`；
  ESM6 `BRP_Df25` 2,518/2,760=`0.9123 [0.9012,0.9223]`，`BRP_Ef10`=1,820/2,752=`0.6613`。
- **不给连续 LOD95 点值**：KnownPositives VCF 的 VAF 与 ESM4 官方计数矛盾、坐标连接
  存在 hg19/hg38 不一致、ESM3 SEQUIN ID 与 ESM6 候选 ID 几乎不重叠；因此
  `continuous_lod95_*` 全部 NOT_VERIFIED / `not_identifiable_from_public_tables`。
  文献区间（LIT-R1–R5）仅为第二阶段报告 §3.4 的原文转录，旧 LIT01–07 引文映射已丢失，
  不冒充本仓复算。
- 这些是标准品/参考品层面的测量学表，**不是**配对 WBC 背景校正后的患者级误差模型，
  也不构成对 ctDNA 模型的外部验证（machine_checked ≠ externally_validated）。

## 6. 许可与数据边界

- 上游 18 仓许可由本次克隆文本粗分类并与阶段一报告口径并列于
  `data/registry/upstream_clone_manifest.csv`；法律意义以各仓 LICENSE 原文为准。
  关键边界：`ichorCNA` 为 GPL-3.0（独立进程/容器调用，不静态链接）；`bcftools` 为
  MIT/GPL 双许可（启用 GSL 受 GPL 约束）；`scPerturb` 代码 MIT 但数据依 Zenodo/原文
  条款；`oncotraj` harmonized 数据明确 not redistributed；nf-core 运行时容器与参考
  基因组另有条款；PhysiCell 含 BioFVM/MaBoSS/pugixml 等子组件许可。
- 受控数据（TRACERx 相关 EGAD/EGAS、TOPMed phs001974、GENIE BPC、肾移植 dd-cfDNA）
  未申请、未下载、未触碰；本仓无 DAC/DUA/IRB/伦理批件，也不伪造。
- `external/`、`data/raw/`、`*.joblib` 等大对象由 `.gitignore` 排除；备份 tar 同样
  排除 `external/`、`data/raw/`、`.git`。

## 7. 远端状态与解封记录

建仓阶段两条路径均被同一集成权限拒绝，确切报错见
`evidence/github/recreate_attempts_2026-12-17.log`：

- MCP `create_repository`：`POST https://api.github.com/user/repos: 403 Resource not accessible by integration`；
- shell 环境内 `GH_TOKEN` 执行 `gh repo create YIMENGLAOSHI/ctdna-modeling --public`（重建前后各一次）：
  `GraphQL: Resource not accessible by integration (createRepository)`（rc=1）。

**解封结果（2026-12-17 07:15–07:19 +0800）**：用户在 GitHub 网页手动创建**空的**
`YIMENGLAOSHI/ctdna-modeling`（API `created_at=2026-12-16T23:15:53Z`）。推送前 MCP
`get_file_contents(path=/)` 返回 `409 Git Repository is empty`，确认无 README/无任何文件。
随后配置**不含令牌**的 remote `https://github.com/YIMENGLAOSHI/ctdna-modeling.git`，
凭据仅经一次性 per-command credential helper 从环境变量 `GH_TOKEN` 读取（未写入
remote URL、`.git/config` 之外的凭据、任何文件、日志或 commit message），
`git push -u origin main` 成功：首次推送 SHA `e0019fa4962f8c7cccd15177407d85635b03eb05`，
`git ls-remote` 与远端 commit API 回读一致，根树
`6fec6e75c4d766ec567b7ce4f9008bbf82285925`，根目录 10 个条目
（`.gitignore`、`README.md`、`data/ docs/ evidence/ methods/ plans/ prereg/ results/ risks/`；
空的 `repro/m1_prototype/` 无文件，git 不跟踪空目录）。本节与审计日志的推送记录由其后的
审计提交携带，最终 main SHA 以远端回读和 `git log` 为准。

仓库 URL：<https://github.com/YIMENGLAOSHI/ctdna-modeling>。不换仓名、不用其他仓顶替；
对话中出现过的明文令牌字符串按用户要求从未使用。

**第三阶段推送与回读（2026-12-17 08:03–08:06 +0800）**：第三阶段四个提交
`37a38e2`（M1 复现，先于报告提交）、`e4be391`（Stan D1–D5 诊断）、
`1e8c5ad`（可辨识性 n=200 实验）、`f415000`（第三阶段报告/README/NV/台账）
精确暂存后 `git push origin main` 成功，区间 `3fd68a7..f415000`（PUSH_RC=0，
推送前 `git status --porcelain` 为 0）。推送后 `git ls-remote origin refs/heads/main`
与 `gh api repos/YIMENGLAOSHI/ctdna-modeling/branches/main` 均回读
`f415000a72724c9da9772eace2e3d814c50aa522`，与本地 `git rev-parse HEAD`、
commit API（committer date `2026-12-17T00:03:43Z`，首行标题一致）三方一致；
recursive tree `truncated=false`、**100 个条目、blob 字节合计 1,164,965**，
`repro/m1_prototype/`（9 文件）、`repro/stan_diagnosis/`（4 个入库文件：补丁/v2 模型/驱动/运行日志，
另有 14 个 `results/phase3/stan/` 结果文件与 `.gitignore` 规则，合计提交 19 文件）、
`methods/phase3/`、`results/phase3/{stan,identifiability}` 全部条目在列，
Stan 二进制、`*.hpp`、`__pycache__` 确认未入库；MCP `get_file_contents`（ref=该 SHA）
抽查第三阶段 HTML 报告可正常下载（远端 blob SHA
`c08243b18e48ec3e62be7643d76d7adb2512e8a3`，47.7 KB 内容完整）。凭据仍只用一次性
per-command credential helper 从环境变量 `GH_TOKEN` 读取，remote URL 保持无令牌干净
HTTPS，令牌未写入 URL/`.git/config`/文件/日志/commit message。本次推送与回读的命令、
计数与哈希记入台账 R08；**R08 与本段所在的审计提交在随后第二次推送产生新的 main SHA，
最终远端 main SHA 以 `git ls-remote origin refs/heads/main` 实时回读为准**（即本段之后
最新审计提交，答复父 Agent 时给出该最终 SHA 与回读输出）。GitHub 仓库 `size` 字段可能
因异步计费长期显示 0/滞后，远端体积以 recursive tree 的 blob size 合计为准。

## 8. 临床与声明边界

本仓为方法学与测量学研究材料，不构成临床建议，不支持仅凭 VAF 换药的自动处方；
任何真实患者参数（rR/rS、β、TF、k、rs 等）、预测性能、死亡率加权增益、临床效用与
伦理状态均为 NOT_VERIFIED。第三阶段已把「两克隆可辨识性」与「Stan 采样有效性」从笼统
NOT_VERIFIED 细化为有锚点的结论：原 `two_clone_ctdna.stan` 在本设计（N_pat=1/4 观测）下
经 D3/D4 实测采样无效、结构不可辨识（合成与诊断级 `machine_checked` 证据）；4 行/两点
真实结构下 k 与 rS/rR 绝对值不可辨识，仅克隆比值（及限定噪声的组合 Q）可由合成实验支持；
诊断模型 v2 与 S1/S3 正对照的有效性仅限合成黄金设计，**不构成外部验证或患者证据**。
第四阶段 compact SBC 完整重跑同样只产出 `machine_checked` 的执行/聚合证据，且六格采样
诊断门全部失败，**不得表述为 SBC 已通过或模型已校准**（详见 §9 与 NV-46–NV-53）。
未执行的计划与未获取的数据不以「初步显示/有望」等措辞表述。

## 9. 第四阶段：compact 180 SBC 完整重跑（2026-12-17）

> 本节数字全部来自 `results/phase4/sbc_compact/` 冻结产物（manifest/CSV/180 分片）与
> `docs/reports/ctDNA_第四阶段报告_2026-12-17.{html,txt}`，可用 §4 第 7c/7d 步只读复算。
> 这是新代码 `ccb63bb` 下的**完整重跑**，不是已丢失旧 480 网格的续跑（NV-51）。

### 9.1 设计冻结与精度取舍

- **网格**：6 批×30 replicate = **180 次 sample 调用**（≤约 200 硬约束）：4 个
  密度×深度主单元（dense `0/2/4/8h` 与 sparse `0/14/28/42d` × depth 500/3000，
  ratio 模型）+ 1 个 sparse_d500 ridge 探针 + 1 个 dense_d3000 `prior_strength=1000`
  敏感性单元（基准 `prior_strength=100`）。每 replicate 2 chains×(500 warmup+500 sampling)，
  `adapt_delta=.95`、`max_treedepth=10`。
- **种子（未改）**：`SEED_BASE=20261217 + rep*1_000_000 + batch_idx*1000 + prior_strength`，
  逐分片写入并由 `--verify-only` 严格校验。
- **精度取舍**：`n_rep=30` 下覆盖率是二项 replicate 统计，p=.5 时 MC SE≈0.091，
  Wilson 95% 区间偏宽；因此 SBC 证据**不只看秩直方图**，同时报告收缩率、联合后验相关、
  Wilson 覆盖率与 Rhat/ESS/发散/treedepth 诊断。
- **审阅修正落地**：`delta_S=1`（脱落权重吸收进 `A_S0`）；`z_j` 跨时间恒定，每位点累加
  全部时间点 R/S 对数似然后一次 `log_sum_exp`；删失使用逐观测 `censor_upper` 与
  `binomial_lcdf`（实际观测 reads 上界，不使用虚构阈值）；VAF 上限 0.5；
  `prior_strength` 做 100 vs 1000 敏感性；片段组学似然默认关闭。
- **诊断门（预注册冻结于 driver）**：核心 q0/d_r `Rhat≤1.01`、`ESS_bulk≥200`，
  单元坏诊断 rep 比例阈值 0.10；覆盖率参考窗 [0.8,1.0]；收缩可估计 ≥.5、无信息 ≤.2；
  ridge 强脊门 `|r|≥.95` 且强脊 rep 比例 ≥.5。

### 9.2 执行、共享盘底本与 22 个 error 的处置

- 顺序遵守「代码先提交推送，再开跑」：开跑前提交 `ccb63bb`（8 文件 +2835 行，含 driver、
  两个 stan、selftest、报告生成器、网格包装器），三方 SHA 核对一致后才启动 B0。
- 每个 replicate 原子写本地 JSON 后立即复制到当时指定的外部共享盘（`--shared-dir`，
  本分支已改为默认不写任何仓外路径，仅保留事实记录），每批重建聚合 CSV/清单并同步，随后增量提交推送：
  B0 `f7b19f5`、B1 `56d8238`、B2 `9528dd8`、B3 `2ed3cf5`、B4 `9d56e77`、B5 `9dd0db0`；
  报告增强与失败控制台归档 `2b5da96`。
- 最终 `run_manifest.json`：`completion_complete=true`，
  `expected=180/json=180/ok=158/error=22/remaining=0`。
- **22 个 error 全部是 Stan 默认 `(-2,2)` 初始化失败**（`Initialization ... failed after
  100 attempts`、`Log probability evaluates to log(0)`；逐观测删失在极端初值下
  `binomial_lcdf=-∞`）：B1 2 个为单链失败（retcode `1,0`/`0,1`），B3 18 个与 B5 2 个为
  双链 `[1,1]`。44 个失败链 stdout + `INDEX.csv` 归档于
  `results/phase4/sbc_compact/error_console/`（并同步共享盘）。按硬性要求：**不删分片、
  不改种子、不挑收敛 rep 补跑、不放宽门限**；冻结代码哈希后任何「修复后重跑」都会被
  `--verify-only` 判为哈希漂移。本次运行期间**未发生沙箱重置**；旧 480 丢失是历史事故
  （NV-51）。
- 收尾只读校验：`--verify-only` rc=0、`valid_existing_shards=180/180`；本地
  `replicates/` 180 JSON 与共享盘 180 JSON 逐文件 SHA-256 比对
  `missing_shared=0 / sha_mismatch=0`；共享目录共 238 文件（180 分片 + 13 聚合/清单/配置
  + `error_console/` 45）。

### 9.3 结果：六格全部采样失败，SBC 结论不可解释

| 批 | 单元 | ok/err | 坏诊断 rep 比例 | 发散 rep（总发散） | td 打满 rep | 核心 Rhat 中位/最大 | ESS_bulk 最小/中位 | 三态判定 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| B0 | dense_d500_ratio | 30/0 | .767 | 0（0） | 0 | 1.008 / 1.836 | 2.95 / 252.8 | not_interpretable_sampling_failure |
| B1 | dense_d3000_ratio | 28/2 | .643 | 6（195） | 1 | 1.049 / 1.894 | 2.91 / 116.9 | not_interpretable_sampling_failure |
| B2 | sparse_d500_ratio | 30/0 | .900 | 22（5048） | 12 | 1.006 / 1.060 | 39.70 / 228.2 | not_interpretable_sampling_failure |
| B3 | sparse_d3000_ratio | 12/18 | 1.000 | 11（2553） | 10 | 1.069 / 1.928 | 2.81 / 31.3 | not_interpretable_sampling_failure |
| B4 | sparse_d500_ridge_probe | 30/0 | 1.000 | 25（8136） | 17 | 1.009 / 1.847 | 2.94 / 228.6 | not_interpretable_sampling_failure |
| B5 | dense_d3000_strength1000 | 28/2 | .643 | 4（555） | 1 | 1.017 / **2.234** | 2.55 / 136.6 | not_interpretable_sampling_failure |

- `target_verdict.csv` **37 行全部 `sampling_failure`**；`phase_transition_events.csv`
  **10 个事件全部 `sampling_failure -> sampling_failure`**（density/depth/prior_strength
  三类对比均未产生可解释的校准转变）。
- **覆盖率（仅描述性）**：表面经验覆盖率多在 0.83–1.00，例如 B0 q0/d_r=0.933
  （Wilson 95% `[0.787,0.982]`）、B5 q0=0.964/d_r=0.929；但这些单元同时有高 Rhat/低 ESS，
  覆盖率不能作为校准通过证据。
- **收缩率漂移**：`d_r` 中位收缩 B0=.699、B1=.959、B2=.146、B3=**−.040**、B5=.954；
  `q0` 为 .656/.953/.810/.714/.962（B4 ridge 探针 q0=.808、d_r=.109）。跨单元不稳定且
  部分为负，符合采样退化/强相关下的不可解释特征。
- **联合后验相关（`correlations.csv` 2550 行）**：ratio 单元 `q0×A_R0` 中位 |r|≈
  .80–.87（最强脊 |r|≥.95 的 rep 比例最高 .333），`d_r×r_R`≈.67–.87；ridge 单元
  `TF0_R×beta_RS` 中位 signed Pearson=**−.558**、`|r|≥.95` 强脊 rep 比例 0.0
  （`ridge_median_abs_product_corr=0.5584`，门 .95 未达），但 B4 坏诊断比例为 1.0，
  不能据此声称分量可独立估计。
- **结论定性**：这是一次真实执行、机器聚合的**阴性/受限结果**——在冻结采样配置与严格
  诊断门下，compact 网格未产生可数值验证的 SBC 通过结论；模型校准与参数恢复能力
  **NOT_VERIFIED**，失败链退化 draws 禁止引用。改进初始化/数值稳定化、增大 `n_rep` 与
  采样密度属于未来新代码下的新运行（NV-49/NV-53），不得与本次 180 分片混算。

### 9.4 复现与只读校验

```bash
# 自检（109 项 + 双模型编译）
python3 methods/phase4/selftest_phase4.py
# 完整重跑（代码须为 ccb63bb；六批顺序执行）
PHASE4_CODE_COMMIT=ccb63bb9937ef7ed19b15bcb71918687aaa1c1a6 \
  bash methods/phase4/run_compact_grid.sh 0 1 2 3 4 5
# 严格校验与报告再生成（不重跑采样）
python3 methods/run_sbc_validation.py --verify-only \
  --code-commit ccb63bb9937ef7ed19b15bcb71918687aaa1c1a6   # rc=0, 180/180
python3 methods/phase4/build_phase4_report.py
```

### 9.5 推送链与远端 SHA 回读

提交顺序：`ccb63bb`（开跑前冻结代码）→ `f7b19f5` B0 → `56d8238` B1 → `9528dd8` B2 →
`2ed3cf5` B3 → `9d56e77` B4 → `9dd0db0` B5+网格完成 → `2b5da96`（报告增强 + HTML/TXT +
error_console 归档）→ 收尾文档提交（R09/E09、NV-46–53、本节）→ R10/E10 审计提交。
每次推送后均按本地 `git rev-parse HEAD`、`git ls-remote origin refs/heads/main`、
`gh api repos/YIMENGLAOSHI/ctdna-modeling/branches/main` 三方核对；最终 main SHA 以最后一次
推送后的实时回读为准并在 R10 与父 Agent 汇报中给出（沿用 §7 的审计约定：审计提交自身的
SHA 由提交后回读确认）。凭据仅经一次性 per-command helper 从环境变量 `GH_TOKEN` 读取，
未写入 remote URL、文件、日志或 commit message。
