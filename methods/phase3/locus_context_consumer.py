"""只读消费 genome-evolution-platform 的 locus context（符号化结果）。

定位
----
本模块是 **consumer 侧**：不实现符号化、不复制对方数据，只调用
`genome_evolution.symbolizer.symbolize_locus`，把 `locus_context` 附加到变异记录上，
供下游展示/审计使用。缺依赖或字段缺失时**显式失败或标 unknown**，不猜。

契约（与 genome-evolution-platform 的 `integration/ctdna_modeling/ctdna_bridge.py` 对齐）
------------------------------------------------------------------------------
输出记录的 `locus_context` 必须包含：
  locus_id, genome_build, assembly_accession, taxon_id, mutation_class, sbs96,
  cpg_context, gc_fraction, repeat_status, mappability_score, platform,
  library_chemistry, umi_mode, read_orientation, schema_version, schema_fingerprint

用法
----
    python methods/phase3/locus_context_consumer.py \
        --gep-root ../genome-evolution-platform --in build/variants_sample.jsonl \
        --out build/locus_context_sample.json
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

CONTRACT_KEYS = (
    "locus_id", "genome_build", "assembly_accession", "taxon_id", "mutation_class",
    "sbs96", "cpg_context", "gc_fraction", "repeat_status", "mappability_score",
    "platform", "library_chemistry", "umi_mode", "read_orientation",
    "schema_version", "schema_fingerprint",
)


def load_bridge(gep_root: pathlib.Path | str | None = None):
    """把 genome-evolution-platform 的 bridge 导入进来（只读，不安装、不写盘）。"""
    root = pathlib.Path(gep_root or os.environ.get("GENOME_EVOLUTION_ROOT", "")).expanduser()
    if not str(root) or not root.is_dir():
        raise SystemExit(
            "需要 genome-evolution-platform 检出目录：设置 --gep-root 或 "
            "GENOME_EVOLUTION_ROOT（例：--gep-root ../genome-evolution-platform）"
        )
    sys.path.insert(0, str(root / "src"))
    sys.path.insert(0, str(root))
    from integration.ctdna_modeling.ctdna_bridge import add_locus_context  # noqa: E402

    return add_locus_context


def apply_context(records: list[dict], add_locus_context, *, taxon_id: str = "9606") -> list[dict]:
    """逐条附加 locus_context；返回新列表，不修改入参。"""
    out = []
    for rec in records:
        enriched = add_locus_context(rec, taxon_id=taxon_id)
        ctx = enriched.get("locus_context") or {}
        missing = [k for k in CONTRACT_KEYS if k not in ctx]
        if missing:
            raise ValueError(f"locus_context 缺字段 {missing}（record={rec.get('chrom')}:{rec.get('pos')}）")
        out.append(enriched)
    return out


def read_jsonl(path: pathlib.Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gep-root", type=pathlib.Path,
                    default=os.environ.get("GENOME_EVOLUTION_ROOT"))
    ap.add_argument("--in", dest="infile", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path)
    ap.add_argument("--taxon-id", default="9606")
    args = ap.parse_args()

    repo = pathlib.Path(__file__).resolve().parents[2]
    infile = args.infile or repo / "data" / "synthetic" / "variants_sample.jsonl"
    outfile = args.out or repo / "build" / "locus_context_sample.json"

    bridge = load_bridge(args.gep_root)
    enriched = apply_context(read_jsonl(infile), bridge, taxon_id=args.taxon_id)
    outfile.parent.mkdir(parents=True, exist_ok=True)
    outfile.write_text(json.dumps({
        "source": str(infile.relative_to(repo)) if infile.is_relative_to(repo) else str(infile),
        "records": enriched,
        "note": "locus_context 由 genome-evolution-platform 只读提供；本文件仅含合成样例",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {outfile} ({len(enriched)} records)")
    for rec in enriched:
        ctx = rec["locus_context"]
        print(f"  {rec['chrom']}:{rec['pos']} {rec['ref']}>{rec['alt']} "
              f"→ {ctx['mutation_class']} sbs96={ctx['sbs96']} locus_id={ctx['locus_id'][:24]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
