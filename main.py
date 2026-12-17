"""CLI: python main.py --rules examples/rules.cdsl --message examples/valid_commit.txt"""
import argparse
import sys
from pathlib import Path

from commitdsl.dsl_parser import DslSyntaxError
from commitdsl.semantic import DslSemanticError
from commitdsl.validator import validate_text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Git Commit Message Validator DSL")
    ap.add_argument("--rules", help="file aturan DSL (.cdsl); default: profil conventional")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--message", help="file berisi pesan commit")
    g.add_argument("--text", help="pesan commit langsung sebagai teks")
    a = ap.parse_args(argv)

    dsl = Path(a.rules).read_text(encoding="utf-8") if a.rules else 'PROFILE "conventional"\n'
    commit = Path(a.message).read_text(encoding="utf-8") if a.message else a.text.replace("\\n", "\n")

    try:
        violations, warnings = validate_text(commit, dsl)
    except DslSyntaxError as e:
        print(f"[DSL ERROR] {e}", file=sys.stderr)
        return 2
    except DslSemanticError as e:
        for i in e.issues:
            where = f" (baris {i.line})" if i.line else ""
            print(f"[DSL ERROR] {i.message}{where}", file=sys.stderr)
        return 2

    for w in warnings:
        print(f"[DSL WARNING] {w.message}")
    for v in violations:
        print(f"[{v.level}] {v.rule} (baris {v.line}): {v.message}")

    n = {lvl: sum(v.level == lvl for v in violations) for lvl in ("ERROR", "WARNING", "INFO")}
    if not violations:
        print("VALID: pesan commit sesuai semua aturan aktif.")
    else:
        print(f"Ringkasan: {n['ERROR']} error, {n['WARNING']} warning, {n['INFO']} info")
    return 1 if n["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
