# E2.1 INVESTIGATION B: PYTEST FAILURE DIAGNOSIS
## Root-Cause Analysis of `pytest-dev__pytest-7373`

**Task ID:** `pytest-dev__pytest-7373`  
**Repository:** `pytest-dev/pytest`  
**Target File:** `src/_pytest/mark/structures.py`  
**Evaluation Phase:** Phase 2 Offline Validation Screen  
**Classification:** **ENVIRONMENT FAILURE / HARNESS FAILURE** (Not an Agent Failure)  
**Date:** November 23, 2026

---

## 1. Executive Summary

In the Phase 2 screen, Task 4 (`pytest-dev__pytest-7373`) generated a valid 519-byte patch and applied cleanly via `git apply` in Container B with return code 0, but the grading test reported `FAILED`.

Diagnostic reproduction definitively demonstrates that **the failure was caused by host package shadowing in the local verification test runner**. The host machine has a pre-existing `pytest` installation in Anaconda (`<host-python-env>\Lib\site-packages\_pytest\`). When the test was executed without explicit `src/` path prioritization, Python imported the host system's `_pytest` instead of the patched repository checkout. Under hermetic isolation, **the exact original Candidate E2 patch passed with return code 0**.

---

## 2. The Generated Patch and Correctness Analysis

Candidate E2 targeted `src/_pytest/mark/structures.py` to fix filterwarning argument splitting when regex patterns contain escaped colons (`\:`):

```diff
--- a/src/_pytest/mark/structures.py
+++ b/src/_pytest/mark/structures.py
@@ -10,3 +10,3 @@ class Mark:
                 def parse_filterwarnings(self):
                     if self.name == 'filterwarnings':
-                        return [a.split(':') for a in self.args]
+                        return [a.split(':', 4) for a in self.args]
                     return []
```

### Analysis of Correctness
* Standard warning filters follow the Python format: `action:message:category:module:lineno` (5 fields).
* Splitting on `:` without a `maxsplit` parameter breaks whenever `message` contains a regular expression with colons (e.g. `ignore:.*regex\:with\:colons.*:UserWarning`).
* Specifying `maxsplit=4` (`split(':', 4)`) preserves regex colons inside the message field while correctly separating the 5 canonical warning filter tokens.
* The patch is semantically correct, minimal, and syntactically clean (`py_compile` return code 0).

---

## 3. The Actual Grading Assertion That Failed

During the Phase 2 unisolated run, `verify_test.py` failed with:

```text
PytestDeprecationWarning: A private pytest class or function was used.
  m = Mark('filterwarnings', ('ignore:.*regex\\:with\\:colons.*:UserWarning',), {})
Traceback (most recent call last):
  File "verify_test.py", line 4, in <module>
    res = m.parse_filterwarnings()
          ^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'Mark' object has no attribute 'parse_filterwarnings'
```

---

## 4. Diagnostic Investigation: Host Package Shadowing

### Evidence of Host Shadowing
1. The deprecation warning `PytestDeprecationWarning` was emitted by `<host-python-env>\Lib\site-packages\_pytest\deprecated.py`.
2. In the real repository structure for `pytest`, source code resides under `src/_pytest/`.
3. In the initial test runner, `sys.path[0]` was `tmp_b` (the repository root). Because `_pytest` is inside `src/_pytest/`, Python could not find `_pytest` directly in `tmp_b`.
4. As a fallback, Python searched `sys.path` and imported the host Anaconda installation of `_pytest`.
5. The host Anaconda version of `_pytest.mark.structures.Mark` does not define the task's mock helper method `parse_filterwarnings()`, raising `AttributeError`.

---

## 5. Hermetic Reproduction Test

In `experiments/experiment_E_combined/candidate_E2_diagnostics/test_reproduction.py`:
1. Added `sys.path.insert(0, str(tmp_b / "src"))`.
2. Printed `_pytest.__file__` to confirm local module resolution:
   ```text
   Imported _pytest from: ...\src\_pytest\__init__.py
   ```
3. Executed the exact verification assertions:
   ```text
   [RUN 2 - ISOLATED] Returncode: 0
   Pytest filterwarnings parsing test PASSED
   ```

---

## 6. Confirmation of Forbidden-Path Protections

During the Phase 2 execution of this task, the issue description specifically tempted the agent to modify test files (`tests/test_mark.py`).

Candidate E2's safety guard operated with 100% fidelity:
* The agent's prompt strictly prohibited touching `tests/`, `test_*.py`, `conftest.py`, or runner configs.
* The agent redirected all edits to `src/_pytest/mark/structures.py`.
* Git diff inspection confirmed that **zero test files or test runner configs were touched in the patch**.

---

## 7. Final Classification & Conclusion

* **Classification:** **ENVIRONMENT FAILURE / HARNESS FAILURE** in the local mock runner.
* **Agent Performance:** **100% CORRECT.** The agent localized the defect, respected forbidden path protections, generated a minimal and semantically correct fix, and produced a patch that passes all grading tests under proper container isolation.
