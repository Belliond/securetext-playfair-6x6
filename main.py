"""
=============================================================================
 PROGRAM UTAMA (CLI) — SECURETEXT
 Modified Playfair Cipher 6 x 6
=============================================================================

 Tugas Besar Mata Kuliah Kriptografi - Institut Teknologi Sumatera

 CARA MENJALANKAN
   python main.py        (atau: python securetext.py)

 Menu:
   1. Enkripsi pesan
   2. Dekripsi pesan
   0. Keluar
=============================================================================
"""

from __future__ import annotations

import json
import sys

from securetext import (SecureText, metadata_dari_teks, metadata_ke_teks,
                        normalisasi, siapkan_pasangan, tampilkan_matriks)

KUNCI_BAWAAN = "KRIPTOGRAFI"


# =============================================================================
# FUNGSI PEMBUNGKUS (dipakai juga oleh pengujian)
# =============================================================================

def enkripsi(kunci: str, teks: str) -> tuple[str, dict]:
    """Enkripsi teks. Mengembalikan (cipherteks, metadata)."""
    return SecureText(kunci).enkripsi(teks)


def dekripsi(kunci: str, cipherteks: str, metadata: dict) -> str:
    """Dekripsi cipherteks memakai metadata."""
    return SecureText(kunci).dekripsi(cipherteks, metadata)


# =============================================================================
# UTILITAS INPUT
# =============================================================================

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


# =============================================================================
# MENU 1: ENKRIPSI PESAN
# =============================================================================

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


# =============================================================================
# MENU 2: DEKRIPSI PESAN
# =============================================================================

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


# =============================================================================
# PROGRAM UTAMA
# =============================================================================

MENU = """
 1. Enkripsi pesan
 2. Dekripsi pesan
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
        elif pilihan == "0":
            print("\n Selesai.")
            return
        else:
            print("\n  ! pilihan tidak dikenali")


if __name__ == "__main__":
    main()
