# ctDNA 资助/监管申请材料归档（2026-12-17）

> 本目录为 2026-12-17 会话产出的三套**工作草稿**的只读归档，供审计留痕与后续修订引用。
> 归档来源：`/workspace` 三个工作目录（沙箱内与共享盘归档包
> `ctdna-grant-package_20261217.tar.gz`，SHA-256
> `d8a4956d29cf7510eeb3244249ef68e339d9993514add0c2d9fcf933e082a2ab` 内容一致）。

## 1. 共同性质声明（适用于本目录全部 8 个文件）

- **性质**：工作草稿（working drafts），**不是**已提交给任何监管机构、IRB、伦理委员会、
  dbGaP DAC 或 EGA DAC 的正式文件；无提交回执、无受理编号、无审批状态。
- **占位符**：含 `[待填]` 及其他方括号占位符（如 `[PI 姓名]`、`[机构全称]`、`[IRB 编号]`）；
  机构、PI、IRB 批号、eCOI、GCP 证书等一律未填写，**不编造**。
- **未验证项**：含 `NOT_VERIFIED` 标记；TRACERx 数据集编号 `EGAD50000002534` 与
  `EGAD00001010031`（及材料中其他 EGA 编号）的差异**显式标为待核实，未择一默认**。
- **患者数据**：**不含**任何患者级数据、测序数据、受试者标识或 PHI；仅含方法学论证、
  公开来源链接与占位字段。
- **法规与临床边界**：仅引用公开法规/指南链接，不构成法律意见，不替代机构 IRB/监管沟通；
  不承诺任何未验证的临床价值；不绕过任何 DUA/DAC/IRB 流程。
- **成本/时间数字**：无可靠来源者均标为区间假设。

## 2. 文件清单与证据等级上限

| # | 文件（相对本目录） | 性质 | 字节 | `[待填]` 计数 | `NOT_VERIFIED` 计数 | 证据等级上限 |
|---|---|---|---:|---:|---:|---|
| 1 | `ctdna-data-access-feasibility/feasibility.md` | 取数路径可行性评估（路径 A 受控队列 / 路径 B 前瞻试点 + 比较表） | 20,996 | 0 | 13 | 文档级；引用事实为公开网页核查，不进入五级实验证据量表 |
| 2 | `ctdna-data-access-feasibility/decision_notes.md` | 决策简报（≤40 行，r_s/k 比值目标下的路径取舍与前置条件） | 2,169 | 0 | 1 | 同上 |
| 3 | `ctdna-dar-eoi-draft/dar_phs003947.md` | dbGaP DAR 草稿（phs003947，含 RUS / 分析计划 / DUC 安排） | 13,298 | 4 | 6 | 同上；申请状态 NOT_VERIFIED（未提交） |
| 4 | `ctdna-dar-eoi-draft/eoi_tracerx.md` | TRACERx DAC EOI 草稿（EGAC00001000632，含 accession 待核实问题） | 15,352 | 0（含 `[PI 姓名]` 等方括号占位） | 3 | 同上；accession 冲突未核实 |
| 5 | `ctdna-dar-eoi-draft/shared_justification.md` | DAR/EOI 共用科学论证（可辨识性结论 + 42 候选五要素筛查） | 9,467 | 0 | 5 | 引用仓内第三阶段合成实验，上限 `machine_checked` |
| 6 | `ctdna-irb-prereview/protocol_synopsis.md` | IRB expedited 预审方案摘要（设计 / 终点 / 可辨识性样本量依据 / 风险） | 24,346 | 4 | 4 | 文档级；引用 `machine_checked` 实验结论；IRB 批准 NOT_VERIFIED |
| 7 | `ctdna-irb-prereview/consent_outline.md` | 知情同意要素清单（21 CFR 50.25 八要素 + ctDNA 特有要素 + 结果返回政策） | 12,734 | 0 | 1 | 文档级（要素清单，非知情同意书成品） |
| 8 | `ctdna-irb-prereview/submission_checklist.md` | 提交附件清单 + expedited 适用性说明 + 15 个待机构确认的监管分类问题 | 20,001 | 5 | 15 | 文档级；监管分类判断留待机构 IRB/Legal |

### 证据等级口径说明（沿用 `yimeng2026/evidence-schema` 五级量表）

`generated → executed → machine_checked → numerically_reproduced → externally_validated`

- 本目录 8 个文件是**文档编制产物**，不新增实验数据，**最高不超过 `executed`（文档编制/公开来源核查）**。
- 文件中引用的 ctDNA 可辨识性数字（FIM 秩 2/3、零空间 ≈(1,1,1)、n=200 合成 replicate、
  比值覆盖率 0.955 等）来自本仓第三阶段真实执行产物，其等级上限为 **`machine_checked`**
  （限固定环境，非外部验证）；本目录只是转述，不提升其等级。
- 真实患者参数、临床效用、IRB/伦理批准、DUA/DAC 批准、任何真实数据获取：**全部 `NOT_VERIFIED`**。
- 公开来源链接（dbGaP / EGA / eCFR / OHRP / 机构 IRB 指南等）为网页核查记录，不计入五级实验证据量表。

## 3. 逐文件 SHA-256（归档时点）

| 文件 | SHA-256 |
|---|---|
| `ctdna-data-access-feasibility/feasibility.md` | `846febba8221306fcc544035b151ad4f4690f2d257be85f1be1667a234399b6b` |
| `ctdna-data-access-feasibility/decision_notes.md` | `31fbf93a09e477bfd150e3c22636bec133d9e9628f316ab25425d2b2dc4f43dd` |
| `ctdna-dar-eoi-draft/dar_phs003947.md` | `43b976e770a5e8a83b862076e28ad403506c7a03037aaa20438939b648ba5190` |
| `ctdna-dar-eoi-draft/eoi_tracerx.md` | `51b46cb084a5b0589e34ac24a1959f3c026500c5f4a63e90e9646e01e498919d` |
| `ctdna-dar-eoi-draft/shared_justification.md` | `59e8352e1d26847a9f512371232e8da52a5317426096b6ff124b1d823d27cbe8` |
| `ctdna-irb-prereview/protocol_synopsis.md` | `26191e29d18567872a6e06c61947bffb6d7d4eb933859be28b0b969c0bcc6441` |
| `ctdna-irb-prereview/consent_outline.md` | `b3beee17bb21632c42126f8a790ce95e9fd2e1057e522e5cba637b7b8b241d25` |
| `ctdna-irb-prereview/submission_checklist.md` | `abc3a2285e8513b21df9b416129ffe6f7d830e8622c66b8153d185decd07ce0f` |

## 4. 已知未决事项（不得在后续引用中当作已确认）

1. TRACERx accession：`EGAD50000002534` vs `EGAD00001010031`（及材料中其他 EGA 编号）**未核实**。
2. phs003947 的 matched germline 是否为 WBC、phenotype 是否含治疗/采样日期：**NOT_VERIFIED**。
3. TRACERx 每例时点数、配对 WBC 类型、是否有绝对浓度：**NOT_VERIFIED**。
4. 本目录任何文件均**未提交**；IRB 编号、PI、机构、DAC 回复：**均待填/未获取**。
5. 本研究不声称临床受益或临床决策价值；结果返回政策为不返回临床决策级结果。

---

*归档日期：2026-12-17。来源目录与共享归档包一致；本文件自身为归档说明，不是监管提交文件。*
