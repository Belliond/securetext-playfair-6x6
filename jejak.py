"""
=============================================================================
 JEJAK LANGKAH SECURETEXT (untuk animasi web)
=============================================================================

 Modul ini TIDAK mengimplementasikan ulang algoritma. Semua perhitungan
 memanggil fungsi dari securetext.py. Tugasnya hanya MEREKAM nilai antara
 agar dapat diputar ulang di peramban.

 PENGAMAN KEBENARAN
   Rangkaian frame di-assert menghasilkan cipherteks/plainteks yang sama
   persis dengan SecureText.enkripsi/dekripsi. Animasi tidak mungkin
   menampilkan langkah yang berbeda dari program inti.
=============================================================================
"""

from __future__ import annotations

from securetext import (SET, SecureText, buang_filler, normalisasi,
                        pulihkan_format, siapkan_pasangan)

# Batas panjang teks inti agar animasi tetap nyaman diputar.
BATAS_KARAKTER = 400


def _frame(fase: str, judul: str, penjelasan: str, **extra) -> dict:
    """Bangun satu frame animasi dengan kunci yang selalu lengkap."""
    f = {
        "fase": fase,
        "judul": judul,
        "penjelasan": penjelasan,
        "teks_inti": None,
        "sorot_inti": [],
        "pad": None,
        "sorot_pad": [],
        "pasangan": [],
        "sorot_pasangan": [],
        "aturan": None,
        "masukan": None,
        "hasil": None,
        "pos_a": None,
        "pos_b": None,
        "pos_hasil": None,
        "pos_sel": [],
        "baris": None,
        "kolom": None,
    }
    f.update(extra)
    return f


def _aturan(st: SecureText, a: str, b: str) -> tuple[str, list[list]]:
    """Tentukan aturan Playfair yang berlaku dan sel yang disorot."""
    ra, ca = st.posisi[a]
    rb, cb = st.posisi[b]
    if ra == rb:
        return "baris", [[ra, ca], [rb, cb]]
    if ca == cb:
        return "kolom", [[ra, ca], [rb, cb]]
    return "persegi", [[ra, ca], [rb, cb], [ra, cb], [rb, ca]]


def _pasangan(pad: str) -> list[str]:
    return [pad[i:i + 2] for i in range(0, len(pad), 2)]


def buat_jejak(mode: str, kunci: str, teks: str,
               metadata: dict | None = None) -> dict:
    """
    Hasilkan jejak lengkap untuk satu proses enkripsi atau dekripsi.

    mode     : 'enkripsi' atau 'dekripsi'
    kunci    : kata kunci
    teks     : plainteks (enkripsi) atau cipherteks (dekripsi)
    metadata : wajib untuk mode 'dekripsi'
    """
    if mode not in ("enkripsi", "dekripsi"):
        raise ValueError("mode harus 'enkripsi' atau 'dekripsi'")
    if not isinstance(teks, str) or not teks.strip():
        raise ValueError("teks tidak boleh kosong")

    st = SecureText(kunci)  # melempar ValueError bila kunci kosong
    langkah: list[dict] = []

    # ---- frame: matriks ------------------------------------------------
    langkah.append(_frame(
        "matriks",
        "Membentuk matriks 6 x 6",
        f"Kata kunci disaring menjadi karakter unik (huruf besar, hanya A-Z "
        f"dan 0-9). Sisa karakter yang belum ada disambungkan pada akhirnya "
        f"secara berurutan, lalu diisikan ke matriks 6 x 6 baris per baris.",
        teks_inti=None,
    ))

    if mode == "enkripsi":
        inti, buang, kecil = normalisasi(teks)
        if not inti:
            raise ValueError("teks tidak memuat huruf atau angka")
        if len(inti) > BATAS_KARAKTER:
            raise ValueError(
                f"teks terlalu panjang untuk animasi ({len(inti)} karakter). "
                f"Maksimum {BATAS_KARAKTER}.")

        pad, sisip = siapkan_pasangan(inti)
        pasangan = _pasangan(pad)

        # ---- frame: normalisasi ----------------------------------------
        catatan = [
            f"Teks asli {len(teks)} karakter.",
            f"Karakter yang dibuang: {len(buang)} "
            f"(spasi, tanda baca, atau simbol).",
        ]
        if kecil:
            catatan.append(
                f"Posisi yang aslinya huruf kecil dicatat: {len(kecil)}.")
        catatan.append(f"Teks inti: {inti}")
        langkah.append(_frame(
            "normalisasi", "Normalisasi teks", " ".join(catatan),
            teks_inti=inti, pad=inti))

        # ---- frame: pasangan + huruf pengisi ---------------------------
        if sisip:
            ket = (f"Ditemukan {len(sisip)} posisi yang perlu disisipi huruf "
                   f"pengisi (X/Q/Z) karena pasangan kembar atau jumlah "
                   f"karakter ganjil.")
        else:
            ket = "Tidak ada pasangan kembar dan jumlah karakter genap."
        langkah.append(_frame(
            "pasangan", "Menyiapkan pasangan dan huruf pengisi", ket,
            teks_inti=inti, pad=pad, sisip=sisip, pasangan=pasangan,
            sorot_pad=list(sisip)))

        # ---- frame: memisahkan dua-dua secara bertahap -----------------
        set_sisip = set(sisip)
        for i, dua in enumerate(pasangan):
            mulai = i * 2
            ada = [p for p in (mulai, mulai + 1) if p in set_sisip]
            if ada:
                rinci = (f"Karakter ke-{mulai + 1} dan ke-{mulai + 2} digabung "
                         f"menjadi '{dua}'. Salah satunya huruf pengisi, jadi "
                         f"bukan bagian asli teks.")
            else:
                rinci = (f"Karakter ke-{mulai + 1} dan ke-{mulai + 2} teks inti "
                         f"digabung menjadi pasangan '{dua}'.")
            langkah.append(_frame(
                "pisah",
                f"Memisahkan {i + 1}/{len(pasangan)}: {dua}",
                rinci,
                teks_inti=inti, pad=pad, pasangan=pasangan[:i + 1],
                sorot_pasangan=[i], sorot_pad=ada))

        # ---- frame: cari posisi lalu terapkan aturan per pasangan ------
        hasil_bagian: list[str] = []
        for i, (a, b) in enumerate(pasangan):
            ra, ca = st.posisi[a]
            rb, cb = st.posisi[b]
            langkah.append(_frame(
                "cari",
                f"Pasangan {i + 1}/{len(pasangan)}: mencari {a}{b} di tabel",
                f"'{a}' ada di baris {ra + 1}, kolom {ca + 1}. "
                f"'{b}' ada di baris {rb + 1}, kolom {cb + 1}.",
                teks_inti=inti, pad=pad, pasangan=pasangan,
                sorot_pasangan=[i], masukan=[a, b],
                pos_a=[ra, ca], pos_b=[rb, cb],
                pos_sel=[[ra, ca], [rb, cb]],
                result_text=(f"{a} \u2192 baris {ra + 1} kolom {ca + 1}"
                             f"    {b} \u2192 baris {rb + 1} kolom {cb + 1}")))

            aturan, pos_sel = _aturan(st, a, b)
            c1, c2 = st.enkripsi_bigram(a, b)
            langkah.append(_frame(
                "aturan",
                f"Pasangan {i + 1}/{len(pasangan)}: {a}{b} \u2192 {c1}{c2}",
                {
                    "baris": f"'{a}' dan '{b}' satu baris, tiap karakter "
                             f"digeser 1 sel ke kanan.",
                    "kolom": f"'{a}' dan '{b}' satu kolom, tiap karakter "
                             f"digeser 1 sel ke bawah.",
                    "persegi": f"'{a}' dan '{b}' beda baris dan kolom; "
                               f"sudut persegi panjangnya ditukar.",
                }[aturan],
                teks_inti=inti, pad=pad, pasangan=pasangan,
                sorot_pasangan=[i], aturan=aturan,
                masukan=[a, b], hasil=[c1, c2],
                pos_a=[ra, ca], pos_b=[rb, cb],
                pos_hasil=[list(st.posisi[c1]), list(st.posisi[c2])],
                pos_sel=pos_sel,
                result_text=f"{a}{b} \u2192 {c1}{c2}   (aturan {aturan})"))
            hasil_bagian.append(c1 + c2)

        ct = "".join(hasil_bagian)

        # ---- frame: selesai --------------------------------------------
        langkah.append(_frame(
            "selesai", "Cipherteks selesai",
            f"Seluruh {len(pasangan)} pasangan selesai dienkripsi. "
            f"Metadata mencatat posisi filler dan info format asli agar "
            f"plainteks dapat dipulihkan persis.",
            teks_inti=inti, pad=pad, pasangan=pasangan, hasil=ct))

        meta = {"v": 1, "sisip": sisip, "buang": buang, "kecil": kecil}

        # pengaman kebenaran
        acuan, meta_acuan = st.enkripsi(teks)
        assert ct == acuan and meta == meta_acuan, (
            f"Jejak tidak konsisten: {ct!r} vs {acuan!r}")

        return {
            "mode": mode, "kunci": kunci, "teks_asli": teks,
            "matriks": list(st.grid), "teks_inti": inti,
            "buang": buang, "kecil": kecil, "pad": pad, "sisip": sisip,
            "pasangan": pasangan, "metadata": meta, "hasil": ct,
            "langkah": langkah,
        }

    # ============================ DEKRIPSI ==============================
    if metadata is None:
        raise ValueError("dekripsi membutuhkan metadata")

    bersih = "".join(ch for ch in teks.upper() if not ch.isspace())
    if not bersih:
        raise ValueError("cipherteks tidak boleh kosong")
    if any(ch not in SET for ch in bersih):
        raise ValueError("cipherteks memuat karakter yang tidak didukung")
    if len(bersih) % 2:
        raise ValueError(
            f"panjang cipherteks harus genap, tetapi {len(bersih)} karakter")
    if len(bersih) > BATAS_KARAKTER:
        raise ValueError("cipherteks terlalu panjang untuk animasi")

    pasangan = [bersih[i:i + 2] for i in range(0, len(bersih), 2)]

    langkah.append(_frame(
        "normalisasi", "Membersihkan cipherteks",
        "Spasi pada cipherteks diabaikan, huruf dijadikan kapital. "
        "Cipherteks harus memuat karakter A-Z / 0-9 dengan jumlah genap.",
        teks_inti=bersih, pad=bersih))
    langkah.append(_frame(
        "pasangan", "Memecah cipherteks menjadi pasangan",
        f"{len(bersih)} karakter cipherteks dipecah menjadi "
        f"{len(pasangan)} pasangan.",
        teks_inti=bersih, pad=bersih, pasangan=pasangan))

    # ---- frame: memisahkan dua-dua secara bertahap ---------------------
    for i, dua in enumerate(pasangan):
        mulai = i * 2
        langkah.append(_frame(
            "pisah",
            f"Memisahkan {i + 1}/{len(pasangan)}: {dua}",
            f"Karakter ke-{mulai + 1} dan ke-{mulai + 2} cipherteks digabung "
            f"menjadi pasangan '{dua}'.",
            teks_inti=bersih, pad=bersih, pasangan=pasangan[:i + 1],
            sorot_pasangan=[i]))

    # ---- frame: cari posisi lalu terapkan aturan per pasangan ----------
    hasil_bagian = []
    for i, (a, b) in enumerate(pasangan):
        ra, ca = st.posisi[a]
        rb, cb = st.posisi[b]
        langkah.append(_frame(
            "cari",
            f"Pasangan {i + 1}/{len(pasangan)}: mencari {a}{b} di tabel",
            f"'{a}' ada di baris {ra + 1}, kolom {ca + 1}. "
            f"'{b}' ada di baris {rb + 1}, kolom {cb + 1}.",
            teks_inti=bersih, pad=bersih, pasangan=pasangan,
            sorot_pasangan=[i], masukan=[a, b],
            pos_a=[ra, ca], pos_b=[rb, cb],
            pos_sel=[[ra, ca], [rb, cb]],
            result_text=(f"{a} \u2192 baris {ra + 1} kolom {ca + 1}"
                         f"    {b} \u2192 baris {rb + 1} kolom {cb + 1}")))

        aturan, pos_sel = _aturan(st, a, b)
        p1, p2 = st.dekripsi_bigram(a, b)
        langkah.append(_frame(
            "aturan",
            f"Pasangan {i + 1}/{len(pasangan)}: {a}{b} \u2192 {p1}{p2}",
            {
                "baris": f"'{a}' dan '{b}' satu baris, tiap karakter "
                         f"digeser 1 sel ke kiri (kebalikan enkripsi).",
                "kolom": f"'{a}' dan '{b}' satu kolom, tiap karakter "
                         f"digeser 1 sel ke atas (kebalikan enkripsi).",
                "persegi": f"'{a}' dan '{b}' beda baris dan kolom; sudut "
                           f"persegi panjangnya ditukar (sama dengan enkripsi).",
            }[aturan],
            teks_inti=bersih, pad=bersih, pasangan=pasangan,
            sorot_pasangan=[i], aturan=aturan,
            masukan=[a, b], hasil=[p1, p2],
            pos_a=[ra, ca], pos_b=[rb, cb],
            pos_hasil=[list(st.posisi[p1]), list(st.posisi[p2])],
            pos_sel=pos_sel,
            result_text=f"{a}{b} \u2192 {p1}{p2}   (aturan {aturan})"))
        hasil_bagian.append(p1 + p2)

    pad = "".join(hasil_bagian)
    sisip = metadata.get("sisip", [])
    inti = buang_filler(pad, sisip)

    langkah.append(_frame(
        "filler", "Membuang filler",
        f"Karakter pada posisi {sisip or '—'} dibuang karena itu filler "
        f"buatan, bukan bagian dari plainteks.",
        teks_inti=inti, pad=pad, pasangan=pasangan,
        sorot_pad=list(sisip)))

    plaintext = pulihkan_format(inti, metadata.get("buang", []),
                                metadata.get("kecil", []))
    langkah.append(_frame(
        "selesai", "Plainteks selesai",
        "Format asli dipulihkan memakai metadata: spasi dan tanda baca "
        "dikembalikan ke posisinya, huruf kecil dikembalikan.",
        teks_inti=inti, pad=pad, pasangan=pasangan, hasil=plaintext))

    acuan = st.dekripsi(teks, metadata)
    assert plaintext == acuan, (
        f"Jejak tidak konsisten: {plaintext!r} vs {acuan!r}")

    return {
        "mode": mode, "kunci": kunci, "teks_asli": teks,
        "matriks": list(st.grid), "teks_inti": bersih,
        "buang": metadata.get("buang", []), "kecil": metadata.get("kecil", []),
        "pad": pad, "sisip": sisip, "pasangan": pasangan,
        "metadata": metadata, "hasil": plaintext, "langkah": langkah,
    }


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    j = buat_jejak("enkripsi", "KRIPTOGRAFI", "Halo, Dunia!")
    print("Hasil:", j["hasil"])
    print("Langkah:", len(j["langkah"]))
    for f in j["langkah"]:
        print(f"  [{f['fase']:<11}] {f['judul']}")
