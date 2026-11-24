"""
=============================================================================
 PLAYCHAIN
 Modifikasi Playfair Cipher dengan Chaining Aditif
=============================================================================

 Tugas Besar Mata Kuliah Kriptografi - Institut Teknologi Sumatera

 -----------------------------------------------------------------------
 ISI FILE
 -----------------------------------------------------------------------
   1. Konstanta dan utilitas dasar
   2. Pembentukan bujursangkar kunci 5 x 5
   3. Penyiapan plainteks menjadi bigram
   4. Kelas PlayfairStandar  -> Playfair asli (sebagai pembanding)
   5. Kelas PlayChain          -> PlayChain (modifikasi)
 -----------------------------------------------------------------------
 DASAR TEORI
 -----------------------------------------------------------------------
 Playfair Cipher (materi 04 - Ragam Cipher Klasik Bagian 2, hal. 37-53)
 mengenkripsi PASANGAN huruf (bigram), bukan huruf tunggal. Bujursangkar
 kunci berukuran 5 x 5 berisi 25 huruf dengan huruf J dihilangkan.

 Tiga aturan enkripsi Playfair standar:
   Aturan 1 : dua huruf satu BARIS   -> tiap huruf digeser 1 ke KANAN (siklik)
   Aturan 2 : dua huruf satu KOLOM   -> tiap huruf digeser 1 ke BAWAH (siklik)
   Aturan 3 : beda baris & beda kolom -> tukar sudut persegi panjang

 -----------------------------------------------------------------------
 KELEMAHAN PLAYFAIR YANG DIPERBAIKI
 -----------------------------------------------------------------------
 (a) Bigram plainteks yang sama SELALU menghasilkan bigram cipherteks yang
     sama. Jika plainteks memuat kata berulang, pola itu ikut terlihat di
     cipherteks sehingga analisis frekuensi bigram masih mungkin dilakukan.

 (b) Simetri AB/BA. Untuk SEMUA pasangan huruf a != b berlaku:
         balik(E(a, b)) == E(b, a)
     Contoh: jika RE -> XK maka ER -> KX. Sifat ini memberi petunjuk
     struktur bagi kriptanalis, dan membuat pola bigram terbalik di dalam
     bahasa alami (mis. REceivER, DEpartED) tetap terlihat.

 -----------------------------------------------------------------------
 MODIFIKASI: PLAYCHAIN
 -----------------------------------------------------------------------
 Sebelum masuk ke aturan Playfair, setiap bigram digeser lebih dahulu oleh
 ciphertext bigram SEBELUMNYA (chaining). Pola ini sama dengan ide mode
 CBC pada block cipher.

   Enkripsi, untuk tiap bigram plainteks p = (p1, p2):
       (o1, o2) = offset(prev)                  <- diturunkan dari ciphertext sebelumnya
       q1 = (p1 + o1) mod 25
       q2 = (p2 + o2) mod 25
       (c1, c2) = Playfair_Encrypt(q1, q2)      <- TIGA ATURAN ASLI, TIDAK DIUBAH
       prev = (c1, c2)

   Dekripsi, untuk tiap bigram cipherteks c = (c1, c2):
       (o1, o2) = offset(prev)
       (q1, q2) = Playfair_Decrypt(c1, c2)      <- TIGA ATURAN ASLI, TIDAK DIUBAH
       p1 = (q1 - o1) mod 25
       p2 = (q2 - o2) mod 25
       prev = (c1, c2)

 Yang dipertahankan dari Playfair asli:
   - bujursangkar 5 x 5, huruf J dihilangkan
   - grid dibangun dari kata kunci
   - penyiapan bigram (sisip X, padding X)
   - ketiga aturan geser/tukar sudut, tanpa perubahan sama sekali

 Yang dimodifikasi:
   - ada state `prev` yang merantai antar bigram
   - masukan aturan Playfair bukan lagi huruf plainteks, melainkan huruf
     yang sudah digeser oleh state tersebut

 Mengapa kelemahan (a) dan (b) hilang:
   (a) bigram plainteks yang sama muncul di posisi berbeda akan memiliki
       `prev` yang berbeda, sehingga hasilnya berbeda.
   (b) karena o1 != o2 (dijamin oleh fungsi offset), maka
           q(a,b) = (a + o1, b + o2)
           q(b,a) = (b + o1, a + o2)
       bukan merupakan pertukaran posisi. Simetri AB/BA runtuh.

 CATATAN KEAMANAN
   PlayChain adalah cipher klasik yang dioperasikan pada 25 huruf. Algoritma ini
   dibuat untuk keperluan pembelajaran dan TIDAK ditujukan untuk mengamankan
   data nyata. Panjang kunci efektifnya tetap terbatas pada 25! kemungkinan
   susunan bujursangkar ditambah nilai awal chaining.
=============================================================================
"""

from __future__ import annotations


# =============================================================================
# 1. KONSTANTA DAN UTILITAS DASAR
# =============================================================================

ALFABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"   # 25 huruf, huruf J dihilangkan
N_HURUF = 25                            # ukuran alfabet (modulus chaining)
HURUF_PENGISI = "X"                     # huruf penyisip dan padding
UKURAN_GRID = 5

INDEKS = {ch: i for i, ch in enumerate(ALFABET)}


def normalisasi(teks: str) -> str:
    """
    Ubah teks menjadi huruf kapital A-Z saja, dan huruf J menjadi I.

    Dipakai untuk PLAINTEKS. Sesuai materi hal. 41 butir 2: "Ganti huruf j
    (bila ada) dengan i". Alfabet Playfair tidak memuat huruf J, sehingga
    setiap J di dalam pesan harus dipetakan ke I.
    """
    hasil = []
    for ch in teks.upper():
        if ch == "J":
            ch = "I"
        if "A" <= ch <= "Z":
            hasil.append(ch)
    return "".join(hasil)


def normalisasi_kunci(kunci: str) -> str:
    """
    Ubah kata kunci menjadi huruf kapital A-Z, dan BUANG huruf J.

    Berbeda dengan plainteks, pada pembentukan bujursangkar materi hal. 40
    menyatakan: "Buang huruf yang berulang dan huruf J jika ada". Jadi huruf
    J dibuang, bukan diubah menjadi I. Perbedaan ini penting: untuk kunci
    "JALAN GANESHA SEPULUH" hasilnya harus "ALNGESHPU", bukan "IALNGESHPU".
    """
    hasil = []
    for ch in kunci.upper():
        if ch == "J":
            continue
        if "A" <= ch <= "Z":
            hasil.append(ch)
    return "".join(hasil)


# =============================================================================
# 2. PEMBENTUKAN BUJURSANGKAR KUNCI 5 x 5
# =============================================================================

def buat_grid(kunci: str) -> tuple[list[str], dict[str, tuple[int, int]]]:
    """
    Bangun bujursangkar 5 x 5 dari kata kunci.

    Cara pembentukan (sesuai materi, hal. 40):
      1. buang huruf berulang dan huruf J dari kata kunci
      2. sambungkan huruf-huruf alfabet yang belum ada
      3. isikan berurutan ke dalam bujursangkar 5 x 5

    Mengembalikan (urutan, posisi):
      urutan : list 25 huruf, dibaca baris per baris
      posisi : kamus huruf -> (baris, kolom)
    """
    dasar = normalisasi_kunci(kunci)

    urutan: list[str] = []
    for ch in dasar:
        if ch not in urutan:
            urutan.append(ch)
    for ch in ALFABET:
        if ch not in urutan:
            urutan.append(ch)

    posisi = {ch: (i // UKURAN_GRID, i % UKURAN_GRID) for i, ch in enumerate(urutan)}
    return urutan, posisi


def tampilkan_grid(urutan: list[str]) -> str:
    """Kembalikan representasi teks bujursangkar 5 x 5 (untuk dicetak)."""
    baris = ["      kolom", "      0 1 2 3 4"]
    for r in range(UKURAN_GRID):
        isi = " ".join(urutan[r * UKURAN_GRID:(r + 1) * UKURAN_GRID])
        baris.append(f"  {r}   {isi}")
    return "\n".join(baris)


# =============================================================================
# 3. PENYIAPAN PLAINTEKS MENJADI BIGRAM
# =============================================================================

def siapkan_bigram(teks: str) -> list[str]:
    """
    Ubah teks menjadi daftar bigram sesuai aturan Playfair (materi hal. 41):
      1. buang semua spasi dan tanda baca
      2. ganti huruf J menjadi I
      3. tulis pesan dalam pasangan huruf
      4. jika ada pasangan huruf kembar, sisipkan X di tengahnya
      5. jika jumlah huruf ganjil, tambahkan X di akhir

    Contoh (materi hal. 42):
      "temui ibu nanti malam"
      -> temuixibunantimalamx
      -> te mu ix ib un an ti ma la mx
    """
    teks = normalisasi(teks)

    bigram: list[str] = []
    i = 0
    while i < len(teks):
        a = teks[i]
        if i + 1 < len(teks):
            b = teks[i + 1]
            if a == b:
                # huruf kembar: sisipkan pengisi, huruf kedua diproses ulang
                bigram.append(a + HURUF_PENGISI)
                i += 1
            else:
                bigram.append(a + b)
                i += 2
        else:
            # sisa satu huruf: tambahkan pengisi di akhir
            bigram.append(a + HURUF_PENGISI)
            i += 1
    return bigram


# =============================================================================
# 4. PLAYFAIR STANDAR (ALGORITMA ASLI, SEBAGAI PEMBANDING)
# =============================================================================

class PlayfairStandar:
    """
    Implementasi Playfair Cipher asli sesuai materi kuliah.

    Kelas ini TIDAK dimodifikasi sama sekali dan dipakai sebagai pembanding
    untuk membuktikan bahwa modifikasi PlayChain benar-benar mengubah perilaku
    algoritma.
    """

    def __init__(self, kunci: str):
        self.kunci = kunci
        self.grid, self.posisi = buat_grid(kunci)

    # -- enkripsi / dekripsi satu bigram (aturan asli) ------------------------
    def enkripsi_bigram(self, a: str, b: str) -> tuple[str, str]:
        """Terapkan tiga aturan Playfair untuk enkripsi satu bigram."""
        ra, ca = self.posisi[a]
        rb, cb = self.posisi[b]

        if ra == rb:
            # Aturan 1: satu baris -> geser ke kanan (siklik)
            return (self.grid[ra * UKURAN_GRID + (ca + 1) % UKURAN_GRID],
                    self.grid[rb * UKURAN_GRID + (cb + 1) % UKURAN_GRID])
        if ca == cb:
            # Aturan 2: satu kolom -> geser ke bawah (siklik)
            return (self.grid[((ra + 1) % UKURAN_GRID) * UKURAN_GRID + ca],
                    self.grid[((rb + 1) % UKURAN_GRID) * UKURAN_GRID + cb])
        # Aturan 3: tukar sudut persegi panjang
        return (self.grid[ra * UKURAN_GRID + cb],
                self.grid[rb * UKURAN_GRID + ca])

    def dekripsi_bigram(self, a: str, b: str) -> tuple[str, str]:
        """Terapkan tiga aturan Playfair untuk dekripsi satu bigram."""
        ra, ca = self.posisi[a]
        rb, cb = self.posisi[b]

        if ra == rb:
            # Aturan 1: satu baris -> geser ke kiri (siklik)
            return (self.grid[ra * UKURAN_GRID + (ca - 1) % UKURAN_GRID],
                    self.grid[rb * UKURAN_GRID + (cb - 1) % UKURAN_GRID])
        if ca == cb:
            # Aturan 2: satu kolom -> geser ke atas (siklik)
            return (self.grid[((ra - 1) % UKURAN_GRID) * UKURAN_GRID + ca],
                    self.grid[((rb - 1) % UKURAN_GRID) * UKURAN_GRID + cb])
        # Aturan 3: tukar sudut persegi panjang (sama dengan enkripsi)
        return (self.grid[ra * UKURAN_GRID + cb],
                self.grid[rb * UKURAN_GRID + ca])

    # -- enkripsi / dekripsi seluruh pesan -----------------------------------
    def enkripsi(self, teks: str) -> str:
        """Enkripsi teks. Mengembalikan string cipherteks tanpa spasi."""
        hasil = []
        for pasangan in siapkan_bigram(teks):
            c1, c2 = self.enkripsi_bigram(pasangan[0], pasangan[1])
            hasil.append(c1 + c2)
        return "".join(hasil)

    def dekripsi(self, cipherteks: str) -> str:
        """
        Dekripsi cipherteks.

        Hasil dekripsi masih memuat huruf pengisi X yang disisipkan pada
        tahap penyiapan bigram. Pembuangan X secara otomatis bersifat
        heuristik karena X juga huruf sah di dalam alfabet.
        """
        teks = normalisasi(cipherteks)
        if len(teks) % 2:
            raise ValueError("panjang cipherteks harus genap (kelipatan 2 huruf)")

        hasil = []
        for i in range(0, len(teks), 2):
            p1, p2 = self.dekripsi_bigram(teks[i], teks[i + 1])
            hasil.append(p1 + p2)
        return "".join(hasil)


# =============================================================================
# 5. PLAYCHAIN -- ALGORITMA MODIFIKASI
# =============================================================================

def offset_chaining(prev: tuple[int, int]) -> tuple[int, int]:
    """
    Turunkan pasangan offset dari ciphertext bigram sebelumnya.

    Nilai offset HARUS selalu berbeda satu sama lain (o1 != o2). Jaminan ini
    yang membuat sifat simetri AB/BA pada Playfair standar runtuh: jika
    o1 == o2, maka q(a,b) dan q(b,a) akan saling bertukar posisi dan
    cipherteksnya kembali simetris.

    Fungsi ini deterministik terhadap `prev`, sehingga proses dekripsi dapat
    menghitung offset yang sama persis dengan proses enkripsi.
    """
    o1, o2 = prev
    if o1 == o2:
        o2 = (o2 + 1) % N_HURUF
    return o1, o2


class PlayChain:
    """
    PlayChain.

    Sama seperti Playfair standar, ditambah state `prev` yang merantai
    bigram satu ke bigram berikutnya. Tiga aturan Playfair dipakai apa
    adanya melalui PlayfairStandar.
    """

    def __init__(self, kunci: str):
        self.kunci = kunci
        self.playfair = PlayfairStandar(kunci)
        self.grid = self.playfair.grid
        self.posisi = self.playfair.posisi
        self.iv = self._iv_dari_kunci(kunci)

    @staticmethod
    def _iv_dari_kunci(kunci: str) -> tuple[int, int]:
        """
        Turunkan nilai awal chaining (IV) secara deterministik dari kunci.

        IV dijamin memiliki dua komponen berbeda, sehingga bigram pertama
        pun sudah tidak simetris terhadap kebalikannya.
        """
        teks = normalisasi_kunci(kunci)
        h = 0
        for ch in teks:
            h = (h * 31 + INDEKS[ch]) % N_HURUF
        o1 = h % N_HURUF
        o2 = (h // N_HURUF + 7) % N_HURUF
        if o1 == o2:
            o2 = (o2 + 1) % N_HURUF
        return o1, o2

    # -- inti modifikasi: satu bigram dengan chaining -------------------------
    def enkripsi_bigram(self, p1: str, p2: str,
                        prev: tuple[int, int]) -> tuple[str, str]:
        """Enkripsi satu bigram dengan chaining. Mengembalikan (c1, c2)."""
        o1, o2 = offset_chaining(prev)
        q1 = ALFABET[(INDEKS[p1] + o1) % N_HURUF]
        q2 = ALFABET[(INDEKS[p2] + o2) % N_HURUF]
        return self.playfair.enkripsi_bigram(q1, q2)

    def dekripsi_bigram(self, c1: str, c2: str,
                        prev: tuple[int, int]) -> tuple[str, str]:
        """Dekripsi satu bigram dengan chaining. Mengembalikan (p1, p2)."""
        o1, o2 = offset_chaining(prev)
        q1, q2 = self.playfair.dekripsi_bigram(c1, c2)
        p1 = ALFABET[(INDEKS[q1] - o1) % N_HURUF]
        p2 = ALFABET[(INDEKS[q2] - o2) % N_HURUF]
        return p1, p2

    # -- enkripsi / dekripsi seluruh pesan -----------------------------------
    def enkripsi(self, teks: str) -> str:
        """Enkripsi teks dengan PlayChain."""
        hasil = []
        prev = self.iv
        for pasangan in siapkan_bigram(teks):
            c1, c2 = self.enkripsi_bigram(pasangan[0], pasangan[1], prev)
            hasil.append(c1 + c2)
            prev = (INDEKS[c1], INDEKS[c2])
        return "".join(hasil)

    def dekripsi(self, cipherteks: str) -> str:
        """
        Dekripsi cipherteks PlayChain.

        Sama seperti Playfair standar, hasil dekripsi masih memuat huruf
        pengisi X dari tahap penyiapan bigram.
        """
        teks = normalisasi(cipherteks)
        if len(teks) % 2:
            raise ValueError("panjang cipherteks harus genap (kelipatan 2 huruf)")

        hasil = []
        prev = self.iv
        for i in range(0, len(teks), 2):
            c1, c2 = teks[i], teks[i + 1]
            p1, p2 = self.dekripsi_bigram(c1, c2, prev)
            hasil.append(p1 + p2)
            prev = (INDEKS[c1], INDEKS[c2])
        return "".join(hasil)


# =============================================================================
# UJI CEPAT (dijalankan langsung: python playfair.py)
# =============================================================================

if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    KUNCI = "JALAN GANESHA SEPULUH"
    PESAN = "temui ibu nanti malam"

    print("=" * 68)
    print(" UJI CEPAT: PLAYCHAIN")
    print("=" * 68)

    std = PlayfairStandar(KUNCI)
    chain = PlayChain(KUNCI)

    print(f"\n Kunci : {KUNCI}")
    print(f" Grid  :\n{tampilkan_grid(std.grid)}")

    print(f"\n Pesan         : {PESAN}")
    print(f" Bigram        : {' '.join(siapkan_bigram(PESAN))}")

    ct_std = std.enkripsi(PESAN)
    ct_chain = chain.enkripsi(PESAN)
    print(f"\n Standar       : {' '.join(ct_std[i:i+2] for i in range(0, len(ct_std), 2))}")
    print(f" PlayChain     : {' '.join(ct_chain[i:i+2] for i in range(0, len(ct_chain), 2))}")

    print(f"\n Dekripsi std  : {std.dekripsi(ct_std)}")
    print(f" Dekripsi PC   : {chain.dekripsi(ct_chain)}")

    asli = "".join(siapkan_bigram(PESAN))
    print(f" Plainteks siap: {asli}")
    print(f" Round-trip std: {'OK' if std.dekripsi(ct_std) == asli else 'GAGAL'}")
    print(f" Round-trip PC : {'OK' if chain.dekripsi(ct_chain) == asli else 'GAGAL'}")

    print("\n" + "=" * 68)
    print(" BUKTI PERBAIKAN: SIFAT SIMETRI AB/BA")
    print("=" * 68)
    simetris_std = 0
    simetris_chain = 0
    for a in ALFABET:
        for b in ALFABET:
            c_ab = std.enkripsi_bigram(a, b)
            c_ba = std.enkripsi_bigram(b, a)
            if (c_ba[1] + c_ba[0]) == (c_ab[0] + c_ab[1]):
                simetris_std += 1

            d_ab = chain.enkripsi_bigram(a, b, chain.iv)
            d_ba = chain.enkripsi_bigram(b, a, chain.iv)
            if (d_ba[1] + d_ba[0]) == (d_ab[0] + d_ab[1]):
                simetris_chain += 1

    total = N_HURUF * N_HURUF
    print(f" Total pasangan bigram          : {total}")
    print(f" Simetris pada Playfair standar : {simetris_std} "
          f"({100.0 * simetris_std / total:.1f}%)")
    print(f" Simetris pada PlayChain        : {simetris_chain} "
          f"({100.0 * simetris_chain / total:.1f}%)")
    print(" Catatan: pada Playfair standar, seluruh 625 pasangan bersifat simetris")
    print("          karena ketiga aturannya memperlakukan kedua huruf secara")
    print("          setara. Pada PlayChain sifat itu hilang total, termasuk untuk")
    print("          pasangan berhuruf sama (AA, BB, ...), sebab o1 != o2.")
