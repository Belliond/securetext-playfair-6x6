# Simulasi Serangan SecureText — Desain

Tanggal: 2026-12-12
Status: menunggu persetujuan sebelum implementasi

## Maksud

Memenuhi permintaan dosen: tunjukkan **serangan yang BERHASIL** dan **serangan yang GAGAL**
terhadap SecureText. Dosen tidak menyebut lokasi; spesifikasi mewajibkan bagian
"Pengujian", jadi simulasi ini ditempatkan sebagai pengujian keamanan
(Bab III §3.5 dan Bab IV) sekaligus dapat didemokan lewat program.

## Non-tujuan

- Tidak menyuntik pesan palsu ke HP Bob (tidak mengubah state chat/endpoint).
- Tidak menjalankan brute force 36! sungguhan; hanya percobaan terbatas + estimasi.
- Tidak mengubah algoritma inti (`securetext.py`, `kripto.js`).

## Dua mode

### Mode 1 — Serangan BERHASIL
- **Pasif (kebocoran informasi):** Eve membaca metadata (`buang`, `kecil`) tanpa kunci
  → mendapat kerangka plainteks.
  Vektor: `Halo, Dunia!` → ct `SHNPFXJODS`, meta
  `{"v":1,"sisip":[9],"buang":[[4,","],[5," "],[11,"!"]],"kecil":[1,2,3,5,6,7,8]}`
  → kerangka `Xxxx, Xxxxx!` (`X` = posisi kapital, `x` = posisi kecil; huruf asli
  tetap rahasia).
- **Aktif (manipulasi metadata):** Eve mengubah metadata → plaintext Bob berubah tanpa error.
  - `buang` `!`→`?` → `Halo, Dunia?`
  - hapus `sisip` → `Halo, Dunia!X`
  - tambah `[12,"0"]` pada `Transfer 500` → `Transfer 5000`

### Mode 2 — Serangan GAGAL
- **Brute force kunci:** ruang kunci 36! ≈ 3,72×10^41; pada 10^9 kunci/detik perlu
  ≈1,18×10^25 tahun (jauh melampaui usia alam semesta) → gagal secara komputasi.
- **Ciphertext-only tanpa kunci:** kunci salah `SALAH` → `Clmo, Jugqs!` (sampah, bukan plainteks).

## Artefak

1. `serangan.py` — CLI, mencetak Mode 1 & Mode 2 dengan vektor di atas.
2. Web: tombol "Simulasi Serangan" di topbar → modal dengan dua tab
   **Berhasil** dan **Gagal**. Berjalan di mode mandiri (`kripto.js`).
   - Berhasil: tampilkan cipherteks + metadata pesan terakhir; hitung kerangka;
     textarea metadata yang bisa diedit → tombol *Terapkan* menampilkan plaintext hasil tamper.
   - Gagal: tombol *Hitung* → tampilkan estimasi 36! + waktu; plus demo kunci salah.
3. `buat_laporan.py`:
   - §3.5 Rancangan Pengujian: tambah rencana uji serangan.
   - §4.6 baru "Pengujian Simulasi Serangan": 4.6.1 Berhasil, 4.6.2 Gagal.
   - Pembahasan geser 4.6 → 4.7; Bab V Saran: metadata butuh MAC/proteksi integritas.
   - Screenshot: keluaran CLI + modal web.
4. `dok/tangkapan.py`: tambah `serangan.py` ke daftar screenshot kode + 2 tangkapan baru.
5. `README.md`: perintah `python serangan.py` + catatan Mode Serangan.

## Keputusan

- Hasil tamper tampil di modal, bukan di HP Bob.
- Brute force dilaporkan lewat estimasi ruang kunci (bukan loop yang tak bisa
  memverifikasi keberhasilan).
- Dua mode dipisah jelas (Berhasil / Gagal) di CLI, web, dan laporan.