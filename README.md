# PlayChain

**Modifikasi Playfair Cipher dengan Chaining Aditif untuk Menghilangkan Sifat
Simetri Bigram dan Pola Pengulangan pada Cipherteks.**

Tugas Besar Mata Kuliah Kriptografi — Institut Teknologi Sumatera.

Playfair Cipher asli mengenkripsi pasangan huruf (bigram) memakai bujursangkar
5×5. Cipher ini punya dua kelemahan: bigram plainteks yang sama selalu
menghasilkan cipherteks yang sama, dan berlaku sifat simetri
`balik(E(a,b)) == E(b,a)` untuk seluruh 625 pasangan. PlayChain menambahkan
**chaining aditif** sebelum ketiga aturan Playfair diterapkan, sehingga kedua
kelemahan itu hilang tanpa mengubah aturan dasar Playfair sama sekali.

---

## Dua bagian

| Bagian | Isi | Cara jalan |
|---|---|---|
| **Program** | Algoritma, CLI, dan 8 kelompok pengujian | `python main.py` |
| **Web** | Animasi langkah demi langkah di peramban | `python server.py` |

Keduanya memakai `playfair.py` yang sama. Web tidak menghitung ulang apa pun;
animasinya diputar dari jejak yang dihitung Python.

---

## Menjalankan

Cukup Python 3.9 atau lebih baru. **Tidak ada pustaka pihak ketiga.**

```bash
python main.py       # program interaktif (menu)
python uji.py        # seluruh pengujian + analisis
python playfair.py   # uji cepat + bukti sifat simetri AB/BA
python server.py     # situs animasi -> http://127.0.0.1:8000
```

> Situs **harus** dibuka lewat `python server.py`, bukan dengan klik ganda
> `web/index.html`. Animasi butuh server Python untuk menghitung langkahnya.

---

## Isi berkas

| Berkas | Isi |
|---|---|
| `playfair.py` | `PlayfairStandar` (asli) + `PlayChain` (modifikasi), grid, penyiapan bigram |
| `jejak.py` | Merekam langkah demi langkah menjadi frame animasi |
| `uji.py` | 8 kelompok uji: fungsional, pengulangan bigram, simetri, chi-square, IC, avalanche, sensitivitas kunci, performa |
| `main.py` | CLI: enkripsi/dekripsi teks dan berkas, tampil grid, jalankan uji |
| `server.py` | Server web + API (`/api/jejak`, `/api/uji-simetri`, `/api/uji-ulang`) |
| `web/` | Antarmuka: `index.html`, `style.css`, `app.js` |
| `buat_laporan.py` | Membangun laporan DOCX Bab I–V + lampiran |

---

## Algoritma

### Playfair standar (materi 04 — Ragam Cipher Klasik Bagian 2, hal. 37–53)

Bujursangkar 5×5 berisi 25 huruf, huruf **J dihilangkan**. Pesan dipecah
menjadi bigram, lalu tiap bigram dienkripsi dengan tiga aturan:

1. Satu **baris** → tiap huruf digeser 1 ke kanan (siklik)
2. Satu **kolom** → tiap huruf digeser 1 ke bawah (siklik)
3. **Beda baris & kolom** → tukar sudut persegi panjang

Contoh materi, kunci `JALAN GANESHA SEPULUH`:

```
Plainteks : TE MU IX IB UN AN TI MA LA MX
Cipherteks: ZB RS FY KU PG LG RK VS NL QV
```

Implementasi ini menghasilkan keluaran yang sama persis, sehingga algoritma
asli terbukti benar sebelum dimodifikasi.

### PlayChain — modifikasi

Sebelum masuk ke aturan Playfair, setiap bigram digeser lebih dahulu oleh
cipherteks bigram sebelumnya (pola *chaining*, seperti mode CBC):

**Enkripsi** — untuk tiap bigram plainteks `p = (p1, p2)`:

```
(o1, o2) = offset(prev)
q1 = (p1 + o1) mod 25
q2 = (p2 + o2) mod 25
(c1, c2) = Playfair_Encrypt(q1, q2)      ← tiga aturan asli, tidak diubah
prev = (c1, c2)
```

**Dekripsi** — untuk tiap bigram cipherteks `c = (c1, c2)`:

```
(o1, o2) = offset(prev)
(q1, q2) = Playfair_Decrypt(c1, c2)      ← tiga aturan asli, tidak diubah
p1 = (q1 - o1) mod 25
p2 = (q2 - o2) mod 25
prev = (c1, c2)
```

Nilai awal `prev` (IV) diturunkan deterministik dari teks kunci. Fungsi
`offset_chaining()` menjamin `o1 != o2` — inilah yang membuat sifat simetri
AB/BA runtuh secara pasti, bukan kebetulan.

**Dipertahankan:** grid 5×5, pembuangan huruf J, pembentukan grid dari kata
kunci, penyiapan bigram (sisip X, padding X), ketiga aturan Playfair.

**Dimodifikasi:** adanya state `prev` yang merantai antar bigram, sehingga
masukan aturan Playfair bukan huruf plainteks melainkan huruf yang sudah
digeser.

---

## Hasil pengujian

Dua kelemahan Playfair yang disebut di materi kuliah (hal. 50–53):

| Kelemahan | Playfair standar | PlayChain |
|---|---|---|
| Bigram plainteks berulang → cipherteks sama | ya (1 cipherteks per bigram) | tidak (tiap kemunculan berbeda) |
| Sifat simetri `balik(E(a,b)) == E(b,a)` | **100%** dari 625 pasangan | **0%** |
| Chi-square distribusi bigram | 5521,4 | 640,1 |
| Index of Coincidence | 0,0572 (1,43× acak) | 0,0400 (1,00× acak) |
| Avalanche (ubah 1 huruf plainteks) | 0,48% | 48,00% |
| Waktu enkripsi 4324 huruf | ±2,3 ms | ±3,1 ms |

Waktu eksekusi bervariasi antar mesin dan antar pengukuran; angkanya hanya
menunjukkan orde besaran. PlayChain sekitar 1,3–1,7 kali lebih lama karena
menambah dua operasi aritmetika modular per bigram.

Dua kunci berbeda yang menghasilkan grid identik: Playfair standar memberi
cipherteks **identik** (0% berubah), PlayChain berubah **93,60%** — karena IV
diturunkan dari teks kunci, bukan hanya dari susunan grid.

---

## Situs animasi

Menampilkan proses per bigram: cara offset diambil dari cipherteks sebelumnya,
pergeseran kedua huruf, aturan Playfair yang terpakai, dan pembaruan state.

Pada bujursangkar:
- **biru** = huruf setelah digeser offset (`q`)
- **amber** = hasil aturan Playfair (`c`)
- **garis putus-putus** = persegi panjang tukar sudut (aturan 3)
- **sorotan baris/kolom** = aturan 1 dan 2

Kendali: play/pause, maju/mundur per langkah, kecepatan 0,5×–4×, serta
pintasan `Spasi`, `←`, `→`, `Home`, `End`.

Ada juga panel pembuktian kelemahan (AB/BA dan bigram berulang) yang
membandingkan Playfair standar dengan PlayChain memakai kunci yang sedang
dipakai.

---

## Catatan

PlayChain adalah cipher klasik yang bekerja pada 25 huruf. Dibuat untuk
**keperluan pembelajaran** dan **tidak ditujukan untuk mengamankan data nyata**.
Panjang kunci efektifnya tetap terbatas pada 25! kemungkinan susunan
bujursangkar ditambah nilai awal chaining.

Karena sifat chaining, satu kesalahan pada bigram cipherteks merusak seluruh
plainteks setelahnya saat dekripsi — sama seperti mode CBC.
