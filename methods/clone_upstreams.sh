#!/usr/bin/env bash
# 重建任务（2026-12-17 沙箱重置后）：重新浅克隆 18 个公开上游仓到 external/upstream。
# external/ 已被 .gitignore 忽略；本脚本只记录事实到 evidence/upstream_clones_raw.tsv
# 与 results/clone_upstreams.log，不修改父仓 evidence-schema 下的任何文件。
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${UPSTREAM_DEST:-$ROOT/external/upstream}"
LOG="${CLONE_LOG:-$ROOT/results/clone_upstreams.log}"
TSV="${CLONE_TSV:-$ROOT/evidence/upstream_clones_raw.tsv}"
mkdir -p "$DEST" "$ROOT/results" "$ROOT/evidence"

printf 'repo\turl\tstatus\thead_sha\tcommit_date\tsize_mb\tlicense_file\n' > "$TSV"

repos=(
  nf-core/oncoanalyser nf-core/sarek nf-core/methylseq nf-core/tools
  broadinstitute/ichorCNA OpenOmics/fragmentomics samtools/bcftools stan-dev/cmdstanpy
  span-ai-labs/oncotraj scverse/scanpy scverse/anndata scverse/scvi-tools scverse/squidpy
  scverse/pertpy sanderlab/scPerturb MathCancer/PhysiCell CompuCell3D/CompuCell3D
  TRON-Bioinformatics/deepctmut
)

for r in "${repos[@]}"; do
  name="${r##*/}"
  url="https://github.com/${r}.git"
  dir="$DEST/$name"
  if [ -d "$dir/.git" ]; then
    sha="$(git -C "$dir" rev-parse HEAD 2>/dev/null)"
    cdate="$(git -C "$dir" log -1 --format=%cI 2>/dev/null)"
    sz="$(du -sm "$dir" 2>/dev/null | cut -f1)"
    lic="$(ls "$dir" 2>/dev/null | grep -iE '^(LICENSE|LICENCE|COPYING)' | head -1)"
    printf '%s\t%s\tSKIP_EXISTING\t%s\t%s\t%s\t%s\n' "$r" "$url" "$sha" "$cdate" "$sz" "$lic" >> "$TSV"
    echo "SKIP $r $sha" | tee -a "$LOG"
    continue
  fi
  echo "=== CLONE $r $(date -Is) ===" >> "$LOG"
  if git clone --depth 1 --single-branch --no-tags "$url" "$dir" >> "$LOG" 2>&1; then
    sha="$(git -C "$dir" rev-parse HEAD)"
    cdate="$(git -C "$dir" log -1 --format=%cI)"
    sz="$(du -sm "$dir" | cut -f1)"
    lic="$(ls "$dir" | grep -iE '^(LICENSE|LICENCE|COPYING)' | head -1 || true)"
    printf '%s\t%s\tOK\t%s\t%s\t%s\t%s\n' "$r" "$url" "$sha" "$cdate" "$sz" "$lic" >> "$TSV"
    echo "OK $r head=$sha date=$cdate size=${sz}MB license=${lic:-NONE}" | tee -a "$LOG"
  else
    printf '%s\t%s\tFAIL\t\t\t\t\n' "$r" "$url" >> "$TSV"
    echo "FAIL $r (see $LOG)" | tee -a "$LOG"
    rm -rf "$dir"
  fi
done
echo "ALL_DONE $(date -Is)" | tee -a "$LOG"
