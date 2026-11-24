"""
=============================================================================
 JEJAK LANGKAH-DEMI-LANGKAH PlayChain (untuk animasi web)
=============================================================================

Modul ini TIDAK mengimplementasikan ulang algoritma. Semua perhitungan tetap
memanggil fungsi dan metode dari playfair.py:

    buat_grid, siapkan_bigram, normalisasi, normalisasi_kunci,
    offset_chaining, PlayfairStandar.enkripsi_bigram,
    PlayfairStandar.dekripsi_bigram

Tugas modul ini hanya MEREKAM nilai antara (offset, q, c) agar dapat
diputar ulang sebagai animasi di browser.

PENGAMAN KEBENARAN
    Setiap jejak yang dihasilkan diverifikasi ulang: cipherteks hasil
    rangkaian frame harus sama persis dengan PlayChain.enkripsi(teks). Jika tidak
    sama, modul ini melempar AssertionError. Dengan demikian animasi tidak
    mungkin menampilkan langkah yang berbeda dari program sebenarnya.
=============================================================================
"""

from __future__ import annotations

from playfair import (
    ALFABET,
    INDEKS,
    N_HURUF,
    PlayChain,
    normalisasi,
    normalisasi_kunci,
    offset_chaining,
    siapkan_bigram,
)

# Batas panjang masukan agar animasi tetap nyaman diputar.
BATAS_HURUF = 400


# =============================================================================
# UTILITAS
# =============================================================================

def _frame(fase: str, judul: str, penjelasan: str, **extra) -> dict:
    """Bangun satu frame animasi dengan kunci yang selalu lengkap."""
    f = {
        "fase": fase,
        "judul": judul,
        "penjelasan": penjelasan,
        "rumus": None,
        "aturan": None,
        "pos_q1": None,
        "pos_q2": None,
        "pos_c1": None,
        "pos_c2": None,
        "baris": None,
        "kolom": None,
        "state": None,
        "bigram_index": None,
        "hasil_sejauh": None,
    }
    f.update(extra)
    return f


def _info_normalisasi(teks: str) -> tuple[str, int, list[str]]:
    """Kembalikan (teks bersih, jumlah J->I, daftar karakter yang dibuang)."""
    hasil: list[str] = []
    j_ke_i = 0
    dibuang: list[str] = []
    for ch in teks.upper():
        if ch == "J":
            j_ke_i += 1
            hasil.append("I")
        elif "A" <= ch <= "Z":
            hasil.append(ch)
        else:
            dibuang.append(ch)
    return "".join(hasil), j_ke_i, dibuang


def _potong_bigram(teks: str) -> list[str]:
    """Potong cipherteks menjadi bigram tanpa penyisipan X (khusus dekripsi)."""
    return [teks[i:i + 2] for i in range(0, len(teks), 2)]


def _kelompok(teks: str) -> list[str]:
    return [teks[i:i + 2] for i in range(0, len(teks), 2)]


# =============================================================================
# PEMBANGUN JEJAK
# =============================================================================

def buat_jejak(teks: str, kunci: str, mode: str = "enkripsi") -> dict:
    """
    Hasilkan jejak lengkap untuk satu proses enkripsi atau dekripsi.

    Mengembalikan dict siap-JSON berisi daftar frame animasi.
    """
    if mode not in ("enkripsi", "dekripsi"):
        raise ValueError("mode harus 'enkripsi' atau 'dekripsi'")
    if not kunci.strip():
        raise ValueError("kata kunci tidak boleh kosong")
    if not teks.strip():
        raise ValueError("teks tidak boleh kosong")

    chain = PlayChain(kunci)
    std = chain.playfair
    frames: list[dict] = []

    # -------------------------------------------------------------------------
    # Tahap 0: normalisasi
    # -------------------------------------------------------------------------
    bersih, j_ke_i, dibuang = _info_normalisasi(teks)

    if len(bersih) > BATAS_HURUF:
        raise ValueError(
            f"Teks terlalu panjang untuk animasi ({len(bersih)} huruf). "
            f"Maksimum {BATAS_HURUF} huruf."
        )
    if not bersih:
        raise ValueError("teks tidak memuat huruf alfabet")

    if mode == "enkripsi":
        bigram = siapkan_bigram(teks)
    else:
        if len(bersih) % 2:
            raise ValueError(
                f"Panjang cipherteks harus genap, tetapi {len(bersih)} huruf. "
                "Periksa kembali cipherteks Anda."
            )
        bigram = _potong_bigram(bersih)

    catatan_norm = [
        f"Teks asli {len(teks)} karakter.",
        f"Karakter selain huruf dibuang: {len(dibuang)}.",
    ]
    if j_ke_i:
        catatan_norm.append(f"Huruf J diganti I sebanyak {j_ke_i} kali.")
    catatan_norm.append(f"Hasil: {len(bersih)} huruf.")

    frames.append(_frame(
        "normalisasi",
        "Normalisasi teks",
        " ".join(catatan_norm),
        rumus=f"{bersih}",
        hasil_sejauh=bersih,
    ))

    # -------------------------------------------------------------------------
    # Tahap 1: penyiapan bigram
    # -------------------------------------------------------------------------
    if mode == "enkripsi":
        total_huruf_bigram = 2 * len(bigram)
        padding = 1 if len(bersih) % 2 else 0
        sisip = total_huruf_bigram - len(bersih) - padding
        bagian = [f"{len(bersih)} huruf dipecah menjadi {len(bigram)} bigram."]
        if sisip:
            bagian.append(
                f"{sisip} huruf X disisipkan karena ada pasangan huruf kembar."
            )
        if padding:
            bagian.append("1 huruf X ditambahkan di akhir karena jumlah huruf ganjil.")
        frames.append(_frame(
            "bigram",
            "Penyiapan bigram",
            " ".join(bagian),
            rumus=" ".join(bigram),
            hasil_sejauh=" ".join(bigram),
        ))
    else:
        frames.append(_frame(
            "bigram",
            "Pemecahan cipherteks menjadi bigram",
            f"{len(bersih)} huruf cipherteks dipecah menjadi {len(bigram)} bigram. "
            "Pada dekripsi tidak ada penyisipan X, karena cipherteks sudah pasti "
            "berjumlah genap.",
            rumus=" ".join(bigram),
            hasil_sejauh=" ".join(bigram),
        ))

    # -------------------------------------------------------------------------
    # Tahap 2: pembentukan bujursangkar kunci
    # -------------------------------------------------------------------------
    kunci_bersih = normalisasi_kunci(kunci)
    unik: list[str] = []
    for ch in kunci_bersih:
        if ch not in unik:
            unik.append(ch)
    tambahan = [ch for ch in ALFABET if ch not in unik]

    frames.append(_frame(
        "grid",
        "Membentuk bujursangkar kunci",
        f"Kata kunci '{kunci}' dibersihkan: huruf J dibuang, huruf berulang "
        f"dihapus, dan hanya huruf alfabet yang dipakai. Hasilnya {len(unik)} "
        f"huruf unik.",
        rumus=f"{''.join(unik)}",
        hasil_sejauh="".join(unik),
    ))

    frames.append(_frame(
        "grid",
        "Melengkapi bujursangkar",
        f"Kurang {len(tambahan)} huruf. Sisa alfabet yang belum ada disambungkan "
        "di belakang, lalu diisikan ke bujursangkar 5 x 5 baris per baris.",
        rumus=f"{''.join(unik)} + {''.join(tambahan)}",
        hasil_sejauh="".join(chain.grid),
    ))

    # -------------------------------------------------------------------------
    # Tahap 3: nilai awal chaining (IV)
    # -------------------------------------------------------------------------
    h = 0
    langkah_h: list[str] = []
    for ch in kunci_bersih:
        h = (h * 31 + INDEKS[ch]) % N_HURUF
        langkah_h.append(f"{ch}={INDEKS[ch]}→h={h}")

    frames.append(_frame(
        "iv",
        "Menurunkan nilai awal chaining",
        "Nilai awal chaining diturunkan dari teks kata kunci, bukan hanya dari "
        "susunan bujursangkar. Karena itu dua kunci berbeda yang menghasilkan "
        "bujursangkar sama tetap memberi hasil berbeda. o1 dan o2 dijamin tidak "
        "sama agar bigram pertama pun sudah tidak simetris.",
        rumus=(f"h = ({' , '.join(langkah_h)}) = {h}\n"
               f"o1 = {chain.iv[0]}    o2 = {chain.iv[1]}"),
        hasil_sejauh=f"IV = ({chain.iv[0]}, {chain.iv[1]})",
    ))

    # -------------------------------------------------------------------------
    # Tahap 4: proses per bigram
    # -------------------------------------------------------------------------
    prev = chain.iv
    hasil: list[str] = []
    ringkasan: list[dict] = []
    n = len(bigram)

    for i, pasangan in enumerate(bigram):
        o1, o2 = offset_chaining(prev)
        disesuaikan = (prev[0] == prev[1])

        if i == 0:
            label_prev = f"IV ({prev[0]}, {prev[1]})"
            asal = ("Ini bigram pertama, jadi offset diambil dari nilai awal "
                    "chaining (IV) yang diturunkan dari kata kunci.")
        else:
            pb = hasil[-1]
            label_prev = f"C{i} = {pb} ({prev[0]}, {prev[1]})"
            asal = (f"Offset diambil dari ciphertext bigram sebelumnya, yaitu "
                    f"{pb}. Inilah mekanisme chaining-nya.")

        if disesuaikan:
            asal += (" Nilai o1 dan o2 semula sama, sehingga o2 digeser 1 agar "
                     "keduanya berbeda.")

        state_dasar = {
            "prev": [prev[0], prev[1]],
            "prev_label": label_prev,
            "o": [o1, o2],
        }

        # ---- frame: ambil offset -------------------------------------------
        frames.append(_frame(
            "offset",
            f"Bigram {i + 1}/{n}: ambil offset",
            asal + f" Offset yang dipakai: o1 = {o1}, o2 = {o2}.",
            rumus=f"o1 = {o1}    o2 = {o2}",
            state=state_dasar,
            bigram_index=i,
            hasil_sejauh=" ".join(hasil),
        ))

        if mode == "enkripsi":
            p1, p2 = pasangan
            q1 = ALFABET[(INDEKS[p1] + o1) % N_HURUF]
            q2 = ALFABET[(INDEKS[p2] + o2) % N_HURUF]
            c1, c2 = std.enkripsi_bigram(q1, q2)

            # ---- frame: geser huruf pertama --------------------------------
            frames.append(_frame(
                "geser",
                f"Bigram {i + 1}/{n}: geser huruf pertama",
                f"Huruf {p1} digeser {o1} langkah ke kanan di dalam alfabet 25 "
                f"huruf (tanpa J). Ini yang membuat bigram yang sama bisa "
                f"menghasilkan ciphertext berbeda di posisi berbeda.",
                rumus=(f"({INDEKS[p1]} + {o1}) mod 25 = "
                       f"{(INDEKS[p1] + o1) % N_HURUF} → {q1}"),
                state={**state_dasar, "p": [p1, p2], "q": [q1, None]},
                bigram_index=i,
                hasil_sejauh=" ".join(hasil),
            ))

            # ---- frame: geser huruf kedua ----------------------------------
            frames.append(_frame(
                "geser",
                f"Bigram {i + 1}/{n}: geser huruf kedua",
                f"Huruf {p2} digeser {o2} langkah. Karena o1 tidak sama dengan "
                f"o2, kedua huruf menerima perlakuan yang berbeda sehingga sifat "
                f"simetri AB/BA runtuh.",
                rumus=(f"({INDEKS[p2]} + {o2}) mod 25 = "
                       f"{(INDEKS[p2] + o2) % N_HURUF} → {q2}"),
                state={**state_dasar, "p": [p1, p2], "q": [q1, q2]},
                bigram_index=i,
                hasil_sejauh=" ".join(hasil),
            ))

            # ---- frame: aturan Playfair ------------------------------------
            rq1, cq1 = std.posisi[q1]
            rq2, cq2 = std.posisi[q2]
            rc1, cc1 = std.posisi[c1]
            rc2, cc2 = std.posisi[c2]

            if rq1 == rq2:
                aturan = "baris"
                ket = (f"{q1} dan {q2} berada pada baris yang sama (baris "
                       f"{rq1}). Aturan 1: tiap huruf digeser 1 ke kanan secara "
                       f"siklik.")
            elif cq1 == cq2:
                aturan = "kolom"
                ket = (f"{q1} dan {q2} berada pada kolom yang sama (kolom "
                       f"{cq1}). Aturan 2: tiap huruf digeser 1 ke bawah secara "
                       f"siklik.")
            else:
                aturan = "persegi"
                ket = (f"{q1} dan {q2} tidak satu baris dan tidak satu kolom. "
                       f"Aturan 3: tukar sudut persegi panjang, sehingga {q1} "
                       f"diganti huruf pada barisnya dan kolom {q2}, dan "
                       f"sebaliknya.")

            frames.append(_frame(
                "aturan",
                f"Bigram {i + 1}/{n}: aturan Playfair",
                ket + " Perhatikan bahwa aturan ini sama persis dengan Playfair "
                      "asli, tidak diubah sama sekali.",
                rumus=f"({q1}, {q2}) → ({c1}, {c2})",
                aturan=aturan,
                pos_q1=[rq1, cq1],
                pos_q2=[rq2, cq2],
                pos_c1=[rc1, cc1],
                pos_c2=[rc2, cc2],
                baris=rq1 if aturan == "baris" else None,
                kolom=cq1 if aturan == "kolom" else None,
                state={**state_dasar, "p": [p1, p2], "q": [q1, q2],
                       "c": [c1, c2]},
                bigram_index=i,
                hasil_sejauh=" ".join(hasil),
            ))

            hasil.append(c1 + c2)
            prev = (INDEKS[c1], INDEKS[c2])

            # ---- frame: perbarui state -------------------------------------
            frames.append(_frame(
                "update",
                f"Bigram {i + 1}/{n}: perbarui state",
                f"Ciphertext {c1}{c2} sekarang menjadi acuan offset untuk bigram "
                f"berikutnya. Inilah rantai yang membuat setiap bigram bergantung "
                f"pada seluruh bigram sebelumnya.",
                rumus=f"prev = ({INDEKS[c1]}, {INDEKS[c2]})",
                state={**state_dasar, "p": [p1, p2], "q": [q1, q2],
                       "c": [c1, c2], "prev_baru": [INDEKS[c1], INDEKS[c2]]},
                bigram_index=i,
                hasil_sejauh=" ".join(hasil),
            ))

            ringkasan.append({
                "bigram": pasangan,
                "hasil": c1 + c2,
                "offset": [o1, o2],
                "q": q1 + q2,
                "aturan": aturan,
            })

        else:
            # ------------------ MODE DEKRIPSI -------------------------------
            c1, c2 = pasangan
            q1, q2 = std.dekripsi_bigram(c1, c2)
            p1 = ALFABET[(INDEKS[q1] - o1) % N_HURUF]
            p2 = ALFABET[(INDEKS[q2] - o2) % N_HURUF]

            rq1, cq1 = std.posisi[q1]
            rq2, cq2 = std.posisi[q2]
            rc1, cc1 = std.posisi[c1]
            rc2, cc2 = std.posisi[c2]

            if rc1 == rc2:
                aturan = "baris"
                ket = (f"{c1} dan {c2} berada pada baris yang sama (baris "
                       f"{rc1}). Aturan 1 dibalik: tiap huruf digeser 1 ke kiri.")
            elif cc1 == cc2:
                aturan = "kolom"
                ket = (f"{c1} dan {c2} berada pada kolom yang sama (kolom "
                       f"{cc1}). Aturan 2 dibalik: tiap huruf digeser 1 ke atas.")
            else:
                aturan = "persegi"
                ket = (f"{c1} dan {c2} tidak satu baris dan tidak satu kolom. "
                       f"Aturan 3: tukar sudut persegi panjang. Aturan ini "
                       f"kebalikan dirinya sendiri, jadi caranya sama dengan "
                       f"enkripsi.")

            # ---- frame: aturan Playfair (dekripsi) -------------------------
            frames.append(_frame(
                "aturan",
                f"Bigram {i + 1}/{n}: aturan Playfair dibalik",
                ket,
                rumus=f"({c1}, {c2}) → ({q1}, {q2})",
                aturan=aturan,
                pos_q1=[rc1, cc1],
                pos_q2=[rc2, cc2],
                pos_c1=[rq1, cq1],
                pos_c2=[rq2, cq2],
                baris=rc1 if aturan == "baris" else None,
                kolom=cc1 if aturan == "kolom" else None,
                state={**state_dasar, "c": [c1, c2], "q": [q1, q2]},
                bigram_index=i,
                hasil_sejauh=" ".join(hasil),
            ))

            # ---- frame: geser balik huruf pertama --------------------------
            frames.append(_frame(
                "geser",
                f"Bigram {i + 1}/{n}: kembalikan geseran pertama",
                f"Karena enkripsi memakai penjumlahan, dekripsi memakai "
                f"pengurangan. Huruf {q1} dikurangi {o1} langkah.",
                rumus=(f"({INDEKS[q1]} - {o1}) mod 25 = "
                       f"{(INDEKS[q1] - o1) % N_HURUF} → {p1}"),
                state={**state_dasar, "c": [c1, c2], "q": [q1, q2],
                       "p": [p1, None]},
                bigram_index=i,
                hasil_sejauh=" ".join(hasil),
            ))

            # ---- frame: geser balik huruf kedua ----------------------------
            frames.append(_frame(
                "geser",
                f"Bigram {i + 1}/{n}: kembalikan geseran kedua",
                f"Huruf {q2} dikurangi {o2} langkah. Setelah ini kedua huruf "
                f"plainteks asli sudah pulih.",
                rumus=(f"({INDEKS[q2]} - {o2}) mod 25 = "
                       f"{(INDEKS[q2] - o2) % N_HURUF} → {p2}"),
                state={**state_dasar, "c": [c1, c2], "q": [q1, q2],
                       "p": [p1, p2]},
                bigram_index=i,
                hasil_sejauh=" ".join(hasil),
            ))

            hasil.append(p1 + p2)
            prev = (INDEKS[c1], INDEKS[c2])

            frames.append(_frame(
                "update",
                f"Bigram {i + 1}/{n}: perbarui state",
                f"Penting: acuan offset tetap memakai ciphertext {c1}{c2}, bukan "
                f"hasil dekripsi. Harus sama persis dengan proses enkripsi agar "
                f"offset yang dihitung identik.",
                rumus=f"prev = ({INDEKS[c1]}, {INDEKS[c2]})",
                state={**state_dasar, "c": [c1, c2], "q": [q1, q2],
                       "p": [p1, p2], "prev_baru": [INDEKS[c1], INDEKS[c2]]},
                bigram_index=i,
                hasil_sejauh=" ".join(hasil),
            ))

            ringkasan.append({
                "bigram": pasangan,
                "hasil": p1 + p2,
                "offset": [o1, o2],
                "q": q1 + q2,
                "aturan": aturan,
            })

    # -------------------------------------------------------------------------
    # Tahap 5: hasil akhir
    # -------------------------------------------------------------------------
    gabung = "".join(hasil)
    if mode == "enkripsi":
        judul_akhir = "Ciphertext selesai"
        penjelasan_akhir = (
            f"Seluruh {n} bigram selesai diproses. Perhatikan bahwa bigram "
            f"plainteks yang sama dapat menghasilkan ciphertext berbeda, dan "
            f"tidak ada pola simetri AB/BA yang tersisa."
        )
    else:
        judul_akhir = "Plaintext selesai"
        penjelasan_akhir = (
            f"Seluruh {n} bigram selesai didekripsi. Hasil ini masih memuat "
            f"huruf X yang disisipkan saat penyiapan bigram, karena X juga "
            f"huruf sah sehingga pembuangan otomatis bersifat heuristik."
        )

    frames.append(_frame(
        "selesai",
        judul_akhir,
        penjelasan_akhir,
        rumus=" ".join(_kelompok(gabung)),
        hasil_sejauh=" ".join(_kelompok(gabung)),
    ))

    # -------------------------------------------------------------------------
    # PENGAMAN KEBENARAN: bandingkan dengan metode resmi
    # -------------------------------------------------------------------------
    if mode == "enkripsi":
        acuan = chain.enkripsi(teks)
    else:
        acuan = chain.dekripsi(teks)

    assert gabung == acuan, (
        "Jejak animasi tidak konsisten dengan algoritma. "
        f"jejak={gabung!r} acuan={acuan!r}"
    )

    return {
        "mode": mode,
        "kunci": kunci,
        "teks_asli": teks,
        "grid": list(chain.grid),
        "iv": [chain.iv[0], chain.iv[1]],
        "kunci_bersih": kunci_bersih,
        "huruf_unik": unik,
        "bigram": bigram,
        "jumlah_bigram": n,
        "hasil": gabung,
        "hasil_kelompok": _kelompok(gabung),
        "ringkasan": ringkasan,
        "frames": frames,
    }


# =============================================================================
# UJI CEPAT
# =============================================================================

if __name__ == "__main__":
    import sys

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    KUNCI = "JALAN GANESHA SEPULUH"
    PESAN = "temui ibu nanti malam"

    for mode in ("enkripsi", "dekripsi"):
        masukan = PESAN if mode == "enkripsi" else "AROAXYKXFCQFDRUQNTXR"
        j = buat_jejak(masukan, KUNCI, mode)
        print("=" * 70)
        print(f" MODE {mode.upper()}")
        print("=" * 70)
        print(f" Grid   : {''.join(j['grid'])}")
        print(f" IV     : {j['iv']}")
        print(f" Bigram : {' '.join(j['bigram'])}")
        print(f" Hasil  : {' '.join(j['hasil_kelompok'])}")
        print(f" Frame  : {len(j['frames'])}")
        print()
        for f in j["frames"]:
            print(f"  [{f['fase']:<12}] {f['judul']}")
        print()
