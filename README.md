# SecureText

**Modifikasi Playfair Cipher menjadi matriks 6×6 alfanumerik dengan filler
dinamis dan pemulihan plainteks persis melalui metadata.**

Tugas Besar Mata Kuliah Kriptografi — Institut Teknologi Sumatera.

Playfair standar memakai bujursangkar 5×5 (25 huruf) sehingga tidak dapat
memuat angka dan pembuangan huruf pengisi bersifat heuristik. SecureText
memodifikasi tiga hal tanpa mengubah tiga aturan inti Playfair:

1. **Matriks 6×6** berisi 36 karakter: `A–Z` dan `0–9` (tanpa penyatuan huruf).
2. **Filler dinamis** dipilih dari `{X, Q, Z}` untuk pasangan kembar dan
   padding, bukan selalu `X`.
3. **Metadata** mencatat posisi filler, karakter yang dibuang (spasi/tanda
   baca), dan posisi huruf kecil, sehingga plainteks dan formatnya dipulihkan
   secara **persis** — bukan secara heuristik.

---

## Menjalankan

Cukup Python 3.9 atau lebih baru. Modul inti, CLI, dan web **tanpa pustaka
pihak ketiga**. `python-docx` hanya dipakai untuk membuat laporan.

```bash
python main.py            # program interaktif (menu CLI)
python securetext.py      # sama: membuka menu interaktif
python uji.py             # 10 kasus uji + keluaran ringkas
python -m unittest -v tes # seluruh pengujian unit
python server.py          # situs web -> http://127.0.0.1:8000
python securetext.py demo # uji cepat modul inti
python serangan.py        # simulasi serangan (mode berhasil & gagal)
python buat_laporan.py    # bangun laporan DOCX
python dok/tangkapan.py   # buat ulang tangkapan layar laporan (butuh Chrome)
node dok/uji_kripto_js.mjs # uji port JavaScript terhadap vektor uji
```

> Situs dapat dijalankan lewat `python server.py` (**mode server**) atau sebagai
> halaman statis tanpa backend (**mode mandiri**). Pada mode server seluruh
> langkah dihitung Python; pada mode mandiri `web/kripto.js` — port JavaScript
> dari modul inti dan `jejak.py` — yang menghitung di peramban. Versi statis
> tayang di <https://belliond.github.io/securetext-playfair-6x6/>.

---

## Isi berkas

| Berkas | Isi |
|---|---|
| `securetext.py` | Modul inti: matriks 6×6, normalisasi, filler dinamis, metadata, kelas `SecureText` |
| `jejak.py` | Merekam langkah demi langkah menjadi frame animasi (memanggil modul inti, bukan menghitung ulang) |
| `main.py` | CLI: enkripsi/dekripsi teks dan berkas, tampilkan matriks, jalankan uji |
| `server.py` | Server web berbasis `http.server`; JSON: `POST /api/proses` (animasi) dan API ruang chat `GET /api/pesan`, `POST /api/kirim`, `POST /api/baca` |
| `web/` | Antarmuka: `index.html`, `style.css`, `app.js` |
| `web/kripto.js` | Port JavaScript modul inti + jejak, dipakai mode mandiri (situs tanpa backend) |
| `uji.py` | 10 kasus uji fungsional + fungsi `jalankan()` |
| `tes.py` | Pengujian unit (`unittest`) untuk seluruh modul |
| `serangan.py` | Demo CLI dua kelas serangan (berhasil/gagal) terhadap skema SecureText |
| `buat_laporan.py` | Membangun laporan DOCX (Cover, Daftar Isi, Bab I–V, Daftar Pustaka, Lampiran) |
| `dok/` | Skrip demo, pembuat tangkapan layar, dan `dok/lampiran/*.png` |

Satu sumber kebenaran: seluruh perhitungan kriptografi ada di `securetext.py`,
sehingga hasil di CLI, web, dan laporan selalu identik. Pada mode mandiri,
kesetaraan port JavaScript dijaga oleh pengujian `dok/uji_kripto_js.mjs`.

---

## Penerapan: Ruang Chat Terenkripsi

Situs web memuat **ruang chat** sebagai contoh penerapan SecureText ke sebuah
sistem. Alurnya memakai aturan yang sama dengan modul inti:

```
Kirim : browser -> POST /api/kirim {pengirim, teks, kunci}
        server meng-enkripsi, MENYIMPAN hanya cipherteks + metadata
Baca  : browser -> GET /api/pesan   (menerima daftar cipherteks saja)
        browser -> POST /api/baca {id, kunci}  (server mendekripsi balik)
```

Yang disimpan di server hanyalah `cipherteks` dan `metadata`. **Kunci tidak
pernah disimpan** di server — ia hanya lewat saat permintaan kirim/baca dan
berada di browser. Kunci salah membuat dekripsi menghasilkan teks rusak, yang
sekaligus menjadi demo bahwa cipherteks saja tidak cukup.

> Batasan (lihat juga **Catatan**): kunci ikut terkirim ke server saat
> kirim/baca, jadi cerita "server hanya melihat cipherteks" berlaku untuk
> **data yang tersimpan**, bukan untuk lalu lintas jaringan. Untuk demonstrasi
> lokal hal ini memadai, tetapi bukan keamanan komunikasi sungguhan.

> Pada **mode mandiri** tidak ada server: enkripsi/dekripsi berjalan di
> peramban dan pesan hanya tersimpan di memori, sehingga riwayat hilang saat
> halaman dimuat ulang.

---

## Algoritma

### Playfair standar (materi 04 — Ragam Cipher Klasik Bagian 2)

Bujursangkar 5×5 berisi 25 huruf (huruf J dihilangkan). Pesan dipecah menjadi
bigram, lalu tiap bigram dienkripsi dengan tiga aturan:

1. Satu **baris** → tiap huruf digeser 1 ke kanan (siklik)
2. Satu **kolom** → tiap huruf digeser 1 ke bawah (siklik)
3. **Beda baris & kolom** → tukar sudut persegi panjang

### SecureText — modifikasi

Matriks dari kata kunci `KRIPTOGRAFI`:

```
K R I P T O
G A F B C D
E H J L M N
Q S U V W X
Y Z 0 1 2 3
4 5 6 7 8 9
```

Tiga aturan inti dipakai apa adanya, hanya modulo pergeseran berubah dari 5
menjadi 6. Contoh (kunci `KRIPTOGRAFI`):

```
Plainteks    : Halo, Dunia!
Teks inti    : HALODUNIA
Setelah pad  : HA LO DU NI AX
Cipherteks   : SHNPFXJODS
Metadata     : {"v":1,"sisip":[9],"buang":[[4,","],[5," "],[11,"!"]],
                "kecil":[1,2,3,5,6,7,8]}
Dekripsi     : Halo, Dunia!
```

Metadata memuat: `v` (versi), `sisip` (indeks filler buatan), `buang`
(`[posisi, karakter]` yang dibuang saat normalisasi), dan `kecil` (indeks huruf
kecil). Dekripsi membutuhkan **cipherteks dan metadata**.

---

## Pengujian

`uji.py` menjalankan 10 kasus: round-trip huruf biasa, teks berangka, karakter
kembar, panjang ganjil, plainteks memuat X/Q/Z asli, kunci berulang, masukan
kosong, kunci berbeda, format persis, dan 200 kata kunci acak. Seluruhnya
lulus. `tes.py` menambah pengujian unit untuk matriks, normalisasi, penyiapan
pasangan, tiga aturan Playfair, round-trip, CLI, jejak, dan laporan.

---

## Simulasi Serangan

`python serangan.py` mencetak dua mode, dan tombol **Simulasi Serangan** di web
membuka keduanya lewat tab **Serangan Berhasil** dan **Serangan Gagal**:

- **Berhasil** — metadata (`buang`, `kecil`) tidak terproteksi, jadi penyerang
  tanpa kunci menyusun kerangka plainteks, dan mengubah metadata membuat
  plainteks hasil dekripsi berubah tanpa galat.
- **Gagal** — ruang kunci 36! tak terjelajahi, dan dekripsi ciphertext-only
  dengan kunci salah menghasilkan sampah.

Artinya yang bocor adalah metadata tanpa proteksi integritas, sedangkan inti
cipher tetap tahan brute force.

---

## Catatan

SecureText adalah cipher klasik yang tetap memakai tiga aturan Playfair. Ia
dibuat untuk **keperluan pembelajaran** dan **tidak ditujukan untuk
mengamankan data nyata**. Metadata yang menyertai cipherteks membocorkan
struktur plainteks (posisi spasi, tanda baca, huruf kecil) dan tidak memiliki
proteksi integritas.
