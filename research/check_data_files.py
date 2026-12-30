import glob
import os
from pathlib import Path

def check_data():
    exts = ["*.json", "*.npz", "*.npy", "*.graphml", "*.pkl", "*.csv"]
    for ext in exts:
        files = glob.glob(f"**/{ext}", recursive=True)
        # exclude node_modules or large git if any
        files = [f for f in files if not f.startswith(".git")]
        print(f"Extension {ext}: {len(files)} files found")
        for f in files[:5]:
            print(f"   {f}")

if __name__ == '__main__':
    check_data()
