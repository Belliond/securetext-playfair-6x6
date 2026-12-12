# Simulasi Serangan SecureText Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Menambahkan dua mode simulasi serangan (Berhasil dan Gagal) ke CLI, web, dan laporan SecureText.

**Architecture:** Logika serangan pasif memakai satu fungsi murni `kerangka(cipherteks, metadata)` yang dipakai ulang oleh Python (`serangan.py`) dan JavaScript (`web/kripto.js`). Serangan aktif hanya memanggil dekripsi dengan metadata yang diubah. Serangan gagal ditampilkan sebagai estimasi ruang kunci dan demo kunci salah. Web menambah satu modal yang memakai fungsi murni tersebut, tanpa mengubah alur chat.

**Tech Stack:** Python 3 (pustaka standar), unittest, HTML/CSS/JavaScript, Node.js untuk uji port JS, python-docx, Chrome headless untuk tangkapan layar.

**Spec:** `docs/superpowers/specs/2026-12-12-simulasi-serangan-design.md`

## Global Constraints

- Bahasa kode, komentar, dan UI: Indonesia.
- Jangan mengubah algoritma inti `securetext.py`, `jejak.py`, atau logika kripto `web/kripto.js`; hanya menambah fungsi bantu.
- Nilai vektor tetap: kunci `KRIPTOGRAFI`; `Halo, Dunia!` → `SHNPFXJODS`, metadata `{"v":1,"sisip":[9],"buang":[[4,","],[5," "],[11,"!"]],"kecil":[1,2,3,5,6,7,8]}`.
- `Transfer 500` → cipherteks `OIDHUAHK6Z3U`, metadata `{"v":1,"sisip":[11],"buang":[[8," "]],"kecil":[1,2,3,4,5,6,7]}`; menambah `[12,"0"]` ke `buang` → `Transfer 5000`.
- Kerangka memakai placeholder: `X` = posisi kapital, `x` = posisi kecil, tanda baca/spasi dipertahankan.
- Web harus tetap berjalan di mode mandiri (GitHub Pages) tanpa backend.
- DOCX harus ditutup di Word sebelum `python buat_laporan.py` dijalankan.

## Review Focus

- Belum ada pesan di chat saat modal dibuka → pakai vektor demo, jangan crash.
- Metadata di textarea bukan JSON valid saat *Terapkan* → tampilkan galat, jangan crash.
- Cipherteks/metadata menghasilkan panjang tak konsisten saat dekripsi → tampilkan galat.
- Pesan tanpa `buang` dan `kecil` (mis. `HELLO`) → kerangka tetap benar (`XXXXX`).
- Halaman dibuka sebagai berkas statis tanpa server → modal tetap jalan (pakai `toko`).

---

### Task 1: Fungsi murni `kerangka` di port JavaScript

**Files:**
- Modify: `web/kripto.js` (tambahkan fungsi sebelum `return {` di baris ~362, dan ekspor di objek `return`)
- Test: `dok/uji_kripto_js.mjs`

**Interfaces:**
- Consumes: tidak ada.
- Produces: `Kripto.kerangka(cipherteks: string, metadata: {sisip:number[], buang:[number,string][], kecil:number[]}) -> string`

- [ ] **Step 1: Tulis uji yang gagal**

Tambahkan setelah baris `samakan(st.dekripsi(ct, meta), "Halo, Dunia!", "round-trip Halo, Dunia!");` di `dok/uji_kripto_js.mjs`:

```js
samakan(K.kerangka("SHNPFXJODS", meta), "Xxxx, Xxxxx!", "kerangka Halo, Dunia!");
const [ctH, metaH] = st.enkripsi("HELLO");
samakan(K.kerangka(ctH, metaH), "XXXXX", "kerangka tanpa buang/kecil");
```

- [ ] **Step 2: Jalankan uji untuk memastikan gagal**

Run: `node dok/uji_kripto_js.mjs`
Expected: `GAGAL kerangka ...` karena `K.kerangka` belum ada (`TypeError`).

- [ ] **Step 3: Implementasikan `kerangka`**

Tambahkan di `web/kripto.js` sebelum `return {`:

```js
function kerangka(cipherteks, metadata) {
  const buang = new Map((metadata.buang || []).map(([p, c]) => [p, c]));
  const kecil = new Set(metadata.kecil || []);
  const intiLen = cipherteks.length - (metadata.sisip || []).length;
  const total = intiLen + buang.size;
  let out = "", core = 0;
  for (let i = 0; i < total; i++) {
    if (buang.has(i)) out += buang.get(i);
    else { out += kecil.has(core) ? "x" : "X"; core++; }
  }
  return out;
}
```

Tambahkan `kerangka` ke objek `return` (baris ~363).

- [ ] **Step 4: Jalankan uji untuk memastikan lulus**

Run: `node dok/uji_kripto_js.mjs`
Expected: `SEMUA UJI JS LULUS`.

- [ ] **Step 5: Commit**

```bash
git add web/kripto.js dok/uji_kripto_js.mjs
git commit -m "feat(web): fungsi kerangka untuk simulasi serangan pasif"
```

---

### Task 2: `serangan.py` (CLI dua mode) + uji unit

**Files:**
- Create: `serangan.py`
- Test: `tes.py` (kelas `TestSerangan` baru)

**Interfaces:**
- Consumes: `securetext.SecureText`, `securetext.metadata_ke_teks`.
- Produces:
  - `kerangka(cipherteks: str, metadata: dict) -> str`
  - `serangan_berhasil(kunci: str = "KRIPTOGRAFI") -> dict`
  - `estimasi_bruteforce(laju: int = 10**9) -> dict` (kunci: `ruang`, `laju`, `tahun`)
  - `serangan_gagal(kunci: str = "KRIPTOGRAFI") -> dict` (kunci: `ruang`, `tahun`, `kunci_salah`, `hasil_salah`)
  - `main() -> None`

- [ ] **Step 1: Tulis uji yang gagal**

Tambahkan di `tes.py` (di akhir, sebelum blok `if __name__` bila ada):

```python
class TestSerangan(unittest.TestCase):
    def test_kerangka_bocor(self):
        import serangan
        ct, meta = SecureText(KUNCI).enkripsi("Halo, Dunia!")
        self.assertEqual(serangan.kerangka(ct, meta), "Xxxx, Xxxxx!")

    def test_kerangka_tanpa_buang(self):
        import serangan
        ct, meta = SecureText(KUNCI).enkripsi("HELLO")
        self.assertEqual(serangan.kerangka(ct, meta), "XXXXX")

    def test_serangan_aktif(self):
        import serangan
        h = serangan.serangan_berhasil(KUNCI)
        self.assertEqual(h["tamper_buang"], "Halo, Dunia?")
        self.assertEqual(h["tamper_sisip"], "Halo, Dunia!X")
        self.assertEqual(h["transfer_tamper"], "Transfer 5000")

    def test_bruteforce_mustahil(self):
        import serangan
        import math
        self.assertEqual(serangan.estimasi_bruteforce()["ruang"], math.factorial(36))
        self.assertGreater(serangan.estimasi_bruteforce()["tahun"], 1e20)

    def test_ciphertext_only_gagal(self):
        import serangan
        g = serangan.serangan_gagal(KUNCI)
        self.assertNotEqual(g["hasil_salah"], "Halo, Dunia!")
```

- [ ] **Step 2: Jalankan uji untuk memastikan gagal**

Run: `python -m unittest tes.TestSerangan -v`
Expected: FAIL `ModuleNotFoundError: No module named 'serangan'`.

- [ ] **Step 3: Implementasikan `serangan.py`**

Isi fungsi mengikuti kontrak di atas. `kerangka` memakai logika yang sama persis dengan Task 1 (versi Python). `serangan_berhasil` mengembalikan minimal kunci: `pesan`, `cipherteks`, `metadata_teks`, `kerangka`, `tamper_buang`, `tamper_sisip`, `transfer_awal`, `transfer_ct`, `transfer_tamper`. `serangan_gagal` mendekripsi cipherteks `Y` dengan `SecureText("SALAH")`.

`main()` mencetak dua bagian dengan judul `-- MODE 1: SERANGAN BERHASIL --` dan `-- MODE 2: SERANGAN GAGAL --`, memuat baris keluaran di bawah (nilai persis dari fungsi, bukan diketik ulang).

- [ ] **Step 4: Jalankan uji untuk memastikan lulus**

Run: `python -m unittest tes.TestSerangan -v`
Expected: 5 tes PASS.

- [ ] **Step 5: Cek keluaran CLI**

Run: `python serangan.py`
Expected: menampilkan `Xxxx, Xxxxx!`, `Halo, Dunia?`, `Halo, Dunia!X`, `Transfer 5000`, dan bagian gagal dengan `3.72e+41` serta `Clmo, Jugqs!`.

- [ ] **Step 6: Commit**

```bash
git add serangan.py tes.py
git commit -m "feat: serangan.py dua mode (berhasil dan gagal)"
```

---

### Task 3: Modal "Simulasi Serangan" di web

**Files:**
- Modify: `web/index.html` (tombol di `.topbar`, markup modal sebelum `<script src="kripto.js">`)
- Modify: `web/style.css` (gaya modal, tema Neo-Brutalism)
- Modify: `web/app.js` (logika modal)

**Interfaces:**
- Consumes: `Kripto.kerangka` (Task 1), `Kripto.SecureText`, `api.pesan()`.
- Produces: elemen dengan id berikut (dipakai uji/tangkapan layar):
  `buka-serangan`, `modal-serangan`, `tutup-serangan`, `tab-berhasil`, `tab-gagal`,
  `serangan-berhasil`, `serangan-gagal`, `serangan-ct`, `serangan-meta`,
  `serangan-kerangka`, `terapkan-serangan`, `serangan-hasil`,
  `coba-bruteforce`, `bruteforce-hasil`, `serangan-gagal-hasil`.

- [ ] **Step 1: Tambahkan markup**

Di `web/index.html`, di dalam `<header class="topbar">` sebelum `<span class="jendela-kontrol">`:

```html
<button id="buka-serangan" class="tombol-serangan" type="button">Simulasi Serangan</button>
```

Sebelum `<script src="kripto.js"></script>`, tambahkan modal:
- root `#modal-serangan` (`class="modal"`, `hidden`), berisi `.modal-kotak` dengan `role="dialog"`, `aria-modal="true"`, `aria-labelledby="serangan-judul"`.
- judul `#serangan-judul`, tombol tutup `#tutup-serangan`.
- dua tab `#tab-berhasil` / `#tab-gagal` (class `tab`).
- panel `#serangan-berhasil`: `code#serangan-ct`, `code#serangan-kerangka`,
  `textarea#serangan-meta`, `button#terapkan-serangan`, `code#serangan-hasil`.
- panel `#serangan-gagal`: `button#coba-bruteforce`, `p#bruteforce-hasil`,
  `code#serangan-gagal-hasil`.

- [ ] **Step 2: Tambahkan gaya**

Di akhir `web/style.css`, tambahkan gaya memakai variabel tema (`--tinta`, `--kuning`, `--kartu`, `--bayang`, `--mono`). Modal: lapisan gelap `position:fixed;inset:0`, kotak putih bergaris tebal + bayangan keras, `max-width` nyaman, gulir di dalam. Tab aktif diberi latar `--kuning`. Textarea metadata memakai `font-family:var(--mono)`.

- [ ] **Step 3: Implementasikan logika di `web/app.js`**

Tambahkan state `let sasaranSerangan = null;` dan fungsi:
- `async function bukaSerangan()`: ambil `await api.pesan()`; bila ada, pakai pesan terakhir; bila kosong, hitung vektor demo `Kripto.SecureText(kunci).enkripsi("Halo, Dunia!")`. Simpan ke `sasaranSerangan`; isi `#serangan-ct`, `#serangan-meta` (JSON rapi 2 spasi), `#serangan-kerangka` (`Kripto.kerangka(...)`), reset `#serangan-hasil` ke `—`; tampilkan modal; pasang tab Berhasil.
- `function tutupSerangan()`: sembunyikan modal.
- `function pasangTab(nama)`: toggle `hidden` panel dan kelas `aktif` tab.
- `function terapkanSerangan()`: `JSON.parse` isi textarea lalu `Kripto.SecureText(kunci).dekripsi(sasaranSerangan.cipherteks, meta)`; tampilkan hasil; `catch` → `#serangan-hasil` berisi `GALAT: <pesan>`.
- `function hitungSeranganGagal()`: hitung `ruang = 36!` dan `tahun = ruang / 1e9 / (365.25*24*3600)`; isi `#bruteforce-hasil` dengan `Ruang kunci 36! ≈ <exponential>; pada 10^9 kunci/detik ≈ <exponential> tahun → GAGAL`. Lalu dekripsi `sasaranSerangan.cipherteks` dengan `SecureText("SALAH")` → isi `#serangan-gagal-hasil`.
- Daftarkan listener: `#buka-serangan`, `#tutup-serangan`, tab, `#terapkan-serangan`, `#coba-bruteforce`. Klik latar modal menutup.
- Di akhir IIFE inisialisasi, setelah `await muatPesan();`: `if (new URLSearchParams(location.search).get("serangan")) await bukaSerangan();` (dipakai tangkapan layar).

- [ ] **Step 4: Verifikasi di browser**

Run: `python server.py` lalu buka `http://127.0.0.1:8000/`
Expected: tombol *Simulasi Serangan* membuka modal; tab Berhasil menampilkan kerangka `Xxxx, Xxxxx!`; ubah `"!"`→`"?"` di textarea dan *Terapkan* → `Halo, Dunia?`; tab Gagal → `3.72e+41` dan `Clmo, Jugqs!`.

- [ ] **Step 5: Pastikan uji JS tetap lulus**

Run: `node dok/uji_kripto_js.mjs`
Expected: `SEMUA UJI JS LULUS`.

- [ ] **Step 6: Commit**

```bash
git add web/index.html web/style.css web/app.js
git commit -m "feat(web): modal simulasi serangan dua mode"
```

---

### Task 4: Tangkapan layar untuk laporan

**Files:**
- Modify: `dok/tangkapan.py`
- Output: `dok/lampiran/serangan.png`, `dok/lampiran/serangan_web.png`, `dok/lampiran/kode_serangan_py.png`

**Interfaces:**
- Consumes: `serangan.py`, `web/?serangan=1` (Task 3).
- Produces: tiga berkas PNG di `dok/lampiran/`.

- [ ] **Step 1: Tambahkan `serangan.py` ke daftar kode**

Ubah `BERKAS_KODE` menjadi menyertakan `"serangan.py"` (setelah `"uji.py"`).

- [ ] **Step 2: Tangkap keluaran CLI**

Tambahkan fungsi `tangkapan_serangan()` yang menjalankan `python serangan.py` (meniru pola `tangkapan_uji`), membungkus `stdout+stderr` dalam `gaya_dasar("Keluaran simulasi serangan (python serangan.py)")`, lalu menangkap ke `KELUARAN / "serangan.png"` dengan ukuran `"1000,900"`.

- [ ] **Step 3: Tangkap modal web**

Di `tangkapan_web()`, setelah `tangkap("http://127.0.0.1:8000/", ...)`, tambahkan `tangkap("http://127.0.0.1:8000/?serangan=1", KELUARAN / "serangan_web.png", "1500,1050")`.

- [ ] **Step 4: Panggil di `main()`**

Panggil `tangkapan_serangan()` sebelum `tangkapan_kode()` (urutan bebas, tetapi sebelum `tangkapan_web()` tidak wajib).

- [ ] **Step 5: Verifikasi**

Run: `python dok/tangkapan.py`
Expected: muncul `-> dok/lampiran/serangan.png`, `serangan_web.png`, `kode_serangan_py.png`.

- [ ] **Step 6: Commit**

```bash
git add dok/tangkapan.py dok/lampiran/serangan.png dok/lampiran/serangan_web.png dok/lampiran/kode_serangan_py.png
git commit -m "docs: tangkapan layar simulasi serangan"
```

---

### Task 5: Integrasi laporan (`buat_laporan.py`)

**Files:**
- Modify: `buat_laporan.py` (`_bab_iii` §3.5, `_bab_iv` §4.6/§4.7, `_lampiran`)

**Interfaces:**
- Consumes: `serangan.png`, `serangan_web.png`, `kode_serangan_py.png` (Task 4).
- Produces: dokumen DOCX dengan bagian serangan.

- [ ] **Step 1: Tambah §3.5**

Setelah paragraf "Kriteria keberhasilan ...", tambahkan satu paragraf yang menyatakan pengujian keamanan mencoba empat serangan (pasif, aktif, brute force, ciphertext-only) dan sebuah tabel `Tabel 3.4 Rancangan pengujian serangan` dengan kolom `Serangan`, `Jenis`, `Hasil yang diharapkan`:
- Kebocoran metadata / pasif / kerangka plainteks terbaca;
- Manipulasi metadata / aktif / plainteks berubah tanpa galat;
- Brute force kunci / exhaustive / gagal (ruang 36!);
- Ciphertext-only / tanpa kunci / gagal (keluaran sampah).

- [ ] **Step 2: Tambah §4.6 dan geser Pembahasan**

Sebelum `h2("4.6 Pembahasan")`, tambahkan:
- `h2("4.6 Pengujian Simulasi Serangan")` + paragraf pengantar.
- `h3("4.6.1 Serangan Berhasil")`: jelaskan kebocoran metadata (kerangka) dan manipulasi metadata (`Halo, Dunia?`, `Halo, Dunia!X`, `Transfer 5000`); sisipkan `gambar("serangan.png", "Gambar 4.12 Keluaran simulasi serangan (dua mode)")`.
- `h3("4.6.2 Serangan Gagal")`: jelaskan ruang kunci 36! ≈ 3,72×10^41, waktu pada 10^9 kunci/detik, dan ciphertext-only dengan kunci salah → sampah; sisipkan `gambar("serangan_web.png", "Gambar 4.13 Modal simulasi serangan pada antarmuka web")`.
- Ubah `h2("4.6 Pembahasan")` menjadi `h2("4.7 Pembahasan")`.
- Di dalam Pembahasan, tambahkan satu kalimat yang menghubungkan hasil: inti cipher tahan brute force, tetapi metadata tanpa proteksi integritas menjadi celah.

- [ ] **Step 3: Tambah lampiran**

Tambahkan ke `daftar` di `_lampiran`: `("kode_serangan_py.png", "Lampiran 10 Kode sumber serangan.py (simulasi serangan)")`.

- [ ] **Step 4: Verifikasi**

Run: `python buat_laporan.py`
Expected: `Selesai: Laporan Tugas Besar Kriptografi - SecureText.docx (... bita)` tanpa galat.

- [ ] **Step 5: Commit**

```bash
git add buat_laporan.py "Laporan Tugas Besar Kriptografi - SecureText.docx"
git commit -m "docs(laporan): bab pengujian simulasi serangan"
```

---

### Task 6: Dokumentasi (`README.md`)

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Tambah bagian simulasi serangan**

Tambahkan satu bagian pendek yang menyebut:
- perintah `python serangan.py` dan dua mode yang dicetak;
- tombol *Simulasi Serangan* pada web (tab Berhasil dan Gagal);
- catatan bahwa serangan mengeksploitasi metadata yang tidak berproteksi integritas, sedangkan inti cipher tahan brute force.

- [ ] **Step 2: Verifikasi**

Run: `Select-String -Path README.md -Pattern "serangan.py|Simulasi Serangan"`
Expected: dua baris cocok.

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: README simulasi serangan"
```

---

### Task 7: Verifikasi menyeluruh

- [ ] **Step 1: Uji unit Python**

Run: `python -m unittest tes -v`
Expected: seluruh tes PASS (termasuk `TestSerangan`).

- [ ] **Step 2: Uji port JS**

Run: `node dok/uji_kripto_js.mjs`
Expected: `SEMUA UJI JS LULUS`.

- [ ] **Step 3: CLI serangan**

Run: `python serangan.py`
Expected: dua mode tampil dengan nilai yang benar.

- [ ] **Step 4: Regenerasi aset dan laporan**

Run: `python dok/tangkapan.py` lalu `python buat_laporan.py`
Expected: PNG baru ada dan DOCX terbentuk.

- [ ] **Step 5: Commit sisa (bila ada)**

```bash
git add -A
git commit -m "chore: verifikasi simulasi serangan"
```