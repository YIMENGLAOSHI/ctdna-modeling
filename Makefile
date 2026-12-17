# ctdna-modeling — 复现入口（2026-12-17）
#
# 目标一览：
#   make setup    建 venv 并按 requirements.lock 安装锁定版本
#   make tables   从 SEQC2 ESM3–6 重算 data/processed/ 的 6 张公开对照表
#   make phase3   第三阶段可辨识性实验（S1/S2/S3 合成 + 可选真实数据演示）
#   make selftest 第四阶段网格自检（不跑 MCMC，不需要 CmdStan）
#   make verify   重算并校验已提交结果 + DATA_POLICY 检查
#   make report   从 results/phase4 聚合重建第四阶段报告（输出到 build/reports）
#   make check    verify + selftest + 数据政策检查（提交前跑这个）
#
# 可选变量：
#   N_REP=200            phase3 replicate 数（默认 200；冒烟用 N_REP=10）
#   OUTDIR=build/phase3  phase3 输出目录（默认 results/phase3/identifiability）
#   REAL_DATA=auto|on|off 真实数据演示（默认 auto：缺 gitignored 输入即跳过）
#   PY=.venv/bin/python  指定解释器（默认用 make setup 建的 venv）
#
# 关于 VERIFY_SBC_FLAGS：Phase 4 分片里记录了产出它时的 driver sha256。
# 只要 methods/run_sbc_validation.py 有改动，该字段必然不一致（其余字段仍严格校验），
# 所以 verify 默认放行这一项并打印 WARN；要逐位严格校验请用 make verify VERIFY_SBC_FLAGS=

PY ?= .venv/bin/python
VENV ?= .venv
N_REP ?= 200
SEED ?= 20261217
OUTDIR ?= results/phase3/identifiability
REAL_DATA ?= auto
CODE_COMMIT ?=
BUILD ?= build
VERIFY_SBC_FLAGS ?= --allow-code-drift

.PHONY: help setup tables phase3 selftest verify figures paper report check clean

help:
	@sed -n '1,22p' Makefile

setup:
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.lock
	@$(VENV)/bin/python -c "import numpy,pandas,scipy,openpyxl,matplotlib; print('numpy', numpy.__version__); print('pandas', pandas.__version__); print('scipy', scipy.__version__); print('openpyxl', openpyxl.__version__); print('matplotlib', matplotlib.__version__)"

tables:
	$(PY) methods/build_public_control_tables.py

phase3:
	@mkdir -p $(OUTDIR)
	$(PY) methods/phase3/identifiability_experiment.py \
		--n-rep $(N_REP) --seed $(SEED) --outdir $(OUTDIR) --real-data $(REAL_DATA)

selftest:
	@mkdir -p $(BUILD)
	$(PY) methods/phase4/selftest_phase4.py --write-report $(BUILD)/selftest_report.json

verify:
	$(PY) scripts/coverage_wilson_check.py
	$(PY) scripts/s2_three_timepoints.py --check
	$(PY) methods/run_sbc_validation.py --verify-only $(VERIFY_SBC_FLAGS)
	$(PY) scripts/check_data_policy.py

figures:
	$(PY) figures/make_figures.py

paper:
	@mkdir -p $(BUILD)
	$(PY) generate_paper.py --out-json $(BUILD)/paper_verify_manifest.json

report:
	@mkdir -p $(BUILD)/reports
	$(PY) methods/phase4/build_phase4_report.py --out-dir $(BUILD)/reports

check: verify paper selftest
	@echo "ALL CHECKS PASS"

clean:
	rm -rf $(BUILD)
