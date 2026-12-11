# Dokumentasi Diskusi Tugas Besar Kriptografi: Modified Playfair Cipher 6×6

Dokumen ini merangkum seluruh pembahasan dalam percakapan mengenai
perancangan program dan laporan tugas kelompok berbasis algoritma
Playfair Cipher.

## 1. Deskripsi Tugas

Tugas dikerjakan secara berkelompok dengan jumlah anggota maksimal lima
orang. Kelompok diminta membuat program dan laporan yang merupakan
implementasi dari: - Modifikasi algoritma kriptografi atau steganografi;
atau - Perancangan algoritma baru.

Modifikasi harus memiliki unsur kebaruan pada bagian tertentu dari
proses algoritma sehingga terdapat perbedaan dengan algoritma yang telah
dipelajari di kelas. Program boleh sederhana atau memiliki antarmuka
pengguna sederhana.

## 2. Algoritma yang Dipilih

Kelompok memilih **Playfair Cipher** sebagai algoritma dasar.

Playfair Cipher klasik menggunakan matriks 5×5 untuk memproses pasangan
huruf. Karena hanya tersedia 25 sel, huruf I dan J biasanya digabungkan.
Algoritma mengenkripsi dua karakter sekaligus menggunakan aturan posisi
karakter pada matriks.

## 3. Usulan Modifikasi Algoritma

Usulan awal yang disepakati adalah mengembangkan Playfair Cipher menjadi
**Modified Playfair Cipher 6×6** dengan dukungan karakter alfanumerik
dan mekanisme filler dinamis.

### 3.1 Matriks 6×6

Matriks berukuran 6×6 memiliki 36 sel, sehingga dapat menampung: - 26
huruf alfabet A--Z; - 10 angka 0--9.

Total: 36 karakter.

Cara pembentukan matriks: 1. Pengguna memasukkan kata kunci. 2. Kata
kunci dinormalisasi, misalnya menjadi huruf kapital. 3. Karakter
duplikat pada kata kunci dihilangkan dengan tetap mempertahankan urutan
kemunculan pertama. 4. Karakter unik dari kata kunci dimasukkan terlebih
dahulu ke matriks. 5. Sisa sel diisi dengan karakter A--Z dan 0--9 yang
belum digunakan.

Contoh kata kunci: `KRIPTOGRAFI`.

Ilustrasi susunan awal matriks (urutan karakter sisa mengikuti alfabet
lalu angka):

  K   R   I   P   T   O
  --- --- --- --- --- ---
  G   A   F   B   C   D
  E   H   J   L   M   N
  Q   S   U   V   W   X
  Y   Z   0   1   2   3
  4   5   6   7   8   9

Catatan: ilustrasi ini mengikuti penghapusan duplikat dari kata kunci
dan pengisian karakter tersisa. Implementasi harus memastikan setiap
karakter muncul tepat satu kali.

### 3.2 Filler Dinamis

Pada Playfair klasik, karakter filler sering digunakan untuk: -
Memisahkan dua karakter identik yang berada dalam satu pasangan; -
Melengkapi plaintext yang memiliki jumlah karakter ganjil.

Usulan modifikasi awal: - Menggunakan `X` sebagai filler utama; -
Menggunakan `Q` jika `X` tidak sesuai; - Menggunakan `Z` sebagai
alternatif berikutnya.

Contoh preprocessing: - Plaintext: `BALLOON` - Pasangan hasil:
`BA LX LO ON`

Filler disisipkan di antara dua huruf `L` yang berurutan agar tidak
menjadi satu pasangan identik.

**Catatan teknis penting:** dekripsi tidak boleh menghapus semua huruf
X, Q, atau Z secara sembarangan karena karakter tersebut mungkin memang
bagian dari plaintext asli. Agar plaintext dapat dipulihkan dengan
tepat, sistem perlu menyimpan metadata preprocessing, misalnya posisi
dan jenis filler yang disisipkan serta informasi filler penutup untuk
panjang ganjil. Metadata tersebut dikirim bersama ciphertext dan
digunakan saat pemulihan plaintext.

### 3.3 Dukungan Karakter Alfanumerik

Modifikasi mendukung huruf A--Z dan angka 0--9. Contoh masukan: -
`KRIPTOGRAFI` - `INFORMATIKA2026` - `TIMOTHY123` - `ITERATECH2026`

Aturan normalisasi perlu ditentukan dengan jelas. Jika spasi dan tanda
baca tidak dimasukkan ke matriks, sistem harus menetapkan apakah
karakter tersebut dihapus atau disimpan sebagai format terpisah agar
dapat dikembalikan saat dekripsi.

## 4. Usulan Nama dan Judul Proyek

Nama aplikasi yang diusulkan:

**SecureText -- Sistem Pengamanan Pesan Menggunakan Modified Playfair
Cipher 6×6**

Judul laporan yang direkomendasikan:

**"Pengembangan Sistem Pengamanan Pesan Menggunakan Modifikasi Algoritma
Playfair Cipher 6×6 dengan Dukungan Karakter Alfanumerik dan Filler
Dinamis."**

## 5. Gambaran Sistem

Sistem dirancang sebagai aplikasi untuk mengenkripsi dan mendekripsi
pesan.

### Skenario penggunaan

1.  Pengirim membuka aplikasi SecureText.
2.  Pengirim memasukkan pesan yang ingin diamankan.
3.  Pengirim memasukkan kata kunci.
4.  Sistem membentuk matriks 6×6 berdasarkan kata kunci.
5.  Sistem melakukan preprocessing dan menyisipkan filler jika
    diperlukan.
6.  Sistem mengenkripsi pasangan karakter menggunakan aturan Playfair.
7.  Sistem menampilkan ciphertext dan metadata preprocessing yang
    diperlukan.
8.  Pengirim menyampaikan ciphertext beserta metadata kepada penerima
    melalui saluran lain.
9.  Penerima memasukkan ciphertext, metadata, dan kata kunci yang sama.
10. Sistem mendekripsi ciphertext dan menggunakan metadata untuk
    memulihkan plaintext.

Sistem ini merupakan demonstrasi akademik. Playfair adalah cipher klasik
dan tidak aman untuk melindungi komunikasi sensitif di dunia nyata.

## 6. Fitur Sistem yang Diusulkan

  -----------------------------------------------------------------------
  No.                     Fitur                   Fungsi
  ----------------------- ----------------------- -----------------------
  1                       Input Key               Memasukkan kata kunci
                                                  untuk membentuk matriks

  2                       Generate Matrix         Membentuk dan
                                                  menampilkan matriks 6×6

  3                       Enkripsi                Mengubah plaintext
                                                  menjadi ciphertext

  4                       Dekripsi                Mengembalikan
                                                  ciphertext menjadi
                                                  plaintext

  5                       Pairing                 Membagi teks menjadi
                                                  pasangan karakter

  6                       Filler Dinamis          Menangani karakter
                                                  berulang dan jumlah
                                                  karakter ganjil

  7                       Visualisasi Proses      Menampilkan tahapan
                                                  preprocessing dan
                                                  transformasi pasangan

  8                       Validasi Input          Memeriksa karakter yang
                                                  didukung dan masukan
                                                  yang tidak valid

  9                       Riwayat Pesan           Menyimpan riwayat hasil
                                                  proses, jika diperlukan
  -----------------------------------------------------------------------

Riwayat tidak sebaiknya menyimpan kata kunci dalam bentuk teks biasa.
Untuk proyek demonstrasi, penyimpanan riwayat dapat dibuat opsional.

## 7. Aturan Enkripsi dan Dekripsi

Playfair Cipher menggunakan tiga aturan utama.

### 7.1 Baris yang Sama

-   Enkripsi: setiap karakter digeser satu posisi ke kanan dalam baris
    yang sama, dengan perputaran ke awal baris jika berada di ujung.
-   Dekripsi: setiap karakter digeser satu posisi ke kiri.

### 7.2 Kolom yang Sama

-   Enkripsi: setiap karakter digeser satu posisi ke bawah dalam kolom
    yang sama, dengan perputaran ke atas jika berada di baris terakhir.
-   Dekripsi: setiap karakter digeser satu posisi ke atas.

### 7.3 Baris dan Kolom Berbeda

Jika kedua karakter berada pada baris dan kolom yang berbeda, keduanya
membentuk persegi panjang. Setiap karakter diganti dengan karakter pada
baris yang sama tetapi kolom milik karakter pasangannya.

Untuk matriks 6×6, aturan yang sama diterapkan dengan batas indeks 0
sampai 5.

## 8. Alur Kerja Program

Alur umum:

1.  Mulai.
2.  Pengguna memasukkan kata kunci.
3.  Sistem memvalidasi dan membentuk matriks 6×6.
4.  Pengguna memilih enkripsi atau dekripsi.
5.  Pengguna memasukkan plaintext atau ciphertext.
6.  Jika enkripsi:
    -   Normalisasi masukan;
    -   Lakukan preprocessing;
    -   Bentuk pasangan karakter;
    -   Simpan metadata filler;
    -   Enkripsi pasangan menggunakan aturan Playfair;
    -   Tampilkan ciphertext dan metadata.
7.  Jika dekripsi:
    -   Validasi ciphertext dan metadata;
    -   Bentuk pasangan ciphertext;
    -   Dekripsi pasangan;
    -   Hapus filler berdasarkan metadata, bukan berdasarkan tebakan;
    -   Pulihkan format plaintext sesuai aturan normalisasi;
    -   Tampilkan plaintext.
8.  Selesai.

## 9. Arsitektur dan Komponen Program

Program dapat dipisahkan menjadi beberapa komponen agar mudah
dikembangkan dan diuji.

  -----------------------------------------------------------------------
  Komponen                            Tanggung jawab
  ----------------------------------- -----------------------------------
  `MatrixGenerator`                   Membentuk matriks 6×6 dan mencari
                                      posisi karakter

  `Preprocessor`                      Normalisasi teks, pembentukan
                                      pasangan, dan filler dinamis

  `PlayfairEncrypt`                   Melakukan enkripsi pasangan
                                      karakter

  `PlayfairDecrypt`                   Melakukan dekripsi pasangan
                                      karakter

  `Validator`                         Memvalidasi kata kunci, plaintext,
                                      ciphertext, dan metadata

  `HistoryManager`                    Mengelola riwayat proses jika fitur
                                      ini digunakan

  `UserInterface`                     Menyediakan tampilan dan interaksi
                                      pengguna
  -----------------------------------------------------------------------

## 10. Teknologi Implementasi

Dua opsi implementasi yang dibahas:

### Opsi A -- Aplikasi Desktop

-   Bahasa pemrograman: C++;
-   GUI: Qt;
-   Database: SQLite (opsional).

Opsi ini direkomendasikan jika kelompok ingin fokus pada algoritma dan
implementasi C++.

### Opsi B -- Aplikasi Web

-   Frontend: HTML, CSS, JavaScript;
-   Backend: C++ atau Python;
-   Database: SQLite (opsional).

Opsi ini cocok jika kelompok menginginkan aplikasi yang dapat diakses
melalui browser, tetapi membutuhkan pekerjaan tambahan untuk
menghubungkan frontend dan backend.

**Rekomendasi sementara:** gunakan C++ dengan antarmuka console terlebih
dahulu. Setelah algoritma benar dan pengujiannya berhasil, kelompok
dapat menambahkan GUI jika waktu dan ketentuan tugas memungkinkan.

## 11. Pembagian Tugas Kelompok

Untuk kelompok maksimal lima orang, pembagian yang diusulkan:

  -----------------------------------------------------------------------
  Anggota                             Tanggung jawab
  ----------------------------------- -----------------------------------
  1                                   Analisis algoritma Playfair,
                                      rancangan modifikasi, dan kebutuhan
                                      sistem

  2                                   Pembentukan matriks 6×6 dan
                                      preprocessing

  3                                   Implementasi enkripsi dan filler
                                      dinamis

  4                                   Implementasi dekripsi, metadata,
                                      dan validasi

  5                                   Integrasi, antarmuka, pengujian,
                                      dan dokumentasi
  -----------------------------------------------------------------------

Pembagian ini bersifat awal. Seluruh anggota tetap perlu memahami
algoritma dan ikut menguji sistem.

## 12. Struktur Laporan

### BAB I -- Pendahuluan

-   Latar belakang;
-   Rumusan masalah;
-   Tujuan;
-   Batasan masalah.

### BAB II -- Landasan Teori

-   Kriptografi;
-   Konsep plaintext dan ciphertext;
-   Playfair Cipher klasik;
-   Matriks 6×6;
-   Karakter alfanumerik;
-   Konsep preprocessing dan filler.

### BAB III -- Perancangan dan Modifikasi Algoritma

-   Analisis Playfair Cipher klasik;
-   Perbedaan algoritma klasik dan modifikasi;
-   Perancangan matriks 6×6;
-   Mekanisme filler dinamis;
-   Metadata pemulihan plaintext;
-   Flowchart;
-   Pseudocode;
-   Perancangan antarmuka dan sistem.

### BAB IV -- Implementasi dan Pengujian

-   Lingkungan dan teknologi implementasi;
-   Implementasi setiap komponen;
-   Tampilan aplikasi;
-   Pengujian enkripsi dan dekripsi;
-   Pengujian karakter berulang;
-   Pengujian panjang plaintext ganjil dan genap;
-   Pengujian huruf dan angka;
-   Analisis hasil.

### BAB V -- Kesimpulan dan Saran

-   Kesimpulan;
-   Keterbatasan;
-   Saran pengembangan.

## 13. Rencana Pengujian

Beberapa kasus uji yang disarankan:

  -----------------------------------------------------------------------
  Kasus                   Masukan atau kondisi    Hasil yang diharapkan
  ----------------------- ----------------------- -----------------------
  1                       Plaintext huruf biasa   Enkripsi dan dekripsi
                                                  berjalan

  2                       Plaintext mengandung    Angka diproses sebagai
                          angka                   karakter matriks

  3                       Ada dua karakter sama   Filler disisipkan
                          dalam satu pasangan     dengan benar

  4                       Panjang plaintext       Filler penutup
                          ganjil                  ditambahkan dan dicatat

  5                       Plaintext mengandung X, Karakter asli tidak
                          Q, atau Z asli          terhapus saat dekripsi

  6                       Kata kunci memiliki     Matriks tetap berisi 36
                          karakter berulang       karakter unik

  7                       Kata kunci atau         Sistem menampilkan
                          ciphertext kosong       validasi yang sesuai

  8                       Dekripsi menggunakan    Hasil tidak diharapkan
                          kunci berbeda           sama dengan plaintext
                                                  asli
  -----------------------------------------------------------------------

Kriteria penting: untuk setiap masukan yang didukung, proses enkripsi
yang diikuti dekripsi dengan kunci dan metadata yang benar harus
mengembalikan plaintext asli sesuai aturan normalisasi yang ditetapkan.

## 14. Keputusan yang Sudah Disepakati dan Hal yang Belum Diputuskan

### Sudah disepakati

-   Algoritma dasar: Playfair Cipher.
-   Arah modifikasi: matriks 6×6.
-   Karakter yang didukung: A--Z dan 0--9.
-   Filler dinamis: X sebagai utama, Q dan Z sebagai alternatif.
-   Sistem memiliki fungsi enkripsi dan dekripsi.
-   Sistem menampilkan matriks dan proses algoritma.
-   Konsep aplikasi: SecureText.

### Belum diputuskan

-   Bahasa pemrograman final;
-   Console, desktop GUI, atau aplikasi web;
-   Apakah riwayat pesan dan database benar-benar diperlukan;
-   Apakah dosen mewajibkan GUI;
-   Format metadata yang akan digunakan untuk memulihkan filler dan
    karakter asli.

## 15. Catatan Penting Sebelum Implementasi

1.  **Tetapkan aturan normalisasi.** Putuskan bagaimana spasi, tanda
    baca, huruf kecil, dan karakter di luar A--Z serta 0--9 ditangani.
    Jika harus dipulihkan, simpan informasi formatnya sebagai metadata.
2.  **Jangan menghapus filler secara sembarangan.** Huruf X, Q, atau Z
    mungkin merupakan bagian dari pesan asli. Gunakan metadata posisi
    filler.
3.  **Pastikan matriks memiliki 36 karakter unik.** Tidak boleh ada
    karakter yang hilang atau muncul lebih dari sekali.
4.  **Pisahkan algoritma dari antarmuka.** Dengan begitu, algoritma
    dapat diuji secara mandiri.
5.  **Uji round-trip.** Enkripsi lalu dekripsi harus memulihkan pesan
    asli sesuai aturan normalisasi.
6.  **Jelaskan batas keamanan.** Playfair Cipher adalah algoritma klasik
    untuk pembelajaran, bukan pengamanan modern untuk data sensitif.

------------------------------------------------------------------------

## Kesimpulan

Proyek yang diusulkan adalah aplikasi **SecureText**, yaitu sistem
pengamanan pesan berbasis modifikasi Playfair Cipher 6×6. Modifikasi
utamanya mencakup penggunaan matriks 6×6 yang mendukung huruf dan angka,
mekanisme filler dinamis, serta metadata agar plaintext dapat dipulihkan
secara tepat.

Sistem tidak hanya melakukan enkripsi dan dekripsi, tetapi juga
menampilkan matriks, proses pembentukan pasangan karakter, validasi,
dan---jika diperlukan---riwayat pesan. Implementasi sebaiknya dimulai
dari algoritma inti di C++ console, kemudian dikembangkan menjadi GUI
apabila dibutuhkan.

Dokumen ini merupakan rangkuman rancangan dan usulan dari diskusi, bukan
laporan hasil implementasi yang sudah selesai.
