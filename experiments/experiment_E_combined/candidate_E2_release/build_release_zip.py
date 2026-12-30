#!/usr/bin/env python3
"""
Build Candidate E2 Release Zip
Project Gemma - Phase 3 Pre-Flight Packaging
"""

import hashlib
import os
import zipfile
from pathlib import Path

RELEASE_DIR = Path("experiments/experiment_E_combined/candidate_E2_release").resolve()
STAGING_DIR = RELEASE_DIR / "staging"
ZIP_PATH = RELEASE_DIR / "E2.zip"

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().lower()

def build_zip():
    print("=" * 70)
    print("BUILDING CANDIDATE E2 RELEASE ARCHIVE (E2.zip)")
    print("=" * 70)
    
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
        
    file_list = []
    for root, _, files in os.walk(STAGING_DIR):
        for f in sorted(files):
            fp = Path(root) / f
            rel = fp.relative_to(STAGING_DIR).as_posix()
            file_list.append((fp, rel))
            
    print(f"Adding {len(file_list)} files to {ZIP_PATH.name}:")
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fp, rel in file_list:
            # Ensure no absolute paths or traversal
            assert not rel.startswith(("/", "\\", "..")), f"Invalid archive path: {rel}"
            zf.write(fp, arcname=rel)
            print(f"  + {rel:<48} ({fp.stat().st_size:>5} B)")
            
    # Verify zip integrity
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        bad_file = zf.testzip()
        assert bad_file is None, f"Corrupted file in zip: {bad_file}"
        namelist = zf.namelist()
        
    zip_size = ZIP_PATH.stat().st_size
    zip_sha256 = sha256_file(ZIP_PATH)
    
    print("-" * 70)
    print(f"Archive Created:    {ZIP_PATH}")
    print(f"Archive Size:       {zip_size:,} bytes")
    print(f"Archive SHA-256:    {zip_sha256}")
    print(f"Archived Files:     {len(namelist)} files")
    print("[PASS] Archive integrity check: 100% CLEAN (0 CRC errors).")
    print("=" * 70)
    return zip_size, zip_sha256, namelist

if __name__ == "__main__":
    build_zip()
