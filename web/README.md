# Situs Animasi — PlayChain

Situs web untuk mempelajari cara kerja PlayChain langkah demi langkah. Setiap
perhitungan dilakukan oleh Python (`playfair.py`), lalu browser hanya memutar
ulang hasilnya sebagai animasi. Dengan cara ini tampilan di web dijamin sama
persis dengan program dan laporan.

## Menjalankan

```
python server.py
```

Lalu buka <http://127.0.0.1:8000> di peramban.

Tidak perlu memasang apa pun. Server memakai modul `http.server` dari pustaka
standar Python 3.9+.

Hentikan server dengan `Ctrl + C`.

## Isi berkas

| Berkas | Isi |
|---|---|
| `server.py` | Server web dan API. Menyajikan berkas di `web/` dan melayani `/api/jejak`. |
| `jejak.py` | Merekam langkah demi langkah proses enkripsi/dekripsi menjadi daftar frame. |
| `web/index.html` | Struktur halaman. |
| `web/style.css` | Tampilan (tema gelap, aksen amber, huruf monospace). |
| `web/app.js` | Mesin animasi: memutar frame, menyorot sel grid, menggambar garis. |

`jejak.py` **tidak** menulis ulang algoritma. Semua perhitungan memanggil
fungsi dari `playfair.py` (`buat_grid`, `siapkan_bigram`, `offset_chaining`,
`PlayfairStandar.enkripsi_bigram`, dan seterusnya). Di akhir, hasil rangkaian
frame dibandingkan dengan `PlayChain.enkripsi()` / `PlayChain.dekripsi()`; bila berbeda,
program melempar `AssertionError`.

## Cara memakai

1. Pilih mode **Enkripsi** atau **Dekripsi**.
2. Isi kata kunci dan teks.
3. Tekan **Mulai animasi**.

Animasi berjalan otomatis. Gunakan tombol kendali untuk maju/mundur per
langkah, atau pintasan papan tombol:

| Tombol | Fungsi |
|---|---|
| `Spasi` | Putar / jeda |
| `→` | Langkah berikutnya |
| `←` | Langkah sebelumnya |
| `Home` | Ke langkah pertama |
| `End` | Ke langkah terakhir |

## Tahapan animasi

1. **Normalisasi** — huruf kecil dikapitalkan, J menjadi I, non-huruf dibuang.
2. **Penyiapan bigram** — huruf kembar disisipi X, padding X bila ganjil.
3. **Bujursangkar kunci** — kata kunci dibersihkan lalu dilengkapi alfabet.
4. **Nilai awal chaining** — IV diturunkan dari teks kata kunci.
5. **Per bigram**, empat langkah:
   - ambil offset dari ciphertext sebelumnya,
   - geser huruf pertama dan kedua,
   - terapkan aturan Playfair (baris / kolom / tukar sudut),
   - perbarui state untuk bigram berikutnya.
6. **Selesai** — hasil lengkap.

Sorotan pada bujursangkar:

- **biru (sian)** = huruf setelah digeser oleh offset (`q`)
- **amber terang** = huruf hasil aturan Playfair (`c`)
- **garis putus-putus** = persegi panjang untuk aturan tukar sudut
- **sorotan baris/kolom** = aturan 1 dan 2

## Panel uji kelemahan

Dua panel di kanan menunjukkan mengapa PlayChain dibuat:

- **Bigram AB/BA** — masukkan dua huruf, lihat Playfair standar selalu
  membalik hasilnya (`RE → TG`, maka `ER → GT`), sedangkan PlayChain tidak.
- **Bigram berulang** — masukkan teks dengan kata berulang, lihat ciphertext
  Playfair standar selalu sama sementara PlayChain selalu berbeda.

## API

`POST /api/jejak`

```json
{ "teks": "temui ibu nanti malam", "kunci": "JALAN GANESHA SEPULUH", "mode": "enkripsi" }
```

Mengembalikan `grid`, `iv`, `bigram`, `hasil`, `ringkasan`, dan `frames`
(daftar langkah animasi). Kesalahan masukan dikembalikan sebagai HTTP 400
dengan `{"galat": "..."}`.

`POST /api/uji-simetri` — `{ "bigram": "RE", "kunci": "..." }`

`POST /api/uji-ulang` — `{ "teks": "...", "kunci": "..." }`

## Catatan

Situs ini untuk pembelajaran. PlayChain adalah cipher klasik 25 huruf dan **tidak
ditujukan untuk mengamankan data nyata**. Panjang teks dibatasi 400 huruf agar
animasi tetap nyaman diputar.
