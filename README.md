# ctdna-modeling

ctDNA 癌症建模方向的预注册、公开对照测量学表、可复现原型与证据分级仓。方法论遵循
「预注册 → 实验 → 零模型/对照 → 证据分级 → 追加式审计留痕」，证据等级沿用
`yimeng2026/evidence-schema` 五级量表：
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

## 1. 当前状态（2026-12-17 重建日）

| 板块 | 状态 | 可声称等级 | 锚点 |
|---|---|---|---|
| 三份附件哈希复核与重新解压 | 3/3 哈希与报告固定值一致；M1 42 条目、M3 145 条目 | machine_checked | `evidence/attachments/attachment_manifest.csv` |
| 18 个上游仓重新浅克隆 | 18/18 OK；短 SHA 与阶段一报告 §4 逐一相同；许可已扫描 | executed（克隆事实）/ 许可为文本粗分类 | `data/registry/upstream_clone_manifest.csv` |
| SEQC2 ESM3–6 重下 | 字节数 + SHA-256 前缀与阶段二报告 §3.1 全吻合 | machine_checked | `data/processed/redownload_manifest.csv` |
| 误差表 / pooled / 矩阵摘要 / LOD 括号 | 659 / 65 / 26 / 25 行；报告代表数值断言全过；两次运行哈希一致 | 建表确定性 machine_checked；**非**外部验证 | `methods/build_public_control_tables.py`、`data/processed/` |
| 连续 LOD95 点值 | 公开汇总表不可识别，未拟合 | NOT_VERIFIED | `lod95_empirical_table.csv` 的 `NOT_VERIFIED` 列 |
| GitHub 远端仓 | 集成建仓两次 403；用户手建空仓后，2026-12-17 07:19(+0800) 已推送 `main`（首次推送 SHA `e0019fa`）并回读一致 | executed（推送+回读留痕） | `evidence/github/recreate_attempts_2026-12-17.log`、<https://github.com/yimeng2026/ctdna-modeling> |
| M1 pandas3 兼容复现 | **第三阶段已重跑**：pristine 5 passed/1 failed → 0001 补丁后原 6 测试 6/6 → 加新回归 7/7；回归在原版确定性 TypeError 失败；提交 `37a38e2` | `machine_checked`（限 Python 3.13.5/pandas 3.0.5/numpy 2.5.3/pytest 9.1.1；跨版本未测） | `repro/m1_prototype/logs/05_summary.txt` |
| Stan 两克隆模型诊断 | **第三阶段已实跑 D1–D5**：原件保留字 rc=1（0002 可修，编译 rc=0）；D3 115/150、D4 491/500 发散，Rhat 2.05/3.61、ESS_bulk 低至 1.41/2.34、4 个无先验尺度参数爆炸至 1e308；判原模型在本设计下采样无效/不可辨识。诊断 v2 仅在合成黄金设计 0 发散、Rhat 1.003、ESS≥1764、真值全覆盖 | 诊断事实 `machine_checked`；D5 为**合成**恢复，非原模型/真实数据验证，非外部验证 | `results/phase3/stan/stan_diagnosis_report.json`；`repro/stan_diagnosis/` |
| 4 行结构可辨识性实验 | **第三阶段 n=200 已跑完**（seed 20261217）：S2 全参数 FIM 秩 2/3、零空间 ≈(1,1,1) 尺度脊，k/rS/rR 绝对值估不出来；仅 fR/rR:rS 可估（偏差<1%，覆盖 0.955 被双侧 gate 机械判边缘）；Q 在 σlog=.15 可估、.30/.50 宽度门失败；S1/S3 正对照能估；真实数据单次拟合 NOT_VERIFIED（P≈9.6e-102 不相容诊断） | 合成实验 `machine_checked`；真实患者参数与 `abs_copies` 单位 `NOT_VERIFIED` | `results/phase3/identifiability/scenario_summary.csv`；`methods/phase3/identifiability_experiment.py` |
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
  phase3/identifiability_experiment.py  # 第三阶段：S1/S2/S3 可辨识性合成实验 + 真实数据单次演示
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
  reproduction_log.csv             # 重建后新台账 R01+（9 列，QUOTE_ALL；第三阶段 R05–R08）
  evidence_ledger.csv              # 重建后新台账 E01+（6 列；第三阶段 E06–E08）
results/
  phase3/stan/                     # D1–D5 结构化诊断 JSON/CSV + cmdstanpy 控制台日志
  phase3/identifiability/          # 汇总/FIM/真实拟合/manifest + replicates/ 逐 replicate 长表
external/upstream/                 # 18 个浅克隆（gitignored，约 1.3 GB，不进备份 tar）
```

## 4. 复现命令

```bash
cd /workspace/ctdna-modeling

# 1) 附件：哈希校验 + 解压到 data/raw/attachments
python3 methods/extract_attachments.py

# 2) 18 个上游仓浅克隆（可选；约 1.3 GB，输出在 external/upstream）
bash methods/clone_upstreams.sh
python3 methods/build_upstream_manifest.py

# 3) SEQC2 公开对照表：需要 data/raw/public_controls/seqc2/ESM{3,4,5,6}.xlsx
#    （重下 URL 与哈希见 data/processed/redownload_manifest.csv）
python3 methods/build_public_control_tables.py

# 4) 第三阶段任务1：M1 pandas3 补丁 + 原 6 测试 + 确定性回归（临时副本，不动 data/raw）
bash repro/m1_prototype/scripts/apply_and_test.sh   # 预期 ALL_CHECKS_PASS；6/6 与 7/7

# 5) 第三阶段任务2：Stan D1–D5 诊断（需 g++/make；沙箱重置后先装 CmdStan）
python3 -m cmdstanpy.install_cmdstan --version 2.40.0 --cores 4
python3 repro/stan_diagnosis/scripts/run_stan_diagnosis.py \
  2>&1 | tee repro/stan_diagnosis/logs/run_stan_diagnosis.log
# 预期 DRIVER_RC=0；verdict original_model_samplable=false、diagnostic_v2_valid=true

# 6) 第三阶段任务3：可辨识性合成实验（n=200，约 1 分钟，纯 numpy/scipy/pandas）
python3 methods/phase3/identifiability_experiment.py --n-rep 200 --seed 20261217 \
  --outdir results/phase3/identifiability
```

重建日环境：Python 3.13.5、openpyxl 3.1.5（表格脚本仅需标准库 + openpyxl）。
第三阶段复跑环境：pandas 3.0.5 / numpy 2.5.3 / scipy 1.18.0 / pytest 9.1.1 /
cmdstanpy 1.3.0 / CmdStan 2.40.0（stanc3 v2.40.0）/ g++ 14.2.0 / GNU Make 4.4.1。
M1 补丁与 7/7 结果已在本仓重跑（提交 `37a38e2`，日志 `repro/m1_prototype/logs/`）；
该结论仅在上述固定版本下验证，pandas 2.x 等跨版本矩阵未实测。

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
- shell 环境内 `GH_TOKEN` 执行 `gh repo create yimeng2026/ctdna-modeling --public`（重建前后各一次）：
  `GraphQL: Resource not accessible by integration (createRepository)`（rc=1）。

**解封结果（2026-12-17 07:15–07:19 +0800）**：用户在 GitHub 网页手动创建**空的**
`yimeng2026/ctdna-modeling`（API `created_at=2026-12-16T23:15:53Z`）。推送前 MCP
`get_file_contents(path=/)` 返回 `409 Git Repository is empty`，确认无 README/无任何文件。
随后配置**不含令牌**的 remote `https://github.com/yimeng2026/ctdna-modeling.git`，
凭据仅经一次性 per-command credential helper 从环境变量 `GH_TOKEN` 读取（未写入
remote URL、`.git/config` 之外的凭据、任何文件、日志或 commit message），
`git push -u origin main` 成功：首次推送 SHA `e0019fa4962f8c7cccd15177407d85635b03eb05`，
`git ls-remote` 与远端 commit API 回读一致，根树
`6fec6e75c4d766ec567b7ce4f9008bbf82285925`，根目录 10 个条目
（`.gitignore`、`README.md`、`data/ docs/ evidence/ methods/ plans/ prereg/ results/ risks/`；
空的 `repro/m1_prototype/` 无文件，git 不跟踪空目录）。本节与审计日志的推送记录由其后的
审计提交携带，最终 main SHA 以远端回读和 `git log` 为准。

仓库 URL：<https://github.com/yimeng2026/ctdna-modeling>。不换仓名、不用其他仓顶替；
对话中出现过的明文令牌字符串按用户要求从未使用。

**第三阶段推送与回读（2026-12-17 08:03–08:06 +0800）**：第三阶段四个提交
`37a38e2`（M1 复现，先于报告提交）、`e4be391`（Stan D1–D5 诊断）、
`1e8c5ad`（可辨识性 n=200 实验）、`f415000`（第三阶段报告/README/NV/台账）
精确暂存后 `git push origin main` 成功，区间 `3fd68a7..f415000`（PUSH_RC=0，
推送前 `git status --porcelain` 为 0）。推送后 `git ls-remote origin refs/heads/main`
与 `gh api repos/yimeng2026/ctdna-modeling/branches/main` 均回读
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
未执行的计划与未获取的数据不以「初步显示/有望」等措辞表述。
