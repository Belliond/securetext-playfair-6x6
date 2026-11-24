"""
=============================================================================
 PROGRAM UTAMA (CLI)
 PlayChain
=============================================================================

 Tugas Besar Mata Kuliah Kriptografi - Institut Teknologi Sumatera

 -----------------------------------------------------------------------
 CARA MENJALANKAN
 -----------------------------------------------------------------------
   python main.py

 Menu:
   1. Enkripsi pesan
   2. Dekripsi pesan
   3. Tampilkan bujursangkar kunci
   4. Enkripsi file teks
   5. Dekripsi file teks
   6. Jalankan pengujian lengkap (memanggil uji.py)
   0. Keluar
=============================================================================
"""

from __future__ import annotations

import sys
from pathlib import Path

from playfair import PlayChain, PlayfairStandar, siapkan_bigram, tampilkan_grid

KUNCI_BAWAAN = "JALAN GANESHA SEPULUH"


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
    """Kelompokkan cipherteks menjadi blok n huruf agar mudah dibaca."""
    return " ".join(teks[i:i + n] for i in range(0, len(teks), n))


def format_bigram(teks: str) -> str:
    return " ".join(teks[i:i + 2] for i in range(0, len(teks), 2))


# =============================================================================
# MENU 1 & 2: ENKRIPSI / DEKRIPSI PESAN
# =============================================================================

def menu_enkripsi() -> None:
    garis()
    print(" ENKRIPSI PESAN")
    garis()

    kunci = baca(f" Kunci (Enter = '{KUNCI_BAWAAN}') : ").strip() or KUNCI_BAWAAN
    pesan = baca(" Plainteks : ").strip()
    while not pesan:
        print("  ! plainteks tidak boleh kosong")
        pesan = baca(" Plainteks : ").strip()

    pilih = baca(" Algoritma [1 = PlayChain (modifikasi), 2 = Playfair standar] (Enter = 1) : ").strip()
    chain = pilih != "2"

    cipher = PlayChain(kunci) if chain else PlayfairStandar(kunci)
    nama = "PlayChain (modifikasi)" if chain else "Playfair Standar"

    bigram = siapkan_bigram(pesan)
    harapan = "".join(bigram)
    hasil = cipher.enkripsi(pesan)

    garis("-")
    print(f" Algoritma      : {nama}")
    print(f" Kunci          : {kunci}")
    print(f" Bujursangkar   :")
    print(tampilkan_grid(cipher.grid))
    garis("-")
    print(f" Plainteks asli : {pesan}")
    print(f" Setelah proses : {harapan}")
    print(f" Bigram         : {format_bigram(harapan)}")
    garis("-")
    print(f" CIPHERTEKS     : {hasil}")
    print(f" Dikelompokkan  : {kelompokkan(hasil, 5)}")
    garis("-")

    verifikasi = cipher.dekripsi(hasil)
    status = "OK" if verifikasi == harapan else "GAGAL"
    print(f" Verifikasi dekripsi : {status}")
    if status == "OK":
        print(f" Hasil dekripsi      : {verifikasi}")


def menu_dekripsi() -> None:
    garis()
    print(" DEKRIPSI PESAN")
    garis()

    kunci = baca(f" Kunci (Enter = '{KUNCI_BAWAAN}') : ").strip() or KUNCI_BAWAAN
    cipherteks = baca(" Cipherteks : ").strip()

    pilih = baca(" Algoritma [1 = PlayChain (modifikasi), 2 = Playfair standar] (Enter = 1) : ").strip()
    chain = pilih != "2"

    cipher = PlayChain(kunci) if chain else PlayfairStandar(kunci)
    nama = "PlayChain (modifikasi)" if chain else "Playfair Standar"

    try:
        hasil = cipher.dekripsi(cipherteks)
    except ValueError as err:
        print(f"\n  ! cipherteks tidak valid: {err}")
        return

    garis("-")
    print(f" Algoritma      : {nama}")
    print(f" Kunci          : {kunci}")
    garis("-")
    print(f" CIPHERTEKS     : {cipherteks}")
    print(f" HASIL DEKRIPSI : {hasil}")
    print(f" Dikelompokkan  : {kelompokkan(hasil, 5)}")
    garis("-")
    print(" Catatan: huruf X di dalam hasil bisa berasal dari dua sumber, yaitu")
    print("          huruf X asli pada plainteks, atau huruf pengisi yang")
    print("          disisipkan otomatis pada tahap penyiapan bigram (untuk")
    print("          memisahkan huruf kembar dan untuk padding di akhir pesan).")
    print("          Karena X juga huruf yang sah, pembuangan otomatis bersifat")
    print("          heuristik sehingga hasil di atas ditampilkan apa adanya.")


# =============================================================================
# MENU 3: TAMPILKAN BUJURSANGKAR
# =============================================================================

def menu_grid() -> None:
    garis()
    print(" BUJURSANGKAR KUNCI 5 x 5")
    garis()

    kunci = baca(f" Kunci (Enter = '{KUNCI_BAWAAN}') : ").strip() or KUNCI_BAWAAN
    cipher = PlayfairStandar(kunci)

    print(f"\n Kunci : {kunci}")
    print(f" Proses: buang huruf berulang dan huruf J, lalu sambung huruf yang belum ada")
    print(f" Hasil : {''.join(cipher.grid)}")
    print()
    print(tampilkan_grid(cipher.grid))

    if isinstance(cipher, PlayfairStandar):
        chain = PlayChain(kunci)
        print(f"\n Nilai awal chaining (IV) yang diturunkan dari kunci: {chain.iv}")


# =============================================================================
# MENU 4 & 5: ENKRIPSI / DEKRIPSI FILE TEKS
# =============================================================================

def menu_file(mode: str) -> None:
    """mode: 'enkripsi' atau 'dekripsi'."""
    garis()
    print(f" {mode.upper()} FILE TEKS")
    garis()

    jalur_masuk = baca(" Nama file masukan : ").strip().strip('"')
    if not Path(jalur_masuk).is_file():
        print(f"\n  ! file tidak ditemukan: {jalur_masuk}")
        return

    kunci = baca(f" Kunci (Enter = '{KUNCI_BAWAAN}') : ").strip() or KUNCI_BAWAAN
    jalur_keluar = baca(" Nama file keluaran : ").strip().strip('"')
    if not jalur_keluar:
        print("\n  ! nama file keluaran tidak boleh kosong")
        return

    pilih = baca(" Algoritma [1 = PlayChain (modifikasi), 2 = Playfair standar] (Enter = 1) : ").strip()
    cipher = PlayChain(kunci) if pilih != "2" else PlayfairStandar(kunci)

    try:
        isi = Path(jalur_masuk).read_text(encoding="utf-8", errors="replace")
    except OSError as err:
        print(f"\n  ! gagal membaca file: {err}")
        return

    try:
        hasil = cipher.enkripsi(isi) if mode == "enkripsi" else cipher.dekripsi(isi)
    except ValueError as err:
        print(f"\n  ! proses gagal: {err}")
        return

    try:
        Path(jalur_keluar).write_text(hasil, encoding="utf-8")
    except OSError as err:
        print(f"\n  ! gagal menulis file: {err}")
        return

    print()
    garis("-")
    print(f" File masukan  : {jalur_masuk}")
    print(f" File keluaran : {jalur_keluar}")
    print(f" Ukuran masuk  : {len(isi)} karakter")
    print(f" Ukuran keluar : {len(hasil)} karakter")
    print(" Selesai.")


# =============================================================================
# MENU 6: PENGUJIAN LENGKAP
# =============================================================================

def menu_uji() -> None:
    garis()
    print(" MENJALANKAN PENGUJIAN LENGKAP")
    garis()
    print(" Modul uji.py akan dijalankan. Keluarannya cukup panjang.\n")

    import uji
    uji.main()


# =============================================================================
# PROGRAM UTAMA
# =============================================================================

MENU = """
 1. Enkripsi pesan
 2. Dekripsi pesan
 3. Tampilkan bujursangkar kunci
 4. Enkripsi file teks
 5. Dekripsi file teks
 6. Jalankan pengujian lengkap
 0. Keluar
"""


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    while True:
        garis()
        print(" PLAYCHAIN")
        print(" Modifikasi Playfair Cipher dengan Chaining Aditif")
        print(" Tugas Besar Kriptografi - Institut Teknologi Sumatera")
        garis()
        print(MENU)

        pilihan = baca(" Pilihan : ").strip()

        if pilihan == "1":
            menu_enkripsi()
        elif pilihan == "2":
            menu_dekripsi()
        elif pilihan == "3":
            menu_grid()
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
