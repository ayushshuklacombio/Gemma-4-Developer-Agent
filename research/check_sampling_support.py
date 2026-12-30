def check_sampling_support():
    txt = open("HARNESS_README.md", encoding="utf-8").read()
    for l in txt.splitlines():
        if any(k in l.lower() for k in ["temperature", "sampling", "generate_content_config"]):
            print(l.strip()[:110])

if __name__ == '__main__':
    check_sampling_support()
