"""Menjalankan rules aktif terhadap CommitMessage dan mengumpulkan Violation."""
from .commit_parser import CommitMessage, parse_commit
from .rules import HEADER_RULES, REGISTRY, Violation
from .semantic import load_rules

ORDER = {"ERROR": 0, "WARNING": 1, "INFO": 2}


def validate(commit: CommitMessage, rules: dict) -> list:
    violations = []
    for name, spec in rules.items():
        if not spec.enabled:
            continue
        if commit.header_error and name not in HEADER_RULES:
            continue                      # tidak ada data type/scope/subject untuk diperiksa
        for message, line in REGISTRY[name](commit, spec):
            violations.append(Violation(name, spec.level, message, line))
    return sorted(violations, key=lambda v: (ORDER[v.level], v.line))


def validate_text(commit_text: str, dsl_text: str):
    """Pintasan: DSL + teks commit -> (violations, peringatan DSL)."""
    rules, warnings = load_rules(dsl_text)
    return validate(parse_commit(commit_text), rules), warnings
