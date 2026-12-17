"""Grammar 1: membaca file aturan DSL (.cdsl) menjadi daftar RuleSpec."""
import json
from dataclasses import dataclass, field
from pathlib import Path

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput
from lark.indenter import Indenter

GRAMMAR = Path(__file__).resolve().parent.parent / "grammar.lark"


class CdslIndenter(Indenter):
    NL_type = "_NEWLINE"
    OPEN_PAREN_types = ["LSQB"]   # baris baru di dalam [ ... ] diabaikan
    CLOSE_PAREN_types = ["RSQB"]
    INDENT_type = "_INDENT"
    DEDENT_type = "_DEDENT"
    tab_len = 4


@dataclass
class RuleSpec:
    name: str
    level: str
    params: dict = field(default_factory=dict)
    enabled: bool = True
    line: int = 0


@dataclass
class DslConfig:
    profile: str | None
    rules: list


class DslSyntaxError(Exception):
    def __init__(self, message, line=0):
        super().__init__(message)
        self.line = line


class _ToConfig(Transformer):
    def STRING(self, t): return json.loads(t)
    def INT(self, t): return int(t)
    def BOOL(self, t): return str(t) == "true"
    def SEVERITY(self, t): return str(t)

    def string_list(self, items): return list(items)
    def profile_stmt(self, c): return c[0]

    def level_stmt(self, c): return ("level", c[0])
    def allowed_stmt(self, c): return ("ALLOWED", c[0])
    def limit_stmt(self, c): return ("LIMIT", c[0])
    def case_stmt(self, c): return ("CASE", c[0])
    def forbid_stmt(self, c): return ("FORBIDDEN", c[0])
    def pattern_stmt(self, c): return ("PATTERN", c[0])
    def required_stmt(self, c): return ("REQUIRED", c[0])
    def enabled_stmt(self, c): return ("enabled", c[0])

    def _rule(self, children):
        name_token, *stmts = children
        spec = RuleSpec(name=str(name_token), level="ERROR", line=name_token.line)
        for key, value in stmts:
            if key == "level":
                spec.level = value
            elif key == "enabled":
                spec.enabled = value
            else:
                spec.params[key] = value
        return spec

    list_rule = limit_rule = case_rule = forbid_rule = pattern_rule = flag_rule = _rule

    def start(self, children):
        profile = next((c for c in children if isinstance(c, str)), None)
        rules = [c for c in children if isinstance(c, RuleSpec)]
        return DslConfig(profile, rules)


_parser = Lark(GRAMMAR.read_text(encoding="utf-8"), parser="lalr",
               postlex=CdslIndenter(), propagate_positions=True)


def parse_dsl(text: str) -> DslConfig:
    """Parse teks DSL. Melempar DslSyntaxError jika melanggar grammar."""
    text = text.replace("\r\n", "\n").rstrip("\n") + "\n"
    try:
        tree = _parser.parse(text)
    except UnexpectedInput as e:
        raise DslSyntaxError(f"Syntax error: {str(e).splitlines()[0]}", getattr(e, "line", 0)) from e
    return _ToConfig().transform(tree)
