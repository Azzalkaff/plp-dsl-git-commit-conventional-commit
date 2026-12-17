"""Sumber tunggal data uji. Dipakai oleh test_all.py (unit test) dan generate_report.py (test_cases.md)."""

BASE = 'PROFILE "conventional"\n'

# (id, deskripsi, pesan commit)  -> harus lolos TANPA pelanggaran apa pun
VALID = [
    ("V1", "Pesan lengkap: header, scope, body, footer",
     "feat(auth): add token validation\n\nValidate access tokens before allowing users\nto access protected resources.\n\nCloses #123"),
    ("V2", "Header saja tanpa scope", "fix: handle null response"),
    ("V3", "Header dengan scope, tanpa body", "docs(readme): update installation steps"),
    ("V4", "Header + footer tanpa body", "fix(api): correct status code\n\nCloses #45"),
    ("V5", "Breaking change: tanda ! dan footer",
     "feat(api)!: remove old response field\n\nBREAKING CHANGE: old response field is removed"),
    ("V6", "Beberapa footer", "fix(api): update response\n\nCloses: #123\nReviewed-by: developer"),
]

# (id, deskripsi, pesan commit, nama aturan yang diharapkan dilanggar)
INVALID = [
    ("I1", "Bukan format Conventional Commits", "memperbaiki bug login", ["HEADER_FORMAT"]),
    ("I2", "Tanpa spasi setelah titik dua", "feat:add login", ["HEADER_FORMAT"]),
    ("I3", "Type tidak ada", ": add login", ["HEADER_FORMAT", "TYPE_EMPTY"]),
    ("I4", "Type tidak ada dalam daftar", "update(auth): improve validation", ["TYPE_ENUM"]),
    ("I5", "Type huruf besar", "FEAT(auth): add login", ["TYPE_CASE"]),
    ("I6", "Scope huruf besar", "feat(Auth): add login", ["SCOPE_CASE"]),
    ("I7", "Subject diawali huruf kapital", "feat(auth): Add login", ["SUBJECT_CASE"]),
    ("I8", "Subject diakhiri titik", "feat(auth): add login.", ["SUBJECT_FULL_STOP"]),
    ("I9", "Subject kosong", "feat(auth):", ["SUBJECT_EMPTY"]),
    ("I10", "Body menempel pada header (tanpa baris kosong)",
     "fix(auth): fix token validation\nPrevent expired tokens.", ["BODY_LEADING_BLANK"]),
    ("I11", "Footer menempel pada body (tanpa baris kosong)",
     "fix(api): update endpoint\n\nUpdate response format.\nCloses #123", ["FOOTER_LEADING_BLANK"]),
    ("I12", "Footer salah format (bukan Token: nilai)",
     "fix(api): update response\n\ncloses issue 123", ["FOOTER_TOKEN"]),
    ("I13", "Baris teks di tengah blok footer",
     "fix(api): update response\n\nCloses: #123\nsee the docs", ["FOOTER_TOKEN"]),
    ("I14", "Footer BREAKING CHANGE tanpa tanda ! pada header",
     "feat(api): remove old field\n\nBREAKING CHANGE: old field removed", ["BREAKING_CHANGE"]),
    ("I15", "Tanda ! tanpa footer BREAKING CHANGE", "feat(api)!: remove old field", ["BREAKING_CHANGE"]),
    ("I16", "Subject dan header terlalu panjang",
     "feat(authentication): add a comprehensive login validation system with extra checks",
     ["HEADER_MAX_LENGTH", "SUBJECT_MAX_LENGTH"]),
    ("I17", "Subject lebih dari 50 karakter",
     "feat(auth): add a login validation that is rather long for a subject", ["SUBJECT_MAX_LENGTH"]),
    ("I18", "Beberapa pelanggaran sekaligus", "FEAT(auth): Add token validation.",
     ["SUBJECT_CASE", "SUBJECT_FULL_STOP", "TYPE_CASE"]),
]

# File aturan DSL yang melanggar grammar -> DslSyntaxError
DSL_SYNTAX = [
    ("S1", "Nama aturan salah", 'RULE TYPE_ENUMM\n    LEVEL ERROR\n'),
    ("S2", "Parameter tidak cocok dengan aturan", 'RULE HEADER_MAX_LENGTH\n    LEVEL ERROR\n    ALLOWED ["a"]\n'),
    ("S3", "Level tidak dikenal", 'RULE SUBJECT_FULL_STOP\n    LEVEL FATAL\n    FORBIDDEN "."\n'),
    ("S4", "LIMIT bukan angka", 'RULE HEADER_MAX_LENGTH\n    LEVEL ERROR\n    LIMIT abc\n'),
    ("S5", "Isi blok tanpa indentasi", 'RULE HEADER_MAX_LENGTH\nLEVEL ERROR\nLIMIT 72\n'),
    ("S6", "LEVEL tidak ada", 'RULE HEADER_MAX_LENGTH\n    LIMIT 72\n'),
]

# Lolos grammar, gagal semantic analysis -> DslSemanticError
DSL_SEMANTIC_ERR = [
    ("M1", "Profil tidak dikenal", 'PROFILE "gitflow"\n'),
    ("M2", "Aturan dideklarasikan dua kali",
     'RULE TYPE_ENUM\n    LEVEL ERROR\n    ALLOWED ["feat"]\n\nRULE TYPE_ENUM\n    LEVEL ERROR\n    ALLOWED ["fix"]\n'),
    ("M3", "LIMIT bernilai 0", 'RULE HEADER_MAX_LENGTH\n    LEVEL ERROR\n    LIMIT 0\n'),
    ("M4", "Nilai CASE tidak valid untuk aturan", 'RULE TYPE_CASE\n    LEVEL ERROR\n    CASE "sentence"\n'),
    ("M5", "Item ALLOWED mengandung spasi", 'RULE TYPE_ENUM\n    LEVEL ERROR\n    ALLOWED ["feat", "bug fix"]\n'),
    ("M6", "PATTERN tidak memuat subject", 'RULE HEADER_FORMAT\n    LEVEL ERROR\n    PATTERN "type only"\n'),
    ("M7", "FORBIDDEN kosong", 'RULE SUBJECT_FULL_STOP\n    LEVEL WARNING\n    FORBIDDEN ""\n'),
]

# Lolos semantic analysis tetapi menghasilkan peringatan DSL
DSL_SEMANTIC_WARN = [
    ("W1", "ALLOWED berisi item duplikat", 'RULE TYPE_ENUM\n    LEVEL ERROR\n    ALLOWED ["feat", "fix", "feat"]\n'),
    ("W2", "SUBJECT_MAX_LENGTH lebih besar dari HEADER_MAX_LENGTH",
     BASE + 'RULE SUBJECT_MAX_LENGTH\n    LEVEL WARNING\n    LIMIT 80\n'),
    ("W3", "HEADER_FORMAT dinonaktifkan",
     BASE + 'RULE HEADER_FORMAT\n    LEVEL ERROR\n    PATTERN "type(scope): subject"\n    ENABLED false\n'),
    ("W4", "Semua aturan dinonaktifkan",
     'RULE TYPE_EMPTY\n    LEVEL ERROR\n    ENABLED false\n\nRULE SUBJECT_EMPTY\n    LEVEL ERROR\n    ENABLED false\n'),
]
