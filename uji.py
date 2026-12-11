"""
=============================================================================
 MODUL PENGUJIAN SECURETEXT
 Sepuluh kasus uji sesuai rancangan
=============================================================================

 Tugas Besar Mata Kuliah Kriptografi - Institut Teknologi Sumatera

 Fungsi jalankan() mengembalikan kamus {nama_kasus: bool} dan dipakai baik
 oleh pengujian otomatis (tes.py) maupun sebagai bahan Bab IV laporan.
 Jalankan langsung: python uji.py
=============================================================================
"""

from __future__ import annotations

import random
import sys

from securetext import SET, SecureText, buat_matriks

KUNCI = "KRIPTOGRAFI"
KUNCI_LAIN = "RAHASIA"


# =============================================================================
# SEPULUH KASUS UJI
# =============================================================================

def kasus_1_roundtrip_biasa() -> bool:
    s = SecureText(KUNCI)
    ct, meta = s.enkripsi("BALLOON")
    return s.dekripsi(ct, meta) == "BALLOON" and ct != "BALLOON"


def kasus_2_roundtrip_angka() -> bool:
    s = SecureText(KUNCI)
    teks = "ITERA 2026"
    ct, meta = s.enkripsi(teks)
    return s.dekripsi(ct, meta) == teks


def kasus_3_karakter_kembar() -> bool:
    s = SecureText(KUNCI)
    ct, meta = s.enkripsi("BALLOON")
    # pasangan LL harus dipisah satu filler
    return meta["sisip"] == [3] and s.dekripsi(ct, meta) == "BALLOON"


def kasus_4_panjang_ganjil() -> bool:
    s = SecureText(KUNCI)
    # "GANJIL" 6 karakter (genap) -> tanpa padding
    ct_genap, meta_genap = s.enkripsi("GANJIL")
    # "GANJI" 5 karakter (ganjil) -> satu filler padding
    ct_ganjil, meta_ganjil = s.enkripsi("GANJI")
    return (not meta_genap["sisip"]
            and s.dekripsi(ct_genap, meta_genap) == "GANJIL"
            and len(meta_ganjil["sisip"]) == 1
            and s.dekripsi(ct_ganjil, meta_ganjil) == "GANJI")


def kasus_5_filler_asli_tidak_termakan() -> bool:
    s = SecureText(KUNCI)
    teks = "XEROX ZOO QUEUE 2026"
    ct, meta = s.enkripsi(teks)
    return s.dekripsi(ct, meta) == teks


def kasus_6_kunci_berulang_matriks_penuh() -> bool:
    urutan, _ = buat_matriks("AAAA-1111")
    return len(urutan) == 36 and sorted(urutan) == sorted(SET)


def kasus_7_masukan_kosong_ditolak() -> bool:
    try:
        SecureText("")
    except ValueError:
        pass
    else:
        return False
    try:
        SecureText(KUNCI).enkripsi("!!!")
    except ValueError:
        return True
    return False


def kasus_8_kunci_berbeda_hasil_beda() -> bool:
    benar = SecureText(KUNCI)
    salah = SecureText(KUNCI_LAIN)
    ct, meta = benar.enkripsi("BALLOON")
    hasil = salah.dekripsi(ct, meta)
    return hasil != "BALLOON"


def kasus_9_roundtrip_persis() -> bool:
    s = SecureText(KUNCI)
    teks = "Halo, Dunia! Apa kabar? 2026."
    ct, meta = s.enkripsi(teks)
    return s.dekripsi(ct, meta) == teks


def kasus_10_matriks_kebal_di_kunci_acak() -> bool:
    rng = random.Random(1234)
    for _ in range(200):
        panjang = rng.randint(1, 20)
        kunci = "".join(rng.choice(SET + " !@#") for _ in range(panjang))
        if not any(c in SET for c in kunci):
            continue
        urutan, _ = buat_matriks(kunci)
        if len(urutan) != 36 or sorted(urutan) != sorted(SET):
            return False
    return True


KASUS = [
    ("Round-trip teks huruf biasa", kasus_1_roundtrip_biasa),
    ("Round-trip teks berisi angka", kasus_2_roundtrip_angka),
    ("Dua karakter sama berurutan (filler)", kasus_3_karakter_kembar),
    ("Panjang ganjil (padding)", kasus_4_panjang_ganjil),
    ("Plainteks memuat X / Q / Z asli", kasus_5_filler_asli_tidak_termakan),
    ("Kata kunci berulang -> matriks 36 unik", kasus_6_kunci_berulang_matriks_penuh),
    ("Kunci / teks kosong ditolak", kasus_7_masukan_kosong_ditolak),
    ("Dekripsi dengan kunci berbeda -> hasil berbeda", kasus_8_kunci_berbeda_hasil_beda),
    ("Round-trip persis (spasi, tanda baca, huruf kecil)", kasus_9_roundtrip_persis),
    ("Kekebalan matriks pada 200 kata kunci acak", kasus_10_matriks_kebal_di_kunci_acak),
]


def jalankan() -> dict[str, bool]:
    """Jalankan sepuluh kasus uji. Kembalikan {nama_kasus: lulus}."""
    hasil: dict[str, bool] = {}
    for nama, fungsi in KASUS:
        try:
            hasil[nama] = bool(fungsi())
        except Exception:
            hasil[nama] = False
    return hasil


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    print("=" * 74)
    print(" PENGUJIAN SECURETEXT - MODIFIED PLAYFAIR 6 x 6")
    print("=" * 74)
    print(f"\n Kunci uji : {KUNCI}")
    print(f" Matriks   : {''.join(buat_matriks(KUNCI)[0])}\n")
    print(f" {'No':>2}  {'Kasus Uji':<50} {'Hasil':>6}")
    print(f" {'-' * 2}  {'-' * 50} {'-' * 6}")

    hasil = jalankan()
    semua = True
    for i, (nama, lulus) in enumerate(hasil.items(), 1):
        semua = semua and lulus
        print(f" {i:>2}  {nama:<50} {'LULUS' if lulus else 'GAGAL':>6}")

    print(f"\n Kesimpulan: {'SELURUH 10 KASUS LULUS' if semua else 'ADA KASUS GAGAL'}")
    print("=" * 74)


if __name__ == "__main__":
    main()
