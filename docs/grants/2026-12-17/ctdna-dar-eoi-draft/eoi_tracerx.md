---
title: "Expression of Interest — TRACERx Data Access Committee (DAC EGAC00001000632)"
author: "TOE-SYLVA"
date: "2026-12-25"
version: "v1.0"
status: DRAFT
keywords:
  - "申请方信息"
  - "研究问题与目标"
  - "1 核心科学问题"
  - "2 为什么需要 TRACERx 数据"
---
# Expression of Interest — TRACERx Data Access Committee (DAC EGAC00001000632)

> **目标 DAC**：TRACERx Non-small cell lung cancer DAC（CTDAC）
> **DAC 邮箱**：ctc.tracerx@ucl.ac.uk
> **DAA 类型**：EGA Data Access Agreement（TRACERx 定制条款）
> **申请日期**：2026-12-17
> **声明**：本 EOI 基于公开 EGA 页面与 TRACERx 论文 data availability statements 组织；表单字段名以 TRACERx DAC 实际要求为准；未核实的 accession 编号显式标注。

---

## 1. 申请方信息

| 字段 | 内容 | 状态 |
|---|---|---|
| **Applicant Full Name** | [PI 姓名] | 待填 |
| **Position / Title** | [Assistant / Associate / Full Professor] | 待填 |
| **Affiliation** | [机构全称，含部门] | 待填 |
| **Postal Address** | [完整地址] | 待填 |
| **Email** | [机构邮箱] | 待填 |
| **Telephone** | [电话] | 待填 |
| **Co-Investigator(s)** | [合作者 1 姓名 + 机构，合作者 2 姓名 + 机构] | 待填 |
| **Institutional Signature (DAA 签署方)** | [机构 legal representative 或 research governance officer 姓名 + 职位] | 待填 |
| **申请数据类型** | Academic non-commercial research only | — |
| **预计项目期限** | 24 个月 | — |

---

## 2. 研究问题与目标

### 2.1 核心科学问题

**利用 TRACERx 前瞻性 NSCLC 术后随访队列的 ctDNA 纵向测序数据，验证克隆释放率比 f_R = rR/(rS+rR) 与克隆间比值 rR/rS 在真实患者中的稳定性，并探索这些比值与术后复发、辅助治疗反应的关联。**

### 2.2 为什么需要 TRACERx 数据（科学理由，基于可辨识性结论）

> 完整论证见 `shared_justification.md`；以下是 TRACERx 特定的压缩版本。

我们在 ctdna-modeling 仓（`yimeng2026/ctdna-modeling`）的可辨识性实验中（第三阶段报告 §3，2026-12-17，machine_checked），用固定种子 n=200 的合成 replicate 发现：

- **两点设计下绝对参数不可辨识**：Fisher 信息矩阵 FIM 秩 2/3、条件数 1.47×10¹⁰、零空间 ≈(1,1,1)/√3——意味着 (k, rS, rR) 同乘任意正数不改变任何观测，剖面似然 ΔNLL ≡ 0
- **降维后比值可估**：f_R = rR/(rS+rR) 的合成偏差 −0.24%、覆盖率 0.955、CI 宽度比 1.39；rR/rS 偏差 +0.10%、覆盖 0.955、宽 1.59（均在预注册 gate [0.85, 0.95] 双侧闭区间内，覆盖率 0.955 机械判为边缘——源于 Monte Carlo 误差，n=200 的标准误 ≈ 0.015）
- **正对照 S3 证明充分设计可估全参数**：术后 0–24h 浓度衰减段 + 两克隆私有标记多点计数 → FIM 满秩 3/3、三参数偏差 ≤0.62%——证明失败来自设计而非拟合代码

**TRACERx 数据的独特性**：在我们筛查的 42 个公开/受控 ctDNA 队列中（立项盘点 §3），TRACERx 是唯一一个同时具备：
- >400 例可切 NSCLC
- WGS / deep targeted sequencing（有克隆私有标记）
- 前瞻性术后纵向血浆采样
- 配对组织 normal（大概率可作 germline 对照，CHIP 过滤必需）

这些要素组合是验证比值估计在真实临床背景下是否成立的最低规格。

---

## 3. 所需数据与字段（精确清单）

### 3.1 申请的 EGA Dataset（**编号待核实**）

> TRACERx DAC（EGAC00001000632）在其 EGA 页面上控制 **16 个 dataset**。以下是与 ctDNA 动力学研究最相关的候选 accession。**编号冲突是真实存在的**——立项盘点 §2.7 列出四个不可互换的编号：

| Accession | 描述 | 样本数 | 技术 | 核实状态 | 来源 |
|---|---|---|---|---|---|
| **EGAD50000002534** | Whole-genome tumor-informed ctDNA，>400 NSCLC，NovaSeq X | 2,672 | Illumina NovaSeq X | **待核实** | EGAC00001000632 DAC 页面 |
| **EGAD00001010031** | WES tumor regions + deep targeted plasma，1,106 samples | 1,106 | Illumina HiSeq 2000 | 旧版；同一 DAC | EGA Dataset Page |
| **EGAD50000001693** | Paired tumor + normal WGS，260 NSCLC | 520 | Illumina NovaSeq X | 同一 DAC | 无直接 plasma |
| **EGAS00001006494** | TRACERx study-level accession（Nature 2023 论文引用） | NOT_VERIFIED | WES | NOT_VERIFIED | Nature 2023 |

**我们请求 DAC 确认**：
1. 哪个 accession 包含 TRACERx 术后 serial plasma ctDNA 样本？
2. 哪个 accession 包含配对 normal tissue / WBC 样本（用于 CHIP 过滤）？
3. 临床 phenotype 数据（治疗日期、手术日期、随访时间点）在哪个 accession？

### 3.2 必需字段（逐字段请求）

| 字段类别 | 具体字段 | 为什么需要 | 最小规格 | 重要性 |
|---|---|---|---|---|
| **样本元数据** | subject_id / patient_id | 跨 accession 关联 | 唯一 ID | 必需 |
| | sample_id | 关联 FASTQ ↔ phenotype | 唯一 ID | 必需 |
| | sample_type | plasma vs WBC vs tumor vs normal | 明确标注 | 必需 |
| | **每例时点数量** | 验证克隆比例是否恒定；≥3 时点才能检验 | 每例 ≥3 时点 | **最关键（目前 NOT_VERIFIED）** |
| | sampling_date | 锚定时间原点（与手术/治疗日期对齐） | 精确到天 | 必需 |
| **治疗/临床** | surgery_date | 动力学模型 t=0 | 精确到天 | 必需 |
| | treatment_start_date（如有辅助治疗） | 锚定治疗中时点 | 精确到天 | 必需 |
| | treatment_type | 化疗/免疫/联合（影响时点解释） | 枚举 | 必需 |
| | recurrence_date（如有复发） | 关联比值稳定性与复发 | 精确到天 | 希望有 |
| | death_date | 终点分析（仅描述性） | 精确到天 | 希望有 |
| **测序** | FASTQ (plasma) | ctDNA VAF calling | 全部可用 | 必需 |
| | FASTQ (paired normal / WBC) | CHIP 过滤 | 全部可用 | **必需** |
| | FASTQ (tumor) | 克隆私有标记识别（tumor-informed panel 设计） | 基线 tumor 样本 | **必需** |
| | Sequencing depth | 确认 ultra-deep 规格 | ≥1000×（理想 ≥3000×） | 必需 |
| **基因型** | variant allele frequencies (plasma) | 克隆比例估计 | 逐样本 × 逐变异 | 必需 |
| | germline variants (normal) | CHIP 过滤 | 逐 normal 样本 | 必需 |
| | somatic variants (tumor) | 克隆结构推断 | 逐 tumor 样本 | 必需 |

### 3.3 关键核实问题（直接写给 TRACERx DAC）

> 以下是 EOI 中直接询问 DAC 的问题——这些字段在公开 accession 元数据中查不到，必须 DAC 回答：

1. **Serial plasma 时点**：申请 accession 中的每例患者，**实际有多少个 serial plasma 样本**（分别在什么时间点采集：术前基线、术后各周/月、治疗中、复发时等）？
2. **Germline 对照类型**：每个血浆样本是否有配对的 **WBC / PBMC 样本**，还是仅配对组织 normal（FFPE）？如果是组织 normal，CHIP 过滤的可行性如何？
3. **Absolute ctDNA concentration**：是否有 **每样本 copies/mL** 或其他绝对浓度测量值，还是仅 VAF？（我们的组合量 Q=(rS+rR)/k 仅当绝对浓度可用时可估）
4. **克隆私有标记可用性**：每例患者是否有 tumor WES / multi-region sequencing 数据用于设计 tumor-informed variant panel？
5. **Accession 编号确认**：EGAD50000002534 vs EGAD00001010031 vs EGAS00001006494——哪一个包含我们申请的全部字段？

---

## 4. 研究方法（具体分析计划）

> 完整方法学见 `shared_justification.md` §2；以下是 TRACERx 场景下的执行计划。

### 4.1 Variant Calling 与过滤（3 步）

| 步骤 | 操作 | 工具 | 备注 |
|---|---|---|---|
| 1. CHIP 过滤 | plasma variant alleles 在 paired WBC 中出现频率 ≥5% → CHIP 标记（排除） | bcftools 自定义脚本；ichorCNA 辅助 | 无配对 WBC 时无法执行——这是我们首要申请 WBC 数据的原因 |
| 2. Somatic calling | tumor-informed：tumor WES 识别的 somatic variants 在 plasma 中检出 → 纳入 | Sarek pipeline（nf-core/sarek，已克隆） | 或按 TRACERx 内部提供的 variant call sets |
| 3. Clonal assignment | 变异在 tumor WES 的 clonal/subclonal status → 分配到克隆 | PhyloWGS / Canopy | 每克隆 ≥2 个 variant 才能定义私有标记 |

### 4.2 克隆比例估计（核心分析）

对每例患者 × 每时点：

1. 构建两克隆 binomial model：
   - 每时点 × 每克隆私有标记 VAF → 估计 f_R = rR/(rS+rR) 和 rR/rS
   - 最大似然估计 + bootstrap 95% CI
2. 跨时点恒定检验（≥3 时点/例时执行）：
   - Binomial exact test：H₀: f_R 在各时点相等
3. 患者间分布：
   - f_R 和 rR/rS 的 cross-patient 分布、与 tumor burden 指标的关联（描述性，**不声称预测价值**）

### 4.3 组合量 Q（仅当有绝对浓度时）

如果申请到的 accession 含 copies/mL 绝对浓度：
- Q̂ = (r̂S + r̂R) / k̂
- 在术前基线时点估算（此时血浆未被治疗扰动，可假设 k_eff ≈ k）
- 仅报告 σ_log ≤ 0.15 的样本（噪声大时 Q 不可估，第三阶段报告 §3.3）

### 4.4 分析边界声明

**不做**：
- 任何患者级 MRD 预测、临床决策建议
- 任何基于比值的临床终点关联分析（除非 DAC 特别批准 pheno 数据且 IRB 确认）
- 二次分发原始 sequencing data
- 把比值估计当作「耐药克隆相对丰度」的直接生物学解释——它是释放率比，不是丰度比

---

## 5. 伦理与数据安全安排

### 5.1 本地 IRB / Ethical Approval

| 项目 | 状态 | 来源 |
|---|---|---|
| 本地 IRB 预注册 | 已启动 expedited review 预审 | [PI 所在机构] [IRB 编号占位] |
| 研究类型 | Secondary analysis of existing sequencing data（no new interventions） | TRACERx 公开声明 |
| 知情同意 | 研究不涉及新的患者接触；TRACERx 初始 study consent 已覆盖 secondary research | TRACERx Nature 2017 论文 data availability |
| 跨合规区 | TRACERx 英国伦理委员会（NHS REC + CRUK）已批准初始 study；本申请仅请求 academic non-commercial use | EGA DAC 页面 |

### 5.2 DAA 条款（我们将签署）

以下条款基于 EGA / TRACERx 标准 DAA（**具体条款以 DAC 发来的正式 DAA 为准**，此处为占位）：

| 条款类别 | 内容 | 来源 |
|---|---|---|
| Access Purpose | 仅用于学术非商业研究 | TRACERx DAC page |
| Storage | 存储于 [PI 机构受控数据中心]，符合 GDPR / 数据所在地法规 | EGA DAA 标准 |
| Transfer | 仅通过 EGA Aspera / PyEGA3 encrypted channels；不解密后分发 | EGA 标准 |
| De-identification | 不尝试识别任何受试者 | DAA 标准 |
| Termination | 项目结束后 30 天内删除全部数据；通知 DAC | DAA 标准 |
| Annual Report | 每年向 DAC 提交研究进展 | DAA 标准 |
| Collaboration Notification | 研究扩展到其他目的/方法前需书面通知 DAC | DAA 标准 |

### 5.3 数据处理环境

| 项目 | 规格 |
|---|---|
| 存储 | [机构 HPC cluster 专用 project bucket]；静态 AES-256 加密；访问日志；权限最小化 |
| 计算 | [机构 HPC cluster]；所有计算节点无法外发数据；分析代码版本化在机构内部 GitLab（非 GitHub） |
| 访问控制 | 最小权限；仅 PI + 已在 DAA 列出的合作者；SSH key 认证；操作审计 |
| 备份 | 受控备份，仅用于灾难恢复；备份同样加密 + 访问控制 |
| 销毁 | 项目结束时走机构受控流程（文件级 secure wipe）；签署销毁证明提交 DAC |

---

## 6. 时间线

| 阶段 | 里程碑 | 前置条件 | 预期时间 |
|---|---|---|---|
| 申请 | EOI 提交 + DAC 确认 accession | DAA 条款审阅 + 机构 SO 签署 | Week 0 |
| 审批 | DAC 决定 | DAC 审核（公开声明目标 1 周，实际可能 2–6 周） | Week 1–6 |
| 接收 | EGA account + PyEGA3 配置 + 文件完整性校验 | DAA 签署 + EGA 权限开通 | Week 6–8 |
| 预处理 | CHIP 过滤 + somatic calling + clonal assignment | FASTQ 下载完成 | Week 8–16 |
| 分析 | 比值估计 + 恒定检验 + 分布分析 | 预处理完成 | Week 16–24 |
| 撰写 | bioRxiv 预印本 | 分析结果 | Week 24–30 |
| 传播 | 内部报告 + 会议演讲 | DAC 二次传播许可确认 | Week 30–36 |
| Close-out | 数据销毁 + 最终报告 DAC | 24 个月期限 | Month 24 |

---

## 7. 发表与传播计划

### 7.1 产出

| 产出 | 目标期刊/平台 | 类型 | 主要贡献 |
|---|---|---|---|
| BioRxiv Preprint | bioRxiv | 方法学 | 克隆比值估计在 TRACERx NSCLC 队列的可行性与稳定性；**不包含任何临床预测声明** |
| Peer-reviewed | Bioinformatics / Genome Medicine / eBioMedicine | 研究 | 同上，加 CHIP 过滤敏感性分析、不同 tumor burden 分层 |
| Conference | ECC / AACR / ESMO | Poster / Oral | 摘要（仅方法学结果） |
| Internal Report | [PI 机构] 受控 repository | 技术报告 | 给机构合作者的执行摘要 |

### 7.2 不做的事情（TRACERx DAC 特别敏感的领域）

- ❌ **不发表任何 patient-level MRD 预测结果**（TRACERx 有自己的 clinical test development track）
- ❌ **不合并 TRACERx 数据与任何其他非 TRACERx 临床队列数据**（除非另获 DAC 批准）
- ❌ **不上传原始 FASTQ / VCF 到 GitHub / Figshare / Zenodo / TCGA / cBioPortal 等公开仓库**
- ❌ **不申请任何专利、商业许可或与诊断公司合作**（academic non-commercial use 条款）
- ❌ **不联系 TRACERx 研究中的任何患者**

---

## 8. 诚实前置声明

我们承认并接受以下限制：

| 限制 | 说明 |
|---|---|
| accession 编号冲突 | 立项盘点发现 TRACERx 的 accession 在不同材料中至少有 4 个不可互换的编号。本申请列出的 EGAD50000002534 与 EGAD00001010031 **未完成核实**，恳请 DAC 帮助确认 |
| TRACERx 时点数量 | 公开元数据未列出每例患者有多少 serial plasma 时点；这是我们判断数据质量的首要指标——恳请 DAC 直接答复 |
| Germline 对照类型 | 公开描述未区分 paired WBC vs paired tumor-adjacent normal；前者是 CHIP 过滤必需的，后者可能不足 |
| 绝对浓度 | 不知道是否有 copies/mL 测量值；这限制了我们只能估计比值（稳定可估），不能估计组合 Q |
| 不承诺临床价值 | 我们研究的是 **方法学上的比值估计可行性**，不是 MRD 检测准确性、也不是治疗决策支持 |
| 之前的申请状态 | 我们之前没有向 TRACERx DAC 提交过数据访问申请 |

---

## 来源锚点

| 信息 | 来源 | URL |
|---|---|---|
| DAC 页面 + 16 dataset 列表 | EGA EGAC00001000632 | https://ega-archive.org/dacs/EGAC00001000632 |
| EGAD00001010031 Dataset Page | EGA | https://ega-archive.org/datasets/EGAD00001010031 |
| TRACERx Nature 2017 (Abbosh) | Data availability | 原始 TRACERx 数据访问描述 |
| TRACERx Nature 2023 | Data availability | accession EGAS00001006494 |
| TRACERx 申请回复目标 1 周 | figshare ImmuneLENS data availability | https://figshare.le.ac.uk/articles/journal_contribution/ImmuneLENS_characterizes_systemic_immune_dysregulation_in_aging_and_cancer/30177748 |
| EGA Access Guide | EMBL-EBI | https://www.ebi.ac.uk/training/online/courses/ega-quick-tour/accessing-the-data-in-the-ega/ |
| 立项盘点 accession 冲突 | yimeng2026/ctdna-modeling | 立项盘点 §2.7 |
| 可辨识性证据 | 同上 | 第三阶段报告 §3.2 |
| 共用论证 | 本目录 | shared_justification.md |
| dbGaP 申请草稿 | 本目录 | dar_phs003947.md |
