# Animasi serangan pada kartu tengah

Tanggal: 2026-12-13
Status: disetujui

## Tujuan

Tombol "Simulasi Serangan" berhenti membuka modal dan mulai **menukar isi kartu
tengah** (`#proses`). Saat aktif, kunci + matriks 6x6 + kotak hasil + catatan
kuning diganti animasi empat langkah yang memperlihatkan bagaimana Eve berhasil.
Klik tombol yang sama mengembalikan kartu ke keadaan semula.

Alasan: pemberi tugas meminta gambaran konkret serangan. Animasi ini alat ajar
untuk pemilik proyek sekaligus bahan demo saat presentasi.

## Batasan

- Web tetap statis: HTML, CSS, JS. Tanpa Python saat runtime.
- Animasi tidak boleh memakai matriks seolah Eve mendekripsi. Eve tidak punya
  kunci; yang dia punya hanya cipherteks dan metadata.
- Modal lama dipertahankan: Gambar 4.13 di laporan menangkapnya, dan tab
  "Serangan Gagal" (brute force 36!) ada di sana.
- Seluruh teks antarmuka berbahasa Indonesia.

## Pendekatan yang ditimbang

- **A. Saklar kelas pada kartu yang ada.** Anak baru `#kartu-serangan` di dalam
  `#proses`; kelas `mode-serangan` menyembunyikan anak lain lewat satu aturan CSS.
  Dipilih: diff terkecil, tata letak HP kiri/kanan tidak tersentuh, tombol yang
  sama jadi saklar dua arah.
- **B. Halaman atau modal terpisah.** Menutupi kedua HP sehingga hubungan dengan
  pesan asli hilang; juga menduplikasi modal yang sudah ada.
- **C. Matriks ikut beranimasi.** Terlihat hebat, tetapi menyesatkan: penonton
  menyimpulkan Eve bisa mendekripsi tanpa kunci.

## Rancangan

### Saklar

`#proses` mendapat satu anak terakhir `#kartu-serangan` dengan atribut `hidden`.
Aturan CSS:

```css
.proses.mode-serangan > :not(#kartu-serangan){display:none}
```

Tombol `#buka-serangan` memanggil `toggleSerangan()`:

- nonaktif: tambah kelas, lepas `hidden`, ganti label tombol menjadi
  "Kembali ke Matriks", jalankan animasi.
- aktif: lepas kelas, pasang `hidden`, kembalikan label "Simulasi Serangan",
  hentikan timer animasi.

`bukaSerangan()` yang lama tetap ada dan membuka modal; dipanggil dari tautan
"Ubah metadata sendiri" di dalam panel animasi. `?serangan=1` tetap membuka
modal (dipakai `dok/tangkapan.py`).

### Isi panel

Empat langkah, satu per satu, memakai pesan terakhir dari `api.pesan()`; bila
belum ada pesan, pakai `Kripto.SecureText(kunci).enkripsi("Halo, Dunia!")`
seperti `bukaSerangan()` sekarang.

1. **Eve menyadap** — cipherteks dan JSON metadata tampil; keterangan "dua
   barang ini, tanpa kunci".
2. **Struktur bocor** — metadata disorot, kerangka hasil `Kripto.kerangka()`
   diketik karakter demi karakter; keterangan "tanpa kunci pun pola terbaca".
3. **Metadata diubah** — baris `[4, " "]` berkedip lalu berubah menjadi
   `[4, "-"]`; keterangan "cipherteks tidak disentuh".
4. **Bob membuka** — bubble hijau berisi plainteks hasil
   `Kripto.SecureText(kunci).dekripsi(cipherteks, metadataUbah)`; keterangan
   "Bob memakai kunci asli, hasilnya sudah diubah Eve".

Langkah 3 mengubah entri `buang` **terakhir**: spasi menjadi `-`, `!` menjadi
`?`, `,` menjadi `.`, karakter lain menjadi `?`. Bila `buang` kosong, langkah 3
dilewati dan animasi menjadi tiga langkah. Metadata masukan tidak boleh diubah
di tempat (deep copy) agar riwayat chat tidak rusak.

Setelah langkah 4 animasi berhenti (tidak berulang). Dua tombol: "Putar ulang"
dan "Ubah metadata sendiri" (membuka modal lama).

### Aksesibilitas

- `prefers-reduced-motion: reduce` menampilkan keempat langkah sekaligus tanpa
  animasi.
- Panel memakai `aria-live="polite"`; tombol tetap `<button>` sehingga bisa
  dicapai keyboard.
- Timer animasi dibersihkan saat saklar dimatikan atau panel ditutup.

### Detail teknis

- `app.js`: `let animasiSerangan = null` menyimpan id timer; fungsi
  `toggleSerangan()`, `jalankanAnimasiSerangan(cipherteks, metadata)`,
  `hentikanAnimasiSerangan()`.
- Semua data diturunkan dari `Kripto` yang sudah ada. Tidak ada algoritma baru.
- `style.css`: aturan saklar, tata letak panel, dan keyframe sorot/kedip.

## Di luar cakupan

- Mengganti Gambar 4.13 atau regenerasi DOCX.
- Mengubah `dok/tangkapan.py`.
- Menghapus modal lama.

## Yang diserahkan ke pelaksana

- Susunan visual panel (jarak, ukuran huruf, warna) mengikuti variabel CSS yang
  sudah ada di `style.css`.
- Durasi tiap langkah; usulan 1,2 detik per langkah.