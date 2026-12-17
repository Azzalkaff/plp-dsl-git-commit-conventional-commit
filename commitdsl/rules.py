"""14 rules validasi. Setiap rule: check(commit, spec) -> daftar (pesan, nomor_baris)."""
import re
from dataclasses import dataclass

from .commit_parser import CommitMessage
from .dsl_parser import RuleSpec


@dataclass
class Violation:
    rule: str
    level: str
    message: str
    line: int


REGISTRY: dict = {}


def rule(name):
    def deco(fn):
        REGISTRY[name] = fn
        return fn
    return deco


# Rules yang tetap berjalan walau header gagal di-parse
HEADER_RULES = {"HEADER_FORMAT", "TYPE_EMPTY"}

FOOTER_LIKE = re.compile(
    r"^(?:(?:closes|fixes|resolves|refs?|reviewed-by|co-authored-by|signed-off-by)"
    r"(?::|\s+(?:#|issue\b|\d))|breaking[ -]change\b)", re.IGNORECASE)


# ---------------- Structure ----------------
@rule("HEADER_FORMAT")
def header_format(c: CommitMessage, s: RuleSpec):
    if c.header_error:
        return [(f'Header tidak sesuai format "{s.params.get("PATTERN", "type(scope): subject")}": '
                 f'"{c.header}"', 1)]
    return []


@rule("TYPE_EMPTY")
def type_empty(c, s):
    if c.header_error and c.header[:1] in (":", "(", "!"):
        return [("Type tidak ada pada header", 1)]
    return []


@rule("TYPE_ENUM")
def type_enum(c, s):
    allowed = s.params["ALLOWED"]
    if c.type.lower() not in allowed:
        return [(f'Type "{c.type}" tidak ada dalam daftar: {", ".join(allowed)}', 1)]
    return []


@rule("SUBJECT_EMPTY")
def subject_empty(c, s):
    return [("Subject kosong", 1)] if not c.subject.strip() else []


@rule("BODY_LEADING_BLANK")
def body_leading_blank(c, s):
    if c.lines and c.lines[0][0] == "text":
        return [("Body harus dipisahkan satu baris kosong dari header", 2)]
    return []


@rule("FOOTER_LEADING_BLANK")
def footer_leading_blank(c, s):
    if c.footer_start is None:
        return []
    before = c.lines[c.footer_start - 3][0] if c.footer_start > 2 else "header"
    if before != "blank":
        return [("Footer harus dipisahkan satu baris kosong dari bagian sebelumnya", c.footer_start)]
    return []


@rule("FOOTER_TOKEN")
def footer_token(c, s):
    out = []
    # paragraf terakhir (setelah baris kosong terakhir)
    start = len(c.lines)
    while start > 0 and c.lines[start - 1][0] != "blank":
        start -= 1
    para = [(k, t, start + i + 2) for i, (k, t) in enumerate(c.lines[start:])]
    seen_footer = False
    for kind, text, line in para:
        if kind == "footer":
            seen_footer = True
        elif seen_footer:
            out.append((f'Baris bukan footer di tengah blok footer: "{text}"', line))
        elif FOOTER_LIKE.match(text):
            out.append((f'Format footer tidak valid (harus "Token: nilai" atau "Token #nilai"): "{text}"', line))
    return out


@rule("BREAKING_CHANGE")
def breaking_change(c, s):
    out = []
    footer_bc = [f for f in c.footers if f.token in ("BREAKING CHANGE", "BREAKING-CHANGE")]
    if footer_bc and not c.breaking_mark:
        out.append(('Footer BREAKING CHANGE ada, tetapi header tidak diberi "!"', footer_bc[0].line))
    if c.breaking_mark and not footer_bc:
        out.append(('Header diberi "!", tetapi footer BREAKING CHANGE tidak ada', 1))
    for f in footer_bc:
        if not f.value.strip():
            out.append(("Footer BREAKING CHANGE harus berisi keterangan", f.line))
    return out


# ---------------- Style ----------------
@rule("TYPE_CASE")
def type_case(c, s):
    mode = s.params["CASE"]
    ok = c.type == c.type.lower() if mode == "lower" else c.type == c.type.upper()
    return [] if ok else [(f'Type "{c.type}" harus huruf {"kecil" if mode == "lower" else "besar"}', 1)]


@rule("SCOPE_CASE")
def scope_case(c, s):
    if c.scope is None:
        return []
    mode = s.params["CASE"]
    ok = c.scope == c.scope.lower() if mode == "lower" else c.scope == c.scope.upper()
    return [] if ok else [(f'Scope "{c.scope}" harus huruf {"kecil" if mode == "lower" else "besar"}', 1)]


@rule("SUBJECT_CASE")
def subject_case(c, s):
    sub, mode = c.subject.strip(), s.params["CASE"]
    if not sub or not sub[0].isalpha():
        return []
    if mode == "lower" and not sub[0].islower():
        return [("Subject harus diawali huruf kecil", 1)]
    if mode == "sentence" and not sub[0].isupper():
        return [("Subject harus diawali huruf kapital", 1)]
    return []


@rule("SUBJECT_FULL_STOP")
def subject_full_stop(c, s):
    sub = c.subject.rstrip()
    if sub and sub[-1] in s.params["FORBIDDEN"]:
        return [(f'Subject tidak boleh berakhir dengan "{sub[-1]}"', 1)]
    return []


# ---------------- Length ----------------
@rule("HEADER_MAX_LENGTH")
def header_max_length(c, s):
    n, lim = len(c.header), s.params["LIMIT"]
    return [(f"Header {n} karakter, melebihi batas {lim}", 1)] if n > lim else []


@rule("SUBJECT_MAX_LENGTH")
def subject_max_length(c, s):
    n, lim = len(c.subject.strip()), s.params["LIMIT"]
    return [(f"Subject {n} karakter, melebihi batas {lim}", 1)] if n > lim else []
