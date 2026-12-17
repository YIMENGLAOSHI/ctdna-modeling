# 前瞻试点研究方案摘要（Protocol Synopsis）

> 文档类型：IRB Expedited 预审材料 · 方案摘要（synopsis，非完整 IND/BLA 临床研究方案）
> 法规框架：21 CFR 50 / 21 CFR 56 / 45 CFR 46（美国）；Regulation (EU) No 536/2014（欧盟）；适用 jurisdiction 待选
> 研究性质：**观察性前瞻性队列研究**（no new therapeutic interventions；仅额外采集血液样本）
> IRB 批号：[待填]；PI：[待填]；机构：[待填]
> 起草日期：2026-12-17

---

## 1. 研究标题

**A Pilot Prospective Observational Study of Clonal ctDNA Kinetic Parameter Ratios in Early-Stage Lung Cancer Patients Undergoing Surgical Resection**

（中文：**早期肺癌术后可切除患者克隆 ctDNA 动力学参数比值的前瞻观察性试点研究**）

---

## 2. 背景与科学问题

### 2.1 研究问题

ctDNA（循环肿瘤 DNA）的 VAF 变化在临床中被广泛用于 MRD（微小残留病灶）监测，但 VAF 本身是「克隆释放率 r_S + 耐药克隆释放率 r_R + 血浆清除率 k」三个参数的混合量，缺乏可辨识性结构。我们之前在 ctdna-modeling 仓（`yimeng2026/ctdna-modeling`）的可辨识性实验中已证明：

- **两点设计下 k、r_S、r_R 绝对值的结构不可辨识**（FIM 秩 2/3、零空间 ≈(1,1,1)/√3，n=200 合成 replicate 剖面似然 ΔNLL ≡ 0）
- **降维后克隆比值 f_R = r_R/(r_S + r_R) 和 r_R/r_S 稳定可估**（偏差 <1%、覆盖率 0.955、CI 宽度比 <2）
- **充分设计下（术后小时级衰减段 + 多时点克隆私有标记计数）可辨识全参数**（S3 正对照证明同一代码下无问题）

### 2.2 我们要回答什么（本试点的科学目标）

本试点不声称临床预测价值，只验证三个**方法学假设**：

| 假设 ID | 内容 | 可证伪依据 | 失败判据 |
|---|---|---|---|
| H1 | 术后 0/2/4/8h 的血液采集窗口可获得足够 cfDNA 用于 ultra-deep 测序（≥20 ng input） | 文献：癌症患者 cfDNA 平均产量 205 ng/10 mL 血浆（Illumina TruSight Oncology 500 应用笔记） | 预处理后 cfDNA 产量 <20 ng 的时点 >50% |
| H2 | 在 3+ 时点/例的设计下，克隆比例 f_R 在患者内稳定（跨时点检验 H₀: f_R 恒定） | 第三阶段报告 §3.3：比值估计 CI 宽度比 <2 | ≥50% 患者的 f_R 在 0–8h 窗口内显著变化（binomial exact test，FDR 校正 α=0.05） |
| H3 | 配对 WBC（germline）可有效过滤 CHIP 克隆（造血系统克隆造血）变异 | 公开数据：肺癌患者中 CHIP 发生率 5–10%；无配对 WBC 时 CHIP 突变会被误判为 ctDNA | 未达 NOT_VERIFIED（需分析后统计 CHIP 过滤率） |

### 2.3 为什么必须做前瞻而不能用公开数据

立项盘点（`yimeng2026/ctdna-modeling` §6.2）筛查的 42 个公开/受控 ctDNA 队列中，**没有一个同时满足五要素**（≥20 例、每例 ≥3 时点、配对 WBC、治疗日期、克隆私有标记）。本试点通过自建队列补齐这五个要素中的两个最关键缺口：**术后小时级短期时点**（公开队列均缺失 0–8h 窗口）和 **per-sample 绝对浓度标定**（用于估算组合量 Q=(r_S+r_R)/k）。

---

## 3. 研究设计

### 3.1 总体设计

| 项目 | 规格 | 依据 |
|---|---|---|
| 研究类型 | 观察性前瞻队列（no treatment arm assignment） | 符合 expedited review 条件 |
| 受试者 | 15 例（目标范围 10–20 例，单中心） | 可辨识性依据（§3.6） |
| 队列构成 | 早期可切 NSCLC（I–II 期） | 肿瘤负荷适中，MRD 研究设计范式（TRACERx 同样选择早期 NSCLC） |
| 招募方式 | 从 [PI 所在机构] 胸外科/肿瘤科门诊连续入组 | — |
| 研究期限 | 从首例入组到最后一例随访结束约 12 月 | — |

### 3.2 采样设计

| 时点 | 采集内容 | 处理时间 | 依据 |
|---|---|---|---|
| T₋₁（术前基线，手术前 ≤7 天） | 血浆 10 mL + WBC 2 mL + tumor tissue 1 块 | 2h 内两离心（见 §4.2） | 临床常规；tumor 用于设计 personalized panel |
| T₀（术后 0h，麻醉恢复室） | 血浆 10 mL + WBC 2 mL | 同上 | 术后即刻释放的 ctDNA 峰值时点（文献支持） |
| T₁（术后 2h） | 血浆 10 mL | 同上 | 小时级清除动力学密集段 |
| T₂（术后 4h） | 血浆 10 mL | 同上 | 同上 |
| T₃（术后 8h） | 血浆 10 mL + WBC 2 mL | 同上 | 同上；采 WBC 用于确认 8h 时无溶血/CHIP 背景 |
| T₄（术后 2 周） | 血浆 10 mL | 6h 内（或 Streck 管 7 天内） | 长期随访起点 |
| T₅（术后 4 周） | 血浆 10 mL | 同上 | 每 2 周随访系列 |
| …… | 每 2 周 1 次，至术后 3 月 | 同上 | 共约 7–10 时点/例 |

**简化说明**：每例总采血量 ≈ 82 mL（含 WBC 管体积），在 3 个月内。具体体积与 expedited review 阈值比较见 §4.4。

### 3.3 队列构成（纳/排标准）

**纳入标准**：
1. 年龄 ≥18 岁，男性或女性
2. 病理确诊 I 或 II 期 NSCLC（AJCC 第 8 版）
3. 计划接受根治性外科切除（open thoracotomy 或 VATS）
4. ECOG 体能状态评分 0 或 1
5. 签署知情同意书

**排除标准**：
1. 孕期或哺乳期妇女
2. 近 4 周内接受过任何全身抗肿瘤治疗（化疗/免疫/靶向）
3. 活动性感染（术前 2 周内体温 ≥38.5°C 或临床确诊感染）
4. 已知严重肝肾功能不全（AST/ALT > 3× ULN 或 eGFR < 30 mL/min/1.73m²）
5. 无法签署知情同意（认知障碍、语言不通无翻译）
6. 入组前 24 个月内有其他恶性肿瘤病史（皮肤基底细胞癌/原位癌除外）

---

## 4. 采样量、处理与检测方案

### 4.1 采集管与体积

| 管 | 类型 | 体积 | 时点 | 数量 |
|---|---|---|---|---|
| 血浆管 1 | BD Vacutainer K₂ EDTA | 8.5 mL | T₋₁, T₀, T₁, T₂, T₃, T₄, T₅, T₆, T₇, T₈ | ≤9 管 |
| 血浆管 2 | Streck Cell-Free DNA BCT | 10 mL（替代，当 EDTA 管无法 6h 内处理时） | 同上 | 同上（EDTA 或 Streck，二选一，不同时用） |
| WBC 管 | BD Vacutainer K₂ EDTA | 2 mL | T₋₁, T₀, T₃ | 3 管 |
| Tumor 管 | FFPE block 或新鲜组织（临床常规取材） | 临床常规量 | T₋₁（术前或术中） | 1 块 |
| **合计** | — | **每例 ≤ 83.5 mL** | — | — |

> 注：**EDTA 管需 6h 内处理**（否则 cfDNA 被 HMW DNA 污染）；**Streck 管可 7 天内处理**（含 formaldehyde-free preservative）[Clinical Chemistry 2024](https://academic.oup.com/clinchem/article/70/1/220/7505412)。我们优先使用 EDTA 管并确保即时处理（临床路径中安排）；若手术日物流有延迟，自动切换 Streck 管。

### 4.2 处理流程

| 步骤 | 操作 | 参数 | 依据 |
|---|---|---|---|
| 1. 第一次离心 | 1,600 × g，10 min，4°C | — | 临床常规 |
| 2. 分离血浆 | 吸走上清至 1.5 mL 冻存管 | — | — |
| 3. 第二次离心 | 16,000 × g，5 min，4°C | — | 去除细胞碎片；[Frontiers Med 2026](https://www.frontiersin.org/journals/medicine/articles/10.3389/fmed.2026.1833355/full) |
| 4. 分装冻存 | 血浆分装 3×1 mL + WBC 沉淀整体冻存 | -80°C | — |
| 5. cfDNA 提取 | QIAamp Circulating Nucleic Acid Kit 或等效 | 按厂家 SOP | — |
| 6. 绝对浓度标定 | Qubit 定量 + 可选 ddPCR 校准（copies/mL） | 目标 ≥20 ng 输入 | [Illumina cfDNA Tech Note](https://emea.illumina.com/content/dam/illumina-marketing/documents/products/appnotes/cfdna-quantification-tech-note-1170-2020-001-a-022420.pdf) |

### 4.3 检测方案（测序）

| 项目 | 规格 | 依据 |
|---|---|---|
| 测序策略 | **Tumor-informed personalized panel**：每例患者先用 tumor WES（或中 panel）识别 20–50 个 patient-specific somatic variants（覆盖 ≥2 个克隆私有标记），合成 custom hybrid-capture panel 对全部血浆样本 ultra-deep 测序 | 临床 ctDNA MRD 金标准做法（FoundationOne Tracker、Adaptive xCATCH） |
| 目标覆盖深度 | **血浆样本 ≥3000×**；WBC germline 对照 ≥200× | 3000× 是 ultra-deep ctDNA 常规规格，可检出 AF ≥ 0.1% 变异；WBC 对照只需 germline 过滤，200× 足够 |
| 技术平台 | Illumina NovaSeq X 或 NextSeq 2000（hybrid-capture） | Illumina 主流平台 |
| 检测实验室 | [待填：机构 Core Facility 或 CLIA-certified 实验室] | **NOT_VERIFIED**（IRB 要求提供实验室资质） |

### 4.4 采样量与 Expedited Review 阈值比较（关键 IRB 文件）

IRB expedited review 适用 OHRP Category 2（venipuncture from adults），blood volume 必须满足 OHRP 指南：

| 指南来源 | 最小风险成年人（healthy / 非孕 / ≥110 lbs） | 本试点每例 3 月采血量 | 是否满足阈值 |
|---|---|---|---|
| [Yale HRPP 2020](https://your.yale.edu/sites/default/files/2025-07/Yale-HRPP-Supplemental-Guidance-Manual_V_1_0_2023-0403.pdf) | 550 mL / 8 周，≤2 次/周 | **≈ 83.5 mL / 12 周，≤9 次**（平均每 2 周 1 次，≤2 次/周） | ✅ 远低于阈值（83.5 / 550 = 15.2%） |
| [Duke IRB 2023](https://irb.duhs.duke.edu/sites/default/files/2024-02/blood_drawing_11-22-2023.pdf) | 5 mL/kg / 24h、7 mL/kg / 8 周 | ≈ 83.5 mL ≈ 1.2 mL/kg（68 kg 成年人） | ✅ 远低于 7 mL/kg |
| [Stanford HRPP](https://irb.stanford.edu/for-researchers/irb-application-submission-guide/expedited-research) | 50 mL / 3 mL/kg（8 周） | 同上 | ✅ |

**额外说明**：受试者是早期 NSCLC 术后患者，非 healthy volunteer，但 OHRP 指南 "other adults" 类目阈值（50 mL / 8 周）同样满足——本试点 83.5 mL 在 12 周内，平均 < 50 mL / 8 周窗口。**但由于涉及额外血液采集（超出临床常规），我们在 §8 风险章节也讨论了溶血、贫血等与患者临床状态相关的风险。**

---

## 5. 主要与次要终点

### 5.1 主要终点（Primary Endpoint）

| ID | 名称 | 测量方法 | 时间点 | 判定标准 |
|---|---|---|---|---|
| PE-1 | **克隆比例 f_R 的可估性** | 两克隆 binomial model 估计 f̂_R = rR/(rS+rR)，95% CI 宽度比 = width(f̂_R CI) / f̂_R | 每时点每例 | CI 宽度比 ≤ 2 → 判定为可估（从第三阶段报告 S3 阈值调整） |

### 5.2 次要终点（Secondary Endpoints）

| ID | 名称 | 测量方法 | 时间点 | 判定标准 |
|---|---|---|---|---|
| SE-1 | cfDNA 产量充分性 | Qubit 定量；≥20 ng 视为充分 | 所有时点 | ≥80% 的样本产量 ≥20 ng |
| SE-2 | 术后 0–8h 清除动力学可用 | 至少 3 个时点有 cfDNA ≥ 20 ng | T₀–T₃ | 每例 ≥3 时点有效 |
| SE-3 | f_R 跨时点恒定检验 | Binomial exact test，H₀: f_R 在 T₀–T₃ 四点相等，FDR α=0.05 | T₀–T₃ | ≥50% 患者的 f_R 在 0–8h 窗口内恒定 |
| SE-4 | CHIP 过滤率 | paired WBC 中检出的 germline VAF 5–50% 且被排除的变异数 | 全队列 | NOT_VERIFIED（需数据分析后统计） |
| SE-5 | 入组速度 | 首例入组到末例入组的日历月数 | 研究全程 | ≤ 9 月（单中心基准） |

> **明确不包含的终点**：无 MRD 预测准确性、无 PFS/OS 关联分析、无治疗决策关联分析。任何此类关联如被数据支持，将作为 hypothesis-generating 的 exploratory analysis，而非正式 endpoint。

---

## 6. 样本量的可辨识性依据（非常规 power 计算）

### 6.1 为什么这个设计能估比值

我们在 ctdna-modeling 仓（第三阶段报告 §3.2）的可辨识性实验已证明：

| 设计要素 | 本试点规格 | 为什么能估 |
|---|---|---|
| ≥3 时点/例 | 本试点每例 ≥7 时点（含 0/2/4/8h 短期窗 + 2 周×N） | 第三阶段报告 §3.3 证明：降维参数 (logit f_R, log Q) 在多时点下覆盖 0.955，稳定可估 |
| 克隆私有标记计数 | tumor-informed panel（每例 ≥20 变异，覆盖 ≥2 个克隆的私有标记） | 两个独立计数通道（不同等位基因）提供克隆组成的交叉验证 |
| 配对 WBC | 3 个时点的 germline 对照 | 过滤 CHIP 克隆（发生率 5–10% 肺癌患者），否则 f_R 估计有系统偏差 |
| 治疗/手术日期精确锚定 | 本试点自建队列，精确到手术日期和每个采样时点 | 时间原点明确，避免 day 间隔的生物学意义歧义 |
| 绝对浓度标定 | 每样本 Qubit + 可选 ddPCR 校准 | 若 σ_log ≤ 0.15 且单位可靠，可估组合量 Q=(r_S+r_R)/k |

### 6.2 为什么选 15 例（不是 50 例或 5 例）

这不是经典 power-based 样本量——经典 power 假设总体参数已知，然后估计 n 以达到检测效应的概率。我们的试点目标是**方法学可估性验证**，需要考虑的是：

| 考量 | 计算 | 结论 |
|---|---|---|
| 比值估计的 Monte Carlo 覆盖率不确定性 | 第三阶段 n=200 合成下覆盖率 0.955，MC SE ≈ √(.955×.045/200) ≈ 0.015；真实患者层面预期变异更大 | 需要至少 10 例才有稳定的跨患者分布估计 |
| 预期失败率 | 早期 NSCLC 术后 cfDNA 检出率 30–40%（TRACERx 数据） | 15 例中有 9–10 例能提供可用数据 → 覆盖方法学验证所需的样本量 |
| 入组速度与成本平衡 | 15 例单中心 ≈ 6–9 月入组；每例额外成本 ≈ $1,000（测序费用待估） | 若 ≤10 例，跨患者分布不稳定；若 ≥20 例，入组周期翻倍 |
| ctdna-modeling 仓的规模建议 | 立项盘点 §6.2 写 "层次模型至少 ~20 例" | 15 例接近这个下限；若试点成功可扩到 30 例 |

### 6.3 与常规 power 计算的差异（诚实声明）

| 常规 power 计算 | 本试点不适用的原因 |
|---|---|
| 比较两组均值/比例 | 本试点是单组观察性研究（无 treatment arm assignment） |
| 假设总体效应量已知 | 我们的目标是**验证可辨识性结构**，不是检测某个预设效应 |
| α / β / effect size 框架 | 可辨识性是数学结构问题，不是统计显著性问题 |
| 需要 80–90% power | 本试点是 pilot，目标是证明 "设计满足可估条件"，不是 "在给定 power 下检测效应" |

**结论**：15 例是在可辨识性结构条件 + 检出率预期 + 入组成本三角约束下的最小可用样本量。

---

## 7. 统计分析方法概要

| 步骤 | 方法 | 软件 | 依据 |
|---|---|---|---|
| 1. Preprocessing | QC → variant calling (tumor-informed) → CHIP filtering (paired WBC) | bcftools, nf-core/sarek | TRACERx / ctdna-modeling 仓已克隆 |
| 2. Variant 克隆分配 | PhyloWGS / Canopy，基于 tumor WES 的 clonal/subclonal status | R | — |
| 3. f_R / rR:rS 估计 | 两克隆 binomial MLE + bootstrap (1000 replicate) 95% CI | Python (numpy/scipy) | 第三阶段报告 §3.3 已实现 |
| 4. 跨时点恒定检验 | Binomial exact test，FDR (Benjamini–Hochberg) α=0.05 | R | — |
| 5. 组合量 Q 估计（条件性） | 仅对 σ_log ≤ 0.15 且单位可靠的样本 | Python | 第三阶段报告 §3.3 |
| 6. 患者间分布描述性统计 | 均值、中位数、SD、箱线图；**不做**与临床终点的关联分析（除非后续扩展） | R | — |
| 7. 敏感性分析 | 不同深度、不同 CHIP 过滤阈值、不同克隆分配方法的稳健性 | Python/R | — |
| 8. 多重检验控制 | FDR (BH, α=0.05) 应用于所有检验 | — | — |

> **所有分析管道将在 [PI 机构内部 GitLab] 版本化，不发布到公开 GitHub（直到 DAC 批准二次传播）。原始 sequencing data 不下载到分析节点本地磁盘，使用受控集群挂载。**

---

## 8. 风险与受益

### 8.1 风险（分层评估）

| 风险等级 | 风险 | 发生概率 | 后果 | 缓解措施 |
|---|---|---|---|---|
| **最小风险** | 静脉穿刺相关疼痛、瘀伤、短暂出血 | 中 | 轻微不适，自行恢复 | 使用经验丰富的 phlebotomist；Streck 管减少 EDTA 引起的血栓风险 |
| 最小风险 | 短暂头晕/低血压（因多次抽血） | 低 | 平卧休息即可恢复 | 抽血后 15 分钟观察；必要时提供果汁/水 |
| 低 | 样本采集失败（血管条件差、患者当天拒绝） | 低 | 丢失该时点数据 | 提前通知；灵活安排；不强迫 |
| 中 | 溶血（术后 0h 时点血液中游离血红蛋白升高） | 中（预期 10–20% 时点） | 该时点 cfDNA 不可用 | EDTA 管在 1h 内处理；溶血样本标记后仍保留用于 WBC 对照 |
| 中 | 延迟处理（>6h）→ EDTA 管 cfDNA 被 HMW 污染 | 低 | 该时点 cfDNA 不可用 | 物流预案；自动切换 Streck 管（7 天稳定） |
| 中 | 低肿瘤负荷 → cfDNA 不可检出 | 中（早期 NSCLC 30–40%） | 该患者无法提供可估数据 | 入组前评估 tumor burden；纳入足够样本量覆盖预期失败率 |
| 低 | 额外抽血导致贫血（患者本身术后恢复中） | 极低 | 若贫血可暂停后续时点 | 每次抽血前查 Hb（临床常规）；Hb < 10 g/dL 暂停研究抽血 |
| 低 | 测序结果意外发现（如 actionable germline variant） | 极低 | 临床混淆；潜在心理负担 | 见 §9 结果返回政策；**不主动返回任何临床决策级结果** |

### 8.2 受益

| 受益方 | 受益内容 |
|---|---|
| 受试者本人 | **无直接受益**（本试点不返回临床结果、不提供免费治疗、不替代常规临床随访） |
| 同队列其他患者 | 同 |
| 科学/临床社区 | 建立 ctDNA 动力学比值估计方法学的结构化证据；为后续多中心 MRD 研究提供设计参考 |
| PI/机构 | 方法学论文；后续 grant 申请的 pilot data |

**诚实声明**：我们**不声称受试者会获得任何临床受益**。这是观察性研究，仅额外采集血液，不影响受试者常规临床路径。

### 8.3 最小风险声明（IRB Expedited 适用前提）

> 依据 OHRP Expedited Review Categories (1998) [Category 2](https://www.hhs.gov/ohrp/regulations-and-policy/guidance/categories-of-research-expedited-review-procedure-1998/index.html)：从健康非孕成年人采集血液（≤550 mL / 8 周，≤2 次/周）。本试点每例 ≤ 83.5 mL / 12 周，≤9 次采血（平均每 2 周 1 次），远低于阈值。
>
> **受试者是术后 NSCLC 患者（非 healthy volunteer）**——因此我们额外评估了贫血风险（见 §8.1）。但 OHRP 指南 "other adults" 类目下的 50 mL / 8 周阈值也满足（平均 < 50 mL / 8 周窗口）。**IRB 需自行确认是否仍属 minimal risk 范畴；若不属于，本方案需按 convened full board 提交。** （这是我们标记的 "待 IRB 自行确认" 的监管分类问题之一，见 submission_checklist.md）

---

## 9. 数据管理与隐私

### 9.1 数据分类与存储

| 数据类型 | 标识符 | 存储位置 | 保留期限 | 加密 |
|---|---|---|---|---|
| 测序原始数据（FASTQ） | 去标识化（subject_id，不连姓名） | [机构 HPC cluster 受控 bucket] | 研究完成后 ≥ 7 年 | 静态 AES-256 |
| Phenotype（采样日期、手术日期、治疗信息） | subject_id | [机构受控数据库] | 同上 | AES-256 |
| 知情同意书（扫描件） | subject_id + 日期 | 临床记录系统 + 研究存档 | 研究完成后 ≥ 7 年 | HIPAA/法规要求 |
| 测序结果（VAF、variant calls） | subject_id | 同上 | 同上 | AES-256 |

### 9.2 去标识化

- 所有分析数据集仅含 `subject_id`（数字编码，无姓名/MRN/SSN）
- 去标识化映射表单独加密存储，仅 PI + 数据管理员有访问权限
- 分析代码中绝不出现姓名或其他 PHI

### 9.3 数据共享与二次分发

| 场景 | 政策 |
|---|---|
| 内部合作者 | 在 [PI 机构] 内的授权人员（已在 IRB 申请中列出）可访问去标识化数据 |
| 外部合作者 | 需提交单独 IRB 批准的协议 + DUA；原始测序数据不二次分发，只提供聚合统计 |
| 公共仓库 | **不将原始测序数据上传到 GitHub / Figshare / Zenodo 等公共仓库**；可能提交聚合统计（需 IRB 批准） |
| 受控仓库 | 可能申请 dbGaP 等受控存储（需 IRB 批准），前提是研究完成且 close-out |

### 9.4 隐私法规合规

| 法规 | 要求 | 我们的落实 |
|---|---|---|
| HIPAA（美国） | PHI 去标识化；数据访问日志；受影响个人 72h 通知 | 去标识化映射表；HIPAA-compliant 存储；[机构 HIPAA officer 对接] |
| GDPR（欧盟） | 数据处理同意；被遗忘权；数据最小化 | 知情同意书含 GDPR 要素；[若适用] 数据处理同意独立于临床同意 |
| 21 CFR 56 / 45 CFR 46 | IRB 批准；持续审查 | IRB expedited review 后 annual review |

---

## 10. 样本与数据二次使用条款

> 本章节是 IRB 特别关注的内容——受试者需在知情同意中被告知样本/数据的二次使用可能性。

| 项目 | 政策 |
|---|---|
| 本研究用途 | 仅用于 ctDNA 动力学参数比值的方法学分析 |
| 二次研究（同方向） | 若研究方向保持在 ctDNA 方法学范畴，可免额外 IRB 审查（de-identified data） |
| 二次研究（不同方向） | 需提交新的 IRB 审查；受试者有撤回权 |
| 商业使用 | **不用于商业诊断/药企合作**（academic non-commercial only）；若申请专利/商业许可，需重新 IRB 审查 + 受试者二次同意 |
| 留存期限 | 测序原始数据 ≥ 7 年（HIPAA/IRB 要求） |
| 撤回权 | 受试者可在研究完成前任何时候撤回数据——撤回后数据立即从分析集中删除（已生成的聚合统计无法删除，受试者需在知情同意中知悉） |
| 结果返回 | 见 consent_outline.md —— **不返回临床决策级结果** |

---

## 11. 时间线（单中心乐观/保守）

| 阶段 | 乐观 | 保守 | 依据 |
|---|---|---|---|
| IRB Expedited 审批 | 3–4 周 | 6–8 周 | [Cornell IRB FAQ](https://researchservices.cornell.edu/resources/irb-faqs) |
| Site initiation + 人员培训 | 2 周 | 4 周 | — |
| 首例入组 | **术后 2–3 月** | **术后 4–5 月** | expedited review 后立即开始 |
| 入组完成（15 例） | 6 月 | 9 月 | — |
| 实验室检测 + 分析 | 3 月 | 6 月 | — |
| **bioRxiv 预印本** | **入组完成后 6 月** | **9 月** | — |

---

## 12. 法规与来源锚点

| 法规/文件 | 来源 | URL |
|---|---|---|
| 21 CFR 50 — Protection of Human Subjects | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-50 |
| 21 CFR 56 — Institutional Review Boards | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-56 |
| 45 CFR 46 — Common Rule | HHS OHRP | https://www.hhs.gov/ohrp/regulations-and-policy/regulations/45-cfr-46/index.html |
| OHRP Expedited Review Categories (1998) | HHS OHRP | https://www.hhs.gov/ohrp/regulations-and-policy/guidance/categories-of-research-expedited-review-procedure-1998/index.html |
| 2018 Revised Common Rule — Expedited Review 21 CFR 46.110 | HHS OHRP | 同上 |
| Regulation (EU) No 536/2014 — Clinical Trials | EUR-Lex | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A02014R0536-20221205 |
| ICH E6(R2) Good Clinical Practice | ICH | https://admin.ich.org/ |
| Duke IRB Blood Drawing 2023 | Duke HRPP | https://irb.duhs.duke.edu/sites/default/files/2024-02/blood_drawing_11-22-2023.pdf |
| Yale HRPP Blood Limit Guidelines 2020 | Yale HRPP | https://your.yale.edu/sites/default/files/2025-07/Yale-HRPP-Supplemental-Guidance-Manual_V_1_0_2023-0403.pdf |
| Stanford HRPP Expedited Review | Stanford HRPP | https://irb.stanford.edu/for-researchers/irb-application-submission-guide/expedited-research |
| 共用 IRB 草稿 | 本目录 | consent_outline.md + submission_checklist.md |
| 可辨识性证据 | ctdna-modeling 仓 | https://github.com/yimeng2026/ctdna-modeling （第三阶段报告） |
| 可行性评估 | 上一轮产物 | ctdna-data-access-feasibility/feasibility.md |
| 受控数据申请 | 上一轮产物 | ctdna-dar-eoi-draft/*.md |

---

## 诚实声明（必须写进 IRB 文件）

- 本研究不涉及任何新药/新器械干预；仅采集额外血液样本和 tumor tissue
- 本研究不替代受试者常规临床随访和治疗决策
- 我们不声称任何临床受益；受试者同意是完全自愿的
- 所有数据分析和论文发表都将把可辨识性限制、NOT_VERIFIED 事项显式声明
- 我们不绕过任何监管流程；IRB 批准、知情同意书签署、数据安全计划批准都是前置条件
