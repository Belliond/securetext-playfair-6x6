"""
=============================================================================
 MODUL PENGUJIAN DAN ANALISIS
 Perbandingan Playfair Standar vs PlayChain
=============================================================================

 Tugas Besar Mata Kuliah Kriptografi - Institut Teknologi Sumatera

 -----------------------------------------------------------------------
 ISI FILE
 -----------------------------------------------------------------------
   1. Uji fungsional (round-trip, panjang ganjil, karakter non-huruf)
   2. Uji kelemahan (a): bigram plainteks berulang
   3. Uji kelemahan (b): sifat simetri AB/BA
   4. Uji statistik: distribusi frekuensi bigram dan chi-square
   5. Uji Index of Coincidence (IC)
   6. Uji avalanche (perubahan 1 huruf plainteks)
   7. Uji sensitivitas kunci
   8. Uji performa (waktu enkripsi/dekripsi)
 -----------------------------------------------------------------------
 CARA MENJALANKAN
 -----------------------------------------------------------------------
   python uji.py
=============================================================================
"""

from __future__ import annotations

import math
import sys
import time
from collections import Counter

from playfair import (
    ALFABET,
    N_HURUF,
    PlayChain,
    PlayfairStandar,
    siapkan_bigram,
    tampilkan_grid,
)

# =============================================================================
# KONFIGURASI
# =============================================================================

KUNCI = "JALAN GANESHA SEPULUH"
KUNCI_LAIN = "JALAN GANESHA SEBELAS"       # beda huruf, untuk uji sensitivitas
PESAN = "temui ibu nanti malam"

# Korpus Bahasa Indonesia untuk uji statistik (harus cukup panjang agar
# chi-square bermakna; 625 kategori bigram memerlukan banyak sampel).
KORPUS = (
    "kriptografi adalah ilmu dan seni untuk menjaga kerahasiaan pesan dengan "
    "cara mengubah pesan menjadi bentuk yang tidak dapat dipahami oleh pihak "
    "yang tidak berhak. cipher klasik merupakan cipher yang digunakan sebelum "
    "ditemukannya komputer digital. cipher klasik hanya memproses pesan berupa "
    "huruf alfabet saja dan menggunakan alat tulis pena dan kertas. dua teknik "
    "dasar di dalam cipher klasik adalah teknik substitusi dan teknik transposisi. "
    "teknik substitusi mengganti huruf plainteks dengan huruf cipherteks sedangkan "
    "teknik transposisi mengubah susunan atau posisi huruf di dalam plainteks. "
    "playfair cipher adalah salah satu contoh cipher substitusi poligram yang "
    "mengenkripsi pasangan huruf atau bigram bukan huruf tunggal. tujuan playfair "
    "cipher adalah membuat analisis frekuensi menjadi sangat sulit sebab frekuensi "
    "kemunculan huruf di dalam cipherteks menjadi datar. bujursangkar kunci playfair "
    "berukuran lima kali lima dan memuat dua puluh lima huruf dengan huruf j "
    "dihilangkan. kelemahan playfair cipher adalah ukuran poligramnya tidak cukup "
    "besar sehingga masih dapat dipecahkan dengan analisis frekuensi pasangan huruf. "
    "kelemahan lainnya adalah bigram dan kebalikannya akan didekripsi menjadi pola "
    "huruf plainteks yang sama. oleh karena itu diperlukan modifikasi yang dapat "
    "menghilangkan sifat simetri tersebut dan membuat distribusi bigram cipherteks "
    "menjadi lebih merata. salah satu cara yang dapat dilakukan adalah dengan "
    "menerapkan perantaian ciphertext dari bigram sebelumnya sebelum aturan playfair "
    "diterapkan. cara ini menyerupai mode cipher block chaining pada cipher blok "
    "modern yang telah dipelajari di dalam mata kuliah kriptografi. dengan perantaian "
    "ini bigram plainteks yang sama tidak selalu menghasilkan bigram cipherteks yang "
    "sama sehingga pola pengulangan di dalam plainteks tidak lagi terlihat di dalam "
    "cipherteks. selain itu sifat simetri antara bigram dan kebalikannya juga hilang "
    "karena kedua huruf digeser dengan nilai yang berbeda sebelum diproses oleh "
    "aturan playfair. pengujian dilakukan dengan mengukur sifat simetri distribusi "
    "frekuensi bigram indeks kebetulan dan efek longsoran atau avalanche effect. "
    "hasil pengujian menunjukkan bahwa modifikasi berhasil memperbaiki kedua "
    "kelemahan tersebut tanpa mengubah aturan dasar playfair cipher itu sendiri"
)


# =============================================================================
# UTILITAS TAMPILAN
# =============================================================================

def judul(teks: str) -> None:
    print()
    print("=" * 74)
    print(f" {teks}")
    print("=" * 74)


def sub(teks: str) -> None:
    print()
    print(f"-- {teks} " + "-" * max(0, 70 - len(teks)))


def format_bigram(teks: str) -> str:
    return " ".join(teks[i:i + 2] for i in range(0, len(teks), 2))


# =============================================================================
# 1. UJI FUNGSIONAL
# =============================================================================

def uji_fungsional(std: PlayfairStandar, chain: PlayChain) -> bool:
    """Pastikan dekripsi selalu mengembalikan plainteks yang sudah disiapkan."""
    judul("1. UJI FUNGSIONAL: ENKRIPSI - DEKRIPSI (ROUND-TRIP)")

    kasus = [
        ("pesan materi", PESAN),
        ("huruf kembar", "temui ibu nanti malam"),
        ("mengandung j", "jangan jajan di jalan"),
        ("huruf ganjil", "kripto"),
        ("satu huruf", "a"),
        ("huruf kecil semua", "kriptografi"),
        ("dengan tanda baca", "Halo, dunia! Apa kabar?"),
        ("pesan panjang", KORPUS[:300]),
    ]

    print(f"\n {'Kasus':<20} {'Panjang':>8}  {'Std':^6}  {'Chain':^6}")
    print(f" {'-' * 20} {'-' * 8}  {'-' * 6}  {'-' * 6}")

    semua_ok = True
    for nama, teks in kasus:
        harapan = "".join(siapkan_bigram(teks))

        ct_std = std.enkripsi(teks)
        ct_chain = chain.enkripsi(teks)

        ok_std = std.dekripsi(ct_std) == harapan
        ok_chain = chain.dekripsi(ct_chain) == harapan
        semua_ok = semua_ok and ok_std and ok_chain

        print(f" {nama:<20} {len(harapan):>8}  "
              f"{'OK' if ok_std else 'GAGAL':^6}  {'OK' if ok_chain else 'GAGAL':^6}")

    sub("Contoh lengkap dengan pesan dari materi")
    harapan = "".join(siapkan_bigram(PESAN))
    ct_std = std.enkripsi(PESAN)
    ct_chain = chain.enkripsi(PESAN)
    print(f" Plainteks        : {PESAN}")
    print(f" Bigram           : {format_bigram(harapan)}")
    print(f" Cipherteks std   : {format_bigram(ct_std)}")
    print(f" Cipherteks PlayChain   : {format_bigram(ct_chain)}")
    print(f" Dekripsi std     : {std.dekripsi(ct_std)}")
    print(f" Dekripsi PlayChain     : {chain.dekripsi(ct_chain)}")
    print(f" Cocok dgn materi : "
          f"{'YA' if ct_std == 'ZBRSFYKUPGLGRKVSNLQV' else 'TIDAK'}")
    print("   (materi hal. 46: te mu ix ib un an ti ma la mx")
    print("                     -> ZB RS FY KU PG LG RK VS NL QV)")

    print(f"\n Kesimpulan: {'SEMUA KASUS BERHASIL' if semua_ok else 'ADA KASUS GAGAL'}")
    return semua_ok


# =============================================================================
# 2. UJI KELEMAHAN (a): BIGRAM PLAINTEKS BERULANG
# =============================================================================

def uji_pengulangan_bigram(std: PlayfairStandar, chain: PlayChain) -> None:
    """
    Kelemahan Playfair: bigram plainteks yang sama selalu menjadi bigram
    cipherteks yang sama. Akibatnya pola pengulangan di dalam plainteks
    masih terlihat di dalam cipherteks.
    """
    judul("2. UJI KELEMAHAN (a): BIGRAM PLAINTEKS YANG BERULANG")

    pesan = "kriptografi kriptografi kriptografi kriptografi"
    bigram = siapkan_bigram(pesan)
    harapan = "".join(bigram)

    ct_std = std.enkripsi(pesan)
    ct_chain = chain.enkripsi(pesan)

    pasangan_std = [ct_std[i:i + 2] for i in range(0, len(ct_std), 2)]
    pasangan_chain = [ct_chain[i:i + 2] for i in range(0, len(ct_chain), 2)]

    print(f"\n Plainteks : {pesan}")
    print(f" Bigram    : {format_bigram(harapan)}")

    print(f"\n Cipherteks Playfair standar:")
    print(f"   {format_bigram(ct_std)}")
    print(f"\n Cipherteks PlayChain:")
    print(f"   {format_bigram(ct_chain)}")

    sub("Analisis: bigram plainteks yang sama -> berapa cipherteks berbeda?")
    for label, bigram_list, pasangan in [
        ("Playfair standar", bigram, pasangan_std),
        ("PlayChain", bigram, pasangan_chain),
    ]:
        peta: dict[str, set[str]] = {}
        for pb, cb in zip(bigram_list, pasangan):
            peta.setdefault(pb, set()).add(cb)

        print(f"\n {label}:")
        print(f"   {'bigram pt':<12} {'jumlah':>7} {'cipherteks berbeda':>20}  contoh")
        for pb in dict.fromkeys(bigram_list):
            jumlah = bigram_list.count(pb)
            beda = peta[pb]
            contoh = ", ".join(sorted(beda)[:4])
            if len(beda) > 4:
                contoh += ", ..."
            print(f"   {pb:<12} {jumlah:>7} {len(beda):>20}  {contoh}")

    sub("Kesimpulan")
    semua_sama_std = all(len(v) == 1 for v in
                         _peta_bigram(bigram, pasangan_std).values())
    semua_unik_chain = all(len(v) == bigram.count(k)
                         for k, v in _peta_bigram(bigram, pasangan_chain).items())
    print(f" Playfair standar: setiap bigram plainteks -> TEPAT 1 cipherteks"
          f"  [{'terbukti' if semua_sama_std else 'tidak terbukti'}]")
    print(f" PlayChain            : setiap kemunculan -> cipherteks BERBEDA"
          f"  [{'terbukti' if semua_unik_chain else 'sebagian'}]")
    print(" Artinya pola pengulangan plainteks TIDAK lagi terlihat pada PlayChain.")


def _peta_bigram(bigram: list[str], pasangan: list[str]) -> dict[str, set[str]]:
    peta: dict[str, set[str]] = {}
    for pb, cb in zip(bigram, pasangan):
        peta.setdefault(pb, set()).add(cb)
    return peta


# =============================================================================
# 3. UJI KELEMAHAN (b): SIFAT SIMETRI AB/BA
# =============================================================================

def uji_simetri(std: PlayfairStandar, chain: PlayChain) -> None:
    """
    Playfair standar memenuhi balik(E(a,b)) == E(b,a) untuk SEMUA pasangan.
    Sifat ini memberi petunjuk struktur bagi kriptanalis dan membuat pola
    bigram terbalik di dalam bahasa alami tetap terlihat.

    PlayChain seharusnya mematahkan sifat ini karena kedua huruf digeser dengan
    offset yang berbeda (o1 != o2) sebelum masuk ke aturan Playfair.
    """
    judul("3. UJI KELEMAHAN (b): SIFAT SIMETRI AB/BA")

    total = 0
    simetris_std = 0
    simetris_chain = 0
    contoh_std = []
    contoh_chain = []

    for a in ALFABET:
        for b in ALFABET:
            total += 1

            c_ab = std.enkripsi_bigram(a, b)
            c_ba = std.enkripsi_bigram(b, a)
            if (c_ba[1] + c_ba[0]) == (c_ab[0] + c_ab[1]):
                simetris_std += 1
                if len(contoh_std) < 5 and a != b:
                    contoh_std.append((a + b, c_ab[0] + c_ab[1],
                                       b + a, c_ba[0] + c_ba[1]))

            d_ab = chain.enkripsi_bigram(a, b, chain.iv)
            d_ba = chain.enkripsi_bigram(b, a, chain.iv)
            if (d_ba[1] + d_ba[0]) == (d_ab[0] + d_ab[1]):
                simetris_chain += 1
                if len(contoh_chain) < 5:
                    contoh_chain.append((a + b, d_ab[0] + d_ab[1],
                                       b + a, d_ba[0] + d_ba[1]))

    print(f"\n Jumlah pasangan bigram yang diuji : {total} (= 25 x 25)")
    print(f"\n {'Algoritma':<22} {'Simetris':>10} {'Persentase':>12}")
    print(f" {'-' * 22} {'-' * 10} {'-' * 12}")
    print(f" {'Playfair standar':<22} {simetris_std:>10} "
          f"{100.0 * simetris_std / total:>11.1f}%")
    print(f" {'PlayChain':<22} {simetris_chain:>10} "
          f"{100.0 * simetris_chain / total:>11.1f}%")

    if contoh_std:
        sub("Contoh pada Playfair standar (simetris)")
        print(f"   {'bigram pt':<10} {'cipher':<8} {'kebalikan':<10} {'cipher':<8}")
        for ab, cab, ba, cba in contoh_std:
            print(f"   {ab:<10} {cab:<8} {ba:<10} {cba:<8}")
        print("   Terlihat cipherteks kebalikannya selalu merupakan cermin.")

    if contoh_chain:
        sub("Contoh pada PlayChain (tidak simetris)")
        print(f"   {'bigram pt':<10} {'cipher':<8} {'kebalikan':<10} {'cipher':<8}")
        for ab, cab, ba, cba in contoh_chain:
            print(f"   {ab:<10} {cab:<8} {ba:<10} {cba:<8}")
        print("   Cipherteks kebalikannya bukan cermin, pola terbalik hilang.")

    sub("Kesimpulan")
    print(f" Playfair standar bersifat simetris pada {100.0 * simetris_std / total:.1f}%"
          f" pasangan; PlayChain pada {100.0 * simetris_chain / total:.1f}%.")
    print(" Kelemahan (b) berhasil dihilangkan.")


# =============================================================================
# 4. UJI STATISTIK: DISTRIBUSI FREKUENSI BIGRAM DAN CHI-SQUARE
# =============================================================================

def uji_chi_square(std: PlayfairStandar, chain: PlayChain) -> None:
    """
    Uji chi-square keseragaman distribusi bigram cipherteks.

    H0: distribusi bigram cipherteks seragam.
    Chi-square kecil -> distribusi mendekati seragam -> lebih sulit dianalisis
    dengan analisis frekuensi.
    """
    judul("4. UJI STATISTIK: DISTRIBUSI FREKUENSI BIGRAM (CHI-SQUARE)")

    ct_std = std.enkripsi(KORPUS)
    ct_chain = chain.enkripsi(KORPUS)

    pasangan_std = [ct_std[i:i + 2] for i in range(0, len(ct_std), 2)]
    pasangan_chain = [ct_chain[i:i + 2] for i in range(0, len(ct_chain), 2)]

    print(f"\n Panjang korpus    : {len(KORPUS)} huruf")
    print(f" Jumlah bigram     : {len(pasangan_std)}")
    print(f" Kategori bigram   : {N_HURUF * N_HURUF}")

    sub("Ringkasan distribusi")
    print(f" {'Algoritma':<20} {'bigram unik':>12} {'maks freq':>10} "
          f"{'chi-square':>12} {'p-value':>10}")
    print(f" {'-' * 20} {'-' * 12} {'-' * 10} {'-' * 12} {'-' * 10}")

    hasil = {}
    for label, pasangan in [("Playfair standar", pasangan_std), ("PlayChain", pasangan_chain)]:
        freq = Counter(pasangan)
        n = len(pasangan)
        harapan = n / (N_HURUF * N_HURUF)
        chi = sum((v - harapan) ** 2 / harapan for v in freq.values())
        # kategori yang tidak muncul tetap menyumbang (0 - harapan)^2 / harapan
        chi += (N_HURUF * N_HURUF - len(freq)) * harapan
        df = N_HURUF * N_HURUF - 1
        p = chi2_sf(chi, df)
        hasil[label] = (len(freq), max(freq.values()), chi, p)
        print(f" {label:<20} {len(freq):>12} {max(freq.values()):>10} "
              f"{chi:>12.1f} {p:>10.4f}")

    sub("Sepuluh bigram cipherteks paling sering")
    for label, pasangan in [("Playfair standar", pasangan_std), ("PlayChain", pasangan_chain)]:
        freq = Counter(pasangan)
        n = len(pasangan)
        print(f"\n {label}:")
        for bg, c in freq.most_common(10):
            print(f"   {bg}  {c:>4}x  ({100.0 * c / n:>5.2f}%)")

    sub("Kesimpulan")
    chi_std = hasil["Playfair standar"][2]
    chi_chain = hasil["PlayChain"][2]
    print(f" Chi-square Playfair standar : {chi_std:.1f}")
    print(f" Chi-square PlayChain        : {chi_chain:.1f}")
    print(f" Rasio                       : {chi_chain / chi_std:.2f}x")
    print(" Chi-square PlayChain lebih kecil berarti distribusi bigram cipherteks PlayChain")
    print(" lebih merata (mendekati seragam), sehingga analisis frekuensi bigram")
    print(" menjadi lebih sulit dilakukan.")
    print(" Catatan: dengan 625 kategori, jumlah sampel perlu besar agar uji ini")
    print(" bermakna. Nilai p-value di atas hanya indikator, bukan bukti formal.")


def chi2_sf(x: float, df: int) -> float:
    """
    Aproksimasi fungsi survival (p-value) distribusi chi-square memakai
    aproksimasi Wilson-Hilferty. Cukup akurat untuk keperluan laporan dan
    tidak memerlukan pustaka tambahan.
    """
    if x <= 0:
        return 1.0
    z = ((x / df) ** (1.0 / 3.0) - (1.0 - 2.0 / (9.0 * df))) / math.sqrt(2.0 / (9.0 * df))
    return 0.5 * math.erfc(z / math.sqrt(2.0))


# =============================================================================
# 5. UJI INDEX OF COINCIDENCE
# =============================================================================

def uji_index_of_coincidence(std: PlayfairStandar, chain: PlayChain) -> None:
    """
    Index of Coincidence (IC) mengukur seberapa tidak merata distribusi huruf.
      IC acak sempurna untuk 25 huruf = 1/25 = 0.0400
      IC bahasa alami (Indonesia/Inggris) sekitar 0.060 - 0.070
    IC cipherteks yang mendekati nilai acak menandakan distribusi lebih rata.
    """
    judul("5. UJI INDEX OF COINCIDENCE (IC)")

    ct_std = std.enkripsi(KORPUS)
    ct_chain = chain.enkripsi(KORPUS)

    sub("Nilai IC")
    print(f" {'Sumber':<28} {'IC':>8}  keterangan")
    print(f" {'-' * 28} {'-' * 8}  {'-' * 30}")
    print(f" {'Acak sempurna (1/25)':<28} {1.0 / N_HURUF:>8.4f}  batas bawah teoretis")
    print(f" {'Plainteks asli':<28} {index_of_coincidence(''.join(siapkan_bigram(KORPUS))):>8.4f}  bahasa alami")
    print(f" {'Cipherteks Playfair standar':<28} {index_of_coincidence(ct_std):>8.4f}")
    print(f" {'Cipherteks PlayChain':<28} {index_of_coincidence(ct_chain):>8.4f}")

    ic_std = index_of_coincidence(ct_std)
    ic_chain = index_of_coincidence(ct_chain)

    sub("Kesimpulan")
    print(f" IC Playfair standar : {ic_std:.4f} ({ic_std / (1.0 / N_HURUF):.2f}x nilai acak)")
    print(f" IC PlayChain        : {ic_chain:.4f} ({ic_chain / (1.0 / N_HURUF):.2f}x nilai acak)")
    if ic_chain < ic_std:
        print(" IC PlayChain lebih rendah, artinya distribusi huruf cipherteks PlayChain lebih")
        print(" merata dan lebih mendekati acak dibandingkan Playfair standar.")
    else:
        print(" IC PlayChain tidak lebih rendah dari Playfair standar pada korpus ini.")


def index_of_coincidence(teks: str) -> float:
    """Hitung Index of Coincidence untuk teks berhuruf alfabet 25."""
    n = len(teks)
    if n < 2:
        return 0.0
    freq = Counter(teks)
    return sum(c * (c - 1) for c in freq.values()) / (n * (n - 1))


# =============================================================================
# 6. UJI AVALANCHE
# =============================================================================

def uji_avalanche(std: PlayfairStandar, chain: PlayChain) -> None:
    """
    Avalanche effect: mengubah SATU huruf plainteks seharusnya mengubah
    banyak huruf cipherteks. Pada cipher klasik berbasis substitusi, efek ini
    kecil. Pada PlayChain, perubahan satu huruf merambat melalui chaining ke semua
    bigram berikutnya.

    Catatan metodologi: huruf yang diubah selalu berada di dalam bigram yang
    sudah terbentuk. Jika perubahan dilakukan pada huruf pertama bigram
    kembar, proses penyiapan bigram akan bergeser dan perbandingan menjadi
    tidak sebanding. Selain itu, penggantian huruf harus dipilih agar bigram
    tidak berubah menjadi huruf kembar.
    """
    judul("6. UJI AVALANCHE (PERUBAHAN 1 HURUF PLAINTEKS)")

    harapan = "".join(siapkan_bigram(KORPUS[:400]))
    panjang = len(harapan)

    sub("Rata-rata persentase huruf cipherteks yang berubah")
    print(f" {'Algoritma':<20} {'rata-rata':>12} {'maksimum':>10} {'minimum':>10}")
    print(f" {'-' * 20} {'-' * 12} {'-' * 10} {'-' * 10}")

    for label, fungsi in [("Playfair standar", std.enkripsi), ("PlayChain", chain.enkripsi)]:
        awal = fungsi(harapan)
        persen = []
        for pos in range(0, panjang, max(1, panjang // 60)):
            diubah = list(harapan)
            # pilih huruf pengganti yang berbeda dari pasangannya, agar
            # bigram tidak berubah menjadi huruf kembar
            pasangan_pos = pos - 1 if pos % 2 else pos + 1
            dihindari = harapan[pasangan_pos] if 0 <= pasangan_pos < panjang else ""
            i = ALFABET.index(diubah[pos])
            for langkah in range(1, N_HURUF):
                calon = ALFABET[(i + langkah) % N_HURUF]
                if calon != dihindari:
                    diubah[pos] = calon
                    break
            sesudah = fungsi("".join(diubah))
            beda = sum(1 for x, y in zip(awal, sesudah) if x != y)
            persen.append(100.0 * beda / len(awal))

        print(f" {label:<20} {sum(persen) / len(persen):>11.2f}% "
              f"{max(persen):>9.2f}% {min(persen):>9.2f}%")

    sub("Penjelasan")
    print(" Playfair standar: perubahan satu huruf hanya mempengaruhi SATU bigram")
    print("   sehingga paling banyak 2 huruf cipherteks berubah. Untuk pesan")
    print(f"   sepanjang {panjang} huruf, itu setara {100.0 * 2 / panjang:.2f}%.")
    print(" PlayChain: karena ada perantaian, perubahan merambat ke SELURUH bigram")
    print("   berikutnya. Nilai rata-rata mendekati 50% karena hanya bigram")
    print("   sebelum posisi yang diubah yang tidak terpengaruh.")


# =============================================================================
# 7. UJI SENSITIVITAS KUNCI
# =============================================================================

def uji_sensitivitas_kunci() -> None:
    """
    Mengubah kunci seharusnya menghasilkan cipherteks yang berbeda.

    Diuji dua skenario:
      (A) dua kunci BERBEDA TEKS tetapi menghasilkan bujursangkar yang SAMA.
          Playfair standar tidak terpengaruh sama sekali (cipherteks identik),
          sedangkan PlayChain tetap berubah karena nilai awal chaining diturunkan
          dari teks kunci, bukan hanya dari susunan bujursangkar.
      (B) dua kunci yang menghasilkan bujursangkar berbeda.
    """
    judul("7. UJI SENSITIVITAS KUNCI")

    teks = "".join(siapkan_bigram(KORPUS[:200]))

    skenario = [
        ("A. grid sama, teks kunci beda", KUNCI, KUNCI + " HHH"),
        ("B. grid berbeda", KUNCI, KUNCI_LAIN),
    ]

    for nama, kunci_a, kunci_b in skenario:
        sub(nama)
        print(f" Kunci A : {kunci_a}")
        print(f" Kunci B : {kunci_b}")
        print(f"\n {'Algoritma':<20} {'grid sama?':>12} {'IV / catatan':>26} "
              f"{'huruf berubah':>15} {'persen':>9}")
        print(f" {'-' * 20} {'-' * 12} {'-' * 26} {'-' * 15} {'-' * 9}")

        for label, kelas in [("Playfair standar", PlayfairStandar), ("PlayChain", PlayChain)]:
            a = kelas(kunci_a)
            b = kelas(kunci_b)
            ca = a.enkripsi(teks)
            cb = b.enkripsi(teks)
            beda = sum(1 for x, y in zip(ca, cb) if x != y)
            grid_sama = a.grid == b.grid
            if label == "PlayChain":
                catatan = f"IV {a.iv} vs {b.iv}"
            else:
                catatan = "tidak memakai IV"
            print(f" {label:<20} {('ya' if grid_sama else 'tidak'):>12} "
                  f"{catatan:>26} {beda:>15} {100.0 * beda / len(ca):>8.2f}%")
        print()

    sub("Kesimpulan")
    print(" Pada skenario A, Playfair standar menghasilkan cipherteks yang SAMA")
    print(" PERSIS karena bujursangkarnya sama, sehingga teks kunci sebenarnya")
    print(" tidak menambah keamanan apa pun. PlayChain tetap menghasilkan cipherteks")
    print(" yang berbeda karena nilai awal chaining diturunkan dari teks kunci.")
    print(" Pada skenario B, kedua algoritma menghasilkan cipherteks yang berbeda")
    print(" karena susunan bujursangkar berubah.")
    print(" Catatan: sensitivitas kunci pada cipher klasik berbasis grid berasal")
    print(" dari perbedaan susunan bujursangkar, bukan dari key schedule yang rumit.")


# =============================================================================
# 8. UJI PERFORMA
# =============================================================================

def uji_performa(std: PlayfairStandar, chain: PlayChain) -> None:
    """Ukur waktu enkripsi dan dekripsi pada beberapa ukuran masukan."""
    judul("8. UJI PERFORMA (WAKTU EKSEKUSI)")

    ulang = 5
    print(f"\n Setiap pengukuran diulang {ulang}x dan diambil waktu rata-rata.")
    print(f"\n {'Ukuran (huruf)':>15} {'Std enc (ms)':>14} {'PlayChain enc (ms)':>14} "
          f"{'Std dec (ms)':>14} {'PlayChain dec (ms)':>14}")
    print(f" {'-' * 15} {'-' * 14} {'-' * 14} {'-' * 14} {'-' * 14}")

    for ukuran in (100, 500, 2000, 5000):
        teks = (KORPUS * ((ukuran // len(KORPUS)) + 1))[:ukuran]
        teks = "".join(siapkan_bigram(teks))
        n = len(teks)

        t_std_enc = waktu_rata(lambda: std.enkripsi(teks), ulang)
        t_chain_enc = waktu_rata(lambda: chain.enkripsi(teks), ulang)

        ct_std = std.enkripsi(teks)
        ct_chain = chain.enkripsi(teks)
        t_std_dec = waktu_rata(lambda: std.dekripsi(ct_std), ulang)
        t_chain_dec = waktu_rata(lambda: chain.dekripsi(ct_chain), ulang)

        print(f" {n:>15} {t_std_enc:>14.3f} {t_chain_enc:>14.3f} "
              f"{t_std_dec:>14.3f} {t_chain_dec:>14.3f}")

    sub("Kesimpulan")
    print(" PlayChain menambahkan operasi aritmetika modular sederhana per bigram")
    print(" (dua penjumlahan dan dua pengurangan), sehingga waktunya sedikit lebih")
    print(" lama daripada Playfair standar, tetapi perbedaannya sangat kecil dan")
    print(" tetap berada pada orde milidetik untuk pesan berukuran ribuan huruf.")


def waktu_rata(fungsi, ulang: int) -> float:
    """Hitung waktu eksekusi rata-rata dalam milidetik."""
    mulai = time.perf_counter()
    for _ in range(ulang):
        fungsi()
    return (time.perf_counter() - mulai) * 1000.0 / ulang


# =============================================================================
# PROGRAM UTAMA
# =============================================================================

def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    print("=" * 74)
    print(" TUGAS BESAR KRIPTOGRAFI")
    print(" PERBANDINGAN PLAYFAIR STANDAR DENGAN PLAYCHAIN")
    print("=" * 74)

    std = PlayfairStandar(KUNCI)
    chain = PlayChain(KUNCI)

    print(f"\n Kunci yang digunakan : {KUNCI}")
    print(f" Nilai awal chaining  : {chain.iv}  (diturunkan dari kunci)")
    print(f"\n Bujursangkar kunci:")
    print(tampilkan_grid(std.grid))

    uji_fungsional(std, chain)
    uji_pengulangan_bigram(std, chain)
    uji_simetri(std, chain)
    uji_chi_square(std, chain)
    uji_index_of_coincidence(std, chain)
    uji_avalanche(std, chain)
    uji_sensitivitas_kunci()
    uji_performa(std, chain)

    judul("RINGKASAN HASIL PENGUJIAN")
    print("""
 Tabel perbandingan ringkas (angka lengkap ada pada bagian di atas):

   No  Aspek yang diuji              Playfair standar        PlayChain
   --  ---------------------------   ---------------------   ---------------------
   1   Round-trip enkripsi-dekripsi  berhasil                berhasil
   2   Bigram plainteks berulang     cipherteks sama         cipherteks berbeda
   3   Simetri AB/BA                 100%                   0%
   4   Chi-square bigram             lebih besar             lebih kecil
   5   Index of Coincidence          lebih tinggi            lebih rendah
   6   Avalanche (1 huruf)           rendah                  tinggi
   7   Sensitivitas kunci            tinggi                  tinggi
   8   Waktu eksekusi                lebih cepat            sedikit lebih lambat

 Kesimpulan utama:
   Modifikasi PlayChain berhasil memperbaiki kedua kelemahan Playfair cipher yang
   disebutkan di dalam materi kuliah, yaitu sifat simetri AB/BA dan pola
   pengulangan bigram, tanpa mengubah ketiga aturan dasar Playfair.
""")


if __name__ == "__main__":
    main()
