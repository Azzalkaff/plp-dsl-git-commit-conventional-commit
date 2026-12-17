"""Menjalankan semua kasus uji dan menulis test_cases/test_cases.md dari HASIL NYATA.
Jalankan: python test_cases/generate_report.py"""
import html, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parent))

from cases import BASE, DSL_SEMANTIC_ERR, DSL_SEMANTIC_WARN, DSL_SYNTAX, INVALID, VALID
from commitdsl.dsl_parser import DslSyntaxError
from commitdsl.semantic import DslSemanticError, load_rules
from commitdsl.validator import validate_text

total = passed = 0


def cell(text: str) -> str:
    """Tampilkan teks multi-baris di sel tabel Markdown."""
    parts = []
    for ln in text.split("\n"):
        parts.append(f"<code>{html.escape(ln)}</code>" if ln else "<i>(baris kosong)</i>")
    return "<br>".join(parts).replace("|", "&#124;")


def status(ok: bool) -> str:
    global total, passed
    total += 1; passed += ok
    return "LULUS" if ok else "**GAGAL**"


def commit_table(rows, valid):
    out = ["| ID | Skenario | Input | Hasil yang diharapkan | Hasil aktual | Status |",
           "|----|----------|-------|-----------------------|--------------|--------|"]
    for row in rows:
        cid, desc, commit = row[:3]
        expected = [] if valid else sorted(row[3])
        v, _ = validate_text(commit, BASE)
        actual = [f"{x.rule} ({x.level})" for x in v]
        exp_txt = "Lolos tanpa pelanggaran" if not expected else ", ".join(expected)
        act_txt = "Lolos tanpa pelanggaran" if not actual else ", ".join(actual)
        ok = sorted({x.rule for x in v}) == expected
        out.append(f"| {cid} | {desc} | {cell(commit)} | {exp_txt} | {act_txt} | {status(ok)} |")
    return "\n".join(out)


def dsl_table(rows, kind):
    out = ["| ID | Skenario | Input (file aturan) | Hasil yang diharapkan | Hasil aktual | Status |",
           "|----|----------|---------------------|-----------------------|--------------|--------|"]
    for cid, desc, text in rows:
        exp = {"syntax": "DslSyntaxError", "error": "DslSemanticError",
               "warn": "Lolos dengan peringatan DSL"}[kind]
        try:
            _, warnings = load_rules(text)
            act, ok = (f"Lolos; peringatan: {warnings[0].message}" if warnings else "Lolos tanpa peringatan"), (kind == "warn" and bool(warnings))
        except DslSyntaxError as e:
            act, ok = f"DslSyntaxError: {str(e)[:70]}", kind == "syntax"
        except DslSemanticError as e:
            act, ok = f"DslSemanticError: {e.issues[0].message}", kind == "error"
        out.append(f"| {cid} | {desc} | {cell(text.rstrip(chr(10)))} | {exp} | {act.replace('|', '&#124;')} | {status(ok)} |")
    return "\n".join(out)


body = [
    "# Test Cases: Git Commit Message Validator DSL\n",
    "Dokumen ini dihasilkan otomatis oleh `test_cases/generate_report.py` dari hasil eksekusi program sebenarnya. "
    "Seluruh kasus pesan commit dijalankan dengan profil `conventional` (`PROFILE \"conventional\"`), "
    "sehingga level yang tampil pada kolom hasil aktual adalah level bawaan profil.\n",
    "Cara menjalankan ulang:\n\n```bash\npython -m unittest discover -s test_cases -v   # unit test\n"
    "python test_cases/generate_report.py            # memperbarui dokumen ini\n```\n",
    "## 1. Pesan Commit Valid\n", commit_table(VALID, True), "",
    "## 2. Pesan Commit Tidak Valid\n",
    "Kolom \"diharapkan\" berisi nama aturan yang seharusnya dilanggar; level ditentukan oleh profil.\n",
    commit_table(INVALID, False), "",
    "## 3. File Aturan DSL: Syntax Error (Grammar)\n", dsl_table(DSL_SYNTAX, "syntax"), "",
    "## 4. File Aturan DSL: Semantic Error\n",
    "Lolos grammar, tetapi ditolak oleh semantic analysis.\n", dsl_table(DSL_SEMANTIC_ERR, "error"), "",
    "## 5. File Aturan DSL: Peringatan Semantic Analysis\n",
    "Diterima, tetapi menghasilkan peringatan.\n", dsl_table(DSL_SEMANTIC_WARN, "warn"), "",
]
summary = f"## 6. Ringkasan\n\n**{passed} dari {total} kasus uji lulus.**\n"
body.append(summary)
(ROOT / "test_cases" / "test_cases.md").write_text("\n".join(body) + "\n", encoding="utf-8")
print(f"{passed}/{total} lulus")
sys.exit(0 if passed == total else 1)
