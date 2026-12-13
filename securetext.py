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
import sys
from pathlib import Path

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
# 7. ANTARMUKA BARIS PERINTAH (CLI)
# =============================================================================

KUNCI_BAWAAN = "KRIPTOGRAFI"


def enkripsi(kunci: str, teks: str) -> tuple[str, dict]:
    """Enkripsi teks. Mengembalikan (cipherteks, metadata)."""
    return SecureText(kunci).enkripsi(teks)


def dekripsi(kunci: str, cipherteks: str, metadata: dict) -> str:
    """Dekripsi cipherteks memakai metadata."""
    return SecureText(kunci).dekripsi(cipherteks, metadata)


def baca(prompt: str) -> str:
    """input() yang aman: keluar rapi bila input ditutup (Ctrl+Z / Ctrl+D)."""
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print("\n Selesai.")
        raise SystemExit


def garis(karakter: str = "=", panjang: int = 68) -> None:
    print(karakter * panjang)


def kelompokkan(teks: str, n: int = 5) -> str:
    """Kelompokkan cipherteks menjadi blok n karakter agar mudah dibaca."""
    return " ".join(teks[i:i + n] for i in range(0, len(teks), n))


def format_pasangan(teks: str) -> str:
    return " ".join(teks[i:i + 2] for i in range(0, len(teks), 2))


def menu_enkripsi() -> None:
    garis()
    print(" ENKRIPSI PESAN")
    garis()

    kunci = baca(f" Kunci (Enter = '{KUNCI_BAWAAN}') : ").strip() or KUNCI_BAWAAN
    pesan = baca(" Plainteks : ").strip()

    try:
        ct, meta = enkripsi(kunci, pesan)
    except ValueError as err:
        print(f"\n  ! gagal: {err}")
        return

    garis("-")
    print(f" Kunci          : {kunci}")
    print(" Matriks        :")
    print(tampilkan_matriks(SecureText(kunci).grid))
    garis("-")
    print(f" Plainteks asli : {pesan}")
    inti = normalisasi(pesan)[0]
    pad, _ = siapkan_pasangan(inti)
    print(f" Teks inti      : {inti}")
    print(f" Setelah proses : {format_pasangan(pad)}")
    garis("-")
    print(f" CIPHERTEKS     : {ct}")
    print(f" Dikelompokkan  : {kelompokkan(ct)}")
    print(f" METADATA       : {metadata_ke_teks(meta)}")
    garis("-")

    balik = dekripsi(kunci, ct, meta)
    print(f" Verifikasi dekripsi : {'OK' if balik == pesan else 'GAGAL'}")
    if balik == pesan:
        print(f" Hasil dekripsi      : {balik}")


def menu_dekripsi() -> None:
    garis()
    print(" DEKRIPSI PESAN")
    garis()

    kunci = baca(f" Kunci (Enter = '{KUNCI_BAWAAN}') : ").strip() or KUNCI_BAWAAN
    cipherteks = baca(" Cipherteks : ").strip()
    mentah = baca(" Metadata (JSON) : ").strip()

    try:
        metadata = metadata_dari_teks(mentah)
    except (ValueError, json.JSONDecodeError) as err:
        print(f"\n  ! metadata tidak sah: {err}")
        return

    try:
        hasil = dekripsi(kunci, cipherteks, metadata)
    except ValueError as err:
        print(f"\n  ! cipherteks tidak valid: {err}")
        return

    garis("-")
    print(f" Kunci          : {kunci}")
    print(f" CIPHERTEKS     : {cipherteks}")
    print(f" HASIL DEKRIPSI : {hasil}")
    garis("-")


def menu_matriks() -> None:
    garis()
    print(" MATRIKS KUNCI 6 x 6")
    garis()

    kunci = baca(f" Kunci (Enter = '{KUNCI_BAWAAN}') : ").strip() or KUNCI_BAWAAN
    try:
        st = SecureText(kunci)
    except ValueError as err:
        print(f"\n  ! gagal: {err}")
        return

    print(f"\n Kunci : {kunci}")
    print(" Proses: ambil karakter unik kunci, lalu sambung sisa A-Z dan 0-9")
    print(f" Hasil : {''.join(st.grid)}")
    print()
    print(tampilkan_matriks(st.grid))


def menu_file(mode: str) -> None:
    """mode: 'enkripsi' atau 'dekripsi'."""
    garis()
    print(f" {mode.upper()} BERKAS TEKS")
    garis()

    jalur_masuk = baca(" Nama berkas masukan : ").strip().strip('"')
    if not Path(jalur_masuk).is_file():
        print(f"\n  ! berkas tidak ditemukan: {jalur_masuk}")
        return

    kunci = baca(f" Kunci (Enter = '{KUNCI_BAWAAN}') : ").strip() or KUNCI_BAWAAN

    try:
        isi = Path(jalur_masuk).read_text(encoding="utf-8", errors="replace")
    except OSError as err:
        print(f"\n  ! gagal membaca berkas: {err}")
        return

    if mode == "enkripsi":
        jalur_keluar = baca(" Nama berkas keluaran : ").strip().strip('"')
        if not jalur_keluar:
            print("\n  ! nama berkas keluaran tidak boleh kosong")
            return
        try:
            ct, meta = enkripsi(kunci, isi)
        except ValueError as err:
            print(f"\n  ! proses gagal: {err}")
            return
        try:
            Path(jalur_keluar).write_text(ct, encoding="utf-8")
            Path(jalur_keluar + ".meta.json").write_text(
                metadata_ke_teks(meta), encoding="utf-8")
        except OSError as err:
            print(f"\n  ! gagal menulis berkas: {err}")
            return
        print()
        garis("-")
        print(f" Berkas masukan  : {jalur_masuk}")
        print(f" Berkas keluaran : {jalur_keluar}")
        print(f" Metadata        : {jalur_keluar}.meta.json")
        print(f" Ukuran keluar   : {len(ct)} karakter")
        print(" Selesai.")
        return

    # mode dekripsi: metadata dibaca dari berkas pendamping
    jalur_meta = jalur_masuk + ".meta.json"
    if not Path(jalur_meta).is_file():
        print(f"\n  ! berkas metadata tidak ditemukan: {jalur_meta}")
        return

    jalur_keluar = baca(" Nama berkas keluaran : ").strip().strip('"')
    if not jalur_keluar:
        print("\n  ! nama berkas keluaran tidak boleh kosong")
        return

    try:
        metadata = metadata_dari_teks(
            Path(jalur_meta).read_text(encoding="utf-8"))
        hasil = dekripsi(kunci, isi, metadata)
    except (ValueError, json.JSONDecodeError) as err:
        print(f"\n  ! proses gagal: {err}")
        return

    try:
        Path(jalur_keluar).write_text(hasil, encoding="utf-8")
    except OSError as err:
        print(f"\n  ! gagal menulis berkas: {err}")
        return

    print()
    garis("-")
    print(f" Berkas masukan  : {jalur_masuk}")
    print(f" Berkas keluaran : {jalur_keluar}")
    print(f" Ukuran keluar   : {len(hasil)} karakter")
    print(" Selesai.")


def menu_uji() -> None:
    garis()
    print(" MENJALANKAN PENGUJIAN")
    garis()
    import uji
    uji.main()


MENU = """
 1. Enkripsi pesan
 2. Dekripsi pesan
 3. Tampilkan matriks kunci
 4. Enkripsi berkas teks
 5. Dekripsi berkas teks
 6. Jalankan pengujian
 0. Keluar
"""


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    while True:
        garis()
        print(" SECURETEXT")
        print(" Modified Playfair Cipher 6 x 6 (A-Z + 0-9)")
        print(" Tugas Besar Kriptografi - Institut Teknologi Sumatera")
        garis()
        print(MENU)

        pilihan = baca(" Pilihan : ").strip()

        if pilihan == "1":
            menu_enkripsi()
        elif pilihan == "2":
            menu_dekripsi()
        elif pilihan == "3":
            menu_matriks()
        elif pilihan == "4":
            menu_file("enkripsi")
        elif pilihan == "5":
            menu_file("dekripsi")
        elif pilihan == "6":
            menu_uji()
        elif pilihan == "0":
            print("\n Selesai.")
            return
        else:
            print("\n  ! pilihan tidak dikenali")


# =============================================================================
# TITIK MASUK
#   python securetext.py        -> program interaktif (menu)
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
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    if "demo" in sys.argv[1:]:
        demo()
    else:
        main()
