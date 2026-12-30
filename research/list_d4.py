from pathlib import Path

def list_d4():
    p = Path("experiments/experiment_D_specialization")
    for f in p.rglob("*"):
        print(f.relative_to(p))

if __name__ == '__main__':
    list_d4()
