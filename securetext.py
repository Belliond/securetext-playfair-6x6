"""
=============================================================================
 SECURETEXT
 Modified Playfair Cipher 6 x 6 (alfanumerik) dengan Filler Dinamis
=============================================================================

 Tugas Besar Mata Kuliah Kriptografi - Institut Teknologi Sumatera

 -----------------------------------------------------------------------
 MODIFIKASI TERHADAP PLAYFAIR STANDAR
 -----------------------------------------------------------------------
   1. Bujursangkar diperbesar dari 5 x 5 (25 huruf) menjadi 6 x 6
      (36 karakter), sehingga dapat memuat 26 huruf A-Z dan 10 angka 0-9.
   2. Filler pengisi TIDAK lagi tunggal (X), melainkan dipilih dinamis
      dari himpunan {X, Q, Z} agar tidak pernah sama dengan pasangannya.
   3. Format teks asli (spasi, tanda baca, dan huruf kecil) dipulihkan
      secara persis lewat metadata, sehingga round-trip tidak lagi
      heuristik seperti pada Playfair standar.

 Tiga aturan inti Playfair (baris, kolom, tukar sudut persegi panjang)
 TIDAK diubah sama sekali.

 -----------------------------------------------------------------------
 METADATA
 -----------------------------------------------------------------------
 Enkripsi mengembalikan (cipherteks, metadata). Dekripsi membutuhkan
 KEDUANYA. Metadata berbentuk JSON kompak:

   {"v":1,"sisip":[...],"buang":[[pos,char],...],"kecil":[...]}

   v     : versi format (selalu 1)
   sisip : indeks filler buatan di dalam teks yang sudah dipasangkan
   buang : daftar [posisi_di_teks_asli, karakter] yang dibuang saat normalisasi
   kecil : indeks (di dalam teks inti) yang aslinya berhuruf kecil

 CATATAN KEAMANAN
 Modul ini dibuat untuk keperluan pembelajaran. Cipher klasik ini TIDAK
 ditujukan untuk mengamankan data nyata. Metadata juga tidak memiliki
 proteksi integritas.
=============================================================================
"""

from __future__ import annotations

import json

# =============================================================================
# 1. KONSTANTA
# =============================================================================

SET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"  # 36 karakter unik
N = len(SET)          # 36
UKURAN = 6            # 6 x 6
FILLER = ("X", "Q", "Z")

INDEKS = {ch: i for i, ch in enumerate(SET)}


# =============================================================================
# 2. PEMBENTUKAN MATRIKS 6 x 6
# =============================================================================

def normalisasi_kunci(kunci: str) -> str:
    """
    Ubah kata kunci menjadi karakter A-Z dan 0-9 kapital tanpa duplikat.

    Urutan kemunculan pertama dipertahankan.
    """
    hasil: list[str] = []
    for ch in kunci.upper():
        if ch in SET and ch not in hasil:
            hasil.append(ch)
    return "".join(hasil)


def buat_matriks(kunci: str) -> tuple[list[str], dict[str, tuple[int, int]]]:
    """
    Bangun matriks 6 x 6 dari kata kunci.

    Isi: karakter unik kata kunci dulu, lalu sisa SET yang belum terpakai
    (urut huruf A-Z lalu angka 0-9), diisikan baris per baris.

    Mengembalikan (urutan, posisi):
      urutan : list 36 karakter, dibaca baris per baris
      posisi : kamus karakter -> (baris, kolom)
    """
    dasar = normalisasi_kunci(kunci)
    urutan = list(dasar)
    for ch in SET:
        if ch not in urutan:
            urutan.append(ch)
    posisi = {ch: (i // UKURAN, i % UKURAN) for i, ch in enumerate(urutan)}
    return urutan, posisi


def tampilkan_matriks(urutan: list[str]) -> str:
    """Kembalikan representasi teks matriks 6 x 6 (untuk dicetak)."""
    baris = ["       kolom", "       0 1 2 3 4 5"]
    for r in range(UKURAN):
        isi = " ".join(urutan[r * UKURAN:(r + 1) * UKURAN])
        baris.append(f"  baris {r}   {isi}")
    return "\n".join(baris)


# =============================================================================
# 3. NORMALISASI DAN PEMULIHAN FORMAT
# =============================================================================

def normalisasi(teks: str) -> tuple[str, list[list], list[int]]:
    """
    Pisahkan teks menjadi inti yang dapat dienkripsi beserta info format.

    Mengembalikan (teks_inti, buang, kecil):
      teks_inti : karakter A-Z / 0-9 kapital
      buang     : [[posisi_di_teks_asli, karakter], ...] untuk karakter
                  yang tidak didukung (spasi, tanda baca, dll.)
      kecil     : indeks di dalam teks_inti yang aslinya berhuruf kecil
    """
    hasil: list[str] = []
    buang: list[list] = []
    kecil: list[int] = []

    for i, ch in enumerate(teks):
        besar = ch.upper()
        if besar in SET:
            if ch.islower():
                kecil.append(len(hasil))
            hasil.append(besar)
        else:
            buang.append([i, ch])

    return "".join(hasil), buang, kecil


def pulihkan_format(teks_inti: str, buang: list[list], kecil: list[int]) -> str:
    """Susun ulang teks asli dari inti, karakter yang dibuang, dan info huruf kecil."""
    total = len(teks_inti) + len(buang)
    hasil: list[str | None] = [None] * total

    for pos, ch in buang:
        hasil[pos] = ch

    kecil_set = set(kecil)
    j = 0
    for i in range(total):
        if hasil[i] is None:
            ch = teks_inti[j]
            if j in kecil_set:
                ch = ch.lower()
            hasil[i] = ch
            j += 1

    return "".join(hasil)  # type: ignore[arg-type]


# =============================================================================
# 4. PENYIAPAN PASANGAN DAN FILLER DINAMIS
# =============================================================================

def pilih_filler(char: str) -> str:
    """Pilih filler pertama dari FILLER yang tidak sama dengan char."""
    for f in FILLER:
        if f != char:
            return f
    return FILLER[0]


def siapkan_pasangan(teks_inti: str) -> tuple[str, list[int]]:
    """
    Bentuk teks berpasangan dua karakter.

    - Dua karakter kembar dipisahkan dengan filler.
    - Jumlah ganjil ditambahi filler di akhir.

    Mengembalikan (teks_pad, sisip) dengan sisip = indeks tiap filler buatan.
    """
    hasil: list[str] = []
    sisip: list[int] = []
    i = 0
    n = len(teks_inti)

    while i < n:
        a = teks_inti[i]
        if i + 1 < n:
            b = teks_inti[i + 1]
            if a == b:
                hasil.append(a)
                sisip.append(len(hasil))
                hasil.append(pilih_filler(a))
                i += 1
            else:
                hasil.append(a)
                hasil.append(b)
                i += 2
        else:
            hasil.append(a)
            sisip.append(len(hasil))
            hasil.append(pilih_filler(a))
            i += 1

    return "".join(hasil), sisip


def buang_filler(teks_pad: str, sisip: list[int]) -> str:
    """Hapus karakter pada posisi filler sehingga inti asli kembali."""
    sisip_set = set(sisip)
    return "".join(ch for i, ch in enumerate(teks_pad) if i not in sisip_set)


# =============================================================================
# 5. KELAS SECURETEXT
# =============================================================================

class SecureText:
    """
    Implementasi Modified Playfair Cipher 6 x 6 alfanumerik.

    Hanya tiga aturan Playfair yang dipakai (baris, kolom, tukar sudut).
    Modifikasi terletak pada matriks 6 x 6, filler dinamis, dan metadata
    pemulihan format.
    """

    def __init__(self, kunci: str):
        if not normalisasi_kunci(kunci):
            raise ValueError(
                "kata kunci tidak boleh kosong dan harus memuat "
                "setidaknya satu huruf atau angka"
            )
        self.kunci = kunci
        self.grid, self.posisi = buat_matriks(kunci)

    # -- enkripsi / dekripsi satu bigram (tiga aturan Playfair) ------------

    def enkripsi_bigram(self, a: str, b: str) -> tuple[str, str]:
        """Terapkan tiga aturan Playfair untuk enkripsi satu pasangan."""
        ra, ca = self.posisi[a]
        rb, cb = self.posisi[b]

        if ra == rb:
            # Aturan 1: satu baris -> geser ke kanan (siklik)
            return (self.grid[ra * UKURAN + (ca + 1) % UKURAN],
                    self.grid[rb * UKURAN + (cb + 1) % UKURAN])
        if ca == cb:
            # Aturan 2: satu kolom -> geser ke bawah (siklik)
            return (self.grid[((ra + 1) % UKURAN) * UKURAN + ca],
                    self.grid[((rb + 1) % UKURAN) * UKURAN + cb])
        # Aturan 3: tukar sudut persegi panjang
        return (self.grid[ra * UKURAN + cb],
                self.grid[rb * UKURAN + ca])

    def dekripsi_bigram(self, a: str, b: str) -> tuple[str, str]:
        """Terapkan tiga aturan Playfair untuk dekripsi satu pasangan."""
        ra, ca = self.posisi[a]
        rb, cb = self.posisi[b]

        if ra == rb:
            # Aturan 1 dibalik: geser ke kiri (siklik)
            return (self.grid[ra * UKURAN + (ca - 1) % UKURAN],
                    self.grid[rb * UKURAN + (cb - 1) % UKURAN])
        if ca == cb:
            # Aturan 2 dibalik: geser ke atas (siklik)
            return (self.grid[((ra - 1) % UKURAN) * UKURAN + ca],
                    self.grid[((rb - 1) % UKURAN) * UKURAN + cb])
        # Aturan 3: sama dengan enkripsi (involutif)
        return (self.grid[ra * UKURAN + cb],
                self.grid[rb * UKURAN + ca])

    # -- enkripsi / dekripsi seluruh pesan --------------------------------

    def enkripsi(self, teks: str) -> tuple[str, dict]:
        """
        Enkripsi teks. Mengembalikan (cipherteks, metadata).

        Melempar ValueError bila teks tidak memuat karakter yang didukung.
        """
        inti, buang, kecil = normalisasi(teks)
        if not inti:
            raise ValueError(
                "teks tidak boleh kosong dan harus memuat huruf atau angka"
            )

        pad, sisip = siapkan_pasangan(inti)

        hasil: list[str] = []
        for i in range(0, len(pad), 2):
            c1, c2 = self.enkripsi_bigram(pad[i], pad[i + 1])
            hasil.append(c1 + c2)

        metadata = {"v": 1, "sisip": sisip, "buang": buang, "kecil": kecil}
        return "".join(hasil), metadata

    def dekripsi(self, cipherteks: str, metadata: dict) -> str:
        """
        Dekripsi cipherteks memakai metadata. Mengembalikan plainteks asli.

        Melempar ValueError bila cipherteks memuat karakter di luar SET atau
        panjangnya ganjil.
        """
        bersih = "".join(ch for ch in cipherteks.upper() if not ch.isspace())
        if not bersih:
            raise ValueError("cipherteks tidak boleh kosong")
        if any(ch not in SET for ch in bersih):
            raise ValueError(
                "cipherteks memuat karakter di luar huruf A-Z dan angka 0-9"
            )
        if len(bersih) % 2:
            raise ValueError(
                f"panjang cipherteks harus genap, tetapi {len(bersih)} karakter"
            )

        hasil: list[str] = []
        for i in range(0, len(bersih), 2):
            p1, p2 = self.dekripsi_bigram(bersih[i], bersih[i + 1])
            hasil.append(p1 + p2)
        pad = "".join(hasil)

        inti = buang_filler(pad, metadata.get("sisip", []))
        return pulihkan_format(inti, metadata.get("buang", []),
                               metadata.get("kecil", []))


# =============================================================================
# 6. UTILITAS METADATA
# =============================================================================

def metadata_ke_teks(m: dict) -> str:
    """Ubah metadata menjadi JSON kompak (untuk ditampilkan atau dikirim)."""
    return json.dumps(m, ensure_ascii=False, separators=(",", ":"))


def metadata_dari_teks(s: str) -> dict:
    """Baca metadata dari JSON. Melempar ValueError bila bukan objek JSON."""
    data = json.loads(s)
    if not isinstance(data, dict):
        raise ValueError("metadata harus berupa objek JSON")
    return data


# =============================================================================
# TITIK MASUK
#   python securetext.py        -> program interaktif (menu, sama dengan main.py)
#   python securetext.py demo   -> uji cepat modul inti
# =============================================================================

def demo() -> None:
    KUNCI = "KRIPTOGRAFI"
    st = SecureText(KUNCI)

    print("=" * 68)
    print(" UJI CEPAT: SECURETEXT (Modified Playfair 6 x 6)")
    print("=" * 68)
    print(f"\n Kunci : {KUNCI}")
    print(f" Matriks:\n{tampilkan_matriks(st.grid)}")

    for pesan in ("BALLOON", "Halo, Dunia!", "XEROX ZOO QUEUE 2026"):
        ct, meta = st.enkripsi(pesan)
        balik = st.dekripsi(ct, meta)
        print(f"\n Plainteks : {pesan!r}")
        print(f" Cipherteks: {ct}")
        print(f" Metadata  : {metadata_ke_teks(meta)}")
        print(f" Dekripsi  : {balik!r}")
        print(f" Round-trip: {'OK' if balik == pesan else 'GAGAL'}")


if __name__ == "__main__":
    import sys

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    if "demo" in sys.argv[1:]:
        demo()
    else:
        from main import main
        main()
