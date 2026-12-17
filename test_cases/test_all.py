"""Unit test. Jalankan: python -m unittest discover -s test_cases -v"""
import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from cases import (BASE, DSL_SEMANTIC_ERR, DSL_SEMANTIC_WARN, DSL_SYNTAX, INVALID, VALID)
from commitdsl.dsl_parser import DslSyntaxError
from commitdsl.semantic import DslSemanticError, load_rules
from commitdsl.validator import validate_text


def rules_hit(commit, dsl=BASE):
    v, _ = validate_text(commit, dsl)
    return sorted({x.rule for x in v})


class CommitTests(unittest.TestCase):
    def test_valid(self):
        for cid, desc, commit in VALID:
            with self.subTest(cid):
                self.assertEqual(rules_hit(commit), [])

    def test_invalid(self):
        for cid, desc, commit, expected in INVALID:
            with self.subTest(cid):
                self.assertEqual(rules_hit(commit), sorted(expected))

    def test_rule_nonaktif(self):
        dsl = BASE + '\nRULE SUBJECT_FULL_STOP\n    LEVEL WARNING\n    FORBIDDEN "."\n    ENABLED false\n'
        self.assertEqual(rules_hit("feat(auth): add login.", dsl), [])

    def test_level_bisa_diubah(self):
        dsl = BASE + '\nRULE SUBJECT_FULL_STOP\n    LEVEL ERROR\n    FORBIDDEN "."\n'
        v, _ = validate_text("feat: add login.", dsl)
        self.assertEqual([(x.rule, x.level) for x in v], [("SUBJECT_FULL_STOP", "ERROR")])

    def test_profil_angular_menolak_chore(self):
        self.assertEqual(rules_hit("chore: update deps", 'PROFILE "angular"\n'), ["TYPE_ENUM"])
        self.assertEqual(rules_hit("chore: update deps"), [])

    def test_override_pengguna_menimpa_profil(self):
        dsl = BASE + 'RULE TYPE_CASE\n    LEVEL ERROR\n    CASE "lower"\n'
        v, _ = validate_text("FEAT: add login", dsl)
        self.assertEqual([(x.rule, x.level) for x in v], [("TYPE_CASE", "ERROR")])
        v, _ = validate_text("FEAT: add login", BASE)
        self.assertEqual([(x.rule, x.level) for x in v], [("TYPE_CASE", "WARNING")])


class DslTests(unittest.TestCase):
    def test_syntax_error(self):
        for cid, desc, text in DSL_SYNTAX:
            with self.subTest(cid), self.assertRaises(DslSyntaxError):
                load_rules(text)

    def test_semantic_error(self):
        for cid, desc, text in DSL_SEMANTIC_ERR:
            with self.subTest(cid), self.assertRaises(DslSemanticError):
                load_rules(text)

    def test_semantic_warning(self):
        for cid, desc, text in DSL_SEMANTIC_WARN:
            with self.subTest(cid):
                _, warnings = load_rules(text)
                self.assertTrue(warnings)


if __name__ == "__main__":
    unittest.main(verbosity=2)
