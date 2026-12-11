"""
Transkrip contoh penggunaan SecureText lewat modul inti (bahan laporan).
Jalankan: python dok/demo_cli.py
"""

import sys

from securetext import (SecureText, metadata_ke_teks, normalisasi,
                        siapkan_pasangan, tampilkan_matriks)

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def garis(karakter="=", panjang=68):
    print(karakter * panjang)


garis()
print(" SECURETEXT — contoh penggunaan modul inti")
garis()

KUNCI = "KRIPTOGRAFI"
st = SecureText(KUNCI)

print(f"\nKata kunci : {KUNCI}")
print(f"Matriks    :\n{tampilkan_matriks(st.grid)}")

for pesan in ("BALLOON", "Halo, Dunia! 2026"):
    inti, buang, kecil = normalisasi(pesan)
    pad, sisip = siapkan_pasangan(inti)
    ct, meta = st.enkripsi(pesan)
    balik = st.dekripsi(ct, meta)

    garis("-")
    print(f"Plainteks    : {pesan}")
    print(f"Teks inti    : {inti}")
    print(f"Setelah pad  : {' '.join(pad[i:i+2] for i in range(0, len(pad), 2))}")
    print(f"Cipherteks   : {ct}")
    print(f"Metadata     : {metadata_ke_teks(meta)}")
    print(f"Dekripsi     : {balik}")
    print(f"Verifikasi   : {'OK' if balik == pesan else 'GAGAL'}")

garis()
