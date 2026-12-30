from typing import Any, Dict, List

def score_diff_risk(diff_text: str) -> Dict[str, Any]:
    raw = str(diff_text or "")
    if not raw.strip():
        return {"ok": False, "error": "empty_diff"}
    files_touched: List[str] = []
    added = 0
    removed = 0
    hazards: List[str] = []
    for ln in raw.splitlines():
        if ln.startswith("+++ b/"):
            fp = ln[6:].strip()
            if fp and fp not in files_touched:
                files_touched.append(fp)
        elif ln.startswith("+") and not ln.startswith("+++"):
            added += 1
            code_ln = ln[1:].strip()
            if "eval(" in code_ln or "exec(" in code_ln:
                hazards.append("dynamic_eval_exec")
            if code_ln == "except:":
                hazards.append("bare_except")
            if code_ln.startswith("def ") and ("=[]" in code_ln.replace(" ", "") or "={}" in code_ln.replace(" ", "")):
                hazards.append("mutable_default_arg")
        elif ln.startswith("-") and not ln.startswith("---"):
            removed += 1
    has_tests = any(("test_" in f.lower() or "_test." in f.lower() or "tests/" in f.lower() or ".spec." in f.lower()) for f in files_touched)
    risk = min(100, len(hazards) * 25 + (20 if (added >= 15 and not has_tests) else 0) + (20 if added > 200 else (10 if added > 80 else 0)) + (15 if len(files_touched) > 5 else 0))
    verdict = "HIGH_RISK" if (hazards or risk >= 50) else ("NEEDS_TESTS" if (added >= 15 and not has_tests) else "APPROVE_CANDIDATE")
    return {"ok": True, "files_touched": files_touched, "lines_added": added, "lines_removed": removed, "has_test_changes": has_tests, "hazards": hazards, "risk_score": risk, "verdict": verdict}
