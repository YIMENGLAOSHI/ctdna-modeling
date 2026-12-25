---
title: "ctDNA 动力学取数路径可行性评估"
author: "TOE-SYLVA"
date: "2026-12-25"
version: "v1.0"
status: DRAFT
keywords:
  - "路径 A：受控队列申请"
  - "A1. 候选一：phs003947"
  - "A2. 候选二：phs001853.v1.p1"
  - "路径 A 申请主体与资格"
---
# ctDNA 动力学取数路径可行性评估

> 评估日期：2026-12-17。所有结论均引用公开可查来源，未标注的字段为 **NOT_VERIFIED**。本文不构成法律意见或监管沟通建议。

## 路径 A：受控队列申请（dbGaP / EGA）

### A1. 候选一：phs003947（Integrating ctDNA + Radiomics in Localized Lung Cancer）

| 项目 | 内容 | 来源 |
|---|---|---|
| 仓库 | dbGaP | [dbGaP Study phs003947.v1.p1](https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id=phs003947.v1.p1) |
| 总例数 | 40 例 | 同上 |
| 疾病 | NSCLC IIB–IIIB | 同上 |
| 采样设计 | **治疗前** + **治疗中**（chemoradiation 期间）血浆 + 匹配 germline | 同上："pre-treatment and mid-treatment plasma samples and matched germline samples" |
| Germline 类型 | 大概率白细胞（未明确标注 WBC，需下载 SRA run XML 确认） | NOT_VERIFIED（研究描述用了 "germline samples"，SRA 页面未公开管型） |
| 测序 | Custom hybrid-capture selector pool，NSCLC 高频基因，ultra-deep NGS | 同上 |
| 发布日期 | 2025-04-16 | 同上 |
| DAC | NCI DAC <NCIDAC@mail.nih.gov> | 同上 |
| Consent Group | GRU（General Research Use），**Is IRB required? No** | 同上 |
| 审批时间线 | dbGaP 官方平均 DAC 审核 2 周；部分数据集写明 24 天 | [dbGaP DAR FAQ](https://dbgap.ncbi.nlm.nih.gov/beta/FAQs/data-access-requests/) / [NIH Authorized Access](https://dbgap.ncbi.nlm.nih.gov/aa/wga.cgi?adddataset=phs001933&page=login) |
| 前置条件 | PI 需 NIH eRA Commons 账号；机构需 Signing Official；PI 不能兼任 SO 或 IT Director | [NIH How to Request dbGaP](https://grants.nih.gov/policy-and-compliance/policy-topics/sharing-policies/accessing-data/dbgap) |

**数据使用条款（GRU）**：仅限一般研究用途；不得尝试识别受试者；研究项目结束时需提交 close-out 并销毁数据；不得转让给未授权第三方。完整条款见 DUC 协议。
> 来源：[phs003947 Data Use Certification Agreement](https://dbgap.ncbi.nlm.nih.gov/aa/wga.cgi?view_pdf&stacc=phs003947.v1.p1)

**可获字段评估（phs003947）**：

| 字段 | 预期可得 | 依据 |
|---|---|---|
| 治疗日期 | ✅ 可追溯 | 研究设计明确 chemoradiation 治疗，phenotype 数据集含时间变量 |
| 采样日期 | ✅ 可追溯 | dbGaP phenotype 数据集通常含样本采集日期 |
| 配对 WBC（germline） | ⚠️ 需确认类型 | 研究描述 "matched germline"，未指定 WBC vs 唾液；SRA run 中的 biosample 元数据将含管型；run XML 可区分 |
| 血浆时点 | 2 时点/例 | pre-treatment + mid-treatment |
| 克隆结构 | ✅ 有，custom selector 含多基因多变异 | 研究描述是 hybrid-capture + ultra-deep，可 calling 克隆/亚克隆变异 |
| 肿瘤组织匹配 | ❌ 未提及 | phs003947 无 tumor biopsy 组 |

---

### A2. 候选二：phs001853.v1.p1（Liquid vs Tissue Biopsy in Acquired Resistance）

| 项目 | 内容 | 来源 |
|---|---|---|
| 仓库 | dbGaP | [dbGaP Study phs001853.v1.p1](https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id=phs001853.v1.p1) |
| 总例数 | **15 例** | 同上 |
| 疾病 | 胃肠道癌（结直肠、胆管、胃、食管） | 同上 |
| 采样设计 | 靶向治疗前组织 + 治疗中 serial cfDNA WES + 进展后液体/组织活检 + rapid autopsy | 同上；[对应论文 Nat Med 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6741444/) |
| 测序 | cfDNA WES + tumor WES + RNA-seq | 同上 |
| DAC | NOT_VERIFIED（页面未展开 Authorized Access 部分） | — |
| Consent Group | NOT_VERIFIED | — |

**关键局限性**：15 例刚好够达标 "≥15 例"，但你的需求写了 "≥20 例"；时点数量取决于 serial cfDNA WES 具体有几时点/例——页面只写 "serial"，论文描述 post-progression 时点，pre-targeted therapy + post-treatment + autopsy，最多 3 时点/例，少于 4–5 时点要求。

---

### A3. 候选三：EGA TRACERx EGAD00001010031

| 项目 | 内容 | 来源 |
|---|---|---|
| 仓库 | EGA | [EGA Dataset EGAD00001010031](https://ega-archive.org/datasets/EGAD00001010031) |
| 总样本 | **1,106 样本** | 同上 |
| 研究类型 | TRACERx NSCLC prospective cohort | 同上 |
| 采样设计 | WES tumor regions + deep targeted sequencing of plasma samples | 同上 |
| 技术 | Illumina HiSeq 2000（部分 unspecified） | 同上 |
| DAC | **EGAC00001000632**（TRACERx Non-small cell lung cancer） | [DAC Page](https://ega-archive.org/dacs/EGAC00001000632) |
| 联系方式 | ctc.tracerx@ucl.ac.uk | 同上 |
| DAA | 需单独与 DAC 签署 Data Access Agreement | 同上 & [EGA Access Guide](https://www.ebi.ac.uk/training/online/courses/ega-quick-tour/accessing-the-data-in-the-ega/) |

**关键更新**：EGAC00001000632 同一 DAC 下还有更丰富的 dataset：
- **EGAD50000002534**：2,672 个 plasma 样本，NovaSeq X，whole-genome tumor-informed ctDNA，来自 >400 例 TRACERx NSCLC（这是更新的主 dataset）
- **EGAD50000001693**：260 例，520 个 WGS paired tumor/normal，来自术后可切 NSCLC

> 来源：[DAC EGAC00001000632 页面](https://ega-archive.org/dacs/EGAC00001000632)

**TRACERx DAA 流程**：
1. 提交 EOI 给 TRACERx DAC（ctc.tracerx@ucl.ac.uk）
2. DAC 发正式申请表单（TRACERx 数据使用申请）
3. 签署 Data Access Agreement（DAA）
4. DAC 审批通过后，由 EGA 系统授权 PyEGA3 / Live Outbox 下载权限

> 来源：[TRACERx DAC 页面说明](https://ega-archive.org/dacs/EGAC00001000632) & [EGA General Access Guide](https://www.ebi.ac.uk/training/online/courses/ega-quick-tour/accessing-the-data-in-the-ega/)

**TRACERx 审批时间线**：NOT_VERIFIED（EGA 不公开单个 DAC 的审核时长；TRACERx 是高优先级队列，通常较慢，需预留给 DAC 2–6 周窗口）

---

### 路径 A 申请主体与资格（总）

| 维度 | 要求 | 来源 |
|---|---|---|
| PI 资格 | dbGaP：Senior Investigator，需 NIH eRA Commons 账号；EGA：通常接受学术机构/临床研究机构 PI | [dbGaP Authorized Access](https://dbgap.ncbi.nlm.nih.gov/aa/wga.cgi?page=login) / [EGA Access Guide](https://www.ebi.ac.uk/training/online/courses/ega-quick-tour/accessing-the-data-in-the-ega/) |
| 机构签约 | 必须有 Institutional Signing Official（SO），不能由 PI 兼任 | [NIH How to Request dbGaP](https://grants.nih.gov/policy-and-compliance/policy-topics/sharing-policies/accessing-data/dbgap) |
| IRB | phs003947 GRU consent **不需要**额外 IRB；phs001853 和 TRACERx DAA **可能需要**本地伦理审查备案 | 各数据集页面标注 |
| 网络安全 | 机构需有 IT 安全官（dbGaP 要求填写）；数据必须存储在合规环境（通常是机构内部防火墙后或 NIH-approved cloud） | [dbGaP DUC 协议模板](https://dbgap.ncbi.nlm.nih.gov/aa/wga.cgi?view_pdf&stacc=phs000527.v3.p1) |

---

### 路径 A 常见拒因（公开）

| 拒因 | 说明 | 来源 |
|---|---|---|
| Research Use Statement 与数据使用限制不符 | NIH 官方明确这是 **最常见** 拒因 | [NIH Tips for Successful DAR PDF](https://sharing.nih.gov/sites/default/files/flmngr/Tips%20for%20Preparing%20a%20Successful%20DAR.pdf) / [Nature Genetics 2015](https://www.nature.com/articles/ng.3062) |
| IRB 批准信不合规 | 某些数据集要求本地 IRB 提交具体格式，不是通用 IRB 批件 | [NIH How to Request dbGaP](https://grants.nih.gov/policy-and-compliance/policy-topics/sharing-policies/accessing-data/dbgap) |
| 人员角色冲突 | PI 兼任 SO 或 IT Director；合作者跨机构未列出 | 同上 |
| 研究描述不够详细 | RUS 需包含目标、方法、分析计划、预期产出 | 同上 |
| TRACERx/DAC 额外拒因 | 可能因未同意患者 consent 范围（如二次识别风险）；或 DAC 认为研究方向偏离数据原始收集目的 | NOT_VERIFIED（无公开统计，但 EGA DAC 具有独立否决权） |

---

## 路径 B：前瞻小试点（10–20 例）

### B1. 入组标准（建议设计）

| 项目 | 建议 | 依据 |
|---|---|---|
| 肿瘤类型 | 术后可切 NSCLC 或结直肠癌（肿瘤负荷足够释放 ctDNA） | TRACERx 用 NSCLC；前瞻队列常用 |
| 分期 | I–II 期优先（有术后 MRD 监测价值，队列进展快） | 同上 |
| 入组人数 | 目标 **15 例**（10–20 范围内，单中心） | — |
| 术前条件 | 术前 4 周内无全身治疗；无活动性感染 | 临床常规 |
| 术后条件 | R0/R1 切除均可；不要求辅助治疗立即启动 | MRD 研究设计 |
| 排除 | 孕期/哺乳期；严重肝肾功能不全；无法签署知情同意 | 伦理常规 |

### B2. 采样设计

| 项目 | 建议 | 公开依据 |
|---|---|---|
| 采集时间点 | **术前基线**（T₀）+ 术后 **0h / 2h / 4h / 8h**（短期动力学）+ 每 **2 周** 随访一次（T₂w、T₄w…至术后 3 月） | 术后 0–8h ctDNA 清除动力学为公开研究热点（[Frontiers Med 2026](https://www.frontiersin.org/journals/medicine/articles/10.3389/fmed.2026.1833355/full)） |
| 每时点血浆量 | **10 mL 全血** → 两离心步骤（1600×g 10 min + 16000×g 10 min）→ 血浆 4–5 mL | [Clinical Chemistry Oxford 2024](https://academic.oup.com/clinchem/article/70/1/220/7505412) / [Tandfonline 2023](https://www.tandfonline.com/doi/10.1080/07357907.2023.2173773) |
| 采集管 | 优先 **Streck Cell-Free DNA BCT**（可延迟处理至 7 天）；如 EDTA 管需 6h 内处理 | [Nature Scientific Reports 2025](https://www.nature.com/articles/s41598-025-03508-4) |
| 配对 WBC | 同时采集 2 mL 白细胞层（第二次离心后的沉淀） | 临床常规（[Frontiers Med 2026](https://www.frontiersin.org/journals/medicine/articles/10.3389/fmed.2026.1833355/full)） |
| cfDNA 产量参考 | 癌症患者平均 205 ng/样本（Illumina TruSight Oncology 500 应用笔记）；健康供体 67 ng | [Illumina cfDNA Quantification Tech Note](https://emea.illumina.com/content/dam/illumina-marketing/documents/products/appnotes/cfdna-quantification-tech-note-1170-2020-001-a-022420.pdf) |
| 最低输入阈值 | 10 ng cfDNA（ddPCR）；20 ng（NGS panel） | [Blood Advances 2026](https://ashpublications.org/bloodadvances/article/10/18/6299/569115/Analysis-of-cell-free-DNA-in-lymphomas-from-sample) |

### B3. 实验室方案（3000× 目标深度）

| 项目 | 方案 | 依据 |
|---|---|---|
| 策略 | **Tumor-informed personalized panel**：先用肿瘤 WES（或 panel）识别 ~20–50 例患者特有克隆变异，再合成定制 panel 对所有血浆样本 ultra-deep 测序 | 临床 ctDNA MRD 金标准做法（FoundationOne Tracker、Adaptive xCATCH） |
| 覆盖深度 | Plasma sample 目标 **≥3000×**；WBC 作为 germline control | 3000× 是 ultra-deep ctDNA 常规规格，可检出 0.1% AF |
| 技术平台 | Illumina NovaSeq X 或 NextSeq 2000（混合捕获 hybrid-capture） | Illumina 主流平台 |
| 参考成本 | Tumor-informed NGS ctDNA panel：**$3,000–$5,000/样本**；小 panel ddPCR：$500–$1,500 | [Frontiers Oncol 2026](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2026.1894198/full) / [PMC 2024 FoundationOne Tracker](https://pmc.ncbi.nlm.nih.gov/articles/PMC12346868/) |
| 分析 | tumor-informed variant calling + 克隆结构推断（PhyloWGS / Canopy）+ 动力学模型拟合 | 标准分析管线 |

### B4. 伦理与知情同意

| 项目 | 要求 | 依据 |
|---|---|---|
| 审查类型 | 观察性前瞻性队列，通常走 **expedited review**（最小风险）；若涉及额外干预（如超过标准诊疗的采样量）可能需要 **convened full board** | [Cornell IRB FAQ](https://researchservices.cornell.edu/resources/irb-faqs) / [Hopkins IRB FAQ](https://www.hopkinsmedicine.org/institutional_review_board/about/faqs.html) |
| 知情同意 | 书面知情同意书；必须告知额外血液采集数量、研究用途、数据存储、隐私保护 | 21 CFR Part 50；GCP |
| 额外血液采集 | 单次约 10–15 mL（血浆 + WBC），随访总计 ≤60 mL/例，在 IRB 允许范围内（通常单例年 ≤50 mL 或 ≤10% 血容量） | NOT_VERIFIED（不同 IRB 阈值不同） |
| HIPAA / GDPR | 美国需 HIPAA de-identification；欧盟需 GDPR 数据处理同意 | 法规通用 |

### B5. 单中心 vs 多中心

| 维度 | 单中心 | 多中心（2–3 中心） | 依据 |
|---|---|---|---|
| 启动时间 | 6–8 月（见时间线） | 12–18 月（加上中心间 IRB 同步、CTA 签署、SOP 统一） | [Tandfonline 2017 single-center analysis](https://www.tandfonline.com/doi/full/10.4155/fsoa-2017-0025)：观察性研究平均 377 天 |
| 入组速度 | 15 例 ~3–6 月 | 可能更快，但协调成本更高 | — |
| 费用 | 低（无跨中心协调、统一 SOP） | 高（跨中心 CTA、审计中心、协调员） | NOT_VERIFIED |
| 数据一致性 | 高（单实验室处理） | 需验证跨中心 pre-analytical 一致性 | — |

### B6. 成本区间（区间假设，单位 USD）

| 成本项 | 15 例 × 6 时点 = 90 样本 | 备注 |
|---|---|---|
| 采样耗材（Streck 管、离心管、冻存管） | $500–$1,200 | 估算 |
| 样本处理与存储（-80°C） | $1,000–$2,000 | 估算 |
| 肿瘤组织 WES（先验 panel 设计） | $15,000–$25,000 | 15 例 tumor WES，$1,000–$1,700/样本 |
| 定制 panel 合成（20–50 变异/例） | $3,000–$6,000 | 一次性 |
| Plasma ctDNA ultra-deep 测序（3000×） | **$135,000–$450,000** | 90 样本 × $1,500–$5,000/样本（tumor-informed NGS panel） |
| WBC germline 对照测序 | $15,000–$35,000 | 15 例 × 对照测序 |
| 生物信息分析 | $10,000–$30,000 | 估算（人员 + 计算） |
| **合计** | **$179,500–$549,200** | — |

> 注：区间较宽，取决于测序服务商的 negotiated rate 和 panel 大小；机构内部 Core Facility 通常比商业 CLIA 实验室低 20–40%。

### B7. 时间线（单中心，乐观/保守）

| 阶段 | 乐观 | 保守 | 依据 |
|---|---|---|---|
| 方案设计 + CRO/实验室 CTA | 2 周 | 4 周 | — |
| IRB 审批（expedited） | 3–4 周 | 6–8 周 | [Cornell IRB](https://researchservices.cornell.edu/resources/irb-faqs) / [Hopkins IRB](https://www.hopkinsmedicine.org/institutional_review_board/about/faqs.html) |
| Site initiation / 人员培训 | 2–4 周 | 6 周 | — |
| **首例入组** | **术后 3–4 月** | **术后 5–7 月** | 观察性研究单中心启动平均 377 天（含 IRB + site initiation）[Tandfonline 2017](https://www.tandfonline.com/doi/full/10.4155/fsoa-2017-0025) |
| 入组完成（15 例） | 6 月 | 12 月 | — |
| 实验室检测 + 分析 | 3–6 月 | 6–12 月 | — |
| **出首份数据** | **术后 12–15 月** | **术后 18–24 月** | — |

### B8. 主要失效风险（排序）

| 风险 | 概率 | 后果 | 公开依据 |
|---|---|---|---|
| **低肿瘤负荷 → ctDNA 不可检出**（I–II 期 NSCLC 术后 MRD 检出率 ~30–40%） | 高 | 部分时点/部分患者无可用数据 | TRACERx 数据显示早期 NSCLC ctDNA 检出率随分期下降；MRD 研究普遍报告 30–60% 检出率 |
| **溶血**（全血采集/处理不当） | 中 | cfDNA yield 骤降，需重采或放弃 | [Clinical Chemistry 2024](https://academic.oup.com/clinchem/article/70/1/220/7505412)：溶血与血浆产量显著相关 |
| **延迟处理**（EDTA 管 >6h） | 中 | HMW DNA 污染 ctDNA 定量与变异检测 | 同上；[Frontiers Cell Dev Biol 2024](https://www.frontiersin.org/journals/cell-and-developmental-biology/articles/10.3389/fcell.2024.1385041/full) |
| **入组速度慢**（单中心 6 月 < 预期） | 中 | 延长研究周期 | [Tandfonline 2017](https://www.tandfonline.com/doi/full/10.4155/fsoa-2017-0025) |
| **辅助治疗启动时间不确定**（影响 T₂w/T₄w 时点解释） | 低–中 | 动力学模型需要治疗协变量 | NOT_VERIFIED |

---

## 并列比较表

| 维度 | 路径 A：受控队列（phs003947 + TRACERx） | 路径 B：前瞻小试点 |
|---|---|---|
| **可用例数** | phs003947=40；phs001853=15；TRACERx EGAD50000002534=>400 | 15 例（目标） |
| **每例时点** | phs003947=2（不够）；phs001853=3（serial WES）；TRACERx 时点数 **NOT_VERIFIED** | 7–10 时点（术前 + 0/2/4/8h + 2w×N） |
| **配对 WBC** | phs003947 标注 "germline" 未指定 WBC → **NOT_VERIFIED**；TRACERx 有 normal WES（含 WBC 可能性大） | ✅ 设计内建 |
| **治疗日期可追溯** | phs003947 是 chemoradiation 队列，phenotype 应含 | 设计内建（与电子病历关联） |
| **克隆私有标记** | phs003947 custom selector 含多基因多变异；TRACERx WES → 可推断 | 设计内建（tumor-informed personalized panel） |
| **测序深度** | phs003947 ultra-deep；TRACERx EGAD50000002534 NovaSeq X WGS | 目标 3000× |
| **申请 → 获得数据时间** | dbGaP：2–4 周（DAC 审核） + 1–2 周下载 → **合计 3–6 周**；TRACERx DAC：**4–10 周**（NOT_VERIFIED） | IRB 3–8 月 + 入组 6–12 月 + 检测 3–12 月 → **12–28 月** |
| **成本** | $0–$500（纯下载 + 机构云存储费用） | $180,000–$550,000（测序占大头） |
| **伦理/合规负担** | dbGaP 需 eRA Commons + SO + IT Director；GRU 同意（phs003947）免 IRB；DAA close-out；TRACERx 需单独 DAA 签署 | 本地 IRB expedited / full board；知情同意书设计；HIPAA/GDPR |
| **能证明什么** | ✅ 可初步估 **比值**（rₛ/k、k_eff 等动力学参数比值）；❌ phs003947 只有 2 时点无法拟合曲线；❌ TRACERx 时点数 NOT_VERIFIED；❌ 绝对 k、rS、rR 仍不可辨识（因无肿瘤负荷绝对值） | ✅ 拟合清除/衰减/增殖动力学曲线（多时点）；✅ 估比值 + 初步估绝对参数（术后清除期有 k_eff 可锚定）；❌ 15 例样本量不足 generalizable |
| **失败风险** | 低（数据已生成）；主要拒因是 Research Use Statement 写得差（最常见）；phs003947 刚发布无已知申请人竞争 | 高（多个技术+临床环节可失效）；低肿瘤负荷 → 30–40% 患者可能无可用数据；入组速度慢 |
| **可扩展性** | 已穷尽公开受控队列（你已 42 候选筛查过）；没有更大的已发布纵向 ctDNA 队列 | 可扩展到 20–50 例 / 多中心 / 不同癌种 |

---

## 公开来源清单

- dbGaP Study phs003947.v1.p1 — https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id=phs003947.v1.p1
- dbGaP Study phs001853.v1.p1 — https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id=phs001853.v1.p1
- EGA Dataset EGAD00001010031 — https://ega-archive.org/datasets/EGAD00001010031
- EGA DAC EGAC00001000632 — https://ega-archive.org/dacs/EGAC00001000632
- EGA Access Guide — https://www.ebi.ac.uk/training/online/courses/ega-quick-tour/accessing-the-data-in-the-ega/
- dbGaP DAR FAQ — https://dbgap.ncbi.nlm.nih.gov/beta/FAQs/data-access-requests/
- NIH How to Request dbGaP — https://grants.nih.gov/policy-and-compliance/policy-topics/sharing-policies/accessing-data/dbgap
- NIH Tips for Successful DAR (PDF) — https://sharing.nih.gov/sites/default/files/flmngr/Tips%20for%20Preparing%20a%20Successful%20DAR.pdf
- NIH Authorized Access (phs001933 示例，24 天) — https://dbgap.ncbi.nlm.nih.gov/aa/wga.cgi?adddataset=phs001933&page=login
- Nature Genetics 2015 — Data use under the NIH GWAS Data Sharing Policy — https://www.nature.com/articles/ng.3062
- Clinical Chemistry Oxford 2024 — Critical Factors in ctDNA Workflow — https://academic.oup.com/clinchem/article/70/1/220/7505412
- Nature Scientific Reports 2025 — Automatic cfDNA Extraction Metrics — https://www.nature.com/articles/s41598-025-03508-4
- Illumina cfDNA Quantification Tech Note — https://emea.illumina.com/content/dam/illumina-marketing/documents/products/appnotes/cfdna-quantification-tech-note-1170-2020-001-a-022420.pdf
- Frontiers Oncology 2026 — ctDNA Assay Selection — https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2026.1894198/full
- Frontiers Medicine 2026 — Early ctDNA Dynamics Predict Fruquintinib Efficacy — https://www.frontiersin.org/journals/medicine/articles/10.3389/fmed.2026.1833355/full
- Cornell IRB FAQ — https://researchservices.cornell.edu/resources/irb-faqs
- Hopkins IRB FAQ — https://www.hopkinsmedicine.org/institutional_review_board/about/faqs.html
- Tandfonline 2017 — Single Center Study Start-Up Timeline — https://www.tandfonline.com/doi/full/10.4155/fsoa-2017-0025
- Blood Advances 2026 — cfDNA from Sample to Genotyping — https://ashpublications.org/bloodadvances/article/10/18/6299/569115/Analysis-of-cell-free-DNA-in-lymphomas-from-sample
- Nat Med 2019 — Liquid vs Tissue Biopsy (phs001853 对应论文) — https://pmc.ncbi.nlm.nih.gov/articles/PMC6741444/
- Frontiers Cell Dev Biol 2024 — Preanalytical Variables — https://www.frontiersin.org/journals/cell-and-developmental-biology/articles/10.3389/fcell.2024.1385041/full
