"""
=============================================================================
 PEMBUAT LAPORAN TUGAS BESAR KRIPTOGRAFI (DOCX) — SECURETEXT
=============================================================================

 Membangun laporan sesuai "Spesifikasi Tugas Besar Kriptografi 2026":

   Cover, Daftar Isi, Bab I-V, Daftar Pustaka, Lampiran.

 Bab IV menyisipkan tangkapan layar dari dok/lampiran/ dan tabel hasil
 pengujian dari uji.jalankan().

 Jalankan: python buat_laporan.py
=============================================================================
"""

from __future__ import annotations

import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = "Laporan Tugas Besar Kriptografi - SecureText.docx"
LAMPIRAN_DIR = os.path.join("dok", "lampiran")

# doc diisi oleh buat(); fungsi bantu di bawah memakainya sebagai global.
doc: Document = None


# =============================================================================
# FUNGSI BANTU PEMBANGUN DOKUMEN
# =============================================================================

def p(teks="", tebal=False, miring=False, rata="justify", ukuran=None):
    pr = doc.add_paragraph()
    pr.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                    "center": WD_ALIGN_PARAGRAPH.CENTER,
                    "left": WD_ALIGN_PARAGRAPH.LEFT,
                    "right": WD_ALIGN_PARAGRAPH.RIGHT}[rata]
    run = pr.add_run(teks)
    run.bold = tebal
    run.italic = miring
    if ukuran:
        run.font.size = Pt(ukuran)
    return pr


def kode(teks, keterangan=None):
    """Blok kode monospasi berlatar abu-abu."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sel = tbl.rows[0].cells[0]
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), "F2F2F2")
    sel._tc.get_or_add_tcPr().append(shd)

    par0 = sel.paragraphs[0]
    par0.paragraph_format.space_after = Pt(0)
    par0.paragraph_format.line_spacing = 1.0
    for i, baris in enumerate(teks.split("\n")):
        if i:
            par0 = sel.add_paragraph()
            par0.paragraph_format.space_after = Pt(0)
            par0.paragraph_format.line_spacing = 1.0
        run = par0.add_run(baris)
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")

    if keterangan:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(keterangan)
        r.font.size = Pt(9)
        r.italic = True
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(0)


def tabel(header, baris, keterangan=None, lebar=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER

    for row in t.rows:
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))
    tr_pr = t.rows[0]._tr.get_or_add_trPr()
    if tr_pr.find(qn("w:tblHeader")) is None:
        tr_pr.append(OxmlElement("w:tblHeader"))

    for i, h in enumerate(header):
        sel = t.rows[0].cells[i]
        sel.text = ""
        pr = sel.paragraphs[0]
        pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pr.paragraph_format.space_after = Pt(2)
        pr.paragraph_format.line_spacing = 1.0
        r = pr.add_run(str(h))
        r.bold = True
        r.font.size = Pt(10)

    for data in baris:
        cells = t.add_row().cells
        tr_pr = cells[0]._tc.getparent().get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))
        for i, nilai in enumerate(data):
            cells[i].text = ""
            pr = cells[i].paragraphs[0]
            pr.paragraph_format.space_after = Pt(2)
            pr.paragraph_format.line_spacing = 1.0
            if i > 0:
                pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = pr.add_run(str(nilai))
            r.font.size = Pt(10)

    if lebar:
        for row in t.rows:
            for i, w in enumerate(lebar):
                row.cells[i].width = Cm(w)

    for row in t.rows[:-1]:
        for sel in row.cells:
            for pr in sel.paragraphs:
                pr.paragraph_format.keep_with_next = True
    if keterangan:
        for sel in t.rows[-1].cells:
            for pr in sel.paragraphs:
                pr.paragraph_format.keep_with_next = True
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.keep_together = True
        r = cap.add_run(keterangan)
        r.font.size = Pt(9)
        r.italic = True
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def butir(items, nomor=True):
    for i, teks in enumerate(items, 1):
        pr = doc.add_paragraph()
        pr.paragraph_format.left_indent = Cm(0.9)
        pr.paragraph_format.first_line_indent = Cm(-0.5)
        pr.paragraph_format.space_after = Pt(3)
        pr.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pr.add_run(f"{i}. " if nomor else "\u2022 ").bold = False
        pr.add_run(teks)


def bab(judul, halaman_baru=True):
    hh = doc.add_heading(judul, level=1)
    hh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if halaman_baru:
        hh.paragraph_format.page_break_before = True
    return hh


def h2(teks):
    return doc.add_heading(teks, level=2)


def h3(teks):
    return doc.add_heading(teks, level=3)


def gambar(nama, keterangan, lebar=15.0):
    """Sisipkan PNG dari dok/lampiran/ bila ada."""
    path = os.path.join(LAMPIRAN_DIR, nama)
    if not os.path.exists(path):
        p(f"[tangkapan layar {nama} belum tersedia]", miring=True, rata="center")
        return
    pr = doc.add_paragraph()
    pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr.add_run().add_picture(path, width=Cm(lebar))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run(keterangan)
    r.font.size = Pt(9)
    r.italic = True


def nomor_halaman(sec, format_angka="decimal", mulai=None):
    footer = sec.footer
    footer.is_linked_to_previous = False
    pr = footer.paragraphs[0]
    pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if format_angka is None:
        return
    sect_pr = sec._sectPr
    pg = sect_pr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sect_pr.append(pg)
    pg.set(qn("w:fmt"), format_angka)
    if mulai is not None:
        pg.set(qn("w:start"), str(mulai))
    run = pr.add_run()
    for jenis, teks in [("begin", None), (None, "PAGE"), ("end", None)]:
        if jenis:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), jenis)
            run._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = teks
            run._r.append(it)
    run.font.size = Pt(10)


def daftar_isi_otomatis():
    """Sisipkan field TOC Word (mengisi sendiri saat dokumen dibuka)."""
    pr = doc.add_paragraph()
    run = pr.add_run()
    awal = OxmlElement("w:fldChar")
    awal.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    pisah = OxmlElement("w:fldChar")
    pisah.set(qn("w:fldCharType"), "separate")
    contoh = OxmlElement("w:t")
    contoh.text = "Buka di Microsoft Word, lalu klik kanan dan pilih Update Field untuk mengisi daftar isi."
    akhir = OxmlElement("w:fldChar")
    akhir.set(qn("w:fldCharType"), "end")
    for x in (awal, instr, pisah, contoh, akhir):
        run._r.append(x)


def aktifkan_perbarui_field():
    settings = doc.settings.element
    uf = settings.find(qn("w:updateFields"))
    if uf is None:
        uf = OxmlElement("w:updateFields")
        settings.append(uf)
    uf.set(qn("w:val"), "true")


# =============================================================================
# PEMBANGUN LAPORAN UTAMA
# =============================================================================

def buat() -> str:
    """Bangun dan simpan laporan. Mengembalikan nama berkas keluaran."""
    global doc
    doc = Document()

    # --- gaya dasar -------------------------------------------------------
    for nama, ukuran, tebal in [
        ("Normal", 11, False),
        ("Heading 1", 14, True),
        ("Heading 2", 12, True),
        ("Heading 3", 11, True),
    ]:
        st = doc.styles[nama]
        st.font.name = "Times New Roman"
        st.font.size = Pt(ukuran)
        st.font.bold = tebal
        st.font.color.rgb = RGBColor(0, 0, 0)
        rpr = st.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.append(rf)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(attr), "Times New Roman")

    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(3.0)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.5)
    sec.bottom_margin = Cm(3.0)

    par = doc.styles["Normal"].paragraph_format
    par.line_spacing = 1.5
    par.space_after = Pt(6)

    # =====================================================================
    # COVER
    # =====================================================================
    for _ in range(2):
        doc.add_paragraph()
    p("LAPORAN TUGAS BESAR", tebal=True, rata="center", ukuran=14)
    p("MATA KULIAH KRIPTOGRAFI", tebal=True, rata="center", ukuran=14)
    doc.add_paragraph()
    p("SECURETEXT: MODIFIKASI PLAYFAIR CIPHER MENJADI MATRIKS 6 x 6 "
      "ALFANUMERIK DENGAN FILLER DINAMIS DAN PEMULIHAN PLAINTEKS PERSIS "
      "MELALUI METADATA",
      tebal=True, rata="center", ukuran=14)
    doc.add_paragraph()
    p("Disusun untuk memenuhi Tugas Besar Mata Kuliah Kriptografi",
      rata="center")
    doc.add_paragraph()
    doc.add_paragraph()
    p("Disusun oleh:", rata="center")
    for nim, nama in [("NIM1", "Nama Mahasiswa 1"),
                      ("NIM2", "Nama Mahasiswa 2"),
                      ("NIM3", "Nama Mahasiswa 3"),
                      ("NIM4", "Nama Mahasiswa 4"),
                      ("NIM5", "Nama Mahasiswa 5")]:
        p(f"{nama} ({nim})", rata="center")
    doc.add_paragraph()
    doc.add_paragraph()
    p("PROGRAM STUDI TEKNIK INFORMATIKA", rata="center", tebal=True)
    p("JURUSAN TEKNOLOGI PRODUKSI DAN INDUSTRI", rata="center", tebal=True)
    p("INSTITUT TEKNOLOGI SUMATERA", rata="center", tebal=True)
    p("2026", rata="center", tebal=True)

    nomor_halaman(doc.sections[0], format_angka=None)

    # =====================================================================
    # DAFTAR ISI (field TOC Word)
    # =====================================================================
    sec_isi = doc.add_section(WD_SECTION.NEW_PAGE)
    nomor_halaman(sec_isi, format_angka="lowerRoman", mulai=1)
    hh = doc.add_heading("DAFTAR ISI", level=1)
    hh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hh.paragraph_format.space_after = Pt(12)
    daftar_isi_otomatis()
    aktifkan_perbarui_field()

    # =====================================================================
    # BATANG TUBUH
    # =====================================================================
    sec_badan = doc.add_section(WD_SECTION.NEW_PAGE)
    nomor_halaman(sec_badan, format_angka="decimal", mulai=1)

    _bab_i()
    _bab_ii()
    _bab_iii()
    _bab_iv()
    _bab_v()
    _daftar_pustaka()
    _lampiran()

    doc.save(OUT)
    return OUT


# ---------------------------------------------------------------------------
# BAB I  PENDAHULUAN
# ---------------------------------------------------------------------------

def _bab_i():
    bab("BAB I\nPENDAHULUAN", halaman_baru=False)

    h2("1.1 Latar Belakang")
    p("Pertukaran data digital melalui jaringan menuntut adanya jaminan kerahasiaan. "
      "Data yang dikirimkan harus dijaga agar tidak dapat dibaca oleh pihak yang tidak "
      "berwenang. Salah satu pendekatan yang digunakan adalah kriptografi, yaitu ilmu "
      "dan teknik untuk mengamankan informasi melalui proses penyandian (enkripsi) "
      "sehingga hanya pihak yang memiliki kunci dapat memulihkan informasi semula "
      "(dekripsi) (Stallings, 2017).")
    p("Kriptografi klasik merupakan kriptografi yang berkembang sebelum adanya komputer "
      "digital. Cipher pada kriptografi klasik umumnya hanya memproses huruf alfabet dan "
      "menggunakan pena serta kertas. Walaupun sudah tidak digunakan untuk mengamankan "
      "data nyata, cipher klasik tetap dipelajari karena menjadi dasar bagi algoritma "
      "kriptografi modern dan karena kelemahannya memberi pelajaran penting tentang cara "
      "merancang cipher yang lebih kuat (Munir, 2019).")
    p("Salah satu cipher klasik yang banyak dikaji adalah Playfair Cipher. Cipher ini "
      "ditemukan oleh Sir Charles Wheatstone pada tahun 1854 dan dipromosikan oleh Baron "
      "Lyon Playfair sehingga namanya melekat. Berbeda dengan cipher klasik lain yang "
      "mengenkripsi satu huruf setiap kali, Playfair mengenkripsi pasangan huruf "
      "(bigram). Tujuannya adalah membuat distribusi frekuensi huruf di dalam cipherteks "
      "menjadi lebih datar sehingga analisis frekuensi huruf tunggal tidak lagi bekerja "
      "(Stinson & Paterson, 2018).")
    p("Meskipun demikian, Playfair Cipher masih memiliki beberapa kelemahan. Pertama, "
      "Playfair hanya memakai bujursangkar 5 x 5 sehingga jumlah karakter yang dapat "
      "ditangani terbatas pada 25 huruf dan tidak dapat memuat angka. Kedua, Playfair "
      "masih dapat dipecahkan dengan analisis frekuensi pasangan huruf karena ukuran "
      "poligramnya hanya dua huruf. Ketiga, Playfair memiliki sifat simetri bigram, yaitu "
      "bila bigram AB dienkripsi menjadi XY, maka bigram BA dienkripsi menjadi YX, "
      "sehingga struktur pasangan terbalik tetap terlihat. Keempat, bigram plainteks "
      "yang sama selalu menghasilkan bigram cipherteks yang sama, sehingga pola "
      "pengulangan pada plainteks ikut terlihat pada cipherteks (Katz & Lindell, 2020).")
    p("Berdasarkan permasalahan tersebut, tugas besar ini merancang sebuah modifikasi "
      "Playfair Cipher yang diberi nama SecureText. Modifikasi dilakukan pada tiga hal. "
      "Pertama, bujursangkar kunci diperbesar menjadi 6 x 6 sehingga dapat memuat 26 "
      "huruf A-Z dan 10 angka 0-9 (36 karakter) sekaligus memperkecil peluang pencocokan "
      "frekuensi. Kedua, karakter pengisi (filler) untuk pasangan kembar dan jumlah ganjil "
      "dipilih secara dinamis dari himpunan {X, Q, Z} sehingga tidak selalu memakai satu "
      "huruf yang dapat dikenali. Ketiga, informasi format asli (spasi, tanda baca, dan "
      "huruf kecil) disimpan di dalam metadata sehingga plainteks dapat dipulihkan "
      "kembali secara persis, bukan secara heuristik. Ketiga aturan inti Playfair "
      "(baris, kolom, dan tukar sudut persegi panjang) tidak diubah, sehingga SecureText "
      "tetap merupakan keluarga Playfair Cipher.")

    h2("1.2 Rumusan Masalah")
    butir([
        "Bagaimana memodifikasi Playfair Cipher agar menggunakan bujursangkar kunci "
        "6 x 6 alfanumerik (A-Z dan 0-9) dan bagaimana pengaruhnya terhadap pembentukan "
        "matriks kunci?",
        "Bagaimana menerapkan filler dinamis untuk menangani pasangan karakter kembar "
        "dan jumlah karakter ganjil tanpa mengubah aturan dasar Playfair?",
        "Bagaimana menyimpan metadata sehingga plainteks beserta format aslinya dapat "
        "dipulihkan kembali secara persis pada proses dekripsi?",
        "Bagaimana hasil pengujian enkripsi dan dekripsi SecureText, termasuk pada teks "
        "yang memuat angka, huruf kecil, spasi, dan tanda baca?",
    ])

    h2("1.3 Tujuan")
    butir([
        "Merancang dan mengimplementasikan Modified Playfair Cipher 6 x 6 alfanumerik "
        "dengan filler dinamis dalam bahasa pemrograman Python.",
        "Membangun mekanisme metadata yang mampu memulihkan plainteks secara persis "
        "sesuai format aslinya pada proses dekripsi.",
        "Membuat program dengan tampilan sederhana, yaitu antarmuka baris perintah (CLI) "
        "dan antarmuka web yang menampilkan proses enkripsi dan dekripsi langkah demi "
        "langkah.",
        "Menguji dan menganalisis kinerja serta kebenaran algoritma melalui sejumlah "
        "kasus uji.",
    ])

    h2("1.4 Batasan Masalah")
    butir([
        "Algoritma yang dimodifikasi terbatas pada Playfair Cipher dengan bujursangkar "
        "kunci 6 x 6.",
        "Karakter yang didukung adalah 26 huruf kapital A-Z dan 10 angka 0-9. Karakter "
        "di luar himpunan tersebut (spasi, tanda baca, simbol) dibuang saat enkripsi dan "
        "dipulihkan melalui metadata.",
        "Metadata tidak dilengkapi proteksi integritas; perubahan pada metadata akan "
        "mengubah hasil pemulihan format. Hal ini berada di luar cakupan tugas.",
        "Metode enkripsi yang dipakai tetap merupakan cipher klasik simetris dan "
        "ditujukan hanya untuk keperluan pembelajaran, bukan untuk mengamankan data "
        "nyata.",
        "Program diimplementasikan memakai bahasa Python dengan pustaka standar; pustaka "
        "tambahan hanya digunakan untuk membuat berkas laporan.",
    ])


# ---------------------------------------------------------------------------
# BAB II  LANDASAN TEORI DAN TINJAUAN PUSTAKA
# ---------------------------------------------------------------------------

def _bab_ii():
    bab("BAB II\nLANDASAN TEORI DAN TINJAUAN PUSTAKA")

    h2("2.1 Kriptografi dan Cipher Klasik")
    p("Kriptografi adalah ilmu dan seni untuk menjaga kerahasiaan pesan dengan mengubah "
      "pesan menjadi bentuk yang tidak dapat dibaca tanpa kunci tertentu. Proses "
      "mengubah pesan asli (plainteks) menjadi pesan tersandi (cipherteks) disebut "
      "enkripsi, sedangkan proses sebaliknya disebut dekripsi (Stallings, 2017).")
    p("Berdasarkan zamannya, kriptografi dibedakan menjadi kriptografi klasik dan "
      "kriptografi modern. Kriptografi klasik bekerja pada satuan huruf atau kelompok "
      "huruf dan hanya menggunakan operasi substitusi dan transposisi, umumnya memproses "
      "alfabet A-Z. Cipher klasik yang mengenkripsi satu huruf setiap kali disebut cipher "
      "substitusi sederhana, sedangkan cipher yang mengenkripsi sekelompok huruf setiap "
      "kali disebut cipher poligram. Playfair Cipher termasuk cipher poligram dengan "
      "ukuran poligram dua huruf (bigram) (Munir, 2019).")
    p("Kelemahan utama cipher substitusi adalah distribusi frekuensi huruf pada "
      "cipherteks masih menyerupai distribusi frekuensi huruf pada bahasa asli, sehingga "
      "dapat dianalisis secara statistik. Enkripsi bigram pada Playfair memperlebar "
      "ruang pasangan karakter dan mempersulit analisis frekuensi huruf tunggal, tetapi "
      "belum menghilangkan analisis frekuensi pasangan huruf (Katz & Lindell, 2020).")

    h2("2.2 Playfair Cipher")
    p("Playfair Cipher menggunakan sebuah bujursangkar kunci berukuran 5 x 5 yang berisi "
      "25 huruf. Enkripsi dilakukan terhadap pasangan huruf, bukan huruf tunggal. "
      "Terdapat tiga tahap utama pada Playfair: pembentukan bujursangkar kunci, "
      "penyiapan plainteks menjadi bigram, dan penerapan tiga aturan enkripsi "
      "(Munir, 2019; Stinson & Paterson, 2018).")

    h3("2.2.1 Bujursangkar Kunci")
    p("Bujursangkar kunci dibentuk dari sebuah kata kunci. Huruf-huruf kata kunci yang "
      "unik dituliskan terlebih dahulu, baru kemudian sisa huruf alfabet yang belum "
      "muncul. Pada Playfair standar, alfabet yang dipakai hanya 25 huruf karena satu "
      "huruf biasanya huruf J dihilangkan atau digabungkan dengan I. Contoh bujursangkar "
      "5 x 5 dengan kata kunci KRIPTOGRAFI ditunjukkan pada Gambar 2.1.")
    kode("K R I P T\n"
         "O G A F B\n"
         "C D E H J\n"
         "L M N Q S\n"
         "U V W X Y\n"
         "Z (huruf ke-26 disatukan, biasanya J/I)",
         "Gambar 2.1 Contoh bujursangkar kunci 5 x 5 Playfair standar")

    h3("2.2.2 Penyiapan Plainteks menjadi Bigram")
    p("Plainteks disiapkan terlebih dahulu sebelum enkripsi. Prosedur penyiapan bigram "
      "pada Playfair standar adalah sebagai berikut.")
    butir([
        "Seluruh huruf diubah menjadi huruf kapital dan karakter non-alfabet dibuang.",
        "Plainteks dibagi menjadi pasangan dua huruf (bigram).",
        "Bila terdapat dua huruf kembar yang berurutan, disisipkan satu huruf pengisi "
        "(umumnya huruf X) di antara keduanya.",
        "Bila jumlah huruf ganjil, ditambahkan satu huruf pengisi di akhir.",
    ])

    h3("2.2.3 Aturan Enkripsi dan Dekripsi")
    p("Untuk setiap bigram, posisi kedua huruf dicari di dalam bujursangkar kunci. "
      "Terdapat tiga aturan yang berlaku, seperti pada Gambar 2.2.")
    kode("1. Bila kedua huruf berada pada BARIS yang sama:\n"
         "   setiap huruf digeser satu kolom ke kanan (siklik).\n"
         "2. Bila kedua huruf berada pada KOLOM yang sama:\n"
         "   setiap huruf digeser satu baris ke bawah (siklik).\n"
         "3. Bila kedua huruf berada pada baris dan kolom berbeda:\n"
         "   kedua huruf ditukar dengan sudut persegi panjangnya,\n"
         "   yaitu huruf pertama diganti huruf pada barisnya dan kolom\n"
         "   pasangannya, begitu pula sebaliknya.",
         "Gambar 2.2 Tiga aturan Playfair Cipher")
    p("Dekripsi dilakukan dengan membalik arah pergeseran: pada aturan baris digeser ke "
      "kiri, dan pada aturan kolom digeser ke atas. Aturan ketiga bersifat involutif, "
      "artinya operasi yang sama dipakai untuk enkripsi maupun dekripsi.")

    h2("2.3 Kelemahan Playfair Cipher")
    p("Playfair memiliki beberapa kelemahan yang menjadi dasar modifikasi pada tugas "
      "ini (Stallings, 2017; Katz & Lindell, 2020).")
    butir([
        "Ukuran bujursangkar 5 x 5 hanya menampung 25 karakter sehingga tidak dapat "
        "memuat seluruh alfabet sekaligus, apalagi angka. Hal ini memaksa penyatuan dua "
        "huruf (misalnya I dan J) yang menimbulkan ambiguitas.",
        "Metadata poligram hanya dua huruf, sehingga analisis frekuensi pasangan huruf "
        "(digram) masih dapat dipakai untuk memecahkan cipherteks.",
        "Sifat simetri bigram: bigram (a, b) dan (b, a) menghasilkan cipherteks yang "
        "memiliki struktur terbalik, sehingga pasangan terbalik di dalam bahasa alami "
        "tetap terlihat.",
        "Bigram plainteks yang sama selalu menghasilkan bigram cipherteks yang sama, "
        "sehingga pola pengulangan pada plainteks terlihat pada cipherteks.",
        "Pembuangan huruf pengisi X pada fase dekripsi bersifat heuristik: huruf X yang "
        "benar-benar bagian dari plainteks berpotensi ikut terhapus.",
    ])

    h2("2.4 Kriptanalisis dan Analisis Frekuensi")
    p("Kriptanalisis adalah usaha untuk memulihkan plainteks tanpa mengetahui kunci. Pada "
      "cipher klasik, salah satu teknik yang paling ampuh adalah analisis frekuensi, "
      "yaitu memanfaatkan kenyataan bahwa huruf atau pasangan huruf tertentu muncul "
      "dengan frekuensi khas di dalam suatu bahasa. Semakin besar satuan yang "
      "dienkripsi (huruf, bigram, atau trigram) dan semakin besar ruang karakter yang "
      "tersedia, semakin datar distribusi frekuensi cipherteks dan semakin sulit "
      "kriptanalisis frekuensi dilakukan. Selain frekuensi, ukuran statistik lain yang "
      "sering dipakai untuk menilai keacakan cipherteks adalah Index of Coincidence (IC), "
      "yaitu peluang dua huruf yang diambil acak dari cipherteks adalah sama "
      "(Stinson & Paterson, 2018).")

    h2("2.5 Modifikasi Matriks Besar dan Filler Dinamis")
    p("Sejumlah pendekatan umum dipakai untuk memperkuat Playfair. Pertama, memperbesar "
      "bujursangkar kunci dari 5 x 5 menjadi 6 x 6 atau 8 x 8 agar dapat memuat angka "
      "dan/atau seluruh alfabet tanpa penyatuan huruf. Memperbesar ukuran matriks berarti "
      "memperbesar jumlah pasangan karakter (untuk 6 x 6 terdapat 36 x 36 = 1.296 "
      "kemungkinan pasangan) sehingga distribusi frekuensi pasangan menjadi lebih datar "
      "(Schneier, 1996).")
    p("Kedua, memilih huruf pengisi (filler) secara dinamis, bukan selalu huruf X. Pada "
      "Playfair standar, kehadiran huruf X pada cipherteks dapat menjadi petunjuk bahwa "
      "di posisi tersebut terdapat pasangan kembar atau padding. Dengan memilih filler "
      "dari beberapa kandidat, petunjuk tersebut dikurangi.")
    p("Ketiga, menyimpan informasi tambahan (metadata) agar plainteks dapat dipulihkan "
      "persis. Pada Playfair standar, huruf pengisi dibuang secara heuristik sehingga "
      "berisiko menghapus karakter yang sebenarnya bagian dari plainteks. Dengan "
      "mencatat posisi filler dan posisi karakter yang dibuang di dalam metadata, proses "
      "dekripsi menjadi deterministik dan tidak ambigu. Pendekatan SecureText pada tugas "
      "ini menggabungkan ketiga gagasan tersebut.")

    h2("2.6 Penyimpanan Metadata Berformat JSON")
    p("Metadata pada SecureText disimpan dalam format JSON (JavaScript Object Notation), "
      "yaitu format pertukaran data berbasis teks yang ringkas dan mudah dibaca "
      "(ECMA International, 2017). JSON "
      "memetakan langsung ke struktur data Python (objek ke dict, larik ke list), "
      "sehingga dapat diserialisasi dan diuraikan memakai modul json pada pustaka "
      "standar tanpa pustaka tambahan. Metadata SecureText memuat versi format, daftar "
      "indeks filler yang disisipkan, daftar posisi karakter yang dibuang beserta "
      "karakternya, dan daftar indeks huruf kecil.")

    h2("2.7 Bahasa Pemrograman Python")
    p("Implementasi SecureText memakai bahasa Python. Python dipilih karena sintaksnya "
      "ringkas dan mudah dibaca, dilengkapi pustaka standar yang lengkap (termasuk modul "
      "json untuk metadata dan modul http.server untuk antarmuka web), serta berjalan "
      "lintas sistem operasi tanpa kompilasi terpisah. Seluruh perhitungan kriptografi "
      "dipusatkan pada satu modul inti sehingga perilaku program konsisten di CLI, web, "
      "dan pengujian (Python Software Foundation, 2026).")

    h2("2.8 Tinjauan Pustaka")
    p("Tinjauan pustaka ini merangkum sumber-sumber yang menjadi dasar perancangan "
      "SecureText. Pembahasan mengenai konsep dasar kriptografi, cipher klasik, dan "
      "Playfair Cipher mengacu pada buku teks kriptografi yang lazim dipakai, yaitu "
      "Stallings (2017) dan Munir (2019), serta materi kuliah mengenai ragam cipher "
      "klasik. Kedua sumber tersebut menjelaskan aturan Playfair dan kelemahannya, "
      "khususnya sifat simetri bigram dan kerentanan terhadap analisis frekuensi.")
    p("Konsep keamanan dan batas antara cipher klasik dan modern, termasuk pentingnya "
      "ukuran ruang kunci serta peran analisis statistik, dibahas pada Katz dan Lindell "
      "(2020) serta Schneier (1996). Sumber-sumber ini menegaskan bahwa cipher klasik "
      "hanya layak untuk pembelajaran dan tidak untuk mengamankan data nyata, karena "
      "ruang kuncinya kecil dan pola statistiknya masih dapat dieksploitasi.")
    p("Untuk aspek perluasan matriks dan penanganan karakter, sejumlah penelitian "
      "terdahulu mengusulkan variasi Playfair dengan matriks yang lebih besar (misalnya "
      "6 x 6 atau 8 x 8) dan penambahan angka maupun simbol pada himpunan karakter. "
      "Gagasan umum dari penelitian tersebut adalah memperbesar jumlah pasangan karakter "
      "yang mungkin sehingga distribusi frekuensi cipherteks menjadi lebih datar. "
      "SecureText mengambil gagasan perluasan matriks menjadi 6 x 6 alfanumerik dan "
      "menambahkan dua hal yang jarang dibahas bersama, yaitu pemilihan filler dinamis "
      "dan penyimpanan metadata untuk pemulihan plainteks secara persis.")
    p("Berdasarkan penelusuran tersebut, dapat disimpulkan bahwa modifikasi SecureText "
      "tidak mengubah aturan inti Playfair, melainkan memodifikasi tahap persiapan "
      "(ukuran matriks dan pemilihan filler) dan menambahkan lapisan metadata. Dengan "
      "demikian, kebenaran tiga aturan Playfair tetap dapat dipertahankan sekaligus "
      "menutup kelemahan pembuangan filler heuristik pada Playfair standar.")


# ---------------------------------------------------------------------------
# BAB III  METODOLOGI PENELITIAN
# ---------------------------------------------------------------------------

def _bab_iii():
    bab("BAB III\nMETODOLOGI PENELITIAN")

    h2("3.1 Analisis Permasalahan")
    p("Playfair standar memiliki keterbatasan yang telah diuraikan pada Bab II. Untuk "
      "mengatasinya, diperlukan modifikasi yang menyentuh tiga titik tanpa mengubah "
      "tiga aturan intinya. Titik pertama adalah ukuran dan isi bujursangkar kunci, yang "
      "perlu diperbesar agar memuat seluruh huruf A-Z dan angka 0-9. Titik kedua adalah "
      "pemilihan huruf pengisi, yang perlu dibuat dinamis agar tidak mudah dikenali. "
      "Titik ketiga adalah proses pemulihan plainteks, yang perlu dibuat deterministik "
      "agar tidak menghapus karakter yang sebenarnya bagian dari plainteks.")
    p("Kebutuhan fungsional program meliputi kemampuan melakukan enkripsi dan dekripsi "
      "teks melalui CLI, menampilkan matriks kunci dan langkah proses, menyediakan "
      "antarmuka web yang memvisualisasikan proses, serta menjalankan serangkaian kasus "
      "uji yang dapat diperiksa ulang secara otomatis.")

    h2("3.2 Rancangan Algoritma")

    h3("3.2.1 Gagasan Dasar Modifikasi")
    p("SecureText memodifikasi Playfair pada tiga aspek, sementara tiga aturan intinya "
      "(baris, kolom, dan tukar sudut) tetap dipakai apa adanya. Ringkasan modifikasi "
      "diberikan pada Tabel 3.1.")
    tabel(
        ["Aspek", "Playfair standar", "SecureText"],
        [
            ["Ukuran matriks", "5 x 5 (25 huruf)", "6 x 6 (36 karakter)"],
            ["Himpunan karakter", "A-Z, satu huruf disatukan",
             "A-Z dan 0-9 tanpa penyatuan"],
            ["Huruf pengisi", "Selalu X", "Dinamis dari {X, Q, Z}"],
            ["Pemulihan format", "Heuristik (buang X)",
             "Persis melalui metadata"],
            ["Tiga aturan inti", "Dipakai", "Tidak diubah"],
        ],
        "Tabel 3.1 Ringkasan modifikasi Playfair menjadi SecureText",
        lebar=[4.0, 5.0, 5.5],
    )

    h3("3.2.2 Pembentukan Matriks 6 x 6")
    p("Himpunan karakter SecureText adalah 36 karakter:")
    kode('SET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"',
         "Gambar 3.1 Himpunan karakter 36 karakter")
    p("Matriks dibentuk dari kata kunci. Karakter unik kata kunci (huruf kapital, hanya "
      "karakter yang termasuk himpunan) dituliskan terlebih dahulu sesuai urutan "
      "kemunculan pertama, lalu sisa karakter himpunan yang belum terpakai "
      "disambungkan pada akhirnya, dan seluruhnya diisikan ke matriks 6 x 6 baris per "
      "baris. Contoh hasil untuk kata kunci KRIPTOGRAFI ditunjukkan pada Gambar 3.2.")
    kode("Matriks 6 x 6 (kunci KRIPTOGRAFI)\n\n"
         "  K R I P T O\n"
         "  G A F B C D\n"
         "  E H J L M N\n"
         "  Q S U V W X\n"
         "  Y Z 0 1 2 3\n"
         "  4 5 6 7 8 9\n\n"
         "Dibaca berurutan: KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789",
         "Gambar 3.2 Matriks 6 x 6 SecureText")

    h3("3.2.3 Prosedur Enkripsi")
    p("Prosedur enkripsi SecureText terdiri atas lima langkah berturut-turut.")
    butir([
        "Normalisasi: ubah setiap huruf menjadi kapital; karakter yang termasuk himpunan "
        "36 karakter disimpan sebagai teks inti; karakter lain (spasi, tanda baca, "
        "simbol) dibuang sambil dicatat posisinya; posisi huruf kecil juga dicatat.",
        "Penyiapan pasangan: bagi teks inti menjadi pasangan; bila dua karakter kembar "
        "berurutan, sisipkan filler dinamis di antara keduanya; bila jumlah karakter "
        "ganjil, tambahkan filler dinamis di akhir. Setiap posisi filler dicatat.",
        "Penerapan aturan Playfair: untuk setiap pasangan, terapkan aturan baris, kolom, "
        "atau tukar sudut persegi panjang memakai matriks 6 x 6.",
        "Penggabungan cipherteks: gabungkan hasil setiap pasangan menjadi satu string "
        "cipherteks.",
        "Pembentukan metadata: simpan versi format, daftar posisi filler, daftar posisi "
        "karakter yang dibuang beserta karakternya, dan daftar posisi huruf kecil.",
    ])
    p("Diagram alir ringkas prosedur enkripsi ditunjukkan pada Gambar 3.3.")
    kode("Plainteks\n"
         "   |  normalisasi (huruf kapital, buang non-himpunan)\n"
         "   v\n"
         "Teks inti  +  metadata buang & kecil\n"
         "   |  penyiapan pasangan (filler dinamis X/Q/Z)\n"
         "   v\n"
         "Teks berpasangan + metadata sisip\n"
         "   |  tiga aturan Playfair pada matriks 6 x 6\n"
         "   v\n"
         "Cipherteks",
         "Gambar 3.3 Diagram alir prosedur enkripsi")

    h3("3.2.4 Prosedur Dekripsi")
    p("Prosedur dekripsi SecureText membalik enkripsi dan membutuhkan cipherteks beserta "
      "metadata-nya.")
    butir([
        "Bersihkan cipherteks: abaikan spasi dan pastikan panjangnya genap serta semua "
        "karakter berasal dari himpunan 36 karakter.",
        "Bagi cipherteks menjadi pasangan dan terapkan kebalikan tiga aturan Playfair "
        "untuk setiap pasangan.",
        "Buang karakter pada posisi filler yang tercatat di metadata sehingga teks inti "
        "kembali.",
        "Pulihkan format: kembalikan karakter yang dibuang ke posisi aslinya dan ubah "
        "kembali huruf yang semula kecil.",
    ])
    p("Perhatikan bahwa langkah ketiga dan keempat bergantung pada metadata. Tanpa "
      "metadata, proses dekripsi hanya menghasilkan teks inti tanpa format aslinya.")

    h3("3.2.5 Penyimpanan Metadata")
    p("Metadata disimpan sebagai objek JSON dengan bentuk baku seperti pada Gambar 3.4. "
      "Metadata ini diberikan bersama cipherteks dan menjadi syarat untuk pemulihan "
      "plainteks yang persis (ECMA International, 2017).")
    kode('{"v":1,"sisip":[9],"buang":[[4,","],[5," "],[11,"!"]],\n'
         ' "kecil":[1,2,3,5,6,7,8]}\n\n'
         "v     : versi format (selalu 1)\n"
         "sisip : indeks filler buatan di dalam teks berpasangan\n"
         "buang : pasangan [posisi_di_teks_asli, karakter] yang dibuang\n"
         "kecil : indeks di dalam teks inti yang aslinya berhuruf kecil",
         "Gambar 3.4 Bentuk metadata SecureText")

    h2("3.3 Analisis Kebenaran Algoritma")
    p("Kebenaran SecureText bergantung pada dua hal. Pertama, kebenaran tiga aturan "
      "Playfair yang bersifat reversibel: dekripsi dengan aturan terbalik selalu "
      "mengembalikan bigram semula. Untuk aturan baris dan kolom, pergeseran siklik ke "
      "kanan dibalik oleh pergeseran siklik ke kiri (sebaliknya pula), sedangkan aturan "
      "tukar sudut bersifat involutif sehingga sama untuk enkripsi dan dekripsi.")
    p("Kedua, ketepatan metadata. Fungsi normalisasi mencatat secara lengkap posisi dan "
      "karakter yang dibuang serta posisi huruf kecil, sementara fungsi penyiapan "
      "pasangan mencatat posisi setiap filler yang disisipkan. Karena setiap penyisipan "
      "dan pembuangan tercatat, fungsi pembalikannya (buang filler dan pulihkan format) "
      "selalu merekonstruksi teks asli secara unik. Dengan kedua hal tersebut, untuk "
      "setiap plainteks yang sah berlaku dekripsi(enkripsi(plainteks)) = plainteks.")

    h2("3.4 Rancangan Program")
    p("Program dibagi menjadi beberapa modul dengan tanggung jawab yang jelas, seperti "
      "pada Tabel 3.2.")
    tabel(
        ["Modul", "Tanggung jawab"],
        [
            ["securetext.py", "Modul inti: konstanta, pembentukan matriks, normalisasi, "
             "filler dinamis, dan kelas SecureText (enkripsi/dekripsi)."],
            ["jejak.py", "Merekam langkah demi langkah proses untuk animasi web. Tidak "
             "menghitung ulang; memanggil fungsi pada securetext.py dan memverifikasi "
             "hasilnya."],
            ["main.py", "Antarmuka baris perintah (CLI): menu enkripsi, dekripsi, "
             "tampilkan matriks, dan pengujian."],
            ["server.py", "Server web berbasis pustaka standar (http.server). Melayani "
             "berkas statis dan endpoint JSON /api/proses, /api/kirim, serta /api/baca "
             "untuk pertukaran pesan terenkripsi."],
            ["web/", "Antarmuka web (index.html, style.css, app.js): dua HP Enkripsi "
             "dan Dekripsi, kartu kata kunci, serta animasi langkah proses."],
            ["web/kripto.js", "Port JavaScript dari modul inti dan perekam jejak "
             "untuk mode mandiri, sehingga situs dapat berjalan tanpa backend Python."],
            ["uji.py", "Sepuluh kasus uji fungsional beserta fungsi jalankan() yang "
             "dipakai pengujian otomatis dan laporan."],
            ["tes.py", "Pengujian unit memakai unittest untuk seluruh modul."],
        ],
        "Tabel 3.2 Rancangan modul program",
        lebar=[3.5, 11.0],
    )
    p("Pemisahan ini menjaga satu sumber kebenaran: seluruh perhitungan kriptografi "
      "berada di securetext.py. Modul jejak.py dan server.py memanggil modul inti, "
      "sehingga hasil di CLI, web, dan laporan selalu identik.")

    h2("3.5 Rancangan Pengujian")
    p("Pengujian disusun dalam dua lapis. Lapis pertama adalah pengujian unit memakai "
      "modul unittest yang memeriksa fungsi-fungsi inti secara terpisah (pembentukan "
      "matriks, normalisasi, penyiapan pasangan, tiga aturan Playfair, dan round-trip). "
      "Lapis kedua adalah sepuluh kasus uji fungsional yang mencakup berbagai bentuk "
      "masukan, seperti ditunjukkan pada Tabel 3.3.")
    tabel(
        ["No", "Kasus uji", "Yang diperiksa"],
        [
            ["1", "Teks huruf biasa", "Round-trip menghasilkan plainteks semula"],
            ["2", "Teks berisi angka", "Angka ikut terenkripsi dan terpulihkan"],
            ["3", "Dua karakter sama berurutan", "Filler disisipkan pada posisi benar"],
            ["4", "Panjang ganjil", "Padding filler ditambahkan"],
            ["5", "Plainteks memuat X/Q/Z asli", "Filler asli tidak ikut terhapus"],
            ["6", "Kata kunci berulang", "Matriks tetap memuat 36 karakter unik"],
            ["7", "Masukan kosong", "Ditolak dengan ValueError"],
            ["8", "Kunci berbeda saat dekripsi", "Menghasilkan teks berbeda"],
            ["9", "Format persis", "Spasi, tanda baca, huruf kecil pulih"],
            ["10", "200 kata kunci acak", "Matriks selalu lengkap dan unik"],
        ],
        "Tabel 3.3 Rancangan sepuluh kasus uji",
        lebar=[1.2, 5.5, 7.5],
    )
    p("Kriteria keberhasilan setiap kasus adalah keluaran benar atau tidaknya pada "
      "pemeriksaan yang telah ditetapkan, dan seluruh kasus diharapkan lulus.")
    p("Di luar pengujian fungsional, dilakukan pula pengujian keamanan yang mencoba "
      "empat serangan terhadap SecureText: dua serangan yang diharapkan berhasil dan "
      "dua serangan yang diharapkan gagal. Rancangannya ditunjukkan pada Tabel 3.4.")
    tabel(
        ["Serangan", "Jenis", "Hasil yang diharapkan"],
        [
            ["Kebocoran metadata", "Pasif", "Kerangka plainteks terbaca"],
            ["Manipulasi metadata", "Aktif", "Plainteks berubah tanpa galat"],
            ["Brute force kunci", "Exhaustive", "Gagal (ruang 36!)"],
            ["Ciphertext-only", "Tanpa kunci", "Gagal (keluaran sampah)"],
        ],
        "Tabel 3.4 Rancangan pengujian serangan",
        lebar=[4.0, 3.0, 8.5],
    )


# ---------------------------------------------------------------------------
# BAB IV  HASIL DAN PEMBAHASAN
# ---------------------------------------------------------------------------

def _bab_iv():
    bab("BAB IV\nHASIL DAN PEMBAHASAN")

    h2("4.1 Lingkungan Implementasi")
    p("Program SecureText diimplementasikan dan dijalankan pada lingkungan seperti pada "
      "Tabel 4.1.")
    tabel(
        ["Komponen", "Keterangan"],
        [
            ["Bahasa pemrograman", "Python 3 (pustaka standar)"],
            ["Pustaka tambahan", "python-docx (hanya untuk membuat laporan)"],
            ["Antarmuka web", "http.server dari pustaka standar + HTML/CSS/JavaScript"],
            ["Peramban uji", "Google Chrome (mode headless untuk tangkapan layar)"],
            ["Runtime mode mandiri", "Node.js (menjalankan uji port JavaScript)"],
            ["Hosting statis", "GitHub Pages (mode mandiri tanpa backend)"],
            ["Sistem operasi", "Windows"],
        ],
        "Tabel 4.1 Lingkungan implementasi",
        lebar=[5.0, 9.5],
    )
    p("Seluruh perhitungan kriptografi berada pada satu modul inti (securetext.py) "
      "sehingga tidak ada perbedaan hasil antara CLI, web, dan pengujian otomatis.")

    h2("4.2 Penjelasan Program")
    p("Penjelasan program disusun bertahap mengikuti bagian-bagian penting pada kode "
      "sumber. Setiap potongan kode yang ditampilkan diambil langsung dari berkas yang "
      "disebutkan. Daftar lengkap kode sumber disertakan pada bagian Lampiran.")

    h3("4.2.1 Modul Inti: Pembentukan Matriks")
    p("Modul securetext.py diawali dengan penetapan himpunan karakter 36 karakter dan "
      "fungsi normalisasi kata kunci. Karakter unik kunci dipertahankan urutannya, lalu "
      "sisa karakter himpunan disambungkan (Gambar 4.1).")
    kode('SET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"\n'
         'N = len(SET)      # 36\n'
         'UKURAN = 6        # 6 x 6\n'
         'FILLER = ("X", "Q", "Z")\n\n'
         'def normalisasi_kunci(kunci):\n'
         '    hasil = []\n'
         '    for ch in kunci.upper():\n'
         '        if ch in SET and ch not in hasil:\n'
         '            hasil.append(ch)\n'
         '    return "".join(hasil)',
         "Gambar 4.1 Konstanta dan normalisasi kata kunci")

    h3("4.2.2 Normalisasi dan Pemulihan Format")
    p("Fungsi normalisasi memisahkan teks menjadi teks inti yang dapat dienkripsi dan "
      "informasi format. Fungsi pulihkan_format menyusun kembali teks asli memakai "
      "informasi tersebut (Gambar 4.2).")
    kode('def normalisasi(teks):\n'
         '    hasil, buang, kecil = [], [], []\n'
         '    for i, ch in enumerate(teks):\n'
         '        besar = ch.upper()\n'
         '        if besar in SET:\n'
         '            if ch.islower():\n'
         '                kecil.append(len(hasil))\n'
         '            hasil.append(besar)\n'
         '        else:\n'
         '            buang.append([i, ch])\n'
         '    return "".join(hasil), buang, kecil',
         "Gambar 4.2 Fungsi normalisasi teks")

    h3("4.2.3 Filler Dinamis dan Penyiapan Pasangan")
    p("Filler tidak lagi selalu X, melainkan dipilih dari {X, Q, Z} sehingga tidak sama "
      "dengan karakter di sebelahnya. Setiap posisi filler dicatat (Gambar 4.3).")
    kode('def pilih_filler(char):\n'
         '    for f in FILLER:\n'
         '        if f != char:\n'
         '            return f\n'
         '    return FILLER[0]\n\n'
         'def siapkan_pasangan(teks_inti):\n'
         '    hasil, sisip, i, n = [], [], 0, len(teks_inti)\n'
         '    while i < n:\n'
         '        a = teks_inti[i]\n'
         '        if i + 1 < n:\n'
         '            b = teks_inti[i + 1]\n'
         '            if a == b:\n'
         '                hasil.append(a)\n'
         '                sisip.append(len(hasil))\n'
         '                hasil.append(pilih_filler(a))\n'
         '                i += 1\n'
         '            else:\n'
         '                hasil.append(a); hasil.append(b); i += 2\n'
         '        else:\n'
         '            hasil.append(a)\n'
         '            sisip.append(len(hasil))\n'
         '            hasil.append(pilih_filler(a))\n'
         '            i += 1\n'
         '    return "".join(hasil), sisip',
         "Gambar 4.3 Filler dinamis dan penyiapan pasangan")

    h3("4.2.4 Tiga Aturan Playfair pada Matriks 6 x 6")
    p("Tiga aturan inti Playfair diterapkan memakai indeks matriks 6 x 6. Aturan baris "
      "dan kolom memakai pergeseran siklik modulo 6, sedangkan aturan tukar sudut "
      "menukar kolom antar dua baris (Gambar 4.4).")
    kode('def enkripsi_bigram(self, a, b):\n'
         '    ra, ca = self.posisi[a]\n'
         '    rb, cb = self.posisi[b]\n'
         '    if ra == rb:\n'
         '        return (self.grid[ra * 6 + (ca + 1) % 6],\n'
         '                self.grid[rb * 6 + (cb + 1) % 6])\n'
         '    if ca == cb:\n'
         '        return (self.grid[((ra + 1) % 6) * 6 + ca],\n'
         '                self.grid[((rb + 1) % 6) * 6 + cb])\n'
         '    return (self.grid[ra * 6 + cb],\n'
         '            self.grid[rb * 6 + ca])',
         "Gambar 4.4 Tiga aturan Playfair pada matriks 6 x 6")

    h3("4.2.5 Antarmuka Web, Mode Mandiri, dan API Ruang Chat")
    p("Antarmuka web menampilkan dua telepon (HP Enkripsi dan HP Dekripsi) beserta "
      "panel proses yang memvisualkan matriks 6 x 6, strip pasangan karakter, dan "
      "langkah aturan Playfair. Halaman ini dapat dijalankan dengan dua cara. Cara "
      "pertama adalah mode server: halaman berkomunikasi dengan server Python melalui "
      "permintaan fetch (MDN Web Docs, 2026). Server melayani berkas statis serta tiga "
      "endpoint JSON: POST /api/proses yang memanggil jejak.buat_jejak() untuk animasi "
      "langkah, POST /api/kirim untuk menyimpan pesan terenkripsi, dan POST /api/baca "
      "untuk mendekripsi pesan pada tampilan HP Dekripsi (Gambar 4.5).")
    kode('def do_POST(self):\n'
         '    jalur = urlparse(self.path).path\n'
         '    if jalur == "/api/kirim":\n'
         '        self._api_kirim(); return      # simpan cipherteks + metadata\n'
         '    if jalur == "/api/baca":\n'
         '        self._api_baca(); return       # dekripsi satu pesan\n'
         '    if jalur != "/api/proses":\n'
         '        self._galat(404, "Endpoint tidak ditemukan."); return\n'
         '    data = self._baca_json()\n'
         '    ...\n'
         '    hasil = buat_jejak(mode, kunci, teks, metadata)\n'
         '    self._json(200, hasil)',
         "Gambar 4.5 Endpoint API pada server web")
    p("Cara kedua adalah mode mandiri. Berkas web/kripto.js merupakan port JavaScript "
      "dari modul inti securetext.py dan perekam jejak jejak.py, sehingga enkripsi, "
      "dekripsi, dan seluruh langkah animasi dapat dihitung langsung di peramban tanpa "
      "server Python. Berkas web/app.js memakai server Python bila tersedia dan "
      "beralih ke perhitungan lokal bila tidak. Kesesuaian port JavaScript dengan modul "
      "Python diverifikasi memakai pengujian dok/uji_kripto_js.mjs dengan vektor uji "
      "yang sama, yaitu pembentukan matriks, contoh enkripsi, round-trip, dan jumlah "
      "langkah jejak. Dengan mode ini situs dapat dijalankan sebagai halaman statis "
      "tanpa backend.")
    p("Mode mandiri menyimpan pesan hanya di memori peramban, sehingga riwayat pesan "
      "hilang ketika halaman dimuat ulang. Hal ini dimaklumi karena contoh ini "
      "ditujukan untuk memperagakan algoritma, bukan untuk penyimpanan pesan permanen.")
    p("Versi statis (mode mandiri) dipublikasikan melalui GitHub Pages pada alamat "
      "https://belliond.github.io/securetext-playfair-6x6/.")

    h3("4.2.6 Tangkapan Layar Kode Sumber")
    p("Sebagai bukti bagian kode sumber secara bertahap, Gambar 4.6 menampilkan "
      "tangkapan layar modul inti. Tangkapan layar berkas kode lainnya disertakan pada "
      "Lampiran.")
    gambar("kode_securetext_py.png",
           "Gambar 4.6 Tangkapan layar kode sumber securetext.py (modul inti)")

    h2("4.3 Screenshot Hasil Menjalankan Program")
    p("Program dijalankan dalam dua bentuk antarmuka, yaitu baris perintah dan web. "
      "Gambar 4.7 menampilkan contoh penggunaan modul inti melalui skrip contoh, dan "
      "Gambar 4.8 menampilkan antarmuka web yang memvisualkan matriks serta langkah "
      "proses.")
    gambar("cli.png", "Gambar 4.7 Contoh penggunaan SecureText (keluaran baris perintah)",
           lebar=15.0)
    gambar("web.png", "Gambar 4.8 Antarmuka web SecureText (dua HP Enkripsi dan Dekripsi "
           "beserta visualisasi langkah)", lebar=15.0)
    p("Antarmuka web disusun menyerupai ruang obrolan dengan dua telepon: HP kiri "
      "(Enkripsi) selalu menampilkan setiap pesan sebagai plainteks, sedangkan HP kanan "
      "(Dekripsi) selalu menampilkannya sebagai cipherteks beserta tombol Buka untuk "
      "menganimasikan dekripsi. Di tengah kedua HP terdapat kartu kata kunci dan panel "
      "proses yang memvisualkan matriks 6 x 6, strip pasangan, serta langkah aturan "
      "Playfair. Warna sorot pada matriks menandai posisi karakter yang sedang diproses, "
      "sedangkan warna berbeda menandai sel hasil. Tampilan memakai gaya Neo-Brutalism "
      "dengan warna blok datar, garis tebal, dan bayangan keras. Pada mode server, "
      "seluruh jejak langkah berasal dari jejak.py sehingga animasi di web identik "
      "dengan perhitungan Python; pada mode mandiri, port JavaScript menghasilkan "
      "langkah yang sama dan telah diverifikasi terhadap vektor uji yang sama.")

    h2("4.4 Pengujian Enkripsi dan Dekripsi")
    p("Pengujian fungsional dijalankan memakai modul uji.py yang memuat sepuluh kasus. "
      "Ringkasan hasil pengujian ditunjukkan pada Tabel 4.2.")
    try:
        import uji
        hasil = uji.jalankan()
        baris = [[str(i), nama, "Lulus" if lulus else "Gagal"]
                 for i, (nama, lulus) in enumerate(hasil.items(), 1)]
    except Exception:
        baris = [["-", "Modul uji tidak dapat dijalankan", "-"]]
    tabel(["No", "Kasus uji", "Hasil"], baris,
          "Tabel 4.2 Hasil pengujian fungsional SecureText",
          lebar=[1.2, 10.3, 2.5])
    p("Keluaran lengkap pengujian dari baris perintah ditampilkan pada Gambar 4.9.")
    gambar("uji.png", "Gambar 4.9 Keluaran pengujian python uji.py")

    p("Selain kesepuluh kasus di atas, pengujian enkripsi-dekripsi dilakukan pada "
      "contoh teks yang memuat huruf kecil, spasi, tanda baca, dan angka. Hasil contoh "
      "untuk kata kunci KRIPTOGRAFI ditunjukkan pada Gambar 4.10.")
    kode("Plainteks     : Halo, Dunia!\n"
         "Teks inti     : HALODUNIA\n"
         "Setelah pad   : HA LO DU NI AX\n"
         "Cipherteks    : SHNPFXJODS\n"
         "Metadata      : {\"v\":1,\"sisip\":[9],\"buang\":[[4,\",\"],[5,\" \"],\n"
         "                 [11,\"!\"]],\"kecil\":[1,2,3,5,6,7,8]}\n"
         "Dekripsi      : Halo, Dunia!\n"
         "Verifikasi    : BERHASIL (persis sama dengan plainteks)",
         "Gambar 4.10 Contoh enkripsi dan dekripsi format persis")
    p("Contoh tersebut memperlihatkan bahwa teks inti HALODUNIA berjumlah 9 karakter "
      "(ganjil) sehingga ditambahkan satu filler pada posisi ke-9. Pada proses dekripsi, "
      "metadata dipakai untuk membuang filler tersebut dan mengembalikan koma, spasi, "
      "tanda seru, serta huruf kecil pada posisi aslinya.")

    h3("4.4.1 Verifikasi Tiga Aturan Playfair")
    p("Untuk memastikan tiga aturan Playfair bekerja benar pada matriks 6 x 6, dilakukan "
      "pemeriksaan manual terhadap beberapa bigram. Hasilnya ditunjukkan pada Tabel 4.3.")
    tabel(
        ["Bigram", "Posisi", "Aturan", "Hasil"],
        [
            ["BA", "baris sama", "geser kanan", "CF"],
            ["KG", "kolom sama", "geser bawah", "GE"],
            ["KA", "beda baris & kolom", "tukar sudut", "RG"],
        ],
        "Tabel 4.3 Verifikasi tiga aturan Playfair pada matriks 6 x 6",
        lebar=[2.5, 4.5, 4.0, 3.0],
    )
    p("Meskipun aturan intinya tidak berubah, verifikasi ini penting karena ukuran "
      "matriks berubah dari 5 x 5 menjadi 6 x 6 sehingga modulo pergeseran juga berubah "
      "dari 5 menjadi 6.")

    h2("4.5 Pengujian Filler Dinamis dan Pemulihan Format")
    p("Pengujian filler dinamis memastikan dua hal. Pertama, filler yang disisipkan "
      "tidak pernah sama dengan karakter yang berdekatan, sehingga tidak menimbulkan "
      "pasangan kembar baru. Kedua, filler asli yang benar-benar bagian dari plainteks "
      "tidak ikut terhapus pada dekripsi, karena pembuangan memakai posisi yang tercatat "
      "di metadata, bukan menebak berdasarkan karakter. Contoh diperlihatkan pada "
      "Gambar 4.11.")
    kode("Plainteks  : XEROX ZOO QUEUE 2026\n"
         "Teks inti  : XEROXZOOQUEUE2026\n"
         "Filler     : (disisipkan pada pasangan kembar)\n"
         "Verifikasi : BERHASIL, X dan Z asli tidak terhapus",
         "Gambar 4.11 Pengujian filler asli yang tidak termakan")

    h2("4.6 Pengujian Simulasi Serangan")
    p("Pengujian keamanan dijalankan memakai program serangan.py yang mencoba empat "
      "vektor serangan terhadap pesan contoh. Dua vektor pertama berhasil dan dua "
      "vektor berikutnya gagal, seperti diuraikan pada subbab berikut.")

    h3("4.6.1 Serangan Berhasil")
    p("Serangan pasif memanfaatkan metadata yang menyertai cipherteks. Untuk pesan "
      "Halo, Dunia! dengan cipherteks SHNPFXJODS, metadata "
      "{\"v\":1,\"sisip\":[9],\"buang\":[[4,\",\"],[5,\" \"],[11,\"!\"]],"
      "\"kecil\":[1,2,3,5,6,7,8]} dapat dibaca penyerang tanpa kunci. Dari posisi "
      "huruf kecil, posisi tanda baca, dan posisi filler, penyerang menyusun kerangka "
      "Xxxx, Xxxxx! sehingga pola plainteks terbaca meskipun huruf aslinya tetap "
      "rahasia.")
    p("Serangan aktif mengubah metadata tersebut, dan plainteks yang dipulihkan ikut "
      "berubah tanpa galat apa pun. Mengubah tanda seru menjadi tanda tanya pada daftar "
      "buang menghasilkan Halo, Dunia?; menghapus penanda sisip menghasilkan "
      "Halo, Dunia!X; dan menambahkan satu angka pada metadata pesan Transfer 500 "
      "menghasilkan Transfer 5000. Keluaran kedua mode ini diperlihatkan pada "
      "Gambar 4.12.")
    gambar("serangan.png", "Gambar 4.12 Keluaran simulasi serangan (dua mode)")

    h3("4.6.2 Serangan Gagal")
    p("Serangan brute force atas kunci dihalangi oleh besarnya ruang kunci. Matriks "
      "6 x 6 alfanumerik disusun dari 36 karakter, sehingga jumlah kunci yang mungkin "
      "adalah 36! atau sekitar 3,72 x 10^41. Pada laju 10^9 kunci per detik, pencarian "
      "menyeluruh memerlukan waktu sekitar 1,18 x 10^25 tahun, jauh melampaui usia alam "
      "semesta, sehingga serangan ini gagal secara komputasi.")
    p("Serangan ciphertext-only juga gagal. Tanpa kunci yang benar, misalnya memakai "
      "kunci SALAH, dekripsi tidak menghasilkan plainteks melainkan keluaran sampah "
      "Clmo, Jugqs!. Modal simulasi serangan pada antarmuka web diperlihatkan pada "
      "Gambar 4.13.")
    gambar("serangan_web.png", "Gambar 4.13 Modal simulasi serangan pada antarmuka web")

    h2("4.7 Pembahasan")
    p("Hasil pengujian menunjukkan bahwa SecureText melengkapi Playfair standar pada "
      "aspek yang telah dirumuskan pada Bab I. Perluasan matriks menjadi 6 x 6 "
      "alfanumerik memungkinkan pemrosesan huruf dan angka tanpa penyatuan karakter, "
      "sekaligus memperbesar ruang pasangan karakter dari 625 (pada 5 x 5) menjadi 1.296 "
      "sehingga distribusi frekuensi pasangan lebih datar. Filler dinamis mengurangi "
      "petunjuk berupa kehadiran huruf pengisi yang selalu sama. Metadata membuat "
      "pemulihan plainteks menjadi deterministik dan persis, berbeda dari pembuangan "
      "heuristik pada Playfair standar.")
    p("Namun, perlu ditegaskan bahwa SecureText tetap merupakan cipher klasik dan tidak "
      "layak dipakai untuk mengamankan data nyata. Tiga aturan inti Playfair yang tidak "
      "diubah tetap menyisakan sifat-sifat struktural, dan metadata yang menyertai "
      "cipherteks justru membocorkan informasi tentang struktur plainteks (posisi spasi, "
      "tanda baca, dan huruf kecil). Metadata juga tidak memiliki proteksi integritas, "
      "sehingga perubahan padanya akan mengubah hasil pemulihan format. Dengan demikian, "
      "nilai utama SecureText terletak pada aspek pembelajaran: mempertahankan kebenaran "
      "tiga aturan Playfair sementara menutup kelemahan praktis pada tahap persiapan dan "
      "pemulihan plainteks. Hasil simulasi serangan menegaskan hal ini: inti cipher tahan "
      "terhadap brute force, tetapi metadata yang tidak diproteksi integritasnya menjadi "
      "celah yang dapat dimanfaatkan.")


# ---------------------------------------------------------------------------
# BAB V  KESIMPULAN DAN SARAN
# ---------------------------------------------------------------------------

def _bab_v():
    bab("BAB V\nKESIMPULAN DAN SARAN")

    h2("5.1 Kesimpulan")
    butir([
        "Modified Playfair Cipher 6 x 6 alfanumerik berhasil dirancang dan "
        "diimplementasikan dengan memperbesar bujursangkar kunci menjadi 36 karakter "
        "(A-Z dan 0-9), sehingga teks berisi angka dapat diproses tanpa penyatuan "
        "huruf.",
        "Filler dinamis dari himpunan {X, Q, Z} berhasil diterapkan untuk menangani "
        "pasangan karakter kembar dan jumlah karakter ganjil tanpa mengubah tiga aturan "
        "inti Playfair.",
        "Mekanisme metadata berbasis JSON berhasil memulihkan plainteks secara persis, "
        "termasuk spasi, tanda baca, dan huruf kecil, serta memastikan filler asli yang "
        "bagian dari plainteks tidak ikut terhapus.",
        "Seluruh sepuluh kasus uji fungsional dan pengujian unit lulus, dan hasil di CLI, "
        "web, serta pengujian otomatis konsisten karena seluruh perhitungan dipusatkan "
        "pada satu modul inti.",
    ])

    h2("5.2 Saran")
    butir([
        "Menambahkan proteksi integritas pada metadata (misalnya nilai hash atau kode "
        "autentikasi) agar perubahan metadata dapat terdeteksi.",
        "Menguji kekuatan SecureText terhadap analisis frekuensi pasangan huruf secara "
        "kuantitatif, misalnya memakai uji chi-square dan Index of Coincidence, agar "
        "peningkatan keacakan dapat diukur, bukan hanya dinyatakan secara kualitatif.",
        "Mengeksplorasi variasi ukuran matriks lain (misalnya 8 x 8 dengan simbol) dan "
        "membandingkan pengaruhnya terhadap distribusi frekuensi.",
        "Menambahkan dukungan untuk berkas biner dan antarmuka grafis yang lebih kaya "
        "bila algoritma kelak dipakai untuk keperluan yang lebih luas.",
    ])


# ---------------------------------------------------------------------------
# DAFTAR PUSTAKA
# ---------------------------------------------------------------------------

def _daftar_pustaka():
    bab("DAFTAR PUSTAKA")
    refs = [
        "ECMA International. (2017). ECMA-404: The JSON Data Interchange Syntax "
        "(2nd ed.). Geneva: ECMA International.",
        "Katz, J., & Lindell, Y. (2020). Introduction to Modern Cryptography (3rd ed.). "
        "Boca Raton: CRC Press.",
        "MDN Web Docs. (2026). Using Fetch (Fetch API). Mozilla. Diakses dari "
        "https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch",
        "Munir, R. (2019). Kriptografi (Edisi Revisi). Bandung: Informatika.",
        "Python Software Foundation. (2026). The Python Standard Library: json dan "
        "http.server. Diakses dari https://docs.python.org/3/library/",
        "Schneier, B. (1996). Applied Cryptography: Protocols, Algorithms, and Source "
        "Code in C (2nd ed.). New York: John Wiley & Sons.",
        "Stallings, W. (2017). Cryptography and Network Security: Principles and "
        "Practice (7th ed.). Boston: Pearson.",
        "Stinson, D. R., & Paterson, M. B. (2018). Cryptography: Theory and Practice "
        "(4th ed.). Boca Raton: CRC Press.",
        "Materi Kuliah Kriptografi. (2026). 04 \u2013 Ragam Cipher Klasik Bagian 2. "
        "Institut Teknologi Sumatera.",
    ]
    for i, r in enumerate(refs, 1):
        pr = doc.add_paragraph()
        pr.paragraph_format.left_indent = Cm(0.9)
        pr.paragraph_format.first_line_indent = Cm(-0.9)
        pr.paragraph_format.space_after = Pt(6)
        pr.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pr.add_run(r)
    p("Catatan: seluruh sitasi di dalam batang tubuh laporan mengacu pada daftar "
      "pustaka di atas dengan format (Penulis, tahun).", miring=True)


# ---------------------------------------------------------------------------
# LAMPIRAN
# ---------------------------------------------------------------------------

def _lampiran():
    bab("LAMPIRAN")
    p("Lampiran memuat tangkapan layar kode sumber program secara bertahap. Setiap "
      "gambar diambil langsung dari berkas yang bersangkutan.")
    daftar = [
        ("kode_securetext_py.png", "Lampiran 1 Kode sumber securetext.py (modul inti)"),
        ("kode_jejak_py.png", "Lampiran 2 Kode sumber jejak.py (perekam langkah)"),
        ("kode_main_py.png", "Lampiran 3 Kode sumber main.py (antarmuka baris perintah)"),
        ("kode_server_py.png", "Lampiran 4 Kode sumber server.py (server web)"),
        ("kode_uji_py.png", "Lampiran 5 Kode sumber uji.py (kasus uji)"),
        ("kode_web_index_html.png", "Lampiran 6 Kode sumber web/index.html"),
        ("kode_web_style_css.png", "Lampiran 7 Kode sumber web/style.css"),
        ("kode_web_kripto_js.png", "Lampiran 8 Kode sumber web/kripto.js (port JavaScript)"),
        ("kode_web_app_js.png", "Lampiran 9 Kode sumber web/app.js"),
        ("kode_serangan_py.png",
         "Lampiran 10 Kode sumber serangan.py (simulasi serangan)"),
    ]
    for nama, ket in daftar:
        gambar(nama, ket, lebar=15.0)


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    nama = buat()
    print(f"Selesai: {nama} ({os.path.getsize(nama)} bita)")
