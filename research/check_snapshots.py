import glob
import os
from pathlib import Path

def check_snapshots():
    for pattern in ["*snapshot*", "*pysnap*", "*fastapi*", "*requests*", "*rich*", "*httpx*"]:
        hits = glob.glob(f"**/{pattern}", recursive=True)
        print(f"Pattern {pattern}: {hits[:5]} (total {len(hits)})")

if __name__ == '__main__':
    check_snapshots()
