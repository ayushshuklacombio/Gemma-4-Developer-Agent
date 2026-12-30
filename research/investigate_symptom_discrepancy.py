import glob
import re

def search_definitions():
    files = glob.glob("research/**/*.py", recursive=True) + glob.glob("research/**/*.md", recursive=True) + glob.glob("*.md")
    for f in files:
        txt = open(f, encoding='utf-8', errors='ignore').read()
        if "symptom" in txt.lower():
            for line in txt.splitlines():
                if any(k in line.lower() for k in ["72%", "72.1%", "9.3%", "symptom-only", "explicit", "93"]):
                    print(f"[{f}]: {line.strip()}")

if __name__ == '__main__':
    search_definitions()
