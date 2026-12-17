# Test Cases: Git Commit Message Validator DSL

Dokumen ini dihasilkan otomatis oleh `test_cases/generate_report.py` dari hasil eksekusi program sebenarnya. Seluruh kasus pesan commit dijalankan dengan profil `conventional` (`PROFILE "conventional"`), sehingga level yang tampil pada kolom hasil aktual adalah level bawaan profil.

Cara menjalankan ulang:

```bash
python -m unittest discover -s test_cases -v   # unit test
python test_cases/generate_report.py            # memperbarui dokumen ini
```

## 1. Pesan Commit Valid

| ID | Skenario | Input | Hasil yang diharapkan | Hasil aktual | Status |
|----|----------|-------|-----------------------|--------------|--------|
| V1 | Pesan lengkap: header, scope, body, footer | <code>feat(auth): add token validation</code><br><i>(baris kosong)</i><br><code>Validate access tokens before allowing users</code><br><code>to access protected resources.</code><br><i>(baris kosong)</i><br><code>Closes #123</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V2 | Header saja tanpa scope | <code>fix: handle null response</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V3 | Header dengan scope, tanpa body | <code>docs(readme): update installation steps</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V4 | Header + footer tanpa body | <code>fix(api): correct status code</code><br><i>(baris kosong)</i><br><code>Closes #45</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V5 | Breaking change: tanda ! dan footer | <code>feat(api)!: remove old response field</code><br><i>(baris kosong)</i><br><code>BREAKING CHANGE: old response field is removed</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V6 | Beberapa footer | <code>fix(api): update response</code><br><i>(baris kosong)</i><br><code>Closes: #123</code><br><code>Reviewed-by: developer</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |

## 2. Pesan Commit Tidak Valid

Kolom "diharapkan" berisi nama aturan yang seharusnya dilanggar; level ditentukan oleh profil.

| ID | Skenario | Input | Hasil yang diharapkan | Hasil aktual | Status |
|----|----------|-------|-----------------------|--------------|--------|
| I1 | Bukan format Conventional Commits | <code>memperbaiki bug login</code> | HEADER_FORMAT | HEADER_FORMAT (ERROR) | LULUS |
| I2 | Tanpa spasi setelah titik dua | <code>feat:add login</code> | HEADER_FORMAT | HEADER_FORMAT (ERROR) | LULUS |
| I3 | Type tidak ada | <code>: add login</code> | HEADER_FORMAT, TYPE_EMPTY | HEADER_FORMAT (ERROR), TYPE_EMPTY (ERROR) | LULUS |
| I4 | Type tidak ada dalam daftar | <code>update(auth): improve validation</code> | TYPE_ENUM | TYPE_ENUM (ERROR) | LULUS |
| I5 | Type huruf besar | <code>FEAT(auth): add login</code> | TYPE_CASE | TYPE_CASE (WARNING) | LULUS |
| I6 | Scope huruf besar | <code>feat(Auth): add login</code> | SCOPE_CASE | SCOPE_CASE (WARNING) | LULUS |
| I7 | Subject diawali huruf kapital | <code>feat(auth): Add login</code> | SUBJECT_CASE | SUBJECT_CASE (WARNING) | LULUS |
| I8 | Subject diakhiri titik | <code>feat(auth): add login.</code> | SUBJECT_FULL_STOP | SUBJECT_FULL_STOP (WARNING) | LULUS |
| I9 | Subject kosong | <code>feat(auth):</code> | SUBJECT_EMPTY | SUBJECT_EMPTY (ERROR) | LULUS |
| I10 | Body menempel pada header (tanpa baris kosong) | <code>fix(auth): fix token validation</code><br><code>Prevent expired tokens.</code> | BODY_LEADING_BLANK | BODY_LEADING_BLANK (ERROR) | LULUS |
| I11 | Footer menempel pada body (tanpa baris kosong) | <code>fix(api): update endpoint</code><br><i>(baris kosong)</i><br><code>Update response format.</code><br><code>Closes #123</code> | FOOTER_LEADING_BLANK | FOOTER_LEADING_BLANK (ERROR) | LULUS |
| I12 | Footer salah format (bukan Token: nilai) | <code>fix(api): update response</code><br><i>(baris kosong)</i><br><code>closes issue 123</code> | FOOTER_TOKEN | FOOTER_TOKEN (ERROR) | LULUS |
| I13 | Baris teks di tengah blok footer | <code>fix(api): update response</code><br><i>(baris kosong)</i><br><code>Closes: #123</code><br><code>see the docs</code> | FOOTER_TOKEN | FOOTER_TOKEN (ERROR) | LULUS |
| I14 | Footer BREAKING CHANGE tanpa tanda ! pada header | <code>feat(api): remove old field</code><br><i>(baris kosong)</i><br><code>BREAKING CHANGE: old field removed</code> | BREAKING_CHANGE | BREAKING_CHANGE (INFO) | LULUS |
| I15 | Tanda ! tanpa footer BREAKING CHANGE | <code>feat(api)!: remove old field</code> | BREAKING_CHANGE | BREAKING_CHANGE (INFO) | LULUS |
| I16 | Subject dan header terlalu panjang | <code>feat(authentication): add a comprehensive login validation system with extra checks</code> | HEADER_MAX_LENGTH, SUBJECT_MAX_LENGTH | HEADER_MAX_LENGTH (ERROR), SUBJECT_MAX_LENGTH (WARNING) | LULUS |
| I17 | Subject lebih dari 50 karakter | <code>feat(auth): add a login validation that is rather long for a subject</code> | SUBJECT_MAX_LENGTH | SUBJECT_MAX_LENGTH (WARNING) | LULUS |
| I18 | Beberapa pelanggaran sekaligus | <code>FEAT(auth): Add token validation.</code> | SUBJECT_CASE, SUBJECT_FULL_STOP, TYPE_CASE | TYPE_CASE (WARNING), SUBJECT_CASE (WARNING), SUBJECT_FULL_STOP (WARNING) | LULUS |

## 3. File Aturan DSL: Syntax Error (Grammar)

| ID | Skenario | Input (file aturan) | Hasil yang diharapkan | Hasil aktual | Status |
|----|----------|---------------------|-----------------------|--------------|--------|
| S1 | Nama aturan salah | <code>RULE TYPE_ENUMM</code><br><code>    LEVEL ERROR</code> | DslSyntaxError | DslSyntaxError: Syntax error: No terminal matches 'M' in the current parser context, a | LULUS |
| S2 | Parameter tidak cocok dengan aturan | <code>RULE HEADER_MAX_LENGTH</code><br><code>    LEVEL ERROR</code><br><code>    ALLOWED [&quot;a&quot;]</code> | DslSyntaxError | DslSyntaxError: Syntax error: Unexpected token Token('ALLOWED', 'ALLOWED') at line 3,  | LULUS |
| S3 | Level tidak dikenal | <code>RULE SUBJECT_FULL_STOP</code><br><code>    LEVEL FATAL</code><br><code>    FORBIDDEN &quot;.&quot;</code> | DslSyntaxError | DslSyntaxError: Syntax error: No terminal matches 'F' in the current parser context, a | LULUS |
| S4 | LIMIT bukan angka | <code>RULE HEADER_MAX_LENGTH</code><br><code>    LEVEL ERROR</code><br><code>    LIMIT abc</code> | DslSyntaxError | DslSyntaxError: Syntax error: No terminal matches 'a' in the current parser context, a | LULUS |
| S5 | Isi blok tanpa indentasi | <code>RULE HEADER_MAX_LENGTH</code><br><code>LEVEL ERROR</code><br><code>LIMIT 72</code> | DslSyntaxError | DslSyntaxError: Syntax error: Unexpected token Token('LEVEL', 'LEVEL') at line 2, colu | LULUS |
| S6 | LEVEL tidak ada | <code>RULE HEADER_MAX_LENGTH</code><br><code>    LIMIT 72</code> | DslSyntaxError | DslSyntaxError: Syntax error: Unexpected token Token('LIMIT', 'LIMIT') at line 2, colu | LULUS |

## 4. File Aturan DSL: Semantic Error

Lolos grammar, tetapi ditolak oleh semantic analysis.

| ID | Skenario | Input (file aturan) | Hasil yang diharapkan | Hasil aktual | Status |
|----|----------|---------------------|-----------------------|--------------|--------|
| M1 | Profil tidak dikenal | <code>PROFILE &quot;gitflow&quot;</code> | DslSemanticError | DslSemanticError: Profil "gitflow" tidak dikenal (tersedia: angular, conventional) | LULUS |
| M2 | Aturan dideklarasikan dua kali | <code>RULE TYPE_ENUM</code><br><code>    LEVEL ERROR</code><br><code>    ALLOWED [&quot;feat&quot;]</code><br><i>(baris kosong)</i><br><code>RULE TYPE_ENUM</code><br><code>    LEVEL ERROR</code><br><code>    ALLOWED [&quot;fix&quot;]</code> | DslSemanticError | DslSemanticError: Aturan TYPE_ENUM dideklarasikan dua kali (pertama di baris 1) | LULUS |
| M3 | LIMIT bernilai 0 | <code>RULE HEADER_MAX_LENGTH</code><br><code>    LEVEL ERROR</code><br><code>    LIMIT 0</code> | DslSemanticError | DslSemanticError: HEADER_MAX_LENGTH: LIMIT harus lebih dari 0 | LULUS |
| M4 | Nilai CASE tidak valid untuk aturan | <code>RULE TYPE_CASE</code><br><code>    LEVEL ERROR</code><br><code>    CASE &quot;sentence&quot;</code> | DslSemanticError | DslSemanticError: TYPE_CASE: CASE "sentence" tidak valid (pilihan: "lower", "upper") | LULUS |
| M5 | Item ALLOWED mengandung spasi | <code>RULE TYPE_ENUM</code><br><code>    LEVEL ERROR</code><br><code>    ALLOWED [&quot;feat&quot;, &quot;bug fix&quot;]</code> | DslSemanticError | DslSemanticError: TYPE_ENUM: setiap item ALLOWED harus berupa kata tanpa spasi | LULUS |
| M6 | PATTERN tidak memuat subject | <code>RULE HEADER_FORMAT</code><br><code>    LEVEL ERROR</code><br><code>    PATTERN &quot;type only&quot;</code> | DslSemanticError | DslSemanticError: HEADER_FORMAT: PATTERN harus memuat "type" dan "subject" | LULUS |
| M7 | FORBIDDEN kosong | <code>RULE SUBJECT_FULL_STOP</code><br><code>    LEVEL WARNING</code><br><code>    FORBIDDEN &quot;&quot;</code> | DslSemanticError | DslSemanticError: SUBJECT_FULL_STOP: FORBIDDEN tidak boleh kosong | LULUS |

## 5. File Aturan DSL: Peringatan Semantic Analysis

Diterima, tetapi menghasilkan peringatan.

| ID | Skenario | Input (file aturan) | Hasil yang diharapkan | Hasil aktual | Status |
|----|----------|---------------------|-----------------------|--------------|--------|
| W1 | ALLOWED berisi item duplikat | <code>RULE TYPE_ENUM</code><br><code>    LEVEL ERROR</code><br><code>    ALLOWED [&quot;feat&quot;, &quot;fix&quot;, &quot;feat&quot;]</code> | Lolos dengan peringatan DSL | Lolos; peringatan: TYPE_ENUM: ALLOWED berisi item duplikat | LULUS |
| W2 | SUBJECT_MAX_LENGTH lebih besar dari HEADER_MAX_LENGTH | <code>PROFILE &quot;conventional&quot;</code><br><code>RULE SUBJECT_MAX_LENGTH</code><br><code>    LEVEL WARNING</code><br><code>    LIMIT 80</code> | Lolos dengan peringatan DSL | Lolos; peringatan: SUBJECT_MAX_LENGTH (80) lebih besar dari HEADER_MAX_LENGTH (72) | LULUS |
| W3 | HEADER_FORMAT dinonaktifkan | <code>PROFILE &quot;conventional&quot;</code><br><code>RULE HEADER_FORMAT</code><br><code>    LEVEL ERROR</code><br><code>    PATTERN &quot;type(scope): subject&quot;</code><br><code>    ENABLED false</code> | Lolos dengan peringatan DSL | Lolos; peringatan: HEADER_FORMAT nonaktif, padahal aturan type/scope/subject aktif: header yang rusak tidak akan terdeteksi | LULUS |
| W4 | Semua aturan dinonaktifkan | <code>RULE TYPE_EMPTY</code><br><code>    LEVEL ERROR</code><br><code>    ENABLED false</code><br><i>(baris kosong)</i><br><code>RULE SUBJECT_EMPTY</code><br><code>    LEVEL ERROR</code><br><code>    ENABLED false</code> | Lolos dengan peringatan DSL | Lolos; peringatan: Tidak ada aturan yang aktif | LULUS |

## 6. Ringkasan

**41 dari 41 kasus uji lulus.**

