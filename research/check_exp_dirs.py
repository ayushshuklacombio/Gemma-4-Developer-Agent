from pathlib import Path

p = Path("experiments")
for sub in p.iterdir():
    if sub.is_dir():
        print(f"Dir: {sub.name}")
