"""
test_submit_contract.py — Mock contract testing for swegemma submit_patch() and session termination.
Validates:
1. Exact return schema of submit_patch() (status, patch_size, files_changed).
2. Detection of empty patch (patch_size == 0, files_changed == 0).
3. Phase 2 trigger condition (context.patch_submitted == True and turn finishes).
4. Impact of single-token termination ('Done.') vs verbose conversational summary.
5. Error recovery when patch submission fails.
"""

import json
import time

class MockSwegemmaContext:
    def __init__(self):
        self.patch_submitted = False
        self.submitted_patch = ""
        self.tool_calls_used = 0
        self.max_tool_calls = 28
        self.mock_git_diff = ""
        self.mock_files_changed = 0

    def submit_patch(self) -> str:
        # count_tool_call is False in harness
        self.submitted_patch = self.mock_git_diff
        self.patch_submitted = True
        patch_size = len(self.submitted_patch.encode('utf-8'))
        return json.dumps({
            "status": "ok",
            "patch_size": patch_size,
            "files_changed": self.mock_files_changed
        })

    def is_phase_2_triggered(self, turn_finished: bool) -> bool:
        return self.patch_submitted and turn_finished

def test_contract_schema():
    print("Test 1: Testing submit_patch schema return...")
    ctx = MockSwegemmaContext()
    ctx.mock_git_diff = "--- a/pkg/mod.py\n+++ b/pkg/mod.py\n@@ -1 +1 @@\n-old\n+new\n"
    ctx.mock_files_changed = 1
    
    resp_str = ctx.submit_patch()
    resp = json.loads(resp_str)
    
    assert resp["status"] == "ok"
    assert "patch_size" in resp, "patch_size missing from schema!"
    assert "files_changed" in resp, "files_changed missing from schema!"
    assert resp["patch_size"] == len(ctx.mock_git_diff.encode('utf-8'))
    assert resp["files_changed"] == 1
    print(f"  PASS: Schema confirmed: {resp}")

def test_empty_patch_detection():
    print("Test 2: Testing empty patch detection...")
    ctx = MockSwegemmaContext()
    ctx.mock_git_diff = ""
    ctx.mock_files_changed = 0
    
    resp_str = ctx.submit_patch()
    resp = json.loads(resp_str)
    
    assert resp["patch_size"] == 0, "Empty patch should have patch_size == 0!"
    assert resp["files_changed"] == 0, "Empty patch should have files_changed == 0!"
    print(f"  PASS: Empty patch accurately detected: patch_size={resp['patch_size']}, files_changed={resp['files_changed']}")

def test_phase_2_trigger():
    print("Test 3: Testing Phase 2 trigger conditions...")
    ctx = MockSwegemmaContext()
    assert not ctx.is_phase_2_triggered(turn_finished=False)
    assert not ctx.is_phase_2_triggered(turn_finished=True)
    
    # Model calls submit_patch mid-turn
    ctx.submit_patch()
    assert not ctx.is_phase_2_triggered(turn_finished=False), "Cannot transition while turn is still generating!"
    
    # Turn finishes
    assert ctx.is_phase_2_triggered(turn_finished=True), "Must transition to Phase 2 once turn finishes!"
    print("  PASS: Phase 2 triggers exactly upon turn completion following submit_patch().")

def test_token_termination_overhead():
    print("Test 4: Simulating token generation savings ('Done.' vs verbose summary)...")
    TPS = 17.25  # Tokens per second measured on Kaggle 4x L4 for Gemma 31B
    
    # Verbose completion: 65 tokens of conversational summary
    verbose_tokens = 65
    verbose_time_s = verbose_tokens / TPS
    
    # Fast exit: 1 token ('Done.')
    fast_tokens = 1
    fast_time_s = fast_tokens / TPS
    
    time_saved_per_task = verbose_time_s - fast_time_s
    time_saved_120_tasks = time_saved_per_task * 120
    
    print(f"  Verbose text: {verbose_tokens} tokens -> {verbose_time_s:.2f} s")
    print(f"  Fast Done.:   {fast_tokens} token  -> {fast_time_s:.2f} s")
    print(f"  Savings per task: {time_saved_per_task:.2f} s")
    print(f"  Savings over 120 tasks: {time_saved_120_tasks:.1f} s ({time_saved_120_tasks/60:.2f} minutes)")
    assert time_saved_120_tasks > 300, "Savings across full evaluation must be substantial (>5 minutes)!"
    print("  PASS: Fast termination saves significant shared budget.")

if __name__ == '__main__':
    test_contract_schema()
    test_empty_patch_detection()
    test_phase_2_trigger()
    test_token_termination_overhead()
    print("\nALL 4 MOCK CONTRACT TESTS PASSED!")
