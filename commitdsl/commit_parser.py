"""Grammar 2: pesan commit -> model CommitMessage (semantic analysis pesan commit)."""
from dataclasses import dataclass, field
from pathlib import Path

from lark import Lark, Token
from lark.exceptions import UnexpectedInput

GRAMMAR = Path(__file__).resolve().parent.parent / "commit_grammar.lark"
_parser = Lark(GRAMMAR.read_text(encoding="utf-8"), parser="lalr")


@dataclass
class Footer:
    token: str
    separator: str
    value: str
    line: int


@dataclass
class CommitMessage:
    raw: str
    header: str                      # baris pertama apa adanya
    header_error: bool = False       # True jika header gagal di-parse (Grammar 2)
    type: str = ""
    scope: str | None = None
    subject: str = ""
    breaking_mark: bool = False      # ada "!" sebelum ":"
    lines: list = field(default_factory=list)   # [(kind, teks)] setelah header; kind: blank|text|footer
    footers: list = field(default_factory=list) # blok footer = baris footer berurutan di akhir pesan
    footer_start: int | None = None  # nomor baris (1-based) footer pertama


def _split_footer(text: str) -> tuple:
    for sep in (": ", " #"):
        i = text.find(sep)
        if i > 0:
            return text[:i], sep, text[i + len(sep):]
    return text, "", ""


def parse_commit(text: str) -> CommitMessage:
    text = text.replace("\r\n", "\n").rstrip("\n")
    msg = CommitMessage(raw=text, header=text.split("\n", 1)[0])
    try:
        tree = _parser.parse(text)
    except UnexpectedInput:
        msg.header_error = True
        return msg

    header, *line_nodes = tree.children
    for node in header.children:
        if isinstance(node, Token):
            if node.type == "TYPE":
                msg.type = str(node)
            elif node.type == "SUBJECT":
                msg.subject = str(node)
            elif node.type == "BANG":
                msg.breaking_mark = True
        else:                                   # subtree "scope"
            msg.scope = str(node.children[0])

    for node in line_nodes:
        kind = {"blank_line": "blank", "text_line": "text", "footer_line": "footer"}[node.data]
        msg.lines.append((kind, str(node.children[0]) if node.children else ""))

    # Blok footer = rentetan baris footer di akhir pesan
    i = len(msg.lines)
    while i > 0 and msg.lines[i - 1][0] == "footer":
        i -= 1
    for idx in range(i, len(msg.lines)):
        token, sep, value = _split_footer(msg.lines[idx][1])
        msg.footers.append(Footer(token, sep, value, line=idx + 2))   # +2: header = baris 1
    if i < len(msg.lines):
        msg.footer_start = i + 2
    return msg
