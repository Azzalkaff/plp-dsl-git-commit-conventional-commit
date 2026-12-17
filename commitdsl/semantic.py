"""Semantic analysis file aturan DSL (dijalankan setelah grammar berhasil)."""
import re
from dataclasses import dataclass
from pathlib import Path

from .dsl_parser import DslConfig, RuleSpec, parse_dsl

PROFILE_DIR = Path(__file__).parent / "profiles"
KNOWN_PROFILES = sorted(p.stem for p in PROFILE_DIR.glob("*.cdsl"))

CASE_OPTIONS = {
    "TYPE_CASE": {"lower", "upper"},
    "SCOPE_CASE": {"lower", "upper"},
    "SUBJECT_CASE": {"lower", "sentence"},
}
TYPE_SCOPE_SUBJECT_RULES = {"TYPE_EMPTY", "TYPE_ENUM", "TYPE_CASE", "SCOPE_CASE",
                            "SUBJECT_EMPTY", "SUBJECT_CASE", "SUBJECT_FULL_STOP",
                            "SUBJECT_MAX_LENGTH"}


@dataclass
class Issue:
    kind: str          # "error" | "warning"
    message: str
    line: int = 0


class DslSemanticError(Exception):
    def __init__(self, issues):
        super().__init__("; ".join(i.message for i in issues))
        self.issues = issues


def check_file(config: DslConfig) -> list:
    """Pemeriksaan 1-7: terhadap isi satu file DSL."""
    issues, seen = [], {}
    if config.profile is not None and config.profile not in KNOWN_PROFILES:
        issues.append(Issue("error", f'Profil "{config.profile}" tidak dikenal '
                                     f'(tersedia: {", ".join(KNOWN_PROFILES)})'))
    for r in config.rules:
        if r.name in seen:
            issues.append(Issue("error", f"Aturan {r.name} dideklarasikan dua kali "
                                         f"(pertama di baris {seen[r.name]})", r.line))
        seen.setdefault(r.name, r.line)
        p = r.params
        if "LIMIT" in p and p["LIMIT"] <= 0:
            issues.append(Issue("error", f"{r.name}: LIMIT harus lebih dari 0", r.line))
        if "CASE" in p and p["CASE"] not in CASE_OPTIONS[r.name]:
            ok = ", ".join(f'"{x}"' for x in sorted(CASE_OPTIONS[r.name]))
            issues.append(Issue("error", f'{r.name}: CASE "{p["CASE"]}" tidak valid (pilihan: {ok})', r.line))
        if "ALLOWED" in p:
            items = p["ALLOWED"]
            if any(not re.fullmatch(r"\S+", x) for x in items):
                issues.append(Issue("error", f"{r.name}: setiap item ALLOWED harus berupa kata tanpa spasi", r.line))
            if len(set(items)) != len(items):
                issues.append(Issue("warning", f"{r.name}: ALLOWED berisi item duplikat", r.line))
        if "FORBIDDEN" in p and p["FORBIDDEN"] == "":
            issues.append(Issue("error", f"{r.name}: FORBIDDEN tidak boleh kosong", r.line))
        if "PATTERN" in p:
            pat = p["PATTERN"]
            if pat == "" or "type" not in pat or "subject" not in pat:
                issues.append(Issue("error", f'{r.name}: PATTERN harus memuat "type" dan "subject"', r.line))
    return issues


def check_merged(rules: dict) -> list:
    """Pemeriksaan 8-10: terhadap kumpulan aturan efektif (profil + file pengguna)."""
    issues = []
    active = {n: r for n, r in rules.items() if r.enabled}
    hm, sm = active.get("HEADER_MAX_LENGTH"), active.get("SUBJECT_MAX_LENGTH")
    if hm and sm and sm.params["LIMIT"] > hm.params["LIMIT"]:
        issues.append(Issue("warning", f"SUBJECT_MAX_LENGTH ({sm.params['LIMIT']}) lebih besar dari "
                                       f"HEADER_MAX_LENGTH ({hm.params['LIMIT']})", sm.line))
    if "HEADER_FORMAT" not in active and TYPE_SCOPE_SUBJECT_RULES & set(active):
        issues.append(Issue("warning", "HEADER_FORMAT nonaktif, padahal aturan type/scope/subject aktif: "
                                       "header yang rusak tidak akan terdeteksi"))
    if not active:
        issues.append(Issue("warning", "Tidak ada aturan yang aktif"))
    return issues


def load_rules(text: str):
    """Grammar -> semantic analysis -> gabungkan dengan profil.
    Return (dict nama->RuleSpec, daftar peringatan). Melempar DslSyntaxError / DslSemanticError."""
    config = parse_dsl(text)
    issues = check_file(config)
    errors = [i for i in issues if i.kind == "error"]
    if errors:
        raise DslSemanticError(errors)

    merged: dict = {}
    if config.profile:
        base = parse_dsl((PROFILE_DIR / f"{config.profile}.cdsl").read_text(encoding="utf-8"))
        merged.update({r.name: r for r in base.rules})
    merged.update({r.name: r for r in config.rules})   # aturan pengguna menimpa profil

    issues += check_merged(merged)
    errors = [i for i in issues if i.kind == "error"]
    if errors:
        raise DslSemanticError(errors)
    return merged, [i for i in issues if i.kind == "warning"]
