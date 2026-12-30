import glob

for p in glob.glob("research/**/*.py", recursive=True) + glob.glob("research/**/*.md", recursive=True) + glob.glob("results/**/*", recursive=True):
    try:
        txt = open(p, encoding='utf-8', errors='ignore').read()
        if "15661" in txt or "file_creation" in txt:
            print(f"Match in {p}")
    except Exception:
        pass
