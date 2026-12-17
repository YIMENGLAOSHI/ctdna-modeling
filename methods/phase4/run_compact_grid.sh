#!/usr/bin/env bash
# Phase 4 compact SBC grid — frozen complete-rerun orchestration entry point.
#
# This is a NEW 180-sample-call compact rerun (6 batches x 30 replicates),
# not a resume of the lost 480-replicate workspace.  The Python driver itself
# checkpoints after every replicate: atomic local JSON -> shared-disk copy ->
# rebuilt aggregate CSVs/manifests -> synced tables.  This wrapper only fixes
# the working directory, records the launched code commit, and runs the given
# batch indices in order with strict resume validation.
#
# Usage:
#   PHASE4_CODE_COMMIT=<40hex> bash methods/phase4/run_compact_grid.sh 0
#   bash methods/phase4/run_compact_grid.sh 0 1 2 3 4 5
#
# Per-batch incremental git commits/pushes are performed by the operator
# after each batch exits; the wrapper never invokes git push and never reads
# or prints credentials.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
cd "$ROOT"

CODE_COMMIT="${PHASE4_CODE_COMMIT:-$(git rev-parse HEAD)}"
if [[ -z "$CODE_COMMIT" ]]; then
  echo "FATAL: cannot resolve code commit; pass PHASE4_CODE_COMMIT" >&2
  exit 2
fi

if [[ "$#" -eq 0 ]]; then
  echo "Usage: $0 <batch_idx> [batch_idx ...]  (indices 0..5)" >&2
  exit 2
fi

for IDX in "$@"; do
  if ! [[ "$IDX" =~ ^[0-5]$ ]]; then
    echo "FATAL: batch index must be 0..5, got: $IDX" >&2
    exit 2
  fi
  echo "[phase4] batch B${IDX} start utc=$(date -u +%Y-%m-%dT%H:%M:%SZ) code_commit=${CODE_COMMIT}"
  python3 methods/run_sbc_validation.py \
    --batch-index "$IDX" \
    --resume \
    --code-commit "$CODE_COMMIT"
  echo "[phase4] batch B${IDX} finish utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
done
