import ast
import hashlib
import re
from difflib import SequenceMatcher


def normalize_ast_fingerprint(code: str) -> str:
    """Computes a structural fingerprint without executing student code."""
    try:
        tree = ast.parse(code)
        dumped = ast.dump(tree, annotate_fields=False)
        return hashlib.sha256(dumped.encode("utf-8")).hexdigest()
    except SyntaxError:
        cleaned = re.sub(r"#.*", "", code).strip()
        return hashlib.sha256(cleaned.encode("utf-8")).hexdigest()


def is_meaningful_edit(prev_hash: str, current_code: str) -> bool:
    if not prev_hash:
        return False
    return normalize_ast_fingerprint(current_code) != prev_hash


def sanitize_hint_output(hint_text: str, reference_solution: str, hidden_tests: list[str]) -> tuple[str, bool]:
    was_redacted = False
    cleaned = hint_text

    for test in hidden_tests:
        core_expr = test.replace("assert ", "").strip()
        if core_expr in cleaned:
            cleaned = cleaned.replace(core_expr, "[REDACTED_TEST]")
            was_redacted = True

    if re.search(r"def\s+\w+\s*\([^)]*\)\s*:[\s\S]*?return\s+", cleaned):
        cleaned = (
            "Focus on tracing how your condition or loop updates the result on edge cases, "
            "rather than rewriting the whole function at once. Check your current hint stage."
        )
        was_redacted = True

    ratio = SequenceMatcher(None, cleaned.strip(), reference_solution.strip()).ratio()
    if ratio > 0.72:
        cleaned = (
            "Look closely at the exact condition or return value in your failing test case. "
            "Try adjusting that single expression and re-running."
        )
        was_redacted = True

    return cleaned, was_redacted 