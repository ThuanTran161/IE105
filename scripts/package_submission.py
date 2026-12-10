"""Cleanly package all IE105 Group 10 submission deliverables into D:\\IE105\\NOP_BAI\\."""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOP_BAI_DIR = PROJECT_ROOT / "NOP_BAI"
ZIP_PATH = NOP_BAI_DIR / "IE105_Nhom10_Flower_OpenSSL_TLS_Code_Tools.zip"

FORBIDDEN_SUFFIXES = {".key", ".srl", ".csr", ".pyc"}
INCLUDE_DIRS = ["src", "scripts", "certs", "dataset", "evidence"]
INCLUDE_ROOT_FILES = ["requirements.txt", ".gitignore", "README.md", "REPORT_OUTLINE.md"]


def main() -> None:
    tmp_demo = PROJECT_ROOT / ".demo_build_tmp"
    if tmp_demo.exists():
        shutil.rmtree(tmp_demo)

    NOP_BAI_DIR.mkdir(parents=True, exist_ok=True)

    # Clean stale artifacts from previous packaging runs
    for stale in (
        "IE105_Flower_OpenSSL_TLS_Code_Tools.zip",
        "KICH_BAN_QUAY_DEMO.md",
        "Bao_Cao_Do_An_IE105_Flower_OpenSSL_TLS_NHOM10.docx",
        "Slide_Bao_Cao_IE105_Flower_OpenSSL_TLS_NHOM10.pptx",
    ):
        sp = NOP_BAI_DIR / stale
        if sp.exists():
            try:
                sp.unlink()
            except PermissionError:
                pass

    # 1. Copy Word report, PowerPoint slides, and Demo Video (if built)
    locked_files: list[str] = []
    for fname in (
        "Bao_Cao_Do_An_IE105_Flower_OpenSSL_TLS.docx",
        "Slide_Bao_Cao_IE105_Flower_OpenSSL_TLS.pptx",
        "Demo_IE105_Nhom10_Flower_OpenSSL_TLS.mp4",
        "Kich_Ban_Thuyet_Trinh_Nhom10_IE105.pdf",
    ):
        src = PROJECT_ROOT / fname
        if src.exists():
            dst = NOP_BAI_DIR / fname
            try:
                shutil.copy2(src, dst)
            except PermissionError:
                if dst.exists() and src.read_bytes() == dst.read_bytes():
                    pass  # Identical content already in place
                else:
                    alt = NOP_BAI_DIR / f"{dst.stem}_NHOM10{dst.suffix}"
                    shutil.copy2(src, alt)
                    locked_files.append(f"{fname} (dang mo trong ung dung khac -> da luu ban moi tai {alt.name})")
        else:
            print(f"[WARN] Optional deliverable not found yet: {src}")

    # 2. Copy Dataset folder ready to upload to Google Drive
    ds_out = NOP_BAI_DIR / "Dataset_Upload_GoogleDrive"
    if ds_out.exists():
        shutil.rmtree(ds_out)
    shutil.copytree(PROJECT_ROOT / "dataset", ds_out)

    # 3. Build clean Code & Tools ZIP (strictly excluding private keys & venv)
    prefix = Path("IE105_Nhom10_Flower_OpenSSL_TLS")
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fname in INCLUDE_ROOT_FILES:
            fp = PROJECT_ROOT / fname
            if fp.exists():
                zf.write(fp, arcname=str(prefix / fname))
        for dname in INCLUDE_DIRS:
            dpath = PROJECT_ROOT / dname
            for fp in sorted(dpath.rglob("*")):
                if fp.is_dir():
                    continue
                if "__pycache__" in fp.parts:
                    continue
                if fp.suffix.lower() in FORBIDDEN_SUFFIXES:
                    continue
                rel = fp.relative_to(PROJECT_ROOT)
                zf.write(fp, arcname=str(prefix / rel))

    # 4. Security & integrity audit
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        names = zf.namelist()
        bad = [
            n
            for n in names
            if any(n.lower().endswith(ext) for ext in FORBIDDEN_SUFFIXES)
            or ".venv" in n
            or "__pycache__" in n
            or ".demo_build_tmp" in n
        ]
        assert not bad, f"SECURITY AUDIT FAILED: {bad}"
        print(f"[OK] ZIP AUDIT PASSED: {len(names)} files, {ZIP_PATH.stat().st_size:,} bytes")

    print("\n--- NOP_BAI CONTENTS ---")
    for p in sorted(NOP_BAI_DIR.rglob("*")):
        if p.is_file() and not p.name.startswith("~$"):
            print(f"  {p.relative_to(NOP_BAI_DIR)}  ({p.stat().st_size:,} bytes)")
    if locked_files:
        print("\n[WARN] LOCKED FILES:")
        for item in locked_files:
            print(f"  - {item}")


if __name__ == "__main__":
    main()
