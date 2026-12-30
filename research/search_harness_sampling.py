def search_harness():
    txt = open("HARNESS_README.md", encoding="utf-8").read()
    for kw in ["generate_content_config", "load_submission_eval_config", "sampling", "override", "eval_config.yaml"]:
        print(f"\n=== KEYWORD: {kw} ===")
        for i, l in enumerate(txt.splitlines()):
            if kw.lower() in l.lower():
                print(f"Line {i+1}: {l.strip()[:100]}")

if __name__ == '__main__':
    search_harness()
