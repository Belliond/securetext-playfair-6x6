# Rancangan: SecureText — Modified Playfair Cipher 6×6

Tanggal: 2026-12-11
Status: menunggu persetujuan

## 1. Maksud dan alasan

Tugas Besar Kriptografi (ITERA) meminta program + laporan yang
mengimplementasikan modifikasi algoritma kriptografi. Folder ini sekarang
berisi proyek lama (PlayChain: Playfair 5×5 + chaining) yang **diganti
seluruhnya**.

Arah baru diambil dari `dokumentasi_diskusi_modified_playfair_6x6.md`:
Playfair Cipher **6×6** dengan dukungan karakter **alfanumerik (A–Z + 0–9)**
dan **filler dinamis**, plus **metadata** agar plaintext dapat dipulihkan
tepat. Nama sistem: **SecureText**.

Yang dinilai: program yang berjalan + laporan yang sesuai Spesifikasi Tugas
Besar 2026.

## 2. Tujuan

- Program Python yang mengimplementasikan Modified Playfair 6×6 alfanumerik.
- Sistem web **SecureText** yang menerapkan algoritma itu dan memvisualkan
  prosesnya, mengambil daftar fitur dari md §6.
- Laporan DOCX digenerate ulang dengan struktur sesuai Spesifikasi.

## 3. Non-tujuan

- Bukan pengaman data nyata (cipher klasik, untuk pembelajaran).
- Tanpa GUI desktop, tanpa database/SQLite, tanpa fitur riwayat.
- Tidak mempertahankan kode PlayChain lama.
- Tidak mengekspor PDF dan tidak mengemas zip/rar — keluaran cukup DOCX.

## 4. Anti-tujuan (gagal walau "jalan")

- Ciphertext yang tidak bisa di-dekripsi balik ke plaintext asli.
- Matriks berisi karakter duplikat atau kurang dari 36 karakter unik.
- Metadata hilang sehingga filler tidak bisa dibedakan dari huruf asli.

## 5. Batasan

- Bahasa: **Python 3.9+**, pustaka standar saja untuk program inti & web
  (`http.server`). Satu-satunya dependensi pihak ketiga: `python-docx`, dan
  hanya untuk generator laporan.
- Lingkungan: Windows, `python` tersedia, Chrome tersedia untuk screenshot.
- Alfabet: 26 huruf + 10 angka = 36 sel. **Tidak ada ruang** untuk spasi,
  tanda baca, atau huruf di luar A–Z/0–9 di dalam matriks.

## 6. Pendekatan yang dipertimbangkan

| Pendekatan | Hasil |
|---|---|
| C++ console + web JS terpisah | Ditolak. Algoritma jadi dua salinan; tidak ada kebutuhan kinerja |
| C++ + server HTTP buatan sendiri | Ditolak. Server HTTP manual pakai winsock = banyak kode berisiko untuk cipher 36 karakter |
| **Python semua** (dipilih) | Inti + CLI + backend web + uji + generator laporan, memakai ulang kerangka yang sudah terbukti di proyek lama |

Keputusan bahasa = milik pengguna (memilih Python). Sisa keputusan teknis di
bawah ini = putusan perancang, boleh dikoreksi.

## 7. Algoritma inti

### 7.1 Himpunan karakter dan matriks 6×6

- `SET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"` (36 karakter, unik).
- Kata kunci dinormalisasi: uppercase, hanya `[A-Z0-9]`, duplikat dibuang
  (urutan kemunculan pertama dipertahankan).
- Matriks 6×6 diisi: karakter unik kata kunci dulu, lalu sisa `SET` yang
  belum terpakai, urut huruf lalu angka (baris per baris).
- Acuan keluaran: md §3.1, kata kunci `KRIPTOGRAFI` menghasilkan
  `KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789` (dibaca baris per baris).
- Invarian: tepat 36 karakter, semuanya unik.

### 7.2 Normalisasi dan pemulihan format

- `normalisasi(teks)`: uppercase, buang semua selain `[A-Z0-9]` → "teks inti".
- Agar round-trip **persis**, metadata menyimpan info format asli:
  - `buang`: daftar `[posisi_di_teks_asli, karakter]` untuk karakter yang dibuang.
  - `kecil`: daftar indeks (dalam teks inti) yang aslinya huruf kecil.
- Pemulihan: susun ulang teks sepanjang `len(teks inti)+len(buang)` dengan
  menaruh karakter tersisa pada posisinya, lalu kembalikan huruf kecil.

### 7.3 Penyiapan pasangan dan filler dinamis

- Dari teks inti, bentuk pasangan dua karakter.
- Jika kedua karakter pasangan **sama** → sisipkan filler di antaranya.
- Jika jumlah karakter **ganjil** → tambahkan filler di akhir.
- Filler dipilih dari `['X', 'Q', 'Z']`: yang pertama **tidak sama** dengan
  mitra pasangannya (untuk padding: `X`, kecuali karakter terakhir `X` → `Q`,
  dan seterusnya). Isi filler tidak memengaruhi pemulihan karena posisinya
  dicatat di metadata.
- Contoh acuan: `BALLOON` → pasangan `BA LX LO ON` (md §3.2).

### 7.4 Aturan enkripsi/dekripsi (sama seperti Playfair, indeks 0–5)

1. Satu baris → geser 1 ke kanan (siklik).
2. Satu kolom → geser 1 ke bawah (siklik).
3. Beda baris & kolom → tukar sudut persegi panjang.
Dekripsi membalik arah (kiri/atas) untuk aturan 1 dan 2; aturan 3 sama.

### 7.5 Metadata

Dikirim bersama ciphertext, berupa JSON kompak (nama kunci pendek):

```json
{"v":1,"sisip":[3,8],"buang":[[5," "],[10,"!"]],"kecil":[0,2]}
```

- `sisip`: indeks, di dalam teks inti yang sudah dipad, tempat filler buatan
  disisipkan. Dipakai saat dekripsi untuk membuang filler dengan tepat.
- `buang`, `kecil`: lihat §7.2.
- `v`: versi format.

### 7.6 Alur

Enkripsi: teks → normalisasi → bentuk pasangan + sisip filler (catat `sisip`)
→ aturan Playfair tiap pasangan → ciphertext + metadata.
Dekripsi: ciphertext → aturan Playfair dibalik → pasangan plaintext → buang
filler sesuai `sisip` → teks inti → pulihkan format sesuai `buang`/`kecil` →
plaintext asli.

## 8. Sistem web SecureText

Ambil fitur dari md §6, minus riwayat (putusan perancang; md menyebutnya
opsional). Yang dibangun:

| Fitur | Wujud |
|---|---|
| Input Key | Kolom kata kunci |
| Generate Matrix | Tampilan matriks 6×6 (huruf/angka), menyorot sel |
| Enkripsi / Dekripsi | Sakelar mode |
| Pairing | Strip pasangan (sebelum/sesudah) |
| Filler Dinamis | Penanda filler pada pasangan |
| Visualisasi Proses | Langkah demi langkah per pasangan (offset tidak ada; yang divisualkan: pergeseran aturan baris/kolom/tukar sudut + penyisipan filler) |
| Validasi Input | Pesan galat jelas untuk karakter tak didukung, teks/kunci kosong, ciphertext ganjil |
| Metadata | Enkripsi: panel tampil + tombol salin. Dekripsi: kolom **tempel metadata** (wajib), di samping kolom ciphertext |

- Backend: `server.py` (stdlib `http.server`) menyajikan `web/` dan
  `POST /api/proses` → hitung di Python, kembalikan matriks, hasil normalisasi,
  pasangan, metadata, ciphertext/plaintext, dan `langkah[]` (daftar frame).
- Web **tidak menghitung** apa pun; hanya memutar frame (pola sama seperti
  proyek lama). Ini menjaga tampilan web identik dengan program inti.
- Pengaman kebenaran: `jejak.py` mem-`assert` bahwa rangkaian frame
  menghasilkan ciphertext/plaintext yang sama dengan `securetext.py`.
- Mode dekripsi menerima **ciphertext dan metadata** (dua kolom) karena
  pemulihan filler dan format bergantung pada metadata.

## 9. Berkas

Dibuat/diganti:

| Berkas | Isi |
|---|---|
| `securetext.py` | Inti: matriks, normalisasi, pasangan, filler, enkripsi/dekripsi, metadata |
| `jejak.py` | Merekam langkah demi langkah untuk animasi web |
| `server.py` | Server web + `POST /api/proses` |
| `web/index.html`, `web/style.css`, `web/app.js` | Antarmuka SecureText |
| `main.py` | CLI: enkripsi/dekripsi teks & berkas, tampil matriks, jalankan uji |
| `uji.py` | Pengujian (lihat §10) |
| `buat_laporan.py` | Generator laporan DOCX |
| `README.md` | Petunjuk jalan + penjelasan singkat |
| `dok/lampiran/*.png` | Tangkapan layar untuk laporan |

Dihapus: berkas PlayChain lama (`playfair.py`, `jejak.py`, `server.py`,
`uji.py`, `main.py`, `web/*`, `buat_laporan.py` versi lama, DOCX lama),
`_halaman.json`, `_hitung_halaman.ps1`.

Dipertahankan: `materi/`, `Spesifikasi Tugas Besar Kriptografi 2026.pdf`,
`dokumentasi_diskusi_modified_playfair_6x6.md`.

## 10. Pengujian (`uji.py`)

Kasus dari md §13, ditambah beberapa:

1. Round-trip teks huruf biasa.
2. Round-trip teks mengandung angka.
3. Dua karakter sama berurutan → filler disisipkan benar.
4. Panjang ganjil → padding benar.
5. Plaintext mengandung `X`/`Q`/`Z` asli → tidak terhapus saat dekripsi.
6. Kata kunci berulang → matriks tetap 36 karakter unik.
7. Kata kunci/teks kosong → validasi menolak.
8. Dekripsi dengan kunci berbeda → hasil != plaintext asli.
9. Round-trip **persis** termasuk spasi, tanda baca, dan huruf kecil.
10. Kekebalan matriks: `set(matriks) == set(SET)` dan panjang 36 untuk banyak kata kunci acak.

Semua uji harus lulus; keluaran ringkas dipakai sebagai bahan Bab IV.

## 11. Laporan

Digenerate ulang oleh `buat_laporan.py` (python-docx) dengan struktur sesuai
Spesifikasi 2026:

- Cover
- Daftar Isi
- Bab I Pendahuluan (latar belakang, rumusan, tujuan, batasan)
- Bab II Landasan Teori **dan Tinjauan Pustaka** (wajib memuat ringkasan
  penelitian sebelumnya dari artikel jurnal)
- Bab III Metodologi Penelitian (analisis masalah, rancangan algoritma,
  rancangan program, rancangan pengujian)
- Bab IV Hasil dan Pembahasan (lingkungan, penjelasan program + **screenshot**,
  semua hasil pengujian)
- Bab V Kesimpulan dan Saran
- Daftar Pustaka
- Lampiran (kode sumber)

Sampul diisi **placeholder** (nama/NIM `NIM1 … NIM5`) sampai data kelompok
tersedia. Keluaran hanya **DOCX** (tanpa ekspor PDF atau arsip zip/rar).

Nomor halaman Daftar Isi memakai **field TOC Word** (diperbarui saat dokumen
dibuka), mengganti lintasan-2 PowerShell yang lama.

Cakupan penuh dikerjakan (putusan pengguna: opsi 1a), dengan urutan agar yang
paling dinilai selesai lebih dulu bila waktu mendesak: inti + uji → laporan →
web → screenshot.

## 12. Yang diserahkan ke pelaksana

- Skema JSON persis untuk `POST /api/proses`.
- Tata letak halaman web dan gaya visual.
- Isi naratif laporan (teks Bab I–V) dan daftar pustaka.

Tangkapan layar sudah diputuskan: semua gambar di laporan = **PNG nyata**
lewat Chrome headless — (a) tampilan web, (b) halaman HTML bergaya terminal
untuk keluaran CLI, (c) listing kode sumber per berkas.

## 13. Risiko yang diketahui

- **Kebaruan tipis.** Matriks 6×6 alfanumerik adalah varian Playfair yang
  sudah umum; kebaruan sebenarnya terletak pada filler+metadata pemulihan,
  bukan pada kekuatan kriptografis. Sesuai md; dicatat sebagai batasan di
  laporan.
- **Metadata tanpa integritas.** Metadata bisa diubah pihak lain dan
  membocorkan struktur plaintext (posisi huruf kembar, panjang). Ditulis di
  bagian Keterbatasan laporan.
