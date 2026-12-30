import hashlib
import json
import subprocess
import sys
import torch
from pathlib import Path

def check_env_and_hashes():
    # 1. Verify Hashes
    baseline_p = Path("backup_022_baseline/submission_022.zip")
    e1_p = Path("experiments/experiment_E_combined/E1.zip")
    d4_p = Path("experiments/experiment_D_specialization/D4.zip")
    
    sha_base = hashlib.sha256(baseline_p.read_bytes()).hexdigest()
    sha_e1 = hashlib.sha256(e1_p.read_bytes()).hexdigest()
    sha_d4 = hashlib.sha256(d4_p.read_bytes()).hexdigest()
    
    print("=== INTEGRITY VERIFICATION ===")
    print(f"Baseline SHA-256: {sha_base}")
    expected_base = "5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2"
    assert sha_base == expected_base, f"Baseline mismatch: {sha_base}"
    print("Baseline integrity: 100% VERIFIED!")
    
    print(f"E1 SHA-256:       {sha_e1}")
    expected_e1 = "5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8"
    assert sha_e1 == expected_e1, f"E1 mismatch: {sha_e1}"
    print("E1 integrity:       100% VERIFIED!")
    
    print(f"D4 SHA-256:       {sha_d4}")
    expected_d4 = "e2e9aab673f8a0ac1e2658028da4ec5eb3f1b8fef3dd59dd0478727b9470aa9f"
    assert sha_d4 == expected_d4, f"D4 integrity: {sha_d4}"
    print("D4 integrity:       100% VERIFIED!")
    
    # 2. Check local GPU & Compute availability
    print("\n=== COMPUTE HARDWARE CHECK ===")
    cuda_avail = torch.cuda.is_available()
    print(f"CUDA Available: {cuda_avail}")
    if cuda_avail:
        device_count = torch.cuda.device_count()
        print(f"CUDA Device Count: {device_count}")
        for i in range(device_count):
            print(f"  Device {i}: {torch.cuda.get_device_name(i)} (VRAM: {torch.cuda.get_device_properties(i).total_memory / (1024**3):.2f} GB)")
    else:
        print("No local CUDA GPU detected. (Local host is Windows CPU).")
        
    # Check docker / container availability
    print("\n=== SANDBOX ENGINE CHECK ===")
    try:
        res = subprocess.run(["docker", "version"], capture_output=True, text=True, timeout=5)
        print("Docker status: available, returncode", res.returncode)
    except Exception as e:
        print("Docker status: not available or not running on host:", e)

if __name__ == '__main__':
    check_env_and_hashes()
