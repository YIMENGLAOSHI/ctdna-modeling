# 决策简报：ctDNA 动力学 rₛ/k 比值 — 取数路径取舍

## 一句话判断

**目标仅估 rₛ/k 比值 → 路径 A 更划算，但需双轨启动 B 的前置成本做对冲。**

---

## A 划算的三角验证

| 维度 | 路径 A | 路径 B |
|---|---|---|
| 成本 | $0–$500（下载+云存储） | $180K–$550K（测序占 75%） |
| 时间 | 最快 3–10 周（dbGaP+TRACERx DAC） | 最快 12 月（含入组） |
| 样本量 | TRACERx EGAD50000002534 含 >400 例 NovaSeq X plasma | 15 例（单中心目标） |

比值估测只需要「同患者相对 AF 变化 × 多克隆时点 × 治疗日期锚定」——这些字段 TRACERx 设计上有 serial post-operative sampling，phs003947 有 chemoradiation 时点锚定。

## A 的致命不确定性（NOT_VERIFIED）

1. TRACERx 每例时点数未公开（EGA 只写 "plasma samples"）
2. phs003947 "matched germline" 未指定 WBC vs 唾液
3. TRACERx DAC 审核时长不公开（积压申请可能超 10 周）
4. RUS 与数据使用限制不符是 dbGaP 最常见拒因（NIH 官方统计 30%+）

## B 仅在 A 全失败时启动

- 需**绝对参数**（k、rS、rR 绝对值）而非仅比值 → 必须前瞻（公开数据无肿瘤负荷绝对值）
- 需术后 0/2/4/8h 清除期 → 公开队列无此窗口
- 需特定癌种/分期/治疗且公开全不覆盖 → 必须自建

## 建议前置动作（$0 启动）

1. 注册 NIH eRA Commons 账号（1 天）
2. 提交 phs003947 DAR，RUS 写 "估 ctDNA 清除动力学参数比值"（2 天，GRU 同意免 IRB）
3. 发 EOI 给 TRACERx DAC（ctc.tracerx@ucl.ac.uk），直接问每例时点（1 天）
4. 同步启动本地 IRB expedited 预审（3–4 周，拿到批件即可对冲）
5. TRACERx 回复后再决定是否 push 全量 B（省掉 $180K–$550K）

## 决策边界（先解锁）

- [ ] phs003947 germline 是否 WBC（获批后看 SRA run XML，2 分钟）
- [ ] TRACERx EGAD50000002534 每例时点数（EOI 里直接问 DAC）
- [ ] phs003947 phenotype 含治疗开始日期（看 data dictionary）

**全 ✅ → A 足够 → 省 $180K–$550K + 1 年等待。任何 ❌ 不可替代 → B 启动。**
