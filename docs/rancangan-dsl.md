# TEMPLATE PROYEK DOMAIN-SPECIFIC LANGUAGE (DSL)

## 1. Identitas Proyek

- **Nama DSL:** Git Commit Message Validator DSL
- **Nama Kelompok:** Rumah Kardus
- **Anggota Kelompok:** Syahid
- **Kelas:** 2D
- **Topik DSL:** Validasi pesan commit Git berdasarkan Conventional Commits

---

## 2. Latar Belakang dan Tujuan

### 2.1 Latar Belakang

Pesan commit pada Git berfungsi sebagai catatan riwayat perubahan sebuah proyek. Dalam praktiknya, pesan commit yang ditulis oleh developer sering tidak seragam dan sulit dipahami, misalnya `update`, `fix bug`, atau `perubahan`. Pesan seperti ini tidak menjelaskan jenis perubahan maupun apa yang diubah, sehingga menimbulkan kebingungan antar developer saat melakukan review, menelusuri riwayat, atau mencari penyebab suatu masalah.

Untuk mengatasi hal tersebut, diperlukan standardisasi penulisan pesan commit. Salah satu standar yang banyak digunakan adalah Conventional Commits, yang menetapkan struktur pesan secara eksplisit sehingga mudah dibaca manusia dan dapat diproses oleh mesin. Namun, standar tersebut hanya efektif jika diterapkan secara konsisten. Pemeriksaan manual rawan terlewat, sehingga dibutuhkan mekanisme validasi otomatis.

### 2.2 Tujuan

1. Merancang Domain-Specific Language (DSL) untuk mendefinisikan aturan penulisan pesan commit Git berdasarkan Conventional Commits.
2. Membangun validator yang memeriksa apakah pesan commit sesuai dengan aturan yang didefinisikan, khususnya aturan `type` dan `subject`.
3. Membantu developer memperoleh umpan balik yang jelas (jenis pelanggaran dan lokasinya) agar pesan commit menjadi seragam dan mengurangi kebingungan antar developer.

---

## 3. Praktik atau Standar Acuan

- **Nama standar/praktik:** Conventional Commits 1.0.0

- **Sumber referensi:**
  - Conventional Commits 1.0.0 (spesifikasi resmi): https://www.conventionalcommits.org/en/v1.0.0/
  - commitlint, Rules Reference (acuan implementasi aturan): https://commitlint.js.org/reference/rules
  - Pro Git, Contributing to a Project (panduan subject): https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project
  - Chris Beams, How to Write a Git Commit Message: https://chris.beams.io/git-commit/

- **Ketentuan yang digunakan:**

  Format header: `<type>[optional scope]: <subject>`

  | Komponen | Aturan | Tingkat | Sumber aturan |
  |----------|--------|---------|---------------|
  | type | Wajib ada (`TYPE_EMPTY`) | ERROR | Conventional Commits |
  | type | Harus termasuk daftar yang diizinkan, misalnya `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore` (`TYPE_ENUM`) | ERROR | commitlint (spesifikasi hanya menetapkan `feat` dan `fix`, type lain boleh) |
  | type | Ditulis huruf kecil (`TYPE_CASE`) | WARNING | commitlint (spesifikasi butir 15: tidak case-sensitive) |
  | subject | Tidak boleh kosong (`SUBJECT_EMPTY`) | ERROR | commitlint |
  | subject | Tidak diakhiri tanda titik (`SUBJECT_FULL_STOP`) | WARNING | commitlint, gitlint |
  | subject | Panjang maksimal 50 karakter (`SUBJECT_MAX_LENGTH`) | WARNING | Pro Git, Chris Beams |
  | subject | Huruf pertama sesuai konfigurasi, kecil atau kapital (`SUBJECT_CASE`) | WARNING | commitlint, Angular (Pro Git berbeda, sehingga dibuat parameter) |
  | scope | Huruf kecil (`SCOPE_CASE`) | WARNING | commitlint |
  | header | Format `<type>[scope]: <subject>` (`HEADER_FORMAT`) | ERROR | Conventional Commits |
  | header | Panjang maksimal 72 karakter (`HEADER_MAX_LENGTH`) | ERROR | commitlint |
  | body | Dipisahkan satu baris kosong dari header (`BODY_LEADING_BLANK`) | ERROR | Conventional Commits |
  | footer | Dipisahkan satu baris kosong (`FOOTER_LEADING_BLANK`) | ERROR | Conventional Commits |
  | footer | Format token dan separator valid, misalnya `Closes: #123` (`FOOTER_TOKEN`) | ERROR | Conventional Commits |
  | breaking change | Penanda `!` dan footer `BREAKING CHANGE:` konsisten (`BREAKING_CHANGE`) | INFO | Conventional Commits butir 11-13 (salah satu cara sudah sah), commitlint |

  Catatan: aturan subject tanpa titik dan maksimal 50 karakter merupakan rekomendasi gaya dari tool dan panduan, bukan kewajiban Conventional Commits. Karena itu tingkatnya WARNING, sedangkan aturan struktur type dan subject kosong bersifat ERROR. Hal serupa berlaku untuk `TYPE_CASE`: butir 15 spesifikasi menyatakan unit informasi tidak boleh diperlakukan case-sensitive (kecuali `BREAKING CHANGE`), sehingga `FEAT` sebenarnya sah. Aturan huruf kecil hanya konvensi konsistensi, jadi levelnya WARNING pada profil bawaan dan dapat dinaikkan oleh tim lewat DSL.

- **Alasan pemilihan acuan:**
  1. Conventional Commits 1.0.0 adalah spesifikasi versi tetap dengan struktur pesan yang eksplisit, sehingga cocok dijadikan dasar yang dapat dirujuk secara akademik.
  2. Strukturnya dapat divalidasi secara otomatis (regex dan parsing per baris), sesuai dengan kebutuhan DSL validator.
  3. Digunakan luas oleh tool yang sudah ada (commitlint, gitlint, Cocogitto), sehingga aturan dan contohnya mudah dibandingkan dan diverifikasi.
  4. Membedakan tingkat kekuatan aturan (wajib, rekomendasi, opsional) sehingga dapat dipetakan ke level ERROR, WARNING, dan INFO pada DSL.

### 3.1 Keterkaitan Ketentuan Acuan, Grammar, dan Rules

Tabel berikut menunjukkan bagaimana tiap butir spesifikasi Conventional Commits 1.0.0 diterjemahkan ke grammar (Lark) dan rules. Nomor butir mengacu pada bagian "Specification" di https://www.conventionalcommits.org/en/v1.0.0/.

| Butir | Ketentuan (ringkasan) | Grammar (Lark) | Rule | Level |
|-------|-----------------------|----------------|------|-------|
| 1 | Commit diawali type, lalu scope opsional, `!` opsional, dan `: ` wajib | `header: TYPE scope? BANG? (COLON_SPACE SUBJECT? \| COLON)` | `HEADER_FORMAT`, `TYPE_EMPTY` | ERROR |
| 4 | Scope berupa kata di dalam tanda kurung | `scope: "(" SCOPE ")"` | `HEADER_FORMAT` (kurung salah ditolak grammar) | ERROR |
| 5 | Description wajib langsung setelah `: ` | `COLON_SPACE SUBJECT` | `SUBJECT_EMPTY` | ERROR |
| 6 | Body dimulai satu baris kosong setelah description | `start: header (_NL line)*` dengan `blank_line` dan `text_line` | `BODY_LEADING_BLANK` | ERROR |
| 8 | Footer satu baris kosong setelah body; berbentuk token + `: ` atau ` #` + nilai | terminal `FOOTER_LINE` | `FOOTER_LEADING_BLANK`, `FOOTER_TOKEN` | ERROR |
| 9 | Token footer memakai `-` pengganti spasi, kecuali `BREAKING CHANGE` | pola token pada `FOOTER_LINE` | `FOOTER_TOKEN` | ERROR |
| 11-13, 16 | Breaking change ditandai `!` atau footer `BREAKING CHANGE:` (huruf kapital, ada deskripsi); keduanya sah | token `BANG` dan `FOOTER_LINE` | `BREAKING_CHANGE` (deskripsi footer wajib terisi; konsistensi `!` dan footer bersifat opsional) | INFO |
| 14 | Type selain `feat` dan `fix` boleh dipakai | `TYPE: /[A-Za-z]+/` menerima type apa pun | `TYPE_ENUM` dengan `ALLOWED` yang dapat dikonfigurasi (kebijakan proyek) | ERROR |
| 15 | Unit informasi tidak case-sensitive, kecuali `BREAKING CHANGE` | `TYPE` menerima huruf besar maupun kecil | `TYPE_ENUM` membandingkan huruf kecil; `TYPE_CASE` hanya konvensi | WARNING |

Aturan di luar spesifikasi (berasal dari tool dan panduan gaya), sehingga level dan nilainya dapat diatur pengguna:

| Rule | Asal | Level bawaan |
|------|------|--------------|
| `SUBJECT_FULL_STOP`, `SUBJECT_CASE`, `SCOPE_CASE` | commitlint, Angular | WARNING |
| `HEADER_MAX_LENGTH` (72) | commitlint | ERROR |
| `SUBJECT_MAX_LENGTH` (50) | Pro Git, Chris Beams | WARNING |

Dengan pemisahan ini, aturan yang berstatus MUST dalam spesifikasi menjadi ERROR, sedangkan aturan yang hanya konvensi tidak menggagalkan commit kecuali tim memutuskan lain.

---

## 4. Rancangan DSL

### 4.1 Karakteristik DSL

- **Jenis:** DSL eksternal (punya sintaks sendiri, diproses parser Lark) dan **deklaratif**: pengguna menyatakan aturan apa yang berlaku, bukan cara memeriksanya.
- **Unit dasar:** `RULE`, yaitu satu aturan dengan nama, level, dan parameter.
- **Keyword:** `PROFILE`, `RULE`, `LEVEL`, `PATTERN`, `ALLOWED`, `FORBIDDEN`, `LIMIT`, `CASE`, `REQUIRED`, `ENABLED`.
- **Level pelanggaran:** `ERROR`, `WARNING`, `INFO`.
- **Input:** file aturan DSL dan satu pesan commit (teks).
- **Output:** daftar pelanggaran (nama aturan, level, pesan), atau keterangan bahwa pesan valid.

Contoh potongan DSL:

```
RULE TYPE_ENUM
    LEVEL ERROR
    ALLOWED ["feat", "fix", "docs", "chore"]

RULE HEADER_MAX_LENGTH
    LEVEL ERROR
    LIMIT 72

RULE SUBJECT_FULL_STOP
    LEVEL WARNING
    FORBIDDEN "."
```

### 4.2 Pengguna

| Pengguna | Peran | Interaksi dengan DSL |
|----------|-------|----------------------|
| Penulis aturan (maintainer atau lead developer) | Menetapkan standar commit tim | Menulis dan mengubah file aturan DSL: memilih aturan, mengatur level, mengisi parameter, serta mengaktifkan atau menonaktifkan aturan. |
| Developer | Menulis pesan commit | Menjalankan validator terhadap pesan commit dan membaca hasil pelanggarannya untuk memperbaiki pesan. |

Pengguna diasumsikan memahami dasar Git, tetapi tidak perlu memahami pemrograman Python maupun regex.

### 4.3 Ruang Lingkup

**Yang dicakup:**

| Kelompok | Aturan |
|----------|--------|
| Structure | `HEADER_FORMAT`, `TYPE_EMPTY`, `TYPE_ENUM`, `SUBJECT_EMPTY`, `BODY_LEADING_BLANK`, `FOOTER_LEADING_BLANK`, `FOOTER_TOKEN`, `BREAKING_CHANGE` |
| Style | `TYPE_CASE`, `SCOPE_CASE`, `SUBJECT_CASE` (parameter `CASE`), `SUBJECT_FULL_STOP` |
| Length | `HEADER_MAX_LENGTH`, `SUBJECT_MAX_LENGTH` |

Komponen yang divalidasi: type, scope (opsional), subject, body, footer, dan penanda breaking change. Level dan status aktif tiap aturan dapat dikonfigurasi.

**Yang tidak dicakup** (dicatat sebagai pengembangan lanjutan):

- Membaca riwayat commit langsung dari repositori Git dan memeriksa isi perubahan kode (diff).
- Menilai makna pesan (`IMPERATIVE_MOOD`, `VAGUE_SUBJECT`, body menjelaskan alasan), karena butuh analisis bahasa.
- Integrasi otomatis sebagai Git hook `commit-msg`.

---

## 5. Grammar DSL

DSL ini memakai **dua grammar Lark** (diuji dengan Lark 1.3.1, parser LALR). Grammar utama DSL disimpan di `grammar.lark` (sesuai struktur wajib proyek), dan grammar pesan commit di `commit_grammar.lark`:

1. **Grammar aturan** (5.1): membaca file aturan DSL yang ditulis penulis aturan.
2. **Grammar pesan commit** (5.2): membaca pesan commit yang akan divalidasi.

### 5.1 Grammar Aturan (`grammar.lark`, untuk membaca file `.cdsl`)

Keputusan desain:
- Blok `RULE` memakai **indentasi** (tanpa kurung), diproses dengan `Indenter` dari Lark.
- **Nama aturan ditulis tetap di grammar.** Nama yang salah (misalnya `TYPE_ENUMM`) atau parameter yang tidak cocok dengan aturannya (misalnya `ALLOWED` pada `HEADER_MAX_LENGTH`) langsung menjadi *syntax error*.
- Aturan dikelompokkan menurut parameter yang dimilikinya, sehingga satu keyword parameter hanya berlaku untuk kelompok aturan yang sesuai.

```lark
// Grammar 1: DSL aturan (file .cdsl) -- Lark, parser LALR + Indenter
start: _NEWLINE? profile_stmt? rule_block*

profile_stmt: "PROFILE" STRING _NEWLINE

?rule_block: list_rule
           | limit_rule
           | case_rule
           | forbid_rule
           | pattern_rule
           | flag_rule

// Aturan dikelompokkan menurut parameter yang dimilikinya.
// Nama aturan ditulis tetap: salah nama atau salah parameter = syntax error.
list_rule:    "RULE" LIST_RULE    _NEWLINE _INDENT level_stmt allowed_stmt  enabled_stmt? _DEDENT
limit_rule:   "RULE" LIMIT_RULE   _NEWLINE _INDENT level_stmt limit_stmt    enabled_stmt? _DEDENT
case_rule:    "RULE" CASE_RULE    _NEWLINE _INDENT level_stmt case_stmt     enabled_stmt? _DEDENT
forbid_rule:  "RULE" FORBID_RULE  _NEWLINE _INDENT level_stmt forbid_stmt   enabled_stmt? _DEDENT
pattern_rule: "RULE" PATTERN_RULE _NEWLINE _INDENT level_stmt pattern_stmt  enabled_stmt? _DEDENT
flag_rule:    "RULE" FLAG_RULE    _NEWLINE _INDENT level_stmt required_stmt? enabled_stmt? _DEDENT

level_stmt:    "LEVEL" SEVERITY _NEWLINE
allowed_stmt:  "ALLOWED" string_list _NEWLINE
limit_stmt:    "LIMIT" INT _NEWLINE
case_stmt:     "CASE" STRING _NEWLINE
forbid_stmt:   "FORBIDDEN" STRING _NEWLINE
pattern_stmt:  "PATTERN" STRING _NEWLINE
required_stmt: "REQUIRED" BOOL _NEWLINE
enabled_stmt:  "ENABLED" BOOL _NEWLINE

string_list: "[" STRING ("," STRING)* "]"

// Nama aturan (terminal tetap)
LIST_RULE:    "TYPE_ENUM"
LIMIT_RULE:   "HEADER_MAX_LENGTH" | "SUBJECT_MAX_LENGTH"
CASE_RULE:    "TYPE_CASE" | "SCOPE_CASE" | "SUBJECT_CASE"
FORBID_RULE:  "SUBJECT_FULL_STOP"
PATTERN_RULE: "HEADER_FORMAT"
FLAG_RULE:    "TYPE_EMPTY" | "SUBJECT_EMPTY" | "BODY_LEADING_BLANK" | "FOOTER_LEADING_BLANK" | "FOOTER_TOKEN" | "BREAKING_CHANGE"

SEVERITY: "ERROR" | "WARNING" | "INFO"
BOOL: "true" | "false"

COMMENT: /\/\/[^\n]*/
_NEWLINE: ( /\r?\n[\t ]*/ | COMMENT )+

%import common.ESCAPED_STRING -> STRING
%import common.INT
%import common.WS_INLINE
%declare _INDENT _DEDENT
%ignore WS_INLINE
```

Kelas `Indenter` pendukung (Python):

```python
from lark.indenter import Indenter

class CdslIndenter(Indenter):
    NL_type = "_NEWLINE"
    OPEN_PAREN_types = ["LSQB"]    # kurung siku: baris baru di dalam list diabaikan
    CLOSE_PAREN_types = ["RSQB"]
    INDENT_type = "_INDENT"
    DEDENT_type = "_DEDENT"
    tab_len = 4
```

Catatan: teks DSL harus diakhiri baris baru. Cara paling aman adalah menambahkan `"\n"` di Python sebelum parsing, yaitu `parser.parse(text.rstrip("\n") + "\n")`.

**Pemetaan aturan ke parameter:**

| Kelompok | Aturan | Parameter |
|----------|--------|-----------|
| `list_rule` | `TYPE_ENUM` | `ALLOWED [..]` |
| `limit_rule` | `HEADER_MAX_LENGTH`, `SUBJECT_MAX_LENGTH` | `LIMIT <angka>` |
| `case_rule` | `TYPE_CASE`, `SCOPE_CASE`, `SUBJECT_CASE` | `CASE "<nilai>"` |
| `forbid_rule` | `SUBJECT_FULL_STOP` | `FORBIDDEN "<karakter>"` |
| `pattern_rule` | `HEADER_FORMAT` | `PATTERN "<pola>"` |
| `flag_rule` | `TYPE_EMPTY`, `SUBJECT_EMPTY`, `BODY_LEADING_BLANK`, `FOOTER_LEADING_BLANK`, `FOOTER_TOKEN`, `BREAKING_CHANGE` | `REQUIRED true/false` (opsional) |

Semua aturan juga menerima `LEVEL` (wajib) dan `ENABLED` (opsional). `PROFILE` hanya boleh sekali di awal file.

### 5.2 Grammar Pesan Commit (`commit_grammar.lark`)

Grammar ini sengaja **longgar terhadap isi** (misalnya `FEAT` huruf besar atau subject berakhir titik tetap berhasil di-parse), karena pelanggaran gaya dan panjang adalah tugas *rules*, bukan grammar. Yang ditolak grammar hanya bentuk header yang rusak (misalnya `memperbaiki bug login` atau `feat:add login`), dan penolakan itu dilaporkan sebagai pelanggaran `HEADER_FORMAT`.

```lark
// Grammar 2: pesan commit -- Lark, parser LALR
// Grammar sengaja longgar pada isi; pelanggaran gaya dan panjang diperiksa oleh Rules.
start: header (_NL line)*

header: TYPE scope? BANG? (COLON_SPACE SUBJECT? | COLON)

scope: "(" SCOPE ")"

?line: FOOTER_LINE  -> footer_line
     | TEXT_LINE    -> text_line
     |              -> blank_line

TYPE: /[A-Za-z]+/
SCOPE: /[^()\n]+/
BANG: "!"
COLON_SPACE: ": "
COLON: ":"
SUBJECT: /[^\n]+/

FOOTER_LINE.2: /(BREAKING CHANGE|[A-Za-z][A-Za-z-]*)(: | #)[^\n]*/
TEXT_LINE.1: /[^\n]+/

_NL: /\r?\n/
```

Cara membaca hasil parse:

| Bagian pada pesan | Hasil pada parse tree |
|-------------------|-----------------------|
| `feat(auth): add login` | `header` dengan token `TYPE`, `SCOPE`, `COLON_SPACE`, `SUBJECT` |
| `feat(api)!: ...` | token tambahan `BANG` |
| `feat(auth):` (subject kosong) | token `COLON` tanpa `SUBJECT` |
| baris kosong | `blank_line` |
| baris berpola `Token: nilai` atau `Token #nilai` | `footer_line` |
| baris teks lainnya | `text_line` |

Pemisahan body dan footer dilakukan pada tahap rules: urutan `blank_line`, `text_line`, dan `footer_line` setelah header menentukan apakah `BODY_LEADING_BLANK` dan `FOOTER_LEADING_BLANK` terpenuhi.

### 5.3 Hasil Uji Grammar

Kedua grammar diuji dengan Lark 1.3.1.

**Grammar aturan:**

| Input | Hasil |
|-------|-------|
| File DSL lengkap (profile, 7 aturan, komentar, list multi-baris) | Berhasil di-parse |
| Nama aturan salah (`TYPE_ENUMM`) | Ditolak (`UnexpectedCharacters`) |
| Parameter tidak cocok (`ALLOWED` pada `HEADER_MAX_LENGTH`) | Ditolak (`UnexpectedToken`) |
| Level tidak dikenal (`FATAL`) | Ditolak (`UnexpectedCharacters`) |
| `LIMIT abc` (bukan angka) | Ditolak (`UnexpectedCharacters`) |
| Isi blok tanpa indentasi | Ditolak (`UnexpectedToken`) |
| `LEVEL` tidak ada | Ditolak (`UnexpectedToken`) |

**Grammar pesan commit:**

| Input | Hasil |
|-------|-------|
| `feat(auth): ...` + body + footer `Closes #123` | Berhasil: header, baris kosong, teks, footer |
| `fix: handle null response` | Berhasil: header saja |
| `FEAT(auth): Add token validation.` | Berhasil (pelanggaran dinilai oleh rules) |
| `feat(auth):` | Berhasil, tanpa `SUBJECT` |
| Body langsung di baris kedua tanpa baris kosong | Berhasil (`BODY_LEADING_BLANK` dinilai oleh rules) |
| `feat(api)!: ...` + `BREAKING CHANGE: ...` | Berhasil, ada `BANG` dan `footer_line` |
| `memperbaiki bug login` | Ditolak, dilaporkan sebagai `HEADER_FORMAT` |
| `feat:add login` | Ditolak, dilaporkan sebagai `HEADER_FORMAT` |

---

## 6. Rules dan Semantic Analysis

Validasi berjalan dalam dua tahap semantic analysis yang berbeda:

1. **Semantic analysis file aturan (DSL):** memastikan aturan yang ditulis pengguna masuk akal, setelah lolos grammar.
2. **Semantic analysis pesan commit:** mengubah parse tree menjadi model commit, lalu menjalankan rules terhadap model tersebut.

### 6.1 Daftar Rules

Level pada kolom terakhir adalah level pada profil `conventional`. Pengguna dapat mengubahnya lewat `LEVEL`.

| No | Rule | Kelompok | Parameter | Yang diperiksa | Level |
|----|------|----------|-----------|----------------|-------|
| 1 | `HEADER_FORMAT` | Structure | `PATTERN` | Header berbentuk `type(scope): subject`. Jika header gagal di-parse oleh Grammar 2, pelanggaran ini dilaporkan. | ERROR |
| 2 | `TYPE_EMPTY` | Structure | - | Type ada. Dilaporkan jika header gagal di-parse dan diawali `:`, `(`, atau `!`. | ERROR |
| 3 | `TYPE_ENUM` | Structure | `ALLOWED` | Type termasuk dalam daftar yang diizinkan. | ERROR |
| 4 | `SUBJECT_EMPTY` | Structure | - | Subject tidak kosong (token `SUBJECT` ada dan bukan spasi saja). | ERROR |
| 5 | `BODY_LEADING_BLANK` | Structure | - | Jika ada teks setelah header, baris kedua harus kosong. | ERROR |
| 6 | `FOOTER_LEADING_BLANK` | Structure | - | Blok footer didahului baris kosong. | ERROR |
| 7 | `FOOTER_TOKEN` | Structure | - | Baris footer berformat `Token: nilai` atau `Token #nilai`. Dilaporkan jika sebuah baris diawali kata footer yang dikenal (`Closes`, `Fixes`, `Refs`, `BREAKING CHANGE`, dst.) tetapi formatnya salah, atau jika satu blok footer bercampur baris footer dan baris teks. | ERROR |
| 8 | `BREAKING_CHANGE` | Structure | - | Footer `BREAKING CHANGE` harus berisi keterangan. Selain itu, penanda `!` pada header dan footer `BREAKING CHANGE:` dicek konsistensinya (jika salah satu ada, yang lain juga ada). Spesifikasi menganggap salah satu cara sudah sah, sehingga konsistensi hanya konvensi. | INFO |
| 9 | `TYPE_CASE` | Style | `CASE` | Type sesuai huruf besar/kecil yang ditetapkan. Spesifikasi tidak mewajibkannya (butir 15), jadi hanya konvensi. | WARNING |
| 10 | `SCOPE_CASE` | Style | `CASE` | Scope (jika ada) sesuai huruf besar/kecil yang ditetapkan. | WARNING |
| 11 | `SUBJECT_CASE` | Style | `CASE` | Huruf pertama subject sesuai pilihan (`"lower"` atau `"sentence"`). | WARNING |
| 12 | `SUBJECT_FULL_STOP` | Style | `FORBIDDEN` | Subject tidak berakhir dengan karakter terlarang (default `.`). | WARNING |
| 13 | `HEADER_MAX_LENGTH` | Length | `LIMIT` | Panjang seluruh header tidak melebihi batas (72). | ERROR |
| 14 | `SUBJECT_MAX_LENGTH` | Length | `LIMIT` | Panjang subject tidak melebihi batas (50). | WARNING |

Perilaku yang perlu dicatat:
- Aturan `ENABLED false` dilewati sepenuhnya.
- `TYPE_ENUM` membandingkan type setelah diubah ke huruf kecil, supaya kesalahan huruf besar (`FEAT`) hanya dilaporkan satu kali oleh `TYPE_CASE`, bukan dua kali.
- Jika header gagal di-parse, aturan 3 sampai 14 yang bergantung pada type, scope, atau subject tidak dijalankan, karena tidak ada data yang bisa diperiksa. Hanya `HEADER_FORMAT` (dan `TYPE_EMPTY` bila sesuai) yang dilaporkan.
- Nilai `CASE` yang diterima: `TYPE_CASE` dan `SCOPE_CASE` menerima `"lower"` atau `"upper"`; `SUBJECT_CASE` menerima `"lower"` atau `"sentence"` (huruf pertama kapital).

### 6.2 Semantic Analysis File Aturan (DSL)

Dijalankan setelah grammar berhasil, sebelum pesan commit diperiksa. Grammar hanya menjamin **bentuk**, sedangkan tahap ini menjamin **makna**.

| No | Pemeriksaan | Contoh yang gagal | Hasil |
|----|-------------|-------------------|-------|
| 1 | Nama profil dikenal (`conventional`, `angular`) | `PROFILE "gitflow"` | Error DSL |
| 2 | Aturan tidak dideklarasikan dua kali | `RULE TYPE_ENUM` muncul dua kali | Error DSL |
| 3 | `LIMIT` bilangan bulat lebih dari 0 | `LIMIT 0` | Error DSL |
| 4 | Nilai `CASE` valid untuk aturan tersebut | `RULE TYPE_CASE` dengan `CASE "sentence"` | Error DSL |
| 5 | `ALLOWED` tidak kosong dan tiap item berupa kata tanpa spasi | `ALLOWED ["feat", "bug fix"]` | Error DSL |
| 6 | `FORBIDDEN` dan `PATTERN` tidak berupa string kosong; `PATTERN` memuat `type` dan `subject` | `PATTERN "subject only"` | Error DSL |
| 7 | Tidak ada item duplikat di `ALLOWED` | `["feat", "fix", "feat"]` | Peringatan DSL |
| 8 | `SUBJECT_MAX_LENGTH` tidak lebih besar dari `HEADER_MAX_LENGTH` jika keduanya aktif | subject 80, header 72 | Peringatan DSL |
| 9 | `HEADER_FORMAT` aktif jika aturan type/scope/subject aktif | `HEADER_FORMAT` dimatikan | Peringatan DSL |
| 10 | Minimal satu aturan aktif | semua `ENABLED false` | Peringatan DSL |

Penanganan hasil:
- **Error DSL:** validasi dihentikan dan pesan error ditampilkan dengan nama aturan, karena aturan yang salah akan menghasilkan hasil validasi yang menyesatkan.
- **Peringatan DSL:** ditampilkan, lalu validasi tetap berjalan.

### 6.3 Semantic Analysis Pesan Commit

Parse tree dari Grammar 2 diubah menjadi model `CommitMessage`:

| Atribut | Sumber dari parse tree |
|---------|------------------------|
| `type`, `scope`, `subject` | token `TYPE`, `SCOPE`, `SUBJECT` pada `header` (`subject` kosong jika token tidak ada) |
| `breaking_mark` | ada tidaknya token `BANG` |
| `has_body` | ada `text_line` di antara header dan blok footer |
| `footers` | daftar `(token, separator, nilai)` dari `footer_line` |
| `blank_after_header` | `blank_line` tepat setelah header |
| `blank_before_footer` | `blank_line` tepat sebelum blok footer |

Aturan penentuan footer: blok footer adalah **rentetan baris `footer_line` berurutan di akhir pesan**. Baris yang terlihat seperti footer tetapi berada di tengah body tetap dianggap teks body. Dengan aturan ini, footer yang menempel langsung di bawah body (tanpa baris kosong) tetap terdeteksi sebagai footer, sehingga `FOOTER_LEADING_BLANK` dapat melaporkannya.

### 6.4 Alur dan Penanganan Hasil

```
file aturan --> grammar 1 --> semantic analysis DSL --> daftar Rule aktif
                                       |                      |
                          (Error DSL: berhenti)               v
pesan commit --> grammar 2 --> CommitMessage ------------> jalankan Rule --> daftar Violation
```

- Semua pelanggaran dikumpulkan (tidak berhenti di pelanggaran pertama), diurutkan menurut level ERROR, WARNING, INFO.
- Setiap pelanggaran memuat: nama aturan, level, pesan penjelasan, dan nomor baris.
- Status akhir: **gagal** jika ada minimal satu `ERROR`; **lolos** jika hanya `WARNING` atau `INFO`.

### 6.5 Contoh Hasil Analisis

Input:

```
FEAT(auth): Add token validation.
```

Hasil dengan `examples/rules.cdsl` (profil `conventional` ditambah kebijakan tim yang menaikkan `TYPE_CASE` menjadi ERROR):

| Rule | Level | Pesan |
|------|-------|-------|
| `TYPE_CASE` | ERROR | Type `FEAT` harus huruf kecil |
| `TYPE_ENUM` | - | Lolos (pengecekan dilakukan setelah type dinormalkan ke huruf kecil: `feat` ada di daftar) |
| `SUBJECT_CASE` | WARNING | Subject diawali huruf kapital |
| `SUBJECT_FULL_STOP` | WARNING | Subject berakhir dengan `.` |

Status akhir: **gagal** (1 ERROR, 2 WARNING).

Dengan profil `conventional` saja, `TYPE_CASE` hanya WARNING sehingga hasilnya **lolos dengan 3 WARNING**. Perbedaan ini menunjukkan bahwa tingkat pelanggaran adalah keputusan tim yang dinyatakan di DSL, bukan hasil tetap dari program.

---

## 7. Implementasi

### 7.1 Teknologi dan Cara Menjalankan

- **Bahasa:** Python 3.10+
- **Library:** Lark 1.3.1 (parser LALR), `unittest` untuk pengujian
- **Kode sumber:** folder `git-commit-message-validator/` (sekitar 500 baris Python, di luar kode pengujian, grammar, dan profil)

```bash
pip install -r requirements.txt
python main.py --rules examples/rules.cdsl --message examples/valid_commit.txt
python main.py --text 'FEAT(auth): Add login.'      # tanpa --rules = profil "conventional"
python -m unittest discover -s test_cases -v
python test_cases/generate_report.py                 # memperbarui test_cases/test_cases.md
```

Kode keluar program: `0` lolos, `1` ada `ERROR` pada pesan commit, `2` file aturan DSL salah.

### 7.2 Struktur Proyek

Struktur minimal yang diwajibkan (README.md, grammar.lark, main.py, test_cases/, docs/) dipenuhi, dengan tambahan paket `commitdsl/` untuk modul implementasi.

```
git-commit-message-validator/
├── README.md
├── grammar.lark                 # Grammar 1 (DSL aturan)
├── commit_grammar.lark          # Grammar 2 (pesan commit)
├── main.py                      # CLI
├── commitdsl/
│   ├── dsl_parser.py            # Grammar 1 + Indenter + Transformer -> RuleSpec
│   ├── semantic.py              # Semantic analysis file DSL + penggabungan profil
│   ├── commit_parser.py         # Grammar 2 -> model CommitMessage
│   ├── rules.py                 # 14 rules
│   ├── validator.py             # Menjalankan rules, mengumpulkan pelanggaran
│   └── profiles/                # conventional.cdsl, angular.cdsl
├── examples/                    # rules.cdsl, valid_commit.txt, invalid_commit.txt
├── test_cases/
│   ├── test_cases.md            # Daftar dan hasil uji (dihasilkan otomatis)
│   ├── cases.py                 # Sumber tunggal data uji
│   ├── test_all.py              # Unit test
│   └── generate_report.py       # Pembuat test_cases.md
└── docs/
    └── rancangan-dsl.md         # Dokumen ini
```

### 7.3 Alur Implementasi

```
rules.cdsl --> parse_dsl --> semantic.check_file --> gabung profil --> check_merged --> {nama: RuleSpec}
                                                                                              |
pesan commit --> parse_commit --> CommitMessage ----------------------------------------> validate --> [Violation]
```

**a. Membaca file aturan (`dsl_parser.py`).** Lark memakai parser LALR dengan `Indenter` untuk blok berindentasi. `Transformer` mengubah parse tree menjadi objek `RuleSpec(name, level, params, enabled, line)`.

```python
_parser = Lark(GRAMMAR.read_text(), parser="lalr",
               postlex=CdslIndenter(), propagate_positions=True)

class _ToConfig(Transformer):
    def STRING(self, t): return json.loads(t)
    def INT(self, t):    return int(t)
    def BOOL(self, t):   return str(t) == "true"
    ...
    list_rule = limit_rule = case_rule = forbid_rule = pattern_rule = flag_rule = _rule
```

Syntax error dari Lark ditangkap dan dibungkus menjadi `DslSyntaxError`.

**b. Semantic analysis DSL (`semantic.py`).** `load_rules()` menjalankan grammar, `check_file` (pemeriksaan 1-7), menggabungkan profil dengan aturan pengguna (aturan pengguna menimpa profil dengan nama yang sama), lalu `check_merged` (pemeriksaan 8-10). Error melempar `DslSemanticError`; peringatan dikembalikan.

```python
merged = {r.name: r for r in base_profile.rules}
merged.update({r.name: r for r in config.rules})   # aturan pengguna menimpa profil
```

**c. Membaca pesan commit (`commit_parser.py`).** Pesan di-parse dengan Grammar 2. Jika gagal, `header_error = True`. Jika berhasil, parse tree diubah menjadi `CommitMessage` (type, scope, subject, tanda `!`, daftar baris, blok footer).

```python
try:
    tree = _parser.parse(text)
except UnexpectedInput:
    msg.header_error = True          # dilaporkan oleh HEADER_FORMAT
    return msg
...
# Blok footer = rentetan baris footer berurutan di akhir pesan
i = len(msg.lines)
while i > 0 and msg.lines[i - 1][0] == "footer":
    i -= 1
```

**d. Rules (`rules.py`).** Setiap rule adalah fungsi yang didaftarkan ke `REGISTRY` dengan nama `UPPER_SNAKE_CASE`, menerima `CommitMessage` dan `RuleSpec`, lalu mengembalikan daftar `(pesan, nomor_baris)`.

```python
@rule("SUBJECT_MAX_LENGTH")
def subject_max_length(c, s):
    n, lim = len(c.subject.strip()), s.params["LIMIT"]
    return [(f"Subject {n} karakter, melebihi batas {lim}", 1)] if n > lim else []
```

Karena nama aturan sudah dijamin valid oleh grammar, `REGISTRY[name]` selalu ditemukan tanpa perlu penanganan nama tak dikenal.

**e. Validator (`validator.py`).** Melewati rule dengan `ENABLED false`, melewati rule yang bergantung pada type/scope/subject bila header rusak, mengumpulkan semua pelanggaran, lalu mengurutkannya (ERROR, WARNING, INFO).

```python
for name, spec in rules.items():
    if not spec.enabled: continue
    if commit.header_error and name not in HEADER_RULES: continue
    for message, line in REGISTRY[name](commit, spec):
        violations.append(Violation(name, spec.level, message, line))
```

**f. CLI (`main.py`).** Membaca file aturan dan pesan commit, memanggil `validate_text`, mencetak peringatan DSL dan pelanggaran, lalu menentukan kode keluar.

### 7.4 Contoh Eksekusi

```
$ python main.py --rules examples/rules.cdsl --message examples/valid_commit.txt
VALID: pesan commit sesuai semua aturan aktif.

$ python main.py --rules examples/rules.cdsl --message examples/invalid_commit.txt
[ERROR] TYPE_CASE (baris 1): Type "FEAT" harus huruf kecil
[WARNING] SUBJECT_CASE (baris 1): Subject harus diawali huruf kecil
[WARNING] SUBJECT_FULL_STOP (baris 1): Subject tidak boleh berakhir dengan "."
Ringkasan: 1 error, 2 warning, 0 info

$ python main.py --text 'memperbaiki bug login'
[ERROR] HEADER_FORMAT (baris 1): Header tidak sesuai format "type(scope): subject": "memperbaiki bug login"
Ringkasan: 1 error, 0 warning, 0 info
```

### 7.5 Keterbatasan Implementasi

- Parameter `PATTERN` pada `HEADER_FORMAT` hanya dipakai sebagai teks pada pesan pelanggaran. Bentuk header yang valid ditentukan oleh Grammar 2, bukan oleh string `PATTERN`.
- Blok footer dikenali dari rentetan baris berpola `Token: nilai` atau `Token #nilai` di akhir pesan. Baris terakhir body yang kebetulan berpola sama (misalnya `Catatan: lihat dokumen`) akan dianggap footer.
- `FOOTER_TOKEN` mendeteksi footer yang salah format dengan daftar kata tetap (`Closes`, `Fixes`, `Resolves`, `Refs`, `Reviewed-by`, `Co-authored-by`, `Signed-off-by`, `BREAKING CHANGE`). Kata footer lain yang salah format tidak terdeteksi.
- `SUBJECT_CASE` hanya memeriksa huruf pertama subject, dan tidak membedakan nama diri atau singkatan.
- Footer yang nilainya berlanjut ke beberapa baris tidak didukung.
- Panjang dihitung dalam jumlah karakter Python, bukan lebar tampilan terminal.
- Validator memeriksa satu pesan commit per eksekusi, belum membaca riwayat repositori Git atau berjalan sebagai Git hook.

---

## 8. Pengujian

Pengujian dilakukan dengan dua cara: (1) unit test `unittest` pada `test_cases/test_all.py`, dan (2) `test_cases/generate_report.py` yang menjalankan setiap kasus ke program sebenarnya lalu menuliskan hasil aktualnya. Dokumen lengkap ada di `test_cases/test_cases.md`. Data uji berasal dari satu sumber (`test_cases/cases.py`) sehingga unit test dan laporan selalu konsisten.

**Hasil: 41 dari 41 kasus uji lulus.**

| Kelompok | Jumlah kasus |
|----------|--------------|
| Pesan commit valid | 6 |
| Pesan commit tidak valid (mencakup ke-14 aturan) | 18 |
| File aturan: syntax error | 6 |
| File aturan: semantic error | 7 |
| File aturan: peringatan semantic analysis | 4 |

Seluruh pesan commit diuji dengan profil `conventional`, sehingga level pada kolom hasil aktual adalah level bawaan profil.

### 8.1 Pesan Commit Valid

| ID | Skenario | Input | Hasil yang diharapkan | Hasil aktual | Status |
|----|----------|-------|-----------------------|--------------|--------|
| V1 | Pesan lengkap: header, scope, body, footer | <code>feat(auth): add token validation</code><br><i>(baris kosong)</i><br><code>Validate access tokens before allowing users</code><br><code>to access protected resources.</code><br><i>(baris kosong)</i><br><code>Closes #123</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V2 | Header saja tanpa scope | <code>fix: handle null response</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V3 | Header dengan scope, tanpa body | <code>docs(readme): update installation steps</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V4 | Header + footer tanpa body | <code>fix(api): correct status code</code><br><i>(baris kosong)</i><br><code>Closes #45</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V5 | Breaking change: tanda ! dan footer | <code>feat(api)!: remove old response field</code><br><i>(baris kosong)</i><br><code>BREAKING CHANGE: old response field is removed</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |
| V6 | Beberapa footer | <code>fix(api): update response</code><br><i>(baris kosong)</i><br><code>Closes: #123</code><br><code>Reviewed-by: developer</code> | Lolos tanpa pelanggaran | Lolos tanpa pelanggaran | LULUS |

### 8.2 Pesan Commit Tidak Valid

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

### 8.3 File Aturan DSL: Syntax Error (Grammar)

| ID | Skenario | Input (file aturan) | Hasil yang diharapkan | Hasil aktual | Status |
|----|----------|---------------------|-----------------------|--------------|--------|
| S1 | Nama aturan salah | <code>RULE TYPE_ENUMM</code><br><code>    LEVEL ERROR</code> | DslSyntaxError | DslSyntaxError: Syntax error: No terminal matches 'M' in the current parser context, a | LULUS |
| S2 | Parameter tidak cocok dengan aturan | <code>RULE HEADER_MAX_LENGTH</code><br><code>    LEVEL ERROR</code><br><code>    ALLOWED [&quot;a&quot;]</code> | DslSyntaxError | DslSyntaxError: Syntax error: Unexpected token Token('ALLOWED', 'ALLOWED') at line 3,  | LULUS |
| S3 | Level tidak dikenal | <code>RULE SUBJECT_FULL_STOP</code><br><code>    LEVEL FATAL</code><br><code>    FORBIDDEN &quot;.&quot;</code> | DslSyntaxError | DslSyntaxError: Syntax error: No terminal matches 'F' in the current parser context, a | LULUS |
| S4 | LIMIT bukan angka | <code>RULE HEADER_MAX_LENGTH</code><br><code>    LEVEL ERROR</code><br><code>    LIMIT abc</code> | DslSyntaxError | DslSyntaxError: Syntax error: No terminal matches 'a' in the current parser context, a | LULUS |
| S5 | Isi blok tanpa indentasi | <code>RULE HEADER_MAX_LENGTH</code><br><code>LEVEL ERROR</code><br><code>LIMIT 72</code> | DslSyntaxError | DslSyntaxError: Syntax error: Unexpected token Token('LEVEL', 'LEVEL') at line 2, colu | LULUS |
| S6 | LEVEL tidak ada | <code>RULE HEADER_MAX_LENGTH</code><br><code>    LIMIT 72</code> | DslSyntaxError | DslSyntaxError: Syntax error: Unexpected token Token('LIMIT', 'LIMIT') at line 2, colu | LULUS |

### 8.4 File Aturan DSL: Semantic Error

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

### 8.5 File Aturan DSL: Peringatan Semantic Analysis

Diterima, tetapi menghasilkan peringatan.

| ID | Skenario | Input (file aturan) | Hasil yang diharapkan | Hasil aktual | Status |
|----|----------|---------------------|-----------------------|--------------|--------|
| W1 | ALLOWED berisi item duplikat | <code>RULE TYPE_ENUM</code><br><code>    LEVEL ERROR</code><br><code>    ALLOWED [&quot;feat&quot;, &quot;fix&quot;, &quot;feat&quot;]</code> | Lolos dengan peringatan DSL | Lolos; peringatan: TYPE_ENUM: ALLOWED berisi item duplikat | LULUS |
| W2 | SUBJECT_MAX_LENGTH lebih besar dari HEADER_MAX_LENGTH | <code>PROFILE &quot;conventional&quot;</code><br><code>RULE SUBJECT_MAX_LENGTH</code><br><code>    LEVEL WARNING</code><br><code>    LIMIT 80</code> | Lolos dengan peringatan DSL | Lolos; peringatan: SUBJECT_MAX_LENGTH (80) lebih besar dari HEADER_MAX_LENGTH (72) | LULUS |
| W3 | HEADER_FORMAT dinonaktifkan | <code>PROFILE &quot;conventional&quot;</code><br><code>RULE HEADER_FORMAT</code><br><code>    LEVEL ERROR</code><br><code>    PATTERN &quot;type(scope): subject&quot;</code><br><code>    ENABLED false</code> | Lolos dengan peringatan DSL | Lolos; peringatan: HEADER_FORMAT nonaktif, padahal aturan type/scope/subject aktif: header yang rusak tidak akan terdeteksi | LULUS |
| W4 | Semua aturan dinonaktifkan | <code>RULE TYPE_EMPTY</code><br><code>    LEVEL ERROR</code><br><code>    ENABLED false</code><br><i>(baris kosong)</i><br><code>RULE SUBJECT_EMPTY</code><br><code>    LEVEL ERROR</code><br><code>    ENABLED false</code> | Lolos dengan peringatan DSL | Lolos; peringatan: Tidak ada aturan yang aktif | LULUS |

---

## 9. Kesimpulan

<!-- Jelaskan hasil dan keterbatasan DSL yang dikembangkan. -->

---

## 10. Referensi

<!-- Cantumkan seluruh sumber yang digunakan. -->

---

## Panduan Proyek DSL

1. [Buka Template Proyek DSL](https://github.com/rahiljumiyani/programming-language-pracmatics/blob/main/templates/templates/README.md)
2. [Buka Dokumentasi Perkuliahan](https://github.com/rahiljumiyani/programming-language-pracmatics/blob/main/templates/docs/README.md)
3. [Buka Folder Pengumpulan Proyek](https://github.com/rahiljumiyani/programming-language-pracmatics/blob/main/templates/dsl-projects)
