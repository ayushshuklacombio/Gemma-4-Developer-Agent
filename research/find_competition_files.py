import os
import glob
from pathlib import Path

def find_files():
    for f in ["tasks.jsonl", "*.tgz", "*.tar.gz"]:
        matches = glob.glob(f"**/{f}", recursive=True)
        print(f"Pattern {f}: {matches[:5]} (total {len(matches)})")

if __name__ == '__main__':
    find_files()
