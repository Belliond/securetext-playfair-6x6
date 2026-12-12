"""
=============================================================================
 SIMULASI SERANGAN — SECURETEXT
 Modified Playfair Cipher 6 x 6
=============================================================================

 Tugas Besar Mata Kuliah Kriptografi - Institut Teknologi Sumatera

 Mendemokan dua kelas serangan terhadap skema SecureText:

   MODE 1 - SERANGAN BERHASIL
     Serangan PASIF: metadata (buang, kecil) tidak terproteksi, jadi
     penyerang tanpa kunci dapat menyusun kerangka plainteks.
     Serangan AKTIF: mengubah metadata membuat plainteks hasil dekripsi
     berubah tanpa galat apa pun.

   MODE 2 - SERANGAN GAGAL
     Brute force kunci: ruang 36! terlalu besar untuk ditelusuri.
     Ciphertext-only tanpa kunci benar: hasilnya sampah.

 Jalankan: python serangan.py

 CATATAN: modul ini hanya memanggil securetext.py; algoritma inti tidak
 diubah. Seluruh kelemahan berasal dari metadata tanpa proteksi integritas.
=============================================================================
"""

from __future__ import annotations

import math
import sys

from securetext import SET, SecureText, metadata_ke_teks

KUNCI = "KRIPTOGRAFI"
KUNCI_SALAH = "SALAH"
PESAN = "Halo, Dunia!"
TRANSFER = "Transfer 500"


# =============================================================================
# 1. SERANGAN PASIF: KERANGKA PLAINTEKS
# =============================================================================

def kerangka(cipherteks: str, metadata: dict) -> str:
    """
    Susun kerangka plainteks dari metadata tanpa kunci.

    'X' = posisi huruf kapital, 'x' = posisi huruf kecil, sedangkan spasi
    dan tanda baca dikembalikan apa adanya. Huruf/angka aslinya tetap
    rahasia karena tidak bisa dibaca tanpa kunci.

    Logika ini identik dengan Kripto.kerangka di web/kripto.js.
    """
    buang = {p: c for p, c in metadata.get("buang", [])}
    kecil = set(metadata.get("kecil", []))
    inti_len = len(cipherteks) - len(metadata.get("sisip", []))
    total = inti_len + len(buang)

    hasil: list[str] = []
    inti = 0
    for i in range(total):
        if i in buang:
            hasil.append(buang[i])
        else:
            hasil.append("x" if inti in kecil else "X")
            inti += 1
    return "".join(hasil)


# =============================================================================
# 2. MODE 1: SERANGAN BERHASIL
# =============================================================================

def serangan_berhasil(kunci: str = KUNCI) -> dict:
    """
    Jalankan serangan pasif dan aktif terhadap satu pesan.

    Mengembalikan nilai antara yang dipakai CLI dan uji: pesan, cipherteks,
    metadata_teks, kerangka, tiga hasil tamper metadata, serta vektor
    transfer.
    """
    st = SecureText(kunci)

    # -- pasif: bocornya kerangka plainteks ------------------------------
    cipherteks, meta = st.enkripsi(PESAN)

    # -- aktif: ubah metadata buang '!' -> '?' ---------------------------
    meta_buang = dict(meta, buang=[[p, "?" if c == "!" else c]
                                   for p, c in meta["buang"]])
    tamper_buang = st.dekripsi(cipherteks, meta_buang)

    # -- aktif: hapus daftar sisip (filler tak dibuang) ------------------
    meta_sisip = dict(meta, sisip=[])
    tamper_sisip = st.dekripsi(cipherteks, meta_sisip)

    # -- aktif: tambah [12,"0"] sehingga nominal transfer berubah --------
    transfer_ct, transfer_meta = st.enkripsi(TRANSFER)
    meta_transfer = dict(transfer_meta,
                         buang=transfer_meta["buang"] + [[12, "0"]])
    transfer_tamper = st.dekripsi(transfer_ct, meta_transfer)

    return {
        "pesan": PESAN,
        "cipherteks": cipherteks,
        "metadata_teks": metadata_ke_teks(meta),
        "kerangka": kerangka(cipherteks, meta),
        "tamper_buang": tamper_buang,
        "tamper_sisip": tamper_sisip,
        "transfer_awal": TRANSFER,
        "transfer_ct": transfer_ct,
        "transfer_tamper": transfer_tamper,
    }


# =============================================================================
# 3. MODE 2: SERANGAN GAGAL
# =============================================================================

def estimasi_bruteforce(laju: int = 10 ** 9) -> dict:
    """Estimasi penelusuran seluruh ruang kunci 36! pada `laju` kunci/detik."""
    ruang = math.factorial(len(SET))  # 36!
    tahun = ruang / laju / (365.25 * 24 * 3600)
    return {"ruang": ruang, "laju": laju, "tahun": tahun}


def serangan_gagal(kunci: str = KUNCI) -> dict:
    """
    Tunjukkan dua serangan yang gagal: estimasi brute force dan dekripsi
    ciphertext-only dengan kunci salah (hasilnya sampah, bukan plainteks).
    """
    est = estimasi_bruteforce()
    cipherteks, meta = SecureText(kunci).enkripsi(PESAN)
    hasil_salah = SecureText(KUNCI_SALAH).dekripsi(cipherteks, meta)
    return {
        "ruang": est["ruang"],
        "tahun": est["tahun"],
        "kunci_salah": KUNCI_SALAH,
        "hasil_salah": hasil_salah,
    }


# =============================================================================
# 4. TAMPILAN CLI
# =============================================================================

def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    h = serangan_berhasil()
    g = serangan_gagal()

    print("=" * 68)
    print(" SIMULASI SERANGAN SECURETEXT")
    print(" Modified Playfair Cipher 6 x 6 (A-Z + 0-9)")
    print("=" * 68)

    print("\n-- MODE 1: SERANGAN BERHASIL --")
    print(f" Pesan               : {h['pesan']}")
    print(f" Cipherteks          : {h['cipherteks']}")
    print(f" Metadata            : {h['metadata_teks']}")
    print(f" Kerangka (pasif)    : {h['kerangka']}")
    print("  -> Penyerang tanpa kunci membaca kerangka plainteks dari metadata.")
    print(f" Tamper buang        : {h['tamper_buang']}")
    print(f" Tamper sisip        : {h['tamper_sisip']}")
    print(f" Transfer awal       : {h['transfer_awal']}")
    print(f" Transfer cipherteks : {h['transfer_ct']}")
    print(f" Transfer tamper     : {h['transfer_tamper']}")
    print("  -> Metadata diubah, plainteks berubah tanpa galat apa pun.")

    print("\n-- MODE 2: SERANGAN GAGAL --")
    print(f" Ruang kunci 36!     : {g['ruang']:.2e}")
    print(f" Laju tebak          : {estimasi_bruteforce()['laju']} kunci/detik")
    print(f" Waktu brute force   : {g['tahun']:.2e} tahun  (gagal secara komputasi)")
    print(f" Kunci salah         : {g['kunci_salah']}")
    print(f" Hasil dekripsi      : {g['hasil_salah']}")
    print("  -> Kunci salah menghasilkan sampah, bukan plainteks.")

    print("\n" + "=" * 68)


if __name__ == "__main__":
    main()
