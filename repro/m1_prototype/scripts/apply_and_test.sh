#!/usr/bin/env bash
# M1 原型 pandas 3 StringDtype 兼容补丁一键复现（第三阶段，2026-12-17）
#
# 流程（所有动作都在 mktemp 临时副本里进行，绝不修改 data/raw 原件）：
#   STEP A1  pristine 原件跑原 6 测试      -> 预期 5 passed / 1 failed（TypeError）
#   STEP A2  pristine 原件跑新增回归       -> 预期确定性 1 failed（同一 TypeError）
#   STEP B   git apply 0001 最小补丁       -> 预期 rc=0
#   STEP C1  补丁后跑原 6 测试             -> 预期 6 passed
#   STEP C2  补丁后原套件 + 回归共 7 测试  -> 预期 7 passed
#
# 日志写入脚本同级 ../logs/（提交进仓）。任一步实际结果与预期不符则退出码非 0。
# 用法：bash repro/m1_prototype/scripts/apply_and_test.sh
set -u -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
M1_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"                 # repro/m1_prototype
REPO_ROOT="$(cd "$M1_DIR/../.." && pwd)"
SRC_PROJ="$REPO_ROOT/data/raw/attachments/M1/ctdna_cancer_project"
PATCH="$M1_DIR/patches/0001-fix-pandas3-string-dtype.patch"
REGRESSION="$M1_DIR/tests/test_regression_pandas3_dtype.py"
LOG_DIR="$M1_DIR/logs"
mkdir -p "$LOG_DIR"

if [[ ! -f "$SRC_PROJ/code/ctdna_pipeline/step678.py" ]]; then
  echo "FATAL: 找不到 M1 原件 code/ctdna_pipeline/step678.py：$SRC_PROJ" >&2
  echo "       先运行 python3 methods/extract_attachments.py 还原 data/raw 附件。" >&2
  exit 2
fi

WORK="$(mktemp -d /tmp/m1_repro.XXXXXX)"
trap 'rm -rf "$WORK"' EXIT
cp -r "$SRC_PROJ" "$WORK/proj"
cp "$REGRESSION" "$WORK/proj/code/tests/test_regression_pandas3_dtype.py"

STEP678="$WORK/proj/code/ctdna_pipeline/step678.py"
SRC_STEP678="$SRC_PROJ/code/ctdna_pipeline/step678.py"

header() {
  local title="$1"
  {
    echo "===== $title ====="
    echo "date_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "host: $(uname -srm)"
    echo "python: $(python3 --version 2>&1)"
    python3 - <<'PY'
import importlib.metadata as m
for pkg in ("pandas", "numpy", "pytest", "openpyxl", "pyarrow"):
    try:
        print(f"{pkg}: {m.version(pkg)}")
    except Exception as e:  # noqa: BLE001
        print(f"{pkg}: NOT_INSTALLED ({e.__class__.__name__})")
PY
    echo "repo_head: $(git -C "$REPO_ROOT" rev-parse HEAD 2>/dev/null || echo NOT_A_GIT_REPO)"
    echo "src_step678_sha256: $(sha256sum "$SRC_STEP678" | cut -d' ' -f1)"
    echo "patch_sha256: $(sha256sum "$PATCH" | cut -d' ' -f1)"
    echo "regression_sha256: $(sha256sum "$REGRESSION" | cut -d' ' -f1)"
    echo "workdir: $WORK/proj (temporary copy; data/raw untouched)"
    echo
  }
}

run_pytest() {  # $1=日志文件 其余=pytest 参数；回显 pytest 退出码
  local log="$1"; shift
  ( cd "$WORK/proj/code" && python3 -m pytest "$@" -q ) 2>&1 | tee -a "$log"
  return "${PIPESTATUS[0]}"
}

declare -a CHECKS=()
check() { # $1=名称 $2=条件(0/1) $3=证据
  CHECKS+=("$1|$2|$3")
  if [[ "$2" == "0" ]]; then echo "[CHECK PASS] $1 :: $3"; else echo "[CHECK FAIL] $1 :: $3"; fi
}

echo "### STEP A1: pristine 原套件（预期 5 passed / 1 failed）"
LOG_A1="$LOG_DIR/01_pytest_before_pandas3.log"
header "STEP A1 pristine original 6 tests (expect 5 passed, 1 failed)" > "$LOG_A1"
set +e
run_pytest "$LOG_A1" tests/test_pipeline.py
RC_A1=$?
set -e
echo "pytest_exit_code: $RC_A1" >> "$LOG_A1"
if grep -qE "1 failed, 5 passed|5 passed, 1 failed" "$LOG_A1" && grep -q "TypeError" "$LOG_A1"; then
  check "A1 pristine 原套件 5 passed/1 failed(TypeError)" 0 "rc=$RC_A1; $(grep -E 'failed|passed' "$LOG_A1" | tail -1)"
else
  check "A1 pristine 原套件 5 passed/1 failed(TypeError)" 1 "rc=$RC_A1; 见 $LOG_A1"
fi

echo "### STEP A2: pristine 新增回归（预期确定性失败）"
LOG_A2="$LOG_DIR/02_regression_on_pristine.log"
header "STEP A2 NEW regression on PRISTINE code (expect 1 failed, TypeError StringDtype)" > "$LOG_A2"
set +e
run_pytest "$LOG_A2" tests/test_regression_pandas3_dtype.py
RC_A2=$?
set -e
echo "pytest_exit_code: $RC_A2" >> "$LOG_A2"
if [[ $RC_A2 -ne 0 ]] && grep -q "1 failed" "$LOG_A2" && grep -q "StringDtype" "$LOG_A2"; then
  check "A2 回归在原版确定性失败(StringDtype TypeError)" 0 "rc=$RC_A2; $(grep -E 'failed|passed' "$LOG_A2" | tail -1)"
else
  check "A2 回归在原版确定性失败(StringDtype TypeError)" 1 "rc=$RC_A2; 见 $LOG_A2"
fi

echo "### STEP B: git apply 0001 补丁"
LOG_B="$LOG_DIR/00_git_apply.log"
{
  header "STEP B git apply 0001 minimal pandas3 dtype patch"
  echo "\$ git apply --verbose --whitespace=nowarn -p1 $PATCH"
} > "$LOG_B"
set +e
( cd "$WORK/proj" && git apply --verbose --whitespace=nowarn -p1 "$PATCH" ) >> "$LOG_B" 2>&1
RC_B=$?
set -e
echo "git_apply_exit_code: $RC_B" >> "$LOG_B"
if [[ $RC_B -eq 0 ]] \
   && grep -q "is_datetime64_any_dtype(v\[\"sample_date\"\])" "$STEP678" \
   && grep -q "is_datetime64_any_dtype(img\[\"imaging_date\"\])" "$STEP678"; then
  check "B 补丁应用且两处判定均替换" 0 "rc=0; step678_sha256=$(sha256sum "$STEP678" | cut -d' ' -f1)"
else
  check "B 补丁应用且两处判定均替换" 1 "rc=$RC_B; 见 $LOG_B"
  echo "FATAL: 补丁未成功应用，终止后续步骤。" >&2
  exit 1
fi

echo "### STEP C1: 补丁后原 6 测试（预期 6 passed）"
LOG_C1="$LOG_DIR/03_pytest_after_pandas3.log"
header "STEP C1 patched original 6 tests (expect 6 passed)" > "$LOG_C1"
set +e
run_pytest "$LOG_C1" tests/test_pipeline.py
RC_C1=$?
set -e
echo "pytest_exit_code: $RC_C1" >> "$LOG_C1"
if [[ $RC_C1 -eq 0 ]] && grep -qE "6 passed" "$LOG_C1"; then
  check "C1 补丁后原套件 6/6 passed" 0 "rc=0; $(grep -E 'passed|failed' "$LOG_C1" | tail -1)"
else
  check "C1 补丁后原套件 6/6 passed" 1 "rc=$RC_C1; 见 $LOG_C1"
fi

echo "### STEP C2: 补丁后原套件+回归（预期 7 passed）"
LOG_C2="$LOG_DIR/04_reproduce_phase3.log"
header "STEP C2 patched original suite + NEW regression (expect 7 passed)" > "$LOG_C2"
set +e
run_pytest "$LOG_C2" tests/test_pipeline.py tests/test_regression_pandas3_dtype.py
RC_C2=$?
set -e
echo "pytest_exit_code: $RC_C2" >> "$LOG_C2"
if [[ $RC_C2 -eq 0 ]] && grep -qE "7 passed" "$LOG_C2"; then
  check "C2 补丁后全套件 7/7 passed（6 原始 + 1 回归）" 0 "rc=0; $(grep -E 'passed|failed' "$LOG_C2" | tail -1)"
else
  check "C2 补丁后全套件 7/7 passed（6 原始 + 1 回归）" 1 "rc=$RC_C2; 见 $LOG_C2"
fi

SUMMARY="$LOG_DIR/05_summary.txt"
{
  echo "M1 pandas3 复现汇总  $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "source: $SRC_PROJ"
  echo "patch:  $PATCH"
  echo
  printf '%-58s %-6s %s\n' "check" "result" "evidence"
  for row in "${CHECKS[@]}"; do
    IFS='|' read -r name rc ev <<< "$row"
    printf '%-58s %-6s %s\n' "$name" "$([[ $rc == 0 ]] && echo PASS || echo FAIL)" "$ev"
  done
} | tee "$SUMMARY"

N_FAIL=0
for row in "${CHECKS[@]}"; do
  IFS='|' read -r _ rc _ <<< "$row"
  [[ $rc == 0 ]] || N_FAIL=$((N_FAIL + 1))
done
echo
if [[ $N_FAIL -eq 0 ]]; then
  echo "ALL_CHECKS_PASS：原版确定性 5/1+回归失败，补丁后 6/6 与 7/7。日志目录：$LOG_DIR"
  exit 0
fi
echo "$N_FAIL 项检查未通过，详见 $LOG_DIR" >&2
exit 1
