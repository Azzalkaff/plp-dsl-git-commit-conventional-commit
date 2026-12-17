# Git Commit Message Validator DSL

**Kelas:** 2D | **Kelompok:** Rumah Kardus | **Anggota:** Syahid
**Mata kuliah:** Programming Language Pragmatics (Praktik)

Domain-Specific Language (DSL) untuk mendefinisikan aturan dan memvalidasi format serta struktur pesan commit Git
berdasarkan **Conventional Commits 1.0.0**. Pengguna menulis aturan dengan sintaks DSL (`RULE ... LEVEL ...`),
lalu program memeriksa pesan commit dan melaporkan pelanggaran per aturan dengan level ERROR, WARNING, atau INFO.

Implementasi: Python 3.10+ dan Lark.

## Contoh singkat

Aturan (`examples/rules.cdsl`):

```
PROFILE "conventional"

RULE TYPE_CASE
    LEVEL ERROR
    CASE "lower"

RULE SUBJECT_MAX_LENGTH
    LEVEL ERROR
    LIMIT 50
```

Pemakaian:

```
$ python main.py --rules examples/rules.cdsl --message examples/invalid_commit.txt
[ERROR] TYPE_CASE (baris 1): Type "FEAT" harus huruf kecil
[WARNING] SUBJECT_CASE (baris 1): Subject harus diawali huruf kecil
[WARNING] SUBJECT_FULL_STOP (baris 1): Subject tidak boleh berakhir dengan "."
Ringkasan: 1 error, 2 warning, 0 info
```

## Menjalankan

```bash
pip install -r requirements.txt
python main.py --rules examples/rules.cdsl --message examples/valid_commit.txt
python main.py --text 'FEAT(auth): Add login.'      # tanpa --rules = profil "conventional"
```

Kode keluar: `0` lolos, `1` ada ERROR pada pesan commit, `2` file aturan DSL salah (syntax atau semantic error).

## Pengujian

```bash
python -m unittest discover -s test_cases -v
python test_cases/generate_report.py        # memperbarui test_cases/test_cases.md
```

Hasil terakhir: 41 dari 41 kasus uji lulus (lihat `test_cases/test_cases.md`).

## Struktur

```
README.md
grammar.lark              Grammar 1: DSL aturan (Lark)
commit_grammar.lark       Grammar 2: pesan commit (Lark)
main.py                   CLI
commitdsl/                dsl_parser, semantic, commit_parser, rules, validator, profiles/
examples/                 contoh file aturan dan pesan commit
test_cases/               test_cases.md, data uji, unit test, pembuat laporan
docs/rancangan-dsl.md     dokumentasi lengkap (acuan, grammar, rules, semantic analysis, implementasi, pengujian)
```

## Dokumentasi

Lihat [docs/rancangan-dsl.md](docs/rancangan-dsl.md).
