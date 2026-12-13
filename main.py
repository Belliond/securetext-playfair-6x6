"""
=============================================================================
 PROGRAM UTAMA (CLI) — SECURETEXT
 Modified Playfair Cipher 6 x 6
=============================================================================

 Tugas Besar Mata Kuliah Kriptografi - Institut Teknologi Sumatera

 CARA MENJALANKAN
   python main.py

 Menu:
   1. Enkripsi pesan
   2. Dekripsi pesan
   3. Tampilkan matriks kunci 6 x 6
   4. Enkripsi berkas teks (+ metadata)
   5. Dekripsi berkas teks (membaca .meta.json)
   6. Jalankan pengujian (memanggil uji.py)
   0. Keluar
=============================================================================
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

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
# MENU 3: TAMPILKAN MATRIKS
# =============================================================================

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


# =============================================================================
# MENU 4 & 5: ENKRIPSI / DEKRIPSI BERKAS TEKS
# =============================================================================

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


# =============================================================================
# MENU 6: PENGUJIAN
# =============================================================================

def menu_uji() -> None:
    garis()
    print(" MENJALANKAN PENGUJIAN")
    garis()
    import uji
    uji.main()


# =============================================================================
# PROGRAM UTAMA
# =============================================================================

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


if __name__ == "__main__":
    main()
