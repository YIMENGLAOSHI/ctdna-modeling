# MANIFEST — 论文发布包 2026-12-17

- **版本**：v1.0.0（tag `paper-v1.0.0`）
- **日期**：2026-12-17
- **性质**：方法学审计报告（技术报告，非同行评议论文）
- **证据等级上限**：machine_checked（未做外部独立验证 externally_validated；NOT_VERIFIED 为登记状态，非等级）
- **归档口径**：内部代码与数据归档，版本 2026-12-17；归档副本可向作者索取，不声称公开可复现

## 文件清单与 SHA-256

| 文件 | 大小 (bytes) | SHA-256 |
|---|---:|---|
| 纵向ctDNA定量可解释性_2026-12-17.pdf | 1046986 | `775fc2d946ec08e9cdd291cac68c8eaab68890d6edc3942dc3e66bf2ce7d2f75` |
| 纵向ctDNA定量可解释性_2026-12-17.docx | 72040 | `9f53d56376bca676944bc2b681aebf39224c6a0186d9611d6527a3f83adc81a1` |
| 纵向ctDNA定量可解释性_2026-12-17.md | 66860 | `03048c16bc02efa9310e665dfce0dd574e8111efe07dae07cc8d682d7c3455ab` |
| 引用核验表.csv | 3884 | `67fd424b821eba287cb1b24fc15d7c39fb7ca09df72b21d65caeb868edfad04c` |
| 数字对照表.csv | 3008 | `a11a3239495eacefb0f1f2510240f390f5423ae773e726f70ab6b23e3dbd1118` |

## 口径说明

- 论文正文：`纵向ctDNA定量可解释性_2026-12-17.md`（Markdown 源） / `.docx`（Word） / `.pdf`（30 页，libreoffice 导出）。
- 数字-来源-出现位置对照见 `数字对照表.csv`；参考文献与核验状态见 `引用核验表.csv`（21 条：17 条一手文献已核验，2 条待核，2 条数据/归档锚点）。
- 关键数字：FIM S2 秩 2/3、cond 1.47e10、最小奇异值 8.15e-10、零空间 (0.577, 0.577, 0.577)；真实数据恒定 f_R 不相容 P≈9.6e-102。
- 覆盖门限判据：Wilson 95% CI [0.917, 0.976] 与 0.95 相交即视为门限一致；复算脚本 `scripts/coverage_wilson_check.py`。
- S2 三时点补充实验（day0/day30/day60）结果见 `results/phase3/identifiability/s2_t3/fim_svd_s2_t3.csv`，复算脚本 `scripts/s2_three_timepoints.py`。
- 不构成临床建议；未恢复任何真实患者参数；不声称临床效用。

## 图与复算入口（2026-12-17 补齐）

| 正文引用 | 状态 | 入口 |
|---|---|---|
| 图 1–5 | **已生成**：PNG（300 dpi）+ PDF 在 `figures/`，源数据全部为仓内已提交 CSV | `make figures` → `figures/make_figures.py`；映射表见 `figures/README.md` |
| `generate_paper.py`（附录 A 的复算入口） | **已重建**（非旧脚本恢复）：读 `数字对照表.csv`，从仓内 CSV/JSON **重算** 31 行数字并与论文写法比对，输出 manifest + 论文包 SHA-256；不重排论文 | `make paper` → `generate_paper.py`（结果 `build/paper_verify_manifest.json`） |

## 已知缺口（2026-12-17 核查，NOT_VERIFIED）

以下产物正文曾引用，但**不在本仓**；本清单不声称其存在，也不新建同名占位文件。

| 正文引用 | 状态 | 仓内现存等价入口 |
|---|---|---|
| `code/stan/two_clone_ctdna.stan`（表 3） | 缺失于 `code/`；原件在 M1 归档内 `ctdna_cancer_project/code/stan/two_clone_ctdna.stan`（gitignored，不入库）。表 3 注中的该路径**标 NOT_VERIFIED** | 诊断版 `repro/stan_diagnosis/models/two_clone_diagnostic_v2.stan`；Phase 4 模型 `models/stan/ctdna_joint_kinetics_{ratio,ridge}.stan`；D1–D5 结果 `results/phase3/stan/` |
| `methods/phase2/seqc2_sensitivity_pool.py`（表 4） | 缺失：第二阶段脚本未随重建恢复。表 4 注中的该路径**标 NOT_VERIFIED** | `methods/build_public_control_tables.py`（同一 ESM4 pooled 口径：659 行误差表 / 65 行 pooled / 25 行 LOD 括号） |
| 论文 docx/pdf 中的图位 | **未嵌入**：归档 `纵向ctDNA定量可解释性_2026-12-17.docx/.pdf` 仍为**无图版**（正文引图但未插图）。重导出需单独版本，且必须与已定稿的 md 数字逐项复核后再发布 | 独立图文件见 `figures/`；`generate_paper.py` 只校验数字与生成 manifest，不重排论文 |

除上表外，正文其余数字均对应仓内已提交的 CSV/JSON（`results/`、`data/processed/`）；
其中 S2 三时点、Wilson 覆盖判据与 Phase 4 分片完整性由 `make verify` 复算比对，
30 行数字由 `make paper` 重算比对（1 行定性判断无对应数字），
可辨识性实验由 `make phase3` 重跑。`make report` 只重建第四阶段报告，不重建论文。
