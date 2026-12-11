# SecureText (Modified Playfair Cipher 6×6) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bangun program Python "SecureText" yang mengimplementasikan Modified Playfair Cipher 6×6 alfanumerik dengan filler dinamis + metadata (round-trip persis), sistem web yang memvisualkannya, dan laporan DOCX sesuai Spesifikasi.

**Architecture:** Satu modul inti `securetext.py` adalah satu-satunya implementasi algoritma. CLI, web (server + jejak), dan laporan memakainya. Web tidak menghitung: `server.py` memanggil inti, `jejak.py` merekam langkah, browser hanya memutar.

**Tech Stack:** Python 3.9+ (stdlib: `http.server`, `json`, `unittest`). Satu dependensi pihak ketiga `python-docx`, hanya untuk generator laporan. Chrome headless untuk screenshot laporan.

**Spec:** `docs/superpowers/specs/2026-12-11-securetext-playfair-6x6-design.md`

## Global Constraints

- Alfabet: tepat `SET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"` (36 karakter, unik). `N = 36`, `UKURAN = 6`.
- Matriks diisi baris-per-baris: karakter unik kata kunci dulu, lalu sisa `SET`, urut huruf (A–Z) lalu angka (0–9). Contoh acuan untuk `KRIPTOGRAFI`: `KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789`.
- Metadata dikirim bersama ciphertext, JSON kompak: `{"v":1,"sisip":[<int>],"buang":[[<pos>,<char>]],"kecil":[<int>]}`. `v` selalu `1`.
- Filler dari `["X","Q","Z"]`; pilih yang pertama != mitra pasangan (untuk padding: `X`, atau `Q` bila karakter terakhir `X`, dst.). Isi filler tidak menentukan pemulihan — posisi dicatat di `sisip`.
- Round-trip **persis**: spasi, tanda baca, dan huruf kecil harus kembali seperti semula.
- Web: browser tidak menghitung. `jejak.py` mem-`assert` hasil rangkaian langkah == hasil `securetext.py`.
- Nama, komentar, dan keluaran dalam Bahasa Indonesia mengikuti gaya proyek.
- Keluaran akhir cukup DOCX (tanpa PDF/zip). Sampul pakai placeholder `NIM1 … NIM5`.

## Review Focus

Kelas masukan/kegagalan yang spec implikasikan walau tidak eksplisit, dan test yang memikulnya:

1. Plainteks sah memuat `X`/`Q`/`Z` → tidak boleh dimakan saat dekripsi. → `test_roundtrip_karakter_filler_asli` (Task 5).
2. Campuran huruf+angka dan huruf kecil+spasi/tanda baca → urutan pemulihan format harus tepat (off-by-one pada posisi `buang`). → `test_pulihkan_format_roundtrip` (Task 3), `test_roundtrip_format` (Task 5).
3. Masukan kosong atau hanya tanda baca (teks inti jadi kosong) → `ValueError`, bukan crash. → `test_kosong_ditolak` (Task 5).
4. Ciphertext panjang ganjil atau memuat karakter luar `SET` saat dekripsi → `ValueError` yang jelas. → `test_dekripsi_ganjil_ditolak` (Task 5).
5. Kata kunci berduplikat/berkarakter tak sah → matriks tetap 36 karakter unik. → `test_matriks_36_unik` (Task 2).

---

### Task 1: Bersihkan proyek lama + kerangka modul

**Files:**
- Delete: `playfair.py`, `_halaman.json`, `_hitung_halaman.ps1`, `web/README.md`, `Laporan Tugas Besar Kriptografi - PlayChain.docx`
- Create: `securetext.py` (kerangka), `tes.py` (runner kosong)

**Interfaces:**
- Produces: modul `securetext.py` dengan konstanta `SET`, `N`, `UKURAN`, `FILLER`.

- [ ] **Step 1: Hapus berkas khusus PlayChain**

```bash
git rm -q playfair.py _halaman.json _hitung_halaman.ps1 web/README.md "Laporan Tugas Besar Kriptografi - PlayChain.docx"
```

(Jika ada berkas yang tidak terlacak, pakai `Remove-Item`.)

- [ ] **Step 2: Buat kerangka `securetext.py`**

```python
SET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
N = len(SET)          # 36
UKURAN = 6
FILLER = ("X", "Q", "Z")
```

- [ ] **Step 3: Buat `tes.py` kosong dengan runner**

```python
"""Uji unit SecureText. Jalankan: python -m unittest -v tes"""
import unittest  # noqa: F401
```

- [ ] **Step 4: Verifikasi runner berjalan**

Run: `python -m unittest -v tes`
Expected: `Ran 0 tests ... OK`

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "chore: hapus proyek PlayChain, siapkan kerangka SecureText"
```

---

### Task 2: Matriks 6×6 dari kata kunci

**Files:**
- Modify: `securetext.py`
- Test: `tes.py`

**Interfaces:**
- Produces:
  - `normalisasi_kunci(kunci: str) -> str` — uppercase, hanya `[A-Z0-9]`, duplikat dibuang (urutan kemunculan pertama).
  - `buat_matriks(kunci: str) -> tuple[list[str], dict[str, tuple[int, int]]]` — `(urutan, posisi)`; `urutan` 36 huruf baris-per-baris, `posisi[huruf] = (baris, kolom)`.
  - `tampilkan_matriks(urutan: list[str]) -> str` — teks matriks untuk dicetak.

- [ ] **Step 1: Tulis test yang gagal**

```python
from securetext import SET, buat_matriks, normalisasi_kunci

class TestMatriks(unittest.TestCase):
    def test_matriks_acuan_kriptografi(self):
        urutan, posisi = buat_matriks("KRIPTOGRAFI")
        self.assertEqual("".join(urutan), "KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789")
        self.assertEqual(posisi["0"], (4, 2))

    def test_matriks_36_unik(self):
        for kunci in ["", "AAA", "123", "kripto 123", "!!!" ]:
            urutan, _ = buat_matriks(kunci)
            self.assertEqual(len(urutan), 36)
            self.assertEqual(sorted(urutan), sorted(SET))

    def test_normalisasi_kunci(self):
        self.assertEqual(normalisasi_kunci("kripto-grafi 1"), "KRIPTOGRAFI1")
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python -m unittest -v tes.TestMatriks`
Expected: FAIL (`ImportError: cannot import name 'buat_matriks'`)

- [ ] **Step 3: Implementasi di `securetext.py`**

`normalisasi_kunci`: iterasi `kunci.upper()`, ambil `ch in SET`, dedup dengan penanda urutan.
`buat_matriks`: `dasar = normalisasi_kunci(kunci)`; `urutan = unik(dasar) + [c for c in SET if c not in unik]`; `posisi = {c: (i//UKURAN, i%UKURAN) for i, c in enumerate(urutan)}`.

- [ ] **Step 4: Jalankan, pastikan lulus**

Run: `python -m unittest -v tes.TestMatriks`
Expected: PASS (3 test)

- [ ] **Step 5: Commit**

```bash
git add securetext.py tes.py && git commit -m "feat: matriks 6x6 dari kata kunci"
```

---

### Task 3: Normalisasi dan pemulihan format

**Files:**
- Modify: `securetext.py`
- Test: `tes.py`

**Interfaces:**
- Consumes: `SET` (Task 1).
- Produces:
  - `normalisasi(teks: str) -> tuple[str, list[list], list[int]]` — `(teks_inti, buang, kecil)`. `teks_inti` = uppercase `[A-Z0-9]`; `buang` = `[[posisi_di_teks_asli, karakter], ...]` untuk yang dibuang; `kecil` = indeks (di `teks_inti`) yang aslinya huruf kecil.
  - `pulihkan_format(teks_inti: str, buang: list[list], kecil: list[int]) -> str`.

- [ ] **Step 1: Tulis test yang gagal**

```python
from securetext import normalisasi, pulihkan_format

class TestNormalisasi(unittest.TestCase):
    def test_normalisasi_buang_dan_besar(self):
        inti, buang, kecil = normalisasi("Halo, Dunia!")
        self.assertEqual(inti, "HALODUNIA")
        self.assertEqual(buang, [[4, ","], [5, " "], [11, "!"]])
        self.assertEqual(kecil, [1, 2, 3, 5, 6, 7, 8])

    def test_pulihkan_format_roundtrip(self):
        inti, buang, kecil = normalisasi("Halo, Dunia!")
        self.assertEqual(pulihkan_format(inti, buang, kecil), "Halo, Dunia!")

    def test_normalisasi_angka(self):
        inti, _, _ = normalisasi("ITERA 2026")
        self.assertEqual(inti, "ITERA2026")
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python -m unittest -v tes.TestNormalisasi`
Expected: FAIL

- [ ] **Step 3: Implementasi**

`normalisasi`: iterasi `teks` dengan indeks asli; huruf kecil (`ch.islower()`) yang dipertahankan → catat indeksnya. Simpan posisi asli tiap karakter yang dibuang.
`pulihkan_format`: bangun list sepanjang `len(teks_inti)+len(buang)`; isi posisi dari `buang` dulu, sisanya dari `teks_inti` berurutan; lalu kecilkan indeks di `kecil` **berdasarkan posisi di teks_inti**, jadi terapkan besar/kecil saat menempatkan hasil `teks_inti` (bukan setelahnya).

- [ ] **Step 4: Jalankan, pastikan lulus**

Run: `python -m unittest -v tes.TestNormalisasi`
Expected: PASS (3 test)

- [ ] **Step 5: Commit**

```bash
git add securetext.py tes.py && git commit -m "feat: normalisasi dan pemulihan format"
```

---

### Task 4: Penyiapan pasangan dan filler dinamis

**Files:**
- Modify: `securetext.py`
- Test: `tes.py`

**Interfaces:**
- Consumes: `FILLER` (Task 1).
- Produces:
  - `siapkan_pasangan(teks_inti: str) -> tuple[str, list[int]]` — `(teks_pad, sisip)`; `teks_pad` panjang genap, `sisip` = indeks filler buatan di dalam `teks_pad`.
  - `buang_filler(teks_pad: str, sisip: list[int]) -> str`.

- [ ] **Step 1: Tulis test yang gagal**

```python
from securetext import siapkan_pasangan, buang_filler

class TestPasangan(unittest.TestCase):
    def test_filler_kembar(self):
        self.assertEqual(siapkan_pasangan("BALLOON"), ("BALXLOON", [3]))

    def test_padding_ganjil(self):
        self.assertEqual(siapkan_pasangan("HALODUNIA"), ("HALODUNIAX", [9]))

    def test_filler_bukan_karakter_sama(self):
        self.assertEqual(siapkan_pasangan("XX"), ("XQXQ", [1, 3]))

    def test_buang_filler(self):
        self.assertEqual(buang_filler("BALXLOON", [3]), "BALLOON")
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python -m unittest -v tes.TestPasangan`
Expected: FAIL

- [ ] **Step 3: Implementasi**

`siapkan_pasangan`: loop indeks `i`; bila `teks[i] == teks[i+1]` → tambah `teks[i]` + filler-pertama-!=`teks[i]`, catat indeks filler, `i += 1`; bila tersisa satu karakter ganjil → tambah karakter + filler (`X`, atau `Q` bila karakternya `X`, dst.), catat indeks filler.
`buang_filler`: hapus posisi di `sisip` (iterasi menurun atau filter by index).

- [ ] **Step 4: Jalankan, pastikan lulus**

Run: `python -m unittest -v tes.TestPasangan`
Expected: PASS (4 test)

- [ ] **Step 5: Commit**

```bash
git add securetext.py tes.py && git commit -m "feat: penyiapan pasangan dan filler dinamis"
```

---

### Task 5: Aturan Playfair & kelas `SecureText`

**Files:**
- Modify: `securetext.py`
- Test: `tes.py`

**Interfaces:**
- Consumes: `buat_matriks`, `normalisasi`, `pulihkan_format`, `siapkan_pasangan`, `buang_filler` (Task 2–4).
- Produces:
  - `class SecureText`: `__init__(kunci: str)`; atribut `grid: list[str]`, `posisi: dict`.
  - `enkripsi_bigram(a, b) -> tuple[str, str]`; `dekripsi_bigram(a, b) -> tuple[str, str]`.
  - `enkripsi(teks: str) -> tuple[str, dict]` — `(cipherteks, metadata)`.
  - `dekripsi(cipherteks: str, metadata: dict) -> str`.
  - `metadata_ke_teks(m: dict) -> str`; `metadata_dari_teks(s: str) -> dict`.

- [ ] **Step 1: Tulis test yang gagal**

```python
from securetext import SecureText, metadata_ke_teks, metadata_dari_teks

class TestPlayfair(unittest.TestCase):
    def setUp(self):
        self.s = SecureText("KRIPTOGRAFI")
    def test_bigram_baris(self):
        self.assertEqual(self.s.enkripsi_bigram("B", "A"), ("C", "F"))
    def test_bigram_kolom(self):
        self.assertEqual(self.s.enkripsi_bigram("K", "G"), ("G", "E"))
    def test_bigram_persegi(self):
        self.assertEqual(self.s.enkripsi_bigram("K", "A"), ("R", "G"))
    def test_dekripsi_balik(self):
        self.assertEqual(self.s.dekripsi_bigram("C", "F"), ("B", "A"))

class TestRoundTrip(unittest.TestCase):
    def test_roundtrip_materi(self):
        s = SecureText("KRIPTOGRAFI")
        ct, meta = s.enkripsi("BALLOON")
        self.assertEqual(ct, "CFNVNPDX")
        self.assertEqual(s.dekripsi(ct, meta), "BALLOON")
    def test_roundtrip_format(self):
        s = SecureText("KRIPTOGRAFI")
        ct, meta = s.enkripsi("Halo, Dunia!")
        self.assertEqual(ct, "SHNPFXJODS")
        self.assertEqual(s.dekripsi(ct, meta), "Halo, Dunia!")
    def test_roundtrip_karakter_filler_asli(self):
        s = SecureText("KRIPTOGRAFI")
        teks = "XEROX ZOO QUEUE 2026"
        ct, meta = s.enkripsi(teks)
        self.assertEqual(s.dekripsi(ct, meta), teks)
    def test_metadata_serialisasi(self):
        m = {"v": 1, "sisip": [3], "buang": [[5, " "]], "kecil": [0]}
        self.assertEqual(metadata_dari_teks(metadata_ke_teks(m)), m)
    def test_kosong_ditolak(self):
        s = SecureText("KRIPTOGRAFI")
        with self.assertRaises(ValueError):
            s.enkripsi("")
        with self.assertRaises(ValueError):
            s.enkripsi("!!!")
    def test_dekripsi_ganjil_ditolak(self):
        s = SecureText("KRIPTOGRAFI")
        with self.assertRaises(ValueError):
            s.dekripsi("ABC", {"v": 1, "sisip": [], "buang": [], "kecil": []})
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python -m unittest -v tes.TestPlayfair tes.TestRoundTrip`
Expected: FAIL

- [ ] **Step 3: Implementasi**

Aturan (indeks 0–5): baris sama → geser kanan (enkripsi) / kiri (dekripsi); kolom sama → geser bawah / atas; beda baris & kolom → tukar sudut.
`enkripsi`: `inti, buang, kecil = normalisasi(teks)`; bila `inti == ""` → `ValueError`. `pad, sisip = siapkan_pasangan(inti)`; enkripsi tiap 2 karakter; `metadata = {"v": 1, "sisip": sisip, "buang": buang, "kecil": kecil}`.
`dekripsi`: `teks = normalisasi(cipherteks)[0]` lalu raih **teks inti ciphertext** (hanya set, tanpa metadata format). Bila panjang ganjil atau karakter luar `SET` → `ValueError`. Dekripsi tiap pasangan → `pad`; `inti = buang_filler(pad, metadata["sisip"])`; `return pulihkan_format(inti, metadata["buang"], metadata["kecil"])`.

- [ ] **Step 4: Jalankan, pastikan lulus**

Run: `python -m unittest -v tes`
Expected: PASS (semua test Task 2–5)

- [ ] **Step 5: Commit**

```bash
git add securetext.py tes.py && git commit -m "feat: aturan Playfair 6x6 dan kelas SecureText"
```

---

### Task 6: `uji.py` — pengujian dan laporan hasil

**Files:**
- Create: `uji.py` (menggantikan berkas PlayChain lama bila ada)
- Modify: `securetext.py` (bila perlu ekspor tambahan)
- Test: `tes.py`

**Interfaces:**
- Consumes: seluruh API `securetext.py`.
- Produces: `uji.main()` mencetak 10 kelompok hasil (dipakai sebagai bahan Bab IV).

- [ ] **Step 1: Tulis test yang gagal untuk ringkasan uji**

```python
import uji

class TestUji(unittest.TestCase):
    def test_semua_kasus_lulus(self):
        hasil = uji.jalankan()          # -> dict {nama_kasus: bool}
        gagal = [n for n, ok in hasil.items() if not ok]
        self.assertEqual(gagal, [], f"kasus gagal: {gagal}")
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python -m unittest -v tes.TestUji`
Expected: FAIL (`ModuleNotFoundError: uji`)

- [ ] **Step 3: Implementasi `uji.py`**

`jalankan() -> dict[str, bool]` menjalankan 10 kasus (spec §10): round-trip biasa; angka; dua karakter sama; panjang ganjil; plainteks memuat X/Q/Z asli; kata kunci berulang → 36 unik; kunci/teks kosong ditolak; kunci berbeda → hasil beda; round-trip persis (spasi/tanda baca/huruf kecil); kekebalan matriks pada kata kunci acak. `main()` memanggil `jalankan()` dan mencetak tabel hasil.

- [ ] **Step 4: Jalankan, pastikan lulus**

Run: `python -m unittest -v tes.TestUji` lalu `python uji.py`
Expected: PASS, dan `python uji.py` mencetak 10 kasus "LULUS"

- [ ] **Step 5: Commit**

```bash
git add uji.py tes.py && git commit -m "feat: uji.py dengan 10 kasus pengujian"
```

---

### Task 7: CLI `main.py`

**Files:**
- Create: `main.py`
- Test: `tes.py`

**Interfaces:**
- Consumes: `SecureText`.
- Produces: `main.main()` — menu: enkripsi, dekripsi (menerima metadata), tampil matriks, jalankan `uji`, keluar.

- [ ] **Step 1: Tulis test yang gagal**

```python
import main

class TestCLI(unittest.TestCase):
    def test_enkripsi_dekripsi_lewat_fungsi(self):
        ct, meta = main.enkripsi("KRIPTOGRAFI", "Halo, Dunia!")
        self.assertEqual(main.dekripsi("KRIPTOGRAFI", ct, meta), "Halo, Dunia!")
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python -m unittest -v tes.TestCLI`
Expected: FAIL

- [ ] **Step 3: Implementasi `main.py`**

`enkripsi(kunci, teks) -> (ct, meta)` dan `dekripsi(kunci, ct, meta) -> teks` membungkus `SecureText`. `main()` mencetak menu interaktif; `input()` dibungkus agar EOF/KeyboardInterrupt keluar rapi; metadata diketik/ditempel pengguna sebagai JSON.

- [ ] **Step 4: Jalankan, pastikan lulus**

Run: `python -m unittest -v tes.TestCLI`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tes.py && git commit -m "feat: CLI main.py"
```

---

### Task 8: Web — `jejak.py`, `server.py`, `web/*`

**Files:**
- Create: `jejak.py`, `server.py`, `web/index.html`, `web/style.css`, `web/app.js`
- Test: `tes.py`

**Interfaces:**
- Consumes: `SecureText`, `buat_matriks`, `normalisasi`, `siapkan_pasangan`.
- Produces:
  - `jejak.buat_jejak(mode: str, kunci: str, teks: str, metadata: dict | None = None) -> dict` — berisi `matriks`, `teks_inti`, `pasangan`, `metadata`, `hasil`, `langkah[]`; mem-`assert` hasil == `SecureText` langsung.
  - `server.py`: menyajikan `web/` dan `POST /api/proses` dengan badan `{mode, kunci, teks, metadata}` → JSON dari `buat_jejak`.

- [ ] **Step 1: Tulis test yang gagal**

```python
import jejak

class TestJejak(unittest.TestCase):
    def test_jejak_enkripsi_konsisten(self):
        j = jejak.buat_jejak("enkripsi", "KRIPTOGRAFI", "BALLOON")
        self.assertEqual(j["hasil"], "CFNVNPDX")
        self.assertEqual(j["matriks"], list("KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789"))
        self.assertTrue(len(j["langkah"]) >= len(j["pasangan"]))

    def test_jejak_dekripsi_konsisten(self):
        j = jejak.buat_jejak("dekripsi", "KRIPTOGRAFI", "SHNPFXJODS",
                             {"v": 1, "sisip": [9], "buang": [[4, ","], [5, " "], [11, "!"]],
                              "kecil": [1, 2, 3, 5, 6, 7, 8]})
        self.assertEqual(j["hasil"], "Halo, Dunia!")
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python -m unittest -v tes.TestJejak`
Expected: FAIL

- [ ] **Step 3: Implementasi**

`jejak.py`: merekam tiap tahap (normalisasi, matriks, pasangan+filler, per pasangan aturan Playfair, hasil) memakai fungsi inti; di akhir `assert` hasil rangkaian == `SecureText.enkripsi`/`dekripsi`.
`server.py`: pola sama seperti proyek lama (`http.server`, cegah path traversal, batas ukuran badan, galat 400 untuk masukan salah). `web/*`: antarmuka SecureText (kolom kunci, teks, mode, tombol proses; grid 6×6; strip pasangan dengan penanda filler; panel metadata dengan tombol salin; pemutar langkah; panel validasi). Pada mode dekripsi, sediakan kolom tempel metadata.

- [ ] **Step 4: Jalankan, pastikan lulus + smoke test server**

Run: `python -m unittest -v tes.TestJejak`
Lalu: jalankan `python server.py`, buka `http://127.0.0.1:8000`, proses `BALLOON`, pastikan ciphertext `CFNVNPDX`.
Expected: PASS dan web menampilkan hasil benar

- [ ] **Step 5: Commit**

```bash
git add jejak.py server.py web && git commit -m "feat: web SecureText dengan visualisasi langkah"
```

---

### Task 9: Tangkapan layar untuk laporan

**Files:**
- Create: `dok/lampiran/*.png`, skrip pembantu `dok/tangkapan.py` (atau `dok/lampiran.html` + perintah Chrome)

**Interfaces:**
- Consumes: `uji.py` (keluaran CLI), `web/` (tampilan).
- Produces: PNG untuk Bab IV: (a) tampilan web, (b) keluaran CLI bergaya terminal, (c) listing kode sumber per berkas.

- [ ] **Step 1: Siapkan halaman HTML pembantu**

Buat `dok/lampiran.html` yang merender, sesuai pilihan argumen: (a) keluaran `python uji.py`, (b) isi berkas kode, dalam gaya terminal/editor monospace.

- [ ] **Step 2: Tangkap PNG dengan Chrome headless**

```bash
"C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new --disable-gpu --window-size=1280,900 --screenshot="dok/lampiran/uji.png" "file:///<path>/dok/lampiran.html?jenis=uji"
```

Ulangi untuk: kode sumber tiap berkas inti, dan tampilan web (jalankan `server.py`, buka lewat Chrome headless ke `http://127.0.0.1:8000`).

- [ ] **Step 3: Verifikasi hasil**

Run: buka folder `dok/lampiran/`
Expected: ada beberapa file `.png` berisi gambar yang terbaca (bukan kosong).

- [ ] **Step 4: Commit**

```bash
git add dok && git commit -m "chore: tangkapan layar laporan"
```

---

### Task 10: Generator laporan `buat_laporan.py`

**Files:**
- Create: `buat_laporan.py`
- Test: `tes.py`
- Produces: `Laporan Tugas Besar Kriptografi - SecureText.docx`

**Interfaces:**
- Consumes: `uji.jalankan()` (nilai hasil), `dok/lampiran/*.png`.
- Produces: `buat_laporan.py` yang menulis DOCX sesuai Spec §11, dengan field TOC Word untuk Daftar Isi.

- [ ] **Step 1: Tulis test yang gagal**

```python
import os, buat_laporan

class TestLaporan(unittest.TestCase):
    def test_dokumen_dibuat(self):
        buat_laporan.buat()          # menulis DOCX
        self.assertTrue(os.path.exists(buat_laporan.OUT))
        self.assertGreater(os.path.getsize(buat_laporan.OUT), 20000)
```

- [ ] **Step 2: Jalankan, pastikan gagal**

Run: `python -m unittest -v tes.TestLaporan`
Expected: FAIL

- [ ] **Step 3: Implementasi `buat_laporan.py`**

python-docx: gaya Times New Roman, margin 3 cm. Bagian: Cover (placeholder `NIM1 … NIM5`), Daftar Isi (field TOC), Bab I Pendahuluan, Bab II Landasan Teori **dan Tinjauan Pustaka**, Bab III Metodologi, Bab IV Hasil (memuat PNG dari Task 9 + tabel hasil `uji.jalankan()`), Bab V Kesimpulan & Saran, Daftar Pustaka, Lampiran (kode sumber). Fungsi `buat()` menulis ke `OUT`.

- [ ] **Step 4: Jalankan, pastikan lulus**

Run: `python -m unittest -v tes.TestLaporan` lalu `python buat_laporan.py`
Expected: PASS dan DOCX terbentuk

- [ ] **Step 5: Commit**

```bash
git add buat_laporan.py tes.py "Laporan Tugas Besar Kriptografi - SecureText.docx"
git commit -m "feat: generator laporan DOCX SecureText"
```

---

### Task 11: `README.md` + verifikasi akhir

**Files:**
- Create: `README.md`
- Delete: sisa berkas proyek lama yang belum terhapus

**Interfaces:**
- Produces: petunjuk menjalankan; repositori bersih.

- [ ] **Step 1: Tulis `README.md`**

Isi: judul SecureText, cara jalan (`python main.py`, `python uji.py`, `python server.py`, `python buat_laporan.py`), ringkas algoritma (matriks 6×6, filler dinamis, metadata), daftar berkas.

- [ ] **Step 2: Verifikasi menyeluruh dari kondisi bersih**

Run: `python -m unittest -v tes` lalu `python uji.py` lalu `python buat_laporan.py`
Expected: semua lulus; DOCX tergenerate ulang.

- [ ] **Step 3: Pastikan tidak ada sisa berkas lama**

Run: `git status --short`
Expected: hanya berkas baru proyek SecureText (plus `materi/` yang tak dilacak).

- [ ] **Step 4: Commit**

```bash
git add -A && git commit -m "docs: README SecureText dan pembersihan akhir"
```
