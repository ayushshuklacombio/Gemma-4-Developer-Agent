import hashlib
import zipfile
import json
import yaml

def inspect_archives():
    base_zip = "backup_022_baseline/submission_022.zip"
    e1_zip = "experiments/experiment_E_combined/E1.zip"
    
    # Checksums
    sha_base = hashlib.sha256(open(base_zip, 'rb').read()).hexdigest()
    sha_e1 = hashlib.sha256(open(e1_zip, 'rb').read()).hexdigest()
    
    print("=== ARCHIVE VERIFICATION ===")
    print(f"Baseline: {base_zip} -> SHA-256: {sha_base}")
    print(f"E1:       {e1_zip} -> SHA-256: {sha_e1}")
    
    print("\n--- BASELINE ARCHIVE CONTENTS ---")
    with zipfile.ZipFile(base_zip, 'r') as z:
        for info in z.infolist():
            print(f"  {info.filename} ({info.file_size} bytes)")
            if any(k in info.filename for k in ["sampling", "eval", "agent"]):
                content = z.read(info.filename).decode('utf-8', errors='ignore')
                print(f"    >>> CONTENT ({info.filename}):\n{content.strip()}\n")
                
    print("\n--- CANDIDATE E1 ARCHIVE CONTENTS ---")
    with zipfile.ZipFile(e1_zip, 'r') as z:
        for info in z.infolist():
            print(f"  {info.filename} ({info.file_size} bytes)")
            if any(k in info.filename for k in ["sampling", "eval", "agent"]):
                content = z.read(info.filename).decode('utf-8', errors='ignore')
                print(f"    >>> CONTENT ({info.filename}):\n{content.strip()}\n")

if __name__ == '__main__':
    inspect_archives()
