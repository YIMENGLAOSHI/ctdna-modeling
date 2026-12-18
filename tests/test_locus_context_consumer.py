"""locus_context consumer 的对接测试。

需要 genome-evolution-platform 检出目录（--gep-root 或 GENOME_EVOLUTION_ROOT），
否则整组 skip——不伪造、不内联一份符号化实现。
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "methods" / "phase3"))

GEP_ROOT = os.environ.get("GENOME_EVOLUTION_ROOT") or str(REPO.parent / "genome-evolution-platform")

pytestmark = pytest.mark.skipif(
    not (pathlib.Path(GEP_ROOT) / "integration" / "ctdna_modeling" / "ctdna_bridge.py").is_file(),
    reason="genome-evolution-platform 不在 GENOME_EVOLUTION_ROOT / ../genome-evolution-platform",
)


def _records():
    path = REPO / "data" / "synthetic" / "variants_sample.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def test_consumer_adds_contract_keys():
    import locus_context_consumer as consumer

    bridge = consumer.load_bridge(GEP_ROOT)
    out = consumer.apply_context(_records(), bridge)
    assert len(out) == 3
    for rec in out:
        ctx = rec["locus_context"]
        for key in consumer.CONTRACT_KEYS:
            assert key in ctx, f"missing {key}"
        assert ctx["taxon_id"] == "9606"
        assert ctx["genome_build"] == "GRCh38"


def test_consumer_does_not_mutate_input_and_keeps_unknowns():
    import locus_context_consumer as consumer

    bridge = consumer.load_bridge(GEP_ROOT)
    records = _records()
    before = json.dumps(records, sort_keys=True)
    out = consumer.apply_context(records, bridge)
    assert json.dumps(records, sort_keys=True) == before, "consumer 不得修改入参"
    assert all("locus_context" not in r for r in records)
    # 合成样例没有三核苷酸上下文 → 必须显式 unknown，不得编造 SBS96
    assert out[0]["locus_context"]["sbs96"] is None
    assert out[0]["locus_context"]["mutation_class"].startswith("SBS_UNKNOWN")


def test_cli_writes_output(tmp_path):
    import subprocess

    out = tmp_path / "ctx.json"
    proc = subprocess.run(
        [sys.executable, str(REPO / "methods" / "phase3" / "locus_context_consumer.py"),
         "--gep-root", GEP_ROOT, "--out", str(out)],
        capture_output=True, text=True, cwd=REPO,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert len(data["records"]) == 3
    assert data["records"][0]["locus_context"]["schema_version"]
