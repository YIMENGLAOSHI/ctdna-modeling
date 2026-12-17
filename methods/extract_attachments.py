#!/usr/bin/env python3
"""重建任务：重新校验并解压三份原始附件（只读源在父仓 .attachments，输出到本仓 data/raw）。

- 校验 SHA-256 与阶段一/二报告固定值一致；
- 修复 zip 文件名「UTF-8 字节但未置 UTF-8 标志」导致的 cp437 乱码；
- 输出 evidence/attachments/attachment_manifest.csv 与 zip_entries.csv。
仅使用 Python 标准库。不修改父仓任何文件。
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import pathlib
import shutil
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
# 原始附件不在公开仓内（含患者级数据，见 DATA_POLICY.md）。放入本机目录后用
# --attachments-dir 或环境变量 CTDNA_ATTACHMENTS_DIR 指定。
DEFAULT_ATTACH_BASE = pathlib.Path(
    os.environ.get("CTDNA_ATTACHMENTS_DIR", ROOT / ".attachments")
)
PARENT_ATT = DEFAULT_ATTACH_BASE
OUT_BASE = ROOT / "data" / "raw" / "attachments"
EVID = ROOT / "evidence" / "attachments"

ATTACHMENTS = [
    {
        "id": "M1",
        "match": "ctDNA癌症建模项目包",
        "path": PARENT_ATT
        / "file_-0t_-qrefftmlo-fbad8068"
        / "file_-0t_-qrefftmlo_ctDNA癌症建模项目包.zip",
        "sha256": "01b2c45874571fcb44d38bedb77802c87cd9fe09b53e8dfceb5cc0e3edcf3121",
        "kind": "zip",
    },
    {
        "id": "M2",
        "match": "新建 DOCX 文档",
        "path": PARENT_ATT
        / "file_nq0to7e49-e1v5-765c26de"
        / "file_nq0to7e49-e1v5_新建 DOCX 文档.docx",
        "sha256": "93124fa42e1fcb30f2a0a1666df3d6566f0311047cf6d3f2d7218a7198e987a4",
        "kind": "docx",
    },
    {
        "id": "M3",
        "match": "可复现研究全量交付包",
        "path": PARENT_ATT
        / "file_3wv8u2h27ozwkq-cee73d2e"
        / "file_3wv8u2h27ozwkq_ctDNA_%E5%85%A8%E9%9D%A2%E6%8E%A8%E8%BF%9B_%E5%8F%AF%E5%A4%8D%E7%8E%B0%E7%A0%94%E7%A9%B6%E5%85%A8%E9%87%8F%E4%BA%A4%E4%BB%98%E5%8C%85_2026-12-17.zip",
        "sha256": "fb050306dac59569bdf37498d9388de27a32964c3d69ba4a6b336da3dd625790",
        "kind": "zip",
    },
]


def resolve_source(att: dict, base: pathlib.Path) -> pathlib.Path:
    """附件以「散列目录 + 原始文件名」形式投递，目录名随会话变化；
    因此先试固定路径，再按关键字在附件根目录下递归匹配。"""
    exact: pathlib.Path = att["path"]
    if exact.is_file():
        return exact
    for cand in base.rglob("*"):
        if cand.is_file() and att["match"] in cand.name:
            return cand
    raise SystemExit(
        f"找不到附件 {att['id']}（关键字「{att['match']}」，"
        f"SHA-256 {att['sha256']}）。\n"
        f"请把三份原始材料放到 {base} 下，或用 "
        f"--attachments-dir / CTDNA_ATTACHMENTS_DIR 指定所在目录；"
        f"清单见 README §2 与 evidence/attachments/attachment_manifest.csv。"
    )


def _rel(p: pathlib.Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def decode_zip_name(info: zipfile.ZipInfo) -> str:
    name = info.filename
    if not (info.flag_bits & 0x800):
        try:
            name = name.encode("cp437").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return name


def safe_extract(zf: zipfile.ZipFile, dest: pathlib.Path) -> list[tuple[str, int]]:
    entries: list[tuple[str, int]] = []
    dest_resolved = dest.resolve()
    for info in zf.infolist():
        name = decode_zip_name(info)
        target = (dest / name).resolve()
        if not str(target).startswith(str(dest_resolved)):
            raise RuntimeError(f"unsafe zip path: {name}")
        entries.append((name, info.file_size))
        if info.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with zf.open(info) as src, target.open("wb") as out:
            shutil.copyfileobj(src, out)
    return entries


def main() -> None:
    global PARENT_ATT
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--attachments-dir", type=pathlib.Path, default=PARENT_ATT,
                    help="三份原始附件所在目录（默认 CTDNA_ATTACHMENTS_DIR 或仓内 .attachments）")
    ap.add_argument("--out-base", type=pathlib.Path, default=OUT_BASE,
                    help="解压输出根目录（默认 data/raw/attachments，gitignored）")
    args = ap.parse_args()
    PARENT_ATT = args.attachments_dir
    out_base = args.out_base

    if not PARENT_ATT.exists():
        raise SystemExit(
            f"附件目录不存在：{PARENT_ATT}\n"
            f"三份原始材料不入公开仓（见 DATA_POLICY.md）；请放到本机目录后用 "
            f"--attachments-dir 指定，或设置 CTDNA_ATTACHMENTS_DIR。"
        )
    out_base.mkdir(parents=True, exist_ok=True)
    EVID.mkdir(parents=True, exist_ok=True)
    manifest_rows = []
    entry_rows = []

    for att in ATTACHMENTS:
        p: pathlib.Path = resolve_source(att, PARENT_ATT)
        actual = sha256_file(p)
        match = actual == att["sha256"]
        dest = out_base / att["id"]
        n_entries = 0
        if att["kind"] == "zip":
            dest.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(p) as zf:
                entries = safe_extract(zf, dest)
            n_entries = len(entries)
            for name, size in entries:
                entry_rows.append([att["id"], name, size])
        else:
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest / p.name)
            n_entries = 1
        manifest_rows.append(
            {
                "attachment_id": att["id"],
                "source_path_in_parent": str(p),
                "bytes": p.stat().st_size,
                "sha256_expected": att["sha256"],
                "sha256_actual": actual,
                "hash_match": "yes" if match else "NO",
                "kind": att["kind"],
                "extracted_to": _rel(dest),
                "entries": n_entries,
            }
        )
        print(f"{att['id']} hash_match={match} entries={n_entries} -> {dest}")
        if not match:
            raise SystemExit(f"SHA-256 mismatch for {att['id']}")

    with (EVID / "attachment_manifest.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()))
        w.writeheader()
        w.writerows(manifest_rows)

    with (EVID / "zip_entries.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["attachment_id", "entry_name_utf8", "file_size_bytes"])
        w.writerows(entry_rows)

    print(f"manifest -> {EVID / 'attachment_manifest.csv'}")
    print(f"entries  -> {EVID / 'zip_entries.csv'} ({len(entry_rows)} rows)")


if __name__ == "__main__":
    main()
