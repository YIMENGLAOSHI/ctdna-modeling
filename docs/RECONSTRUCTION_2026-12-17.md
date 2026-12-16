# 重建说明（2026-12-17 沙箱重置后）

> **本文档由阶段报告重建，原提交 84ff645/012474c/2b880ee 已随沙箱丢失。**

## 1. 发生了什么

- 2026-12-17 的会话中，`/workspace/ctdna-modeling` 曾是独立 git 仓，历史包含
  `84ff645`（第二阶段用户版 HTML 随仓迁移）、`012474c`（迁移后附件候选路径修复与
  7 passed 复跑）、`2b880ee`（R15/E21-E22 审计与 MCP 403 留证），以及更早的阶段二
  内容主提交 `217bad4`。
- 随后沙箱重置：`/workspace/ctdna-modeling` 整个目录消失，`/workspace` 下仅剩
  `evidence-schema-0ex7hzu4/`（父仓 evidence-schema，HEAD `05c0290`，分支
  `trae/agent-5ac0b67470acc2ce`）与空的 `.uploads/`；共享盘旧 Agent 目录在本沙箱
  也不可见。旧仓 `.git`、1.3 GB 上游克隆、`data/raw/public_controls/` 与旧台账
  R01–R15 / E01–E22 均不在当前文件系统中。
- 本次工作是**就地重建的新仓与新 git 历史**：不伪造旧提交 SHA、不续写旧台账编号；
  新台账从 R01/E01 重新起编，并在本条声明中保留丢失历史的锚点。

## 2. 重建的唯一结论来源

父仓中幸存的两份自包含 HTML 报告（本次**只读复制**进本仓 `docs/reports/`，父仓一个
字节未改，包括其 gitlink 与根目录 HTML）：

| 报告 | 仓内路径 | 字节 | SHA-256 |
|---|---|---:|---|
| 立项盘点与总体评估（第一阶段） | `docs/reports/ctDNA_立项盘点与总体评估_2026-12-17.html` | 29,663 | `553122adb1cf9234db63b92c7b27e80dc526a2d69b5ebea4c2727319645545d1` |
| 第二阶段报告 | `docs/reports/ctDNA_第二阶段报告_2026-12-17.html` | 33,716 | `a37b28a3c50de527bf18cc7e9850cd9dc16054d0280c531b5e83fe71164f9f08` |

同名 `.txt` 是用标准库从 HTML 去标签得到的文本提取，便于检索；内容以 HTML 原件为准。

重建文档（README、预注册、风险清单、三阶段计划、NOT_VERIFIED 登记册）只转录/整理
两份报告中**已经写出的数字与结论**；报告里没有的数字一律不补，无法恢复的产物明确标
NOT_VERIFIED。

## 3. 本次实际重新执行并核实的事项

1. **三份附件重新校验 + 解压**（`methods/extract_attachments.py`）：SHA-256 与报告
   固定值全部一致；M1 解压 42 个 zip 条目、M3 解压 145 个条目（M2 为 docx 单文件），
   清单见 `evidence/attachments/attachment_manifest.csv` 与 `zip_entries.csv`。
2. **18 个上游仓重新浅克隆 18/18 成功**（`methods/clone_upstreams.sh` →
   `external/upstream/`，gitignored）：本次实读短 SHA、日期、体积与许可文本，见
   `data/registry/upstream_clone_manifest.csv`；18 个短 SHA 与第一阶段报告 §4 表
   **逐一相同**。
3. **SEQC2 原始 ESM3–6 重新下载并核对**：字节数（22,457 / 32,467 / 11,591 /
   1,263,498）与 SHA-256 前 12 位（`418fba7d990c` / `4542f8bb5d73` / `f888c16c1f0f` /
   `edc7e8435f11`）与第二阶段报告 §3.1 完全吻合，清单见
   `data/processed/redownload_manifest.csv`。
4. **误差表与 LOD 括号按报告口径重写并复跑**
   （`methods/build_public_control_tables.py`，仅标准库 + openpyxl，离线确定性）：
   产出 659 误差行 / 65 pooled 行 / 26 sheet 摘要 / 25 LOD 条件 / 5 行报告文献值转录；
   报告 §3.3/§5.1 列举的代表数值与 Wilson 区间由脚本断言逐项复现（73/88、628/952、
   664/720、2518/2760、1820/2752 等），连续 LOD95 列仍全部 NOT_VERIFIED；连续两次
   运行产物 SHA-256 一致。新脚本生成的 CSV 哈希与丢失旧产物的哈希前缀**不声称一致**
   （schema 为重写版本），可声称的是「同一批经哈希验证的输入 + 报告锚点数值全部复现」。
5. **GitHub 建仓两条不落盘路径均失败**：MCP 集成令牌 403 与 shell `GH_TOKEN` 的
   GraphQL `Resource not accessible by integration (createRepository)`，原文见
   `evidence/github/recreate_attempts_2026-12-17.log`；未 push、未顶替。

## 4. 本次**没有**恢复/复跑的事项（不做假）

- 旧仓的 `repro/m1_prototype/` 补丁 `0001`/`0002`、回归测试与一键脚本、
  `evidence/stan_smoke/` 采样摘要、EGA 99 提及/8 编号台账与 `ega_http/json/`、
  旧版 21 行 `public_control_manifest.csv`、SRA runinfo 与 GIAB/figshare 文件、
  阶段二的 7 个原始派生 CSV（旧 SHA 前缀仅在报告中留存）。
- 因此：pandas3 补丁后的 7 passed、Stan 编译/采样、EGA 元数据扫描在本重建仓当前
  **NOT_VERIFIED**（报告中有 executed/machine_checked 的历史声称与日志摘录，但原始
  可执行证据已随旧仓丢失，本仓不把报告转述冒充本次复跑）。
- 任何参数估计、临床性能、连续 LOD95 点值、WBC 配对误差模型、外部验证结论维持
  NOT_VERIFIED（见 `docs/NOT_VERIFIED_REGISTER.md`）。

## 5. 父仓边界

本次所有写入均在 `/workspace/ctdna-modeling/` 与用户指定的共享备份目录；未对
`/workspace/evidence-schema-0ex7hzu4/` 执行任何写操作（未 `git add`、未
update-index、未改 HTML、未动 gitlink）。
