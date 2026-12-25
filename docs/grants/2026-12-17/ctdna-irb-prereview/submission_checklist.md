---
title: "IRB / Ethics Committee Expedited 预审提交清单与监管分类说明"
author: "TOE-SYLVA"
date: "2026-12-25"
version: "v1.0"
status: DRAFT
keywords:
  - "常见附件清单"
  - "Expedited Review 类别适用性说明"
  - "需要机构自行确认的监管分类问题"
  - "1 研究性质分类"
---
# IRB / Ethics Committee Expedited 预审提交清单与监管分类说明

> 本文档覆盖 **美国（IRB / OHRP / FDA）** 和 **欧盟（Ethics Committee / Regulation 536/2014）** 两套监管框架，jurisdiction 未定，两套口径均列出并标注 `[待选]`。
> **本文档不代替机构做监管判断**——最终分类必须由机构 IRB Office / Ethics Committee Legal Advisor 确认。
> 起草日期：2026-12-17。

---

## 1. 常见附件清单（IRB/Ethics Committee 通常要求）

| # | 附件 | 是否必需 | 本研究状态 | 来源/模板 |
|---|---|---|---|---|
| 1 | **完整研究方案（Protocol）** | ✅ 必需 | 本目录 `protocol_synopsis.md` 为**摘要**；需扩写为完整 Protocol（含 SOPs、统计分析 plan、CRFs 草案） | IRB 模板；或扩展本目录 synopsis |
| 2 | **知情同意书草稿（Consent Form Draft）** | ✅ 必需 | 本目录 `consent_outline.md` 为**要素清单**；需扩写为 IRB 格式的完整知情同意书（按 21 CFR 50 / GCP E6 要素撰写） | IRB Office 知情同意书模板 |
| 3 | **同意书的非技术摘要（Plain Language Consent）** | ✅ 必需（大多数 IRB） | **NOT_VERIFIED**（需按 IRB 要求撰写：≤8th grade reading level） | IRB 模板；[HHS Plain Language Consent Resources](https://www.hhs.gov/ohrp/education-and-outreach/plain-language/index.html) |
| 4 | **研究者简历（PI CV）** | ✅ 必需 | `[PI 姓名] CV（需机构 HR 签字确认任职状态）` | 机构标准格式 |
| 5 | **Sub-Investigator 清单与资质** | ✅ 必需 | `[所有参与人员：MD/PhD/RN/RCT 资质、GCP 培训证书、COI 声明]` | 机构标准格式 |
| 6 | **GCP 培训证书** | ✅ 必需（GCP 要求） | **NOT_VERIFIED**（所有参与人员需完成 GCP 培训；OHRP / NIH 提供免费在线培训） | [OHRP Human Subjects Research Training](https://www.hhs.gov/ohrp/education-and-outreach/training/index.html) |
| 7 | **机构审查委员会 / Ethics Committee 审查申请表单** | ✅ 必需 | `[机构 IRB Office 标准表单；需填写研究标题、PI、风险等级、审查类别、法规框架等]` | IRB Office 提供 |
| 8 | **招募材料（Recruitment Flyer / 广告）** | ✅ 必需 | **NOT_VERIFIED**（招募材料需经 IRB 审阅：不得含有疗效/受益声明；不得有诱导性语言） | IRB 模板 |
| 9 | **排除/纳入标准检查表（Eligibility Screening Log）** | 通常必需 | **NOT_VERIFIED**（需设计 CRF 字段：AJCC 分期、ECOG、术前抽血确认、知情同意签字记录） | IRB 模板或自建 |
| 10 | **数据安全与隐私保护计划（Data Safety Plan）** | ✅ 必需（HIPAA/GDPR 要求） | 需撰写：去标识化方法、存储位置、加密方案、访问控制、备份/销毁流程、违反响应程序 | [HHS Data Security Plan Guidance](https://www.hhs.gov/ohrp/sachrp-website/) |
| 11 | **HIPAA Privacy Authorization（仅美国）** | ✅ 必需（若受试者 PHI 被访问） | **NOT_VERIFIED**（本研究去标识化后可能不需要，但 IRB 需确认） | IRB 模板 |
| 12 | **检测实验室资质** | ✅ 必需 | **NOT_VERIFIED**（若使用外部测序实验室：需提供 CLIA 编号 / ISO 15189 资质；机构 Core Facility 需提供设备校准记录） | IRB 通常要求 |
| 13 | **样本处理 SOPs（Standard Operating Procedures）** | ✅ 必需 | **NOT_VERIFIED**（需涵盖：采集 → 离心 → 分装 → 冻存 → cfDNA 提取 → 建库 → 测序 → 数据交付） | 实验室内部 SOP |
| 14 | **冲突利益声明（Conflict of Interest Disclosure）** | ✅ 必需 | **NOT_VERIFIED**（PI 和所有 Sub-Investigator 需披露：股东权益、专利、咨询合同等；本研究学术性质，大概率无冲突但仍需声明） | IRB 模板 |
| 15 | **保险/赔偿政策（Insurance / Indemnification）** | 视情况 | **NOT_VERIFIED**（若机构有 blanket policy，需提供证明；若无，需说明研究不提供额外保险） | IRB Office 提供 |
| 16 | **Blood Drawing Justification Sheet** | 通常必需 | 本目录 `protocol_synopsis.md` §4.4 已提供 volume vs IRB 阈值对照表；单独抽一页附件给 IRB | IRB 模板 |
| 17 | **Statistical Analysis Plan（SAP）** | 通常必需 | **NOT_VERIFIED**（需扩写：样本量依据、endpoint 定义、主要/次要分析方法、协变量、缺失数据处理、多重检验控制） | [FDA 统计原则](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/statistical-principles-clinical-trials) |
| 18 | **IRB Expedited Review Category Justification** | ✅ 必需（下节详述） | 本目录 §2 提供草稿 | — |
| 19 | **ClinicalTrials.gov 注册计划（仅美国）** | 视情况（观察性研究通常不需要） | **NOT_VERIFIED**（若需注册：https://clinicaltrials.gov 注册 ID NCT[待填]） | [ClinicalTrials.gov Registration](https://prsinfo.clinicaltrials.gov/) |
| 20 | **PharmacoVigilance 计划（仅临床试验）** | 不适用 | 本研究是观察性队列，非临床试验，通常不需要 | — |

---

## 2. Expedited Review 类别适用性说明（需 IRB 自行确认）

### 2.1 OHRP Expedited Review Categories（1998，9 类，美国 45 CFR 46.110 / 21 CFR 56.110）

> OHRP 明确规定：**Expedited review 仅适用于 no greater than minimal risk** 的研究；且随机分配到治疗组的研究不符合 expedited（UCSF IRB FAQ）。本研究是观察性队列，无随机分配。

| OHRP Category | 描述 | 本研究匹配度 | 置信度 | 备注 |
|---|---|---|---|---|
| **Category 2** | "(a) Collection of blood samples by finger stick, heel stick, ear stick, or venipuncture as follows: from healthy, nonpregnant adults who weigh at least 110 pounds" | **高度匹配** | 高 | venipuncture from adults（受试者是 NSCLC 术后患者，但 OHRP 其他机构指南将 "other adults" 阈值 50 mL/8周 也给了 |
| **Category 5** | "(b) Research involving materials (data, documents, records, or specimens) that have been collected, or will be collected solely for non-research purposes (such as medical treatment or diagnosis)." | **匹配** | 中 | Tumor tissue 和 WBC 采集的临床常规部分算这个；但**额外血液采集**部分不属此类 |
| Category 6 | "(b) Collection of data from voice, video, digital, or image recordings made for research purposes." | 不适用 | — | — |
| Category 8 | "(d) Research involving individual or group interviews and/or focus groups." | 不适用 | — | — |
| **Category 9** | "(e) Research involving behavioral interventions to subjects." | **不适用** | — | 本研究无干预 |
| Category 1/3/4/7 | 其他 | 不适用 | — | 涉及危险物质、饮食摄入、生理数据等 |

**初步判定**：本研究主要匹配 **Category 2 + Category 5** 的组合。但 **IRB 必须自行确认**：

| 待 IRB 自行判断的问题 | 为什么关键 | 依据 |
|---|---|---|
| **受试者是否属于 "minimal risk" 范畴？** | OHRP Category 2 的前提是 "no greater than minimal risk"；受试者是术后 NSCLC 患者（非 healthy volunteer），IRB 需评估额外抽血（≤83 mL）是否仍属 minimal risk | OHRP 1998 guidance "Activities listed should not be deemed to be of minimal risk simply because they are included on this list" |
| **若 IRB 判定为 > minimal risk，是否仍可用 expedited？** | OHRP 规则：只有 minimal risk 研究才能 expedited | 45 CFR 46.110 |
| **是否有 "random assignment to treatment"？** | 若是，不允许 expedited | UCSF IRB FAQ |

### 2.2 欧盟 Ethics Committee Review（非 expedited 术语，使用 Amendment / Substantial Amendment 分类）

欧盟 Regulation (EU) No 536/2014 **没有美国式的 "expedited review" 术语**，但有类似的简化审查路径（Amendment 类）：

| 场景 | 审查速度 | 本研究匹配 | 依据 |
|---|---|---|---|
| 全新研究（初始授权） | 最长 60 天（Article 7） | **NOT_VERIFIED** | 若本研究被归类为 "clinical trial"，需走完整授权流程 |
| 实质性 Amendment | 60 天内 | 不适用（本研究是初始提交） | Regulation 536/2014 Article 8 |
| 非实质性 Amendment | 通常 30 天内 | 不适用 | 同上 |
| 观察性队列（非 CTIS 注册） | 由成员国法律规定 | **NOT_VERIFIED**（不同成员国差异大） | Regulation 536/2014 主要覆盖 medicinal product trials |

**欧盟监管分类的关键待确认问题**：

| 问题 | 影响 |
|---|---|
| **本研究是否被成员国法律定义为 "clinical trial"？** | 若是 → 需注册到 CTIS（Clinical Trials Information System），走 60 天完整授权；若不是（仅观察性队列 + 非 medicinal product intervention）→ 走当地 REC（Research Ethics Committee）的标准队列审查流程 |
| **是否涉及 GDPR 数据处理？** | 是 → 需提交 Data Protection Impact Assessment（DPIA）或简化处理同意 |
| **是否需要 EudraCT / CTIS 注册？** | 若有任何 medicinal product intervention（哪怕只是观察已上市药物）→ 可能需要 |

---

## 3. 需要机构自行确认的监管分类问题（逐项列出）

> 以下问题**不在我们的专业范围内**，IRB Legal Advisor 必须逐一回答。每项的 "是/否" 决定了后续的审查路径、附件清单和 SOP 要求。

### 3.1 研究性质分类

| # | 问题 | 可能的回答 | 后果 |
|---|---|---|---|
| Q1 | 本研究是否属于 FDA 定义的 **clinical investigation**？ | 是/否/可能 | 是 → 需申请 IND（Investigational New Drug）或 510(k) 器械豁免；否 → 仅 IRB review |
| Q2 | 本研究是否被欧洲 REC 定义为 **clinical trial**？ | 是/否/可能 | 是 → 需 CTIS 注册 + 60 天完整授权 |
| Q3 | 本研究是否涉及 **investigational drug or device**？ | 否（我们只用了商业测序实验室 / Core Facility） | — |
| Q4 | 本研究是否属于 **observational study**（与 intervention clinical trial 对立）？ | 是 | 观察性研究通常不需要 IND / CTIS，但仍需 IRB 批准 |
| Q5 | 本研究是否需要 **ClinicalTrials.gov** 注册？ | 通常不需要（非 intervention、仅观察性队列）；但 NIH-funded 研究可能被要求 | [ClinicalTrials.gov Eligibility](https://prsinfo.clinicaltrials.gov/eligibilityandrequirements.html) |

### 3.2 审查路径选择

| # | 问题 | 待选答案 | 依据 |
|---|---|---|---|
| Q6 | **美国**：IRB 最终判定的审查类别 | Expedited Category 2 + Category 5 / Convened Full Board | 取决于 minimal risk 判定 |
| Q7 | **欧盟**：REC 最终判定的审查类别 | 标准队列审查 / 完整临床试验授权 | 取决于是否被定义为 clinical trial |
| Q8 | 是否需要 **local IRB 审批**（除牵头 IRB 外）？ | 单中心通常不需要；多中心需要 | NOT_VERIFIED（目前计划单中心） |

### 3.3 样本与数据的监管分类

| # | 问题 | 后果 |
|---|---|---|
| Q9 | 本研究的 **genomic data** 是否需要提交到 dbGaP / EGA 等受控仓库？ | 是 → 额外受控访问协议；否 → 机构内部受控存储即可 |
| Q10 | 本研究采集的样本是否属于 **Human Biological Materials (HBMs)** 且需要额外的生物库合规管理？ | 是 → 需额外的 Material Transfer Agreement / 样本银行 IRB 批准 |
| Q11 | 是否涉及 **international sample/data transfer**？ | 是 → 需 GDPR 数据处理契约（Data Processing Agreement）或等价安排 |

### 3.4 其他法规合规

| # | 问题 | 依据 |
|---|---|---|
| Q12 | 是否需要 **FDA IND 豁免（IND Exemption）**？ | 若测序结果不会用于临床决策（我们的政策）→ 可能不需要；但 IRB Legal 需确认 |
| Q13 | 是否涉及 **CLIA-waived testing**？ | 本研究测序是 research use only，不属 CLIA 监管；但需在知情同意中声明 "not CLIA-validated" |
| Q14 | 若受试者有 **access to their research data** 的请求（HIPAA right of access / GDPR data subject rights），我们的响应程序是什么？ | 需提前制定响应 SOP |
| Q15 | 是否需要 **annual continuing review**？ | Expedited review 的研究仍需 annual continuing review（OHRP 2018 规则） |

---

## 4. Expedited Review 适用性论证（可直接粘贴进 IRB 申请表单）

> 以下是标准化的 Expedited Review 合理性论证，供 PI 在 IRB 申请表单的 Expedited Category Justification 栏填写。

### 4.1 美国（OHRP 规则）

> **Expedited Review Category Justification**
>
> This observational prospective cohort research [protocol ID: 待填] proposes to collect an additional ≤ 83.5 mL of blood per subject over a 12-week period, via venipuncture at up to 9 time points (preoperative baseline + postoperative 0/2/4/8h + every-2-week follow-up), from 15 adult subjects (≥18 years, ≥ECOG 0/1) with resectable stage I–II NSCLC undergoing surgical resection at [PI 所在机构].
>
> We request **Expedited Review under OHRP Category 2** (45 CFR 46.110 / 21 CFR 56.110), which covers blood collection by venipuncture as a minimal risk procedure. Category 2 blood-drawing thresholds used by peer institutions (Duke HRPP, Yale HRPP, Stanford HRPP) are: (a) 550 mL in 8 weeks (≤2x/week) for healthy nonpregnant adults ≥110 lbs; and (b) the lesser of 50 mL or 3 mL/kg in 8 weeks (≤2x/week) for "other adults." Our protocol collects ≤83.5 mL total over 12 weeks, with average collection frequency ≤ 2x/week. In any rolling 8-week window, total volume ≤ 50 mL (the "other adults" ceiling). For a typical 68-kg subject, 83.5 mL ≈ 1.23 mL/kg, well below 3 mL/kg. We acknowledge the OHRP rule that category listing does not automatically confer minimal risk; our risk assessment (protocol §8) identifies only minimal risks (venipuncture discomfort, transient dizziness, 研究数据不用于临床决策) and implements safeguards (experienced phlebotomists, post-draw observation, Hb check prior to each draw). We additionally request **Category 5** eligibility for tumor tissue that would be collected for non-research clinical purposes.
>
> This study is **observational (no random assignment to treatment)** and does not involve therapeutic intervention. All research procedures supplement, rather than replace, standard clinical care.
>
> **Defer to IRB discretion**: Because our subjects are postoperative NSCLC patients (not "healthy volunteers" per Category 2's primary wording), we acknowledge that the IRB may consider a Convened Full Board review if it determines the risk exceeds minimal. We will promptly provide any additional information requested.

### 4.2 欧盟（非 expedited 术语，供 Ethics Committee 申请）

> **研究性质与审查路径说明（欧盟 REC）**
>
> This observational prospective cohort study [待填] collects additional blood samples (≤83.5 mL per subject over 12 weeks) and tumor tissue (routine clinical sampling) from 15 adult subjects undergoing surgical resection for NSCLC at [PI 所在机构, 欧盟成员国]. The research hypothesis is methodological: validating clonal ctDNA kinetic ratio estimation, with **no therapeutic intervention** and **no clinical decision-making use of research data**.
>
> We request standard observational cohort review under [member state law 待填]. This study is not an interventional clinical trial as defined in Regulation (EU) No 536/2014 Article 2, as it does not involve administration of an investigational medicinal product. Therefore, CTIS registration may not be required—we defer to the Ethics Committee and national competent authority (NCA) for final classification.
>
> [GDPR 合规说明（适用时）]
> [研究注册说明（适用时）]

---

## 5. 法规框架来源锚点（本清单引用的所有公开文档）

| 文档 | 来源 | URL |
|---|---|---|
| 21 CFR 56 — Institutional Review Boards | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-56 |
| 21 CFR 50 — Protection of Human Subjects | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-50 |
| 45 CFR 46 — Common Rule (2018 Rev) | HHS OHRP | https://www.hhs.gov/ohrp/regulations-and-policy/regulations/45-cfr-46/index.html |
| **OHRP Expedited Review Categories (1998)** | HHS OHRP | https://www.hhs.gov/ohrp/regulations-and-policy/guidance/categories-of-research-expedited-review-procedure-1998/index.html |
| OHRP 2018 Revised Common Rule Expedited Changes | HHS OHRP | https://www.hhs.gov/ohrp/regulations-and-policy/regulations/finalized-revisions-common-rule/index.html |
| FDA IND Application 21 CFR 312 | FDA | https://www.ecfr.gov/current/title-21/chapter-I/subchapter-D/part-312 |
| Regulation (EU) No 536/2014 | EUR-Lex | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A02014R0536-20221205 |
| ICH E6(R2) GCP | ICH | https://admin.ich.org/ |
| Duke IRB Blood Drawing 2023 | Duke HRPP | https://irb.duhs.duke.edu/sites/default/files/2024-02/blood_drawing_11-22-2023.pdf |
| Yale HRPP Blood Limit Guidelines 2020 | Yale HRPP | https://your.yale.edu/sites/default/files/2025-07/Yale-HRPP-Supplemental-Guidance-Manual_V_1_0_2023-0403.pdf |
| Stanford HRPP Expedited Review | Stanford HRPP | https://irb.stanford.edu/for-researchers/irb-application-submission-guide/expedited-research |
| UCSF IRB Levels of Review | UCSF HRPP | https://irb.ucsf.edu/levels-review |
| Cornell IRB FAQ | Cornell Research Services | https://researchservices.cornell.edu/resources/irb-faqs |
| GDPR Regulation (EU) 2016/679 | EUR-Lex | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0679-20210611 |
| HIPAA Privacy Rule 45 CFR 164 | HHS OCR | https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164 |
| ClinicalTrials.gov Registration | NIH | https://prsinfo.clinicaltrials.gov/ |
| 本目录姊妹文件 | — | protocol_synopsis.md + consent_outline.md |
| 可行性评估与数据申请 | — | ctdna-data-access-feasibility/ + ctdna-dar-eoi-draft/ |

---

## 6. 诚实声明（提交给 IRB 时必须附）

> 我（PI 姓名）声明：
>
> 1. 本研究**不涉及任何新药或新器械干预**——仅采集额外血液样本和肿瘤组织用于研究用途。
>
> 2. 本研究的 **ctDNA 动力学参数比值估计不构成临床决策支持**——我们明确不声称受试者能获得任何直接临床受益，且测序结果**不会**返回给受试者或其医生用于诊断/治疗/预后。
>
> 3. 本研究的所有数据分析都将把可辨识性限制（第三阶段报告证明的绝对参数不可辨识）作为核心结论的边界条件，不将合成实验的恢复结果外推到真实患者。
>
> 4. 我已确认提交的所有附件（Protocol、Consent Form、CV、GCP certificate、SAP、Data Safety Plan 等）均为最新版本，内容准确。
>
> 5. 我理解 Expedited Review 的最终适用性由 IRB 自行判断，若被判定为 > minimal risk，我将按 Convened Full Board 的要求补充材料。

**PI 签字**：[待填] **日期**：[待填]

---

## 7. 快速检查（提交前逐项打勾）

- [ ] Protocol 已完整撰写（不是 synopsis，是可执行的完整方案）
- [ ] Consent Form 已撰写（不是 outline，是 IRB 格式的完整表单），包含 §3 的结果返回政策完整文本
- [ ] Expedited Category Justification 已粘贴进 IRB 申请表单
- [ ] 血液采集量对照 IRB 阈值的计算已包含在 Protocol §4.4 和单独附件
- [ ] PI CV、Sub-Investigator 清单、GCP 培训证书已准备
- [ ] Data Safety Plan 已撰写（去标识化 + 存储 + 加密 + 访问控制 + 销毁）
- [ ] IRB Legal Advisor 已确认 Q1–Q15 的回答（研究性质分类）
- [ ] 知情同意书封面页已标注 IRB 批准号 [待填] 和版本日期
- [ ] 招募材料已按 IRB 模板撰写（不含疗效/受益声明）
- [ ] 检测实验室资质（CLIA / ISO 15189）已收集
- [ ] 所有 NOT_VERIFIED 项已由 PI + 机构共同确认
- [ ] **不绕过任何监管流程** 已在提交前被 PI 正式确认
