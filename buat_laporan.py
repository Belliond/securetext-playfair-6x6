"""
Membangun laporan Tugas Besar Kriptografi dalam format DOCX.
Jalankan: python buat_laporan.py
"""

import json
import os
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT,
                            WD_TAB_LEADER)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = "Laporan Tugas Besar Kriptografi - PlayChain.docx"

# Nomor halaman Daftar Isi diisi oleh lintasan kedua (lihat _hitung_halaman.py).
# Pada lintasan pertama berkas ini belum ada, sehingga nomor dibiarkan kosong.
if os.path.exists("_halaman.json"):
    with open("_halaman.json", encoding="utf-8-sig") as f:
        NOMOR = json.load(f)
else:
    NOMOR = {}

doc = Document()

# =============================================================================
# PENGATURAN GAYA DASAR
# =============================================================================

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


# =============================================================================
# FUNGSI BANTU
# =============================================================================

def p(teks="", tebal=False, miring=False, rata="justify", ukuran=None,
      spasi_setelah=None):
    """Tambah paragraf biasa."""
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
    if spasi_setelah is not None:
        pr.paragraph_format.space_after = Pt(spasi_setelah)
    return pr


def kode(teks, keterangan=None):
    """Tambah blok kode monospasi dengan latar abu-abu."""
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
    """Tambah tabel dengan header tebal dan garis penuh."""
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Cegah baris terpotong di tengah dan jaga agar tabel tidak pecah
    # antar halaman hanya karena satu baris tersisa.
    for row in t.rows:
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))

    # Ulangi baris header bila tabel memang harus terpotong.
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

    # Trik agar tabel tidak pecah antar halaman: semua paragraf di dalam
    # tabel diberi keep_with_next, sehingga Word memindahkan seluruh tabel
    # ke halaman berikutnya bila tidak cukup ruang.
    for row in t.rows[:-1]:
        for sel in row.cells:
            for pr in sel.paragraphs:
                pr.paragraph_format.keep_with_next = True

    # Baris terakhir ikut menempel ke keterangan tabel, agar judul tabel
    # tidak terpisah dari tabelnya.
    if keterangan:
        for sel in t.rows[-1].cells:
            for pr in sel.paragraphs:
                pr.paragraph_format.keep_with_next = True

    # Keterangan tabel diberi opsi keep_with_next pada paragraf sebelumnya
    # tidak berlaku untuk tabel, jadi keterangan diletakkan langsung setelah
    # tabel dan diberi keep_together.
    if keterangan:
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
    """Tambah daftar butir atau bernomor."""
    for i, teks in enumerate(items, 1):
        pr = doc.add_paragraph()
        pr.paragraph_format.left_indent = Cm(0.9)
        pr.paragraph_format.first_line_indent = Cm(-0.5)
        pr.paragraph_format.space_after = Pt(3)
        pr.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pr.add_run(f"{i}. " if nomor else "• ").bold = False
        pr.add_run(teks)


def h1(teks):
    doc.add_page_break()
    hh = doc.add_heading(teks, level=1)
    hh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return hh


def h2(teks):
    return doc.add_heading(teks, level=2)


def h3(teks):
    return doc.add_heading(teks, level=3)


def nomor_halaman(sec, format_angka="decimal", mulai=None):
    """Tambahkan nomor halaman pada footer section tertentu."""
    footer = sec.footer
    footer.is_linked_to_previous = False
    pr = footer.paragraphs[0]
    pr.alignment = WD_ALIGN_PARAGRAPH.CENTER

    if format_angka is None:
        return

    # Atur format dan nilai awal penomoran section.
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


# =============================================================================
# HALAMAN JUDUL
# =============================================================================

for _ in range(3):
    doc.add_paragraph()

p("LAPORAN TUGAS BESAR", tebal=True, rata="center", ukuran=14)
p("MATA KULIAH KRIPTOGRAFI", tebal=True, rata="center", ukuran=14)
doc.add_paragraph()

p("MODIFIKASI PLAYFAIR CIPHER MENJADI PLAYCHAIN "
  "DENGAN CHAINING ADITIF UNTUK MENGHILANGKAN SIFAT SIMETRI BIGRAM "
  "DAN POLA PENGULANGAN PADA CIPHERTEKS",
  tebal=True, rata="center", ukuran=14)
doc.add_paragraph()
doc.add_paragraph()
p("Disusun untuk memenuhi Tugas Besar Mata Kuliah Kriptografi", rata="center")
doc.add_paragraph()
doc.add_paragraph()
p("Disusun oleh:", rata="center")
p("Nama Mahasiswa (NIM)", rata="center")
doc.add_paragraph()
doc.add_paragraph()
p("PROGRAM STUDI TEKNIK INFORMATIKA", rata="center", tebal=True)
p("JURUSAN TEKNOLOGI PRODUKSI DAN INDUSTRI", rata="center", tebal=True)
p("INSTITUT TEKNOLOGI SUMATERA", rata="center", tebal=True)
p("2026", rata="center", tebal=True)

# Section 0 = halaman judul, tanpa nomor halaman.
nomor_halaman(doc.sections[0], format_angka=None)

# =============================================================================
# DAFTAR ISI
# =============================================================================

sec_isi = doc.add_section(WD_SECTION.NEW_PAGE)
nomor_halaman(sec_isi, format_angka="lowerRoman", mulai=1)

hh = doc.add_heading("DAFTAR ISI", level=1)
hh.alignment = WD_ALIGN_PARAGRAPH.CENTER
hh.paragraph_format.space_after = Pt(12)

isi = [
    "BAB I PENDAHULUAN",
    "1.1 Latar Belakang",
    "1.2 Rumusan Masalah",
    "1.3 Tujuan",
    "1.4 Batasan Masalah",
    "BAB II LANDASAN TEORI DAN TINJAUAN PUSTAKA",
    "2.1 Kriptografi dan Cipher Klasik",
    "2.2 Playfair Cipher",
    "2.2.1 Bujursangkar Kunci",
    "2.2.2 Penyiapan Plainteks menjadi Bigram",
    "2.2.3 Aturan Enkripsi dan Dekripsi",
    "2.3 Kelemahan Playfair Cipher",
    "2.4 Kriptanalisis dan Analisis Frekuensi",
    "2.5 Chaining pada Mode Operasi Block Cipher",
    "2.6 Tinjauan Pustaka",
    "BAB III METODOLOGI PENELITIAN",
    "3.1 Analisis Permasalahan",
    "3.2 Rancangan Algoritma PlayChain",
    "3.2.1 Gagasan Dasar Modifikasi",
    "3.2.2 Prosedur Enkripsi",
    "3.2.3 Prosedur Dekripsi",
    "3.2.4 Penurunan Nilai Awal Chaining",
    "3.3 Analisis Kebenaran Algoritma",
    "3.4 Rancangan Program",
    "3.5 Rancangan Pengujian",
    "BAB IV HASIL DAN PEMBAHASAN",
    "4.1 Lingkungan Implementasi",
    "4.2 Penjelasan Program",
    "4.3 Pengujian Enkripsi dan Dekripsi",
    "4.4 Pengujian Kelemahan Pola Pengulangan Bigram",
    "4.5 Pengujian Sifat Simetri Bigram",
    "4.6 Pengujian Distribusi Frekuensi Bigram",
    "4.7 Pengujian Index of Coincidence",
    "4.8 Pengujian Efek Longsoran",
    "4.9 Pengujian Sensitivitas Kunci",
    "4.10 Pengujian Performa",
    "4.11 Pembahasan",
    "BAB V KESIMPULAN DAN SARAN",
    "5.1 Kesimpulan",
    "5.2 Saran",
    "DAFTAR PUSTAKA",
    "LAMPIRAN",
]

for teks in isi:
    pr = doc.add_paragraph()
    pr.paragraph_format.space_after = Pt(1.5)
    pr.paragraph_format.line_spacing = 1.0
    pr.paragraph_format.tab_stops.add_tab_stop(
        Cm(15.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

    if teks.startswith(("BAB", "DAFTAR", "LAMPIRAN")):
        indent, tebal = 0, True
    elif len(teks) > 3 and teks[1] == "." and teks[3] != ".":
        indent, tebal = 0.5, False
    else:
        indent, tebal = 1.0, False

    pr.paragraph_format.left_indent = Cm(indent)
    r = pr.add_run(teks)
    r.bold = tebal
    r.font.size = Pt(11)
    nomor = NOMOR.get(teks, "")
    pr.add_run("\t" + str(nomor)).font.size = Pt(11)

# Section 2 = batang tubuh, penomoran arab mulai dari 1.
sec_badan = doc.add_section(WD_SECTION.NEW_PAGE)
nomor_halaman(sec_badan, format_angka="decimal", mulai=1)

# =============================================================================
# BAB I PENDAHULUAN
# =============================================================================

doc.add_heading("BAB I\nPENDAHULUAN", level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER

h2("1.1 Latar Belakang")
p("Perkembangan teknologi informasi menyebabkan pertukaran data digital berlangsung "
  "semakin luas. Data yang dikirimkan melalui jaringan perlu dijaga kerahasiaannya "
  "agar tidak mudah dibaca oleh pihak yang tidak berwenang. Salah satu pendekatan "
  "yang digunakan untuk menjaga kerahasiaan data adalah kriptografi, yaitu ilmu dan "
  "teknik untuk mengamankan informasi melalui proses penyandian.")
p("Kriptografi klasik merupakan kriptografi yang telah ada sejak ribuan tahun lalu, "
  "sebelum ditemukannya komputer digital. Cipher pada kriptografi klasik hanya "
  "memproses pesan berupa huruf alfabet dan menggunakan alat tulis pena dan kertas. "
  "Meskipun sudah tidak digunakan untuk mengamankan data nyata, kriptografi klasik "
  "tetap dipelajari karena menjadi dasar bagi algoritma kriptografi modern dan karena "
  "kelemahannya memberi pelajaran penting tentang cara merancang cipher yang lebih "
  "kuat.")
p("Salah satu cipher klasik yang menarik untuk dikaji adalah Playfair Cipher. Cipher "
  "ini ditemukan oleh Sir Charles Wheatstone pada tahun 1854 dan dipromosikan oleh "
  "Baron Lyon Playfair sehingga namanya melekat pada cipher tersebut. Berbeda dengan "
  "cipher klasik lain yang mengenkripsi satu huruf setiap kali, Playfair mengenkripsi "
  "pasangan huruf atau bigram. Tujuannya adalah membuat distribusi frekuensi huruf di "
  "dalam cipherteks menjadi datar sehingga analisis frekuensi huruf tunggal tidak lagi "
  "bekerja.")
p("Meskipun demikian, Playfair Cipher masih memiliki kelemahan yang disebutkan secara "
  "eksplisit di dalam materi kuliah. Pertama, Playfair dapat dipecahkan dengan analisis "
  "frekuensi pasangan huruf karena ukuran poligramnya hanya dua huruf. Kedua, bigram "
  "dan kebalikannya akan didekripsi menjadi pola huruf plainteks yang sama. Artinya, "
  "jika bigram AB dienkripsi menjadi XY, maka bigram BA akan dienkripsi menjadi YX. "
  "Sifat simetri ini memberi petunjuk struktur bagi kriptanalis dan membuat pola bigram "
  "terbalik di dalam bahasa alami, seperti pada kata REceivER dan DEpartED, tetap "
  "terlihat di dalam cipherteks.")
p("Selain kedua kelemahan tersebut, Playfair juga memiliki kelemahan yang bersifat "
  "umum pada cipher substitusi, yaitu bigram plainteks yang sama selalu menghasilkan "
  "bigram cipherteks yang sama. Jika plainteks memuat kata yang berulang, pola "
  "pengulangan tersebut ikut terlihat di dalam cipherteks. Hal ini membuka peluang "
  "dilakukannya analisis pola terhadap cipherteks.")
p("Berdasarkan permasalahan tersebut, tugas besar ini merancang sebuah modifikasi "
  "Playfair Cipher yang diberi nama PlayChain. Modifikasi "
  "dilakukan dengan menambahkan proses perantaian atau chaining aditif sebelum ketiga "
  "aturan Playfair diterapkan. Gagasan chaining ini diambil dari mode operasi Cipher "
  "Block Chaining (CBC) pada cipher blok modern, yang tujuan utamanya juga membuat blok "
  "plainteks yang sama tidak menghasilkan blok cipherteks yang sama. Dengan modifikasi "
  "ini, diharapkan kedua kelemahan Playfair Cipher dapat dihilangkan tanpa mengubah "
  "aturan dasar Playfair itu sendiri.")

h2("1.2 Rumusan Masalah")
butir([
    "Bagaimana Playfair Cipher bekerja dan apa saja kelemahannya?",
    "Bagaimana merancang modifikasi Playfair Cipher dengan chaining aditif sehingga "
    "sifat simetri bigram dan pola pengulangan bigram pada cipherteks dapat dihilangkan?",
    "Bagaimana membuktikan bahwa modifikasi yang dirancang benar-benar memperbaiki "
    "kelemahan Playfair Cipher?",
])

h2("1.3 Tujuan")
butir([
    "Menjelaskan cara kerja Playfair Cipher beserta kelemahannya.",
    "Merancang dan mengimplementasikan PlayChain sebagai "
    "modifikasi Playfair Cipher dengan chaining aditif.",
    "Menguji dan membandingkan kinerja PlayChain dengan Playfair Cipher standar menggunakan "
    "sejumlah metrik, yaitu sifat simetri bigram, distribusi frekuensi bigram, Index of "
    "Coincidence, efek longsoran, sensitivitas kunci, dan waktu eksekusi.",
])

h2("1.4 Batasan Masalah")
butir([
    "Algoritma yang dimodifikasi adalah Playfair Cipher dengan bujursangkar kunci "
    "berukuran 5 x 5 dan alfabet 25 huruf, yaitu A sampai Z tanpa huruf J.",
    "Masukan program berupa teks berhuruf alfabet. Karakter selain huruf, seperti spasi, "
    "angka, dan tanda baca, dibuang pada tahap penyiapan plainteks.",
    "Modifikasi yang dilakukan terbatas pada penambahan proses chaining aditif sebelum "
    "aturan Playfair. Ketiga aturan dasar Playfair tidak diubah.",
    "Pengujian dilakukan pada teks berbahasa Indonesia sebagai korpus uji dan tidak "
    "mencakup pengujian terhadap citra, audio, atau berkas biner.",
    "Program dibuat untuk keperluan pembelajaran dan tidak ditujukan untuk mengamankan "
    "data nyata.",
])

# =============================================================================
# BAB II LANDASAN TEORI DAN TINJAUAN PUSTAKA
# =============================================================================

h1("BAB II\nLANDASAN TEORI DAN TINJAUAN PUSTAKA")

h2("2.1 Kriptografi dan Cipher Klasik")
p("Kriptografi adalah ilmu dan seni untuk menjaga kerahasiaan pesan dengan cara "
  "mengubah pesan menjadi bentuk yang tidak dapat dipahami oleh pihak yang tidak "
  "berhak. Pesan asli disebut plainteks, pesan hasil penyandian disebut cipherteks, "
  "dan proses pengubahan kembali cipherteks menjadi plainteks disebut dekripsi. Kunci "
  "merupakan nilai rahasia yang mengendalikan proses enkripsi dan dekripsi.")
p("Berdasarkan prinsip Kerckhoff, keamanan suatu sistem kriptografi tidak boleh "
  "bergantung pada kerahasiaan algoritmanya, melainkan pada kerahasiaan kunci. Dengan "
  "demikian, algoritma boleh diketahui secara publik dan hanya kunci yang harus dijaga.")
p("Cipher klasik disusun oleh dua teknik dasar, yaitu teknik substitusi dan teknik "
  "transposisi. Teknik substitusi mengganti huruf plainteks dengan huruf cipherteks, "
  "sedangkan teknik transposisi mengubah susunan atau posisi huruf di dalam plainteks. "
  "Kombinasi kedua teknik tersebut membentuk product cipher atau super-enkripsi. Cipher "
  "modern pada dasarnya juga menggunakan kombinasi kedua teknik tersebut, tetapi "
  "operasinya dibuat jauh lebih kompleks dan diulang dalam banyak ronde.")
p("Berdasarkan unit yang diproses, cipher substitusi dibedakan menjadi cipher abjad "
  "tunggal, cipher substitusi homofonik, cipher abjad majemuk, dan cipher substitusi "
  "poligram. Playfair Cipher termasuk ke dalam kategori terakhir karena memproses "
  "pasangan huruf sebagai satu unit.")

h2("2.2 Playfair Cipher")
p("Playfair Cipher adalah cipher substitusi poligram yang mengenkripsi pasangan huruf "
  "atau bigram. Cipher ini menggunakan bujursangkar berukuran 5 x 5 yang berisi 25 "
  "huruf. Karena alfabet Latin memiliki 26 huruf, salah satu huruf harus dihilangkan, "
  "dan huruf yang umum dihilangkan adalah huruf J. Dengan demikian jumlah kemungkinan "
  "susunan bujursangkar adalah 25 faktorial atau sekitar 1,55 x 10^25.")

h3("2.2.1 Bujursangkar Kunci")
p("Bujursangkar kunci dibentuk dari sebuah kata kunci dengan langkah berikut:")
butir([
    "Buang huruf yang berulang dan huruf J dari kata kunci.",
    "Sambungkan huruf-huruf alfabet yang belum ada, kecuali huruf J.",
    "Isikan hasilnya ke dalam bujursangkar 5 x 5 secara berurutan baris per baris.",
])
p("Sebagai contoh, kata kunci JALAN GANESHA SEPULUH setelah huruf berulang dan huruf J "
  "dibuang menghasilkan ALNGESHPU. Setelah disambung dengan huruf yang belum ada, "
  "diperoleh ALNGESHPUBCDFIKMOQRTVWXYZ sehingga bujursangkar yang terbentuk adalah:")
kode("     kolom\n"
     "     0 1 2 3 4\n"
     " 0   A L N G E\n"
     " 1   S H P U B\n"
     " 2   C D F I K\n"
     " 3   M O Q R T\n"
     " 4   V W X Y Z",
     "Gambar 2.1 Bujursangkar kunci dari kata kunci JALAN GANESHA SEPULUH")

h3("2.2.2 Penyiapan Plainteks menjadi Bigram")
p("Sebelum dienkripsi, plainteks disiapkan terlebih dahulu dengan aturan berikut:")
butir([
    "Buang semua spasi dan tanda baca.",
    "Ganti huruf J dengan huruf I.",
    "Tulis pesan dalam pasangan huruf atau bigram.",
    "Jika terdapat pasangan huruf yang sama, sisipkan huruf X di tengahnya.",
    "Jika jumlah huruf ganjil, tambahkan huruf X di akhir pesan.",
])
p("Sebagai contoh, plainteks temui ibu nanti malam setelah spasi dibuang menjadi "
  "temuiibunantimalam. Karena terdapat pasangan huruf ii yang kembar, disisipkan huruf "
  "X sehingga menjadi temuixibunantimalam. Jumlah hurufnya ganjil, sehingga ditambahkan "
  "huruf X di akhir menjadi temuixibunantimalamx. Hasil pemecahan menjadi bigram "
  "adalah te mu ix ib un an ti ma la mx.")

h3("2.2.3 Aturan Enkripsi dan Dekripsi")
p("Setiap bigram plainteks dienkripsi menggunakan salah satu dari tiga aturan berikut, "
  "bergantung pada posisi kedua huruf di dalam bujursangkar:")
butir([
    "Jika dua huruf terdapat pada baris yang sama, setiap huruf diganti dengan huruf di "
    "sebelah kanannya secara siklik.",
    "Jika dua huruf terdapat pada kolom yang sama, setiap huruf diganti dengan huruf di "
    "bawahnya secara siklik.",
    "Jika dua huruf tidak berada pada baris yang sama maupun kolom yang sama, huruf "
    "pertama diganti dengan huruf pada perpotongan baris huruf pertama dengan kolom "
    "huruf kedua, dan huruf kedua diganti dengan huruf pada titik sudut keempat dari "
    "persegi panjang yang dibentuk oleh kedua huruf tersebut.",
])
p("Dekripsi merupakan kebalikan dari proses enkripsi. Untuk aturan pertama, huruf "
  "digeser ke kiri. Untuk aturan kedua, huruf digeser ke atas. Aturan ketiga tetap sama "
  "karena penukaran sudut persegi panjang bersifat involutif. Setelah dekripsi, huruf X "
  "yang tidak bermakna dibuang.")
p("Dengan menggunakan bujursangkar pada Gambar 2.1, enkripsi plainteks temui ibu nanti "
  "malam menghasilkan cipherteks sebagai berikut:")
kode("Plainteks  : TE MU IX IB UN AN TI MA LA MX\n"
     "Cipherteks : ZB RS FY KU PG LG RK VS NL QV",
     "Gambar 2.2 Enkripsi Playfair Cipher sesuai materi kuliah")

h2("2.3 Kelemahan Playfair Cipher")
p("Playfair Cipher memang lebih sulit dipecahkan dengan analisis frekuensi huruf "
  "tunggal dibandingkan cipher abjad tunggal, karena 25 huruf menghasilkan 625 "
  "kemungkinan bigram sehingga distribusi frekuensi huruf menjadi lebih datar. Namun "
  "demikian, cipher ini masih memiliki beberapa kelemahan.")
p("Kelemahan pertama adalah ukuran poligramnya tidak cukup besar. Karena Playfair "
  "hanya mengenkripsi dua huruf setiap kali, cipherteks masih dapat dipecahkan dengan "
  "analisis frekuensi pasangan huruf. Di dalam bahasa alami, beberapa pasangan huruf "
  "muncul jauh lebih sering daripada yang lain, sehingga pola tersebut masih dapat "
  "dimanfaatkan kriptanalis jika cipherteks cukup panjang.")
p("Kelemahan kedua adalah sifat simetri bigram dan kebalikannya. Untuk setiap pasangan "
  "huruf a dan b, Playfair selalu memenuhi hubungan:")
kode("balik(E(a, b)) = E(b, a)")
p("Artinya, jika bigram AB dienkripsi menjadi XY, maka bigram BA selalu dienkripsi "
  "menjadi YX. Sifat ini timbul karena ketiga aturan Playfair memperlakukan kedua huruf "
  "di dalam bigram secara setara. Akibatnya, bigram terbalik di dalam bahasa alami, "
  "seperti pada kata REceivER dan DEpartED, tetap terlihat sebagai pola terbalik di "
  "dalam cipherteks. Kriptanalis dapat memanfaatkan pola tersebut untuk menebak "
  "plainteks.")
p("Kelemahan ketiga bersifat umum pada cipher substitusi, yaitu bigram plainteks yang "
  "sama selalu menghasilkan bigram cipherteks yang sama. Jika plainteks memuat kata "
  "yang berulang, pola pengulangan itu ikut terlihat di dalam cipherteks. Hal ini "
  "memungkinkan dilakukannya analisis pola terhadap cipherteks tanpa memerlukan "
  "pengetahuan tentang kunci.")

h2("2.4 Kriptanalisis dan Analisis Frekuensi")
p("Kriptanalisis adalah usaha untuk memperoleh plainteks atau kunci dari suatu "
  "cipherteks. Berdasarkan data yang tersedia bagi penyerang, serangan dibedakan "
  "menjadi ciphertext-only attack, known-plaintext attack, chosen-plaintext attack, "
  "adaptive-chosen-plaintext attack, dan chosen-ciphertext attack. Berdasarkan teknik "
  "yang digunakan, serangan dibedakan menjadi exhaustive attack atau brute force dan "
  "analytical attack.")
p("Analisis frekuensi adalah teknik kriptanalisis yang memanfaatkan ketidakmerataan "
  "distribusi huruf atau pasangan huruf di dalam bahasa alami. Pada cipher abjad "
  "tunggal, huruf yang paling sering muncul di dalam cipherteks berkemungkinan besar "
  "merupakan huruf yang paling sering muncul di dalam plainteks. Pada cipher yang "
  "mengenkripsi bigram, teknik ini diterapkan pada pasangan huruf, bukan huruf tunggal.")
p("Salah satu ukuran yang digunakan untuk menilai seberapa merata distribusi huruf di "
  "dalam cipherteks adalah Index of Coincidence, yaitu peluang dua huruf yang dipilih "
  "secara acak dari cipherteks merupakan huruf yang sama. Untuk alfabet berukuran n, "
  "nilai Index of Coincidence dihitung dengan rumus:")
kode("IC = sum( f_i * (f_i - 1) ) / ( N * (N - 1) )")
p("dengan f_i adalah frekuensi kemunculan huruf ke-i dan N adalah panjang teks. Untuk "
  "teks yang benar-benar acak dengan 25 huruf, nilai Index of Coincidence adalah "
  "1/25 = 0,0400. Untuk teks bahasa alami, nilainya lebih tinggi, yaitu sekitar 0,060 "
  "sampai 0,070. Semakin rendah nilai Index of Coincidence suatu cipherteks, semakin "
  "merata distribusi hurufnya dan semakin sulit cipherteks tersebut dianalisis dengan "
  "analisis frekuensi.")
p("Ukuran lain yang digunakan adalah uji chi-square untuk menguji keseragaman "
  "distribusi kategori. Nilai chi-square yang kecil menunjukkan distribusi yang "
  "mendekati seragam. Ukuran ketiga adalah efek longsoran atau avalanche effect, yaitu "
  "persentase bit atau huruf cipherteks yang berubah ketika satu bit atau satu huruf "
  "plainteks diubah. Pada cipher yang baik, perubahan kecil pada plainteks atau kunci "
  "menyebar ke seluruh cipherteks.")

h2("2.5 Chaining pada Mode Operasi Block Cipher")
p("Pada cipher blok, mode operasi menentukan cara blok-blok plainteks diproses sebelum "
  "dienkripsi. Mode Electronic Code Book atau ECB mengenkripsi setiap blok secara "
  "independen sehingga blok plainteks yang sama selalu menghasilkan blok cipherteks "
  "yang sama. Kelemahan ini menimbulkan pola pengulangan pada cipherteks.")
p("Untuk mengatasinya, dirancang mode Cipher Block Chaining atau CBC. Pada mode CBC, "
  "setiap blok cipherteks bergantung tidak hanya pada blok plainteksnya sendiri, "
  "melainkan juga pada seluruh blok plainteks sebelumnya. Hasil enkripsi blok "
  "sebelumnya diumpanbalikkan ke dalam proses enkripsi blok yang sedang diproses. "
  "Secara matematis, enkripsi pada mode CBC dinyatakan sebagai:")
kode("C_i = E_K( P_i XOR C_(i-1) )")
p("dengan C_0 adalah vektor inisialisasi atau IV. Dengan cara ini, blok plainteks yang "
  "sama tidak lagi menghasilkan blok cipherteks yang sama karena nilai umpan balik yang "
  "diterimanya berbeda.")
p("Gagasan umpan balik inilah yang diadopsi pada tugas besar ini. Perbedaan utamanya, "
  "pada PlayChain umpan balik diterapkan pada tingkat bigram dan dilakukan sebelum aturan "
  "Playfair, bukan pada tingkat blok bit dan bukan sebagai bagian dari fungsi enkripsi "
  "blok.")

h2("2.6 Tinjauan Pustaka")
p("Berbagai penelitian sebelumnya telah mengusulkan modifikasi terhadap Playfair "
  "Cipher dengan pendekatan yang berbeda-beda.")
p("Mittal (2020) mengusulkan perbaikan algoritma Playfair dengan mengubah cara "
  "pembentukan bujursangkar kunci dan menambahkan proses tambahan pada tahap "
  "penyiapan plainteks. Pendekatan ini memperbaiki keacakan cipherteks, tetapi tidak "
  "secara khusus menangani sifat simetri bigram.")
p("Villafuerte, Sison, dan Medina (2019) mengusulkan i3D-Playfair, yaitu perluasan "
  "Playfair menjadi tiga dimensi sehingga unit yang dienkripsi menjadi tiga huruf "
  "atau trigram. Dengan memperbesar ukuran poligram, sifat simetri yang ada pada "
  "bigram tidak lagi berlaku. Namun pendekatan ini memerlukan ruang kunci yang jauh "
  "lebih besar dan struktur data tiga dimensi, sehingga tidak lagi menggunakan "
  "bujursangkar 5 x 5 yang menjadi ciri khas Playfair.")
p("Pandey dan Badal (2019) mengusulkan versi sirkular dari Playfair Cipher dengan "
  "mengubah arah pergeseran pada aturan pertama dan kedua. Modifikasi ini mengubah "
  "pemetaan bigram, tetapi aturan yang digunakan masih memperlakukan kedua huruf "
  "secara setara sehingga sifat simetri bigram belum tentu hilang.")
p("Sukmawati, Riski, dan Kamsyakawuni (2021) membandingkan Playfair Cipher dengan 3D "
  "Playfair Cipher pada pengamanan citra. Hasil perbandingan menunjukkan bahwa "
  "memperbesar ukuran poligram meningkatkan keamanan, tetapi juga meningkatkan "
  "kompleksitas komputasi.")
p("Pada ranah penerapan, Siswanto, Wahyuni, dan Arta (2019) menggabungkan Playfair "
  "Cipher dengan steganografi LSB untuk perlindungan data teks, sedangkan Frobenius "
  "dan Hidayat (2020) membandingkan penerapan beberapa cipher klasik, termasuk "
  "Playfair, pada citra. Kedua penelitian tersebut menunjukkan bahwa Playfair masih "
  "banyak digunakan sebagai komponen dalam sistem pengamanan data.")
p("Dari tinjauan tersebut terlihat bahwa modifikasi Playfair yang telah diusulkan "
  "umumnya menempuh salah satu dari dua arah, yaitu memperbesar ukuran poligram atau "
  "mengubah pembentukan bujursangkar kunci. Belum banyak penelitian yang secara khusus "
  "menambahkan mekanisme umpan balik berbasis ciphertext pada tingkat bigram sambil "
  "mempertahankan ketiga aturan dasar Playfair secara utuh. Celah inilah yang diisi "
  "oleh tugas besar ini melalui PlayChain.")

# =============================================================================
# BAB III METODOLOGI
# =============================================================================

h1("BAB III\nMETODOLOGI PENELITIAN")

h2("3.1 Analisis Permasalahan")
p("Berdasarkan landasan teori pada Bab II, terdapat tiga permasalahan pada Playfair "
  "Cipher yang akan diselesaikan, yaitu:")
butir([
    "Sifat simetri bigram, yaitu berlakunya hubungan balik(E(a, b)) = E(b, a) untuk "
    "semua pasangan huruf.",
    "Pola pengulangan bigram, yaitu bigram plainteks yang sama selalu menghasilkan "
    "bigram cipherteks yang sama.",
    "Distribusi frekuensi bigram cipherteks yang masih belum merata sehingga analisis "
    "frekuensi pasangan huruf masih dapat dilakukan.",
])
p("Ketiga permasalahan tersebut memiliki satu akar penyebab yang sama, yaitu tidak "
  "adanya ketergantungan antar bigram. Setiap bigram dienkripsi seolah-olah berdiri "
  "sendiri, hanya berdasarkan posisi kedua hurufnya di dalam bujursangkar. Karena "
  "posisi huruf di dalam bujursangkar bersifat tetap, maka pemetaan dari bigram "
  "plainteks ke bigram cipherteks juga bersifat tetap dan simetris.")
p("Oleh karena itu, pendekatan yang dipilih adalah menambahkan ketergantungan antar "
  "bigram. Jika setiap bigram diproses dengan mempertimbangkan ciphertext bigram "
  "sebelumnya, maka pemetaan yang tadinya tetap menjadi berubah-ubah sepanjang pesan. "
  "Pendekatan ini sama dengan gagasan yang mendasari mode CBC pada cipher blok.")

h2("3.2 Rancangan Algoritma PlayChain")

h3("3.2.1 Gagasan Dasar Modifikasi")
p("PlayChain adalah modifikasi Playfair Cipher yang "
  "menambahkan proses chaining aditif sebelum ketiga aturan Playfair diterapkan. "
  "Sebelum sebuah bigram plainteks masuk ke aturan Playfair, kedua hurufnya digeser "
  "terlebih dahulu di dalam alfabet sejauh nilai offset yang diturunkan dari ciphertext "
  "bigram sebelumnya.")
p("Dengan cara ini, bigram plainteks yang sama akan menerima offset yang berbeda jika "
  "muncul pada posisi yang berbeda, sehingga menghasilkan ciphertext yang berbeda. "
  "Selain itu, karena kedua huruf digeser dengan nilai offset yang berbeda, sifat "
  "simetri bigram juga hilang.")
p("Yang dipertahankan dari Playfair Cipher adalah bujursangkar 5 x 5, pembuangan huruf "
  "J, pembentukan bujursangkar dari kata kunci, penyiapan plainteks menjadi bigram, dan "
  "ketiga aturan geser dan tukar sudut. Ketiga aturan tersebut dipakai tanpa perubahan "
  "sama sekali. Yang dimodifikasi hanyalah masukan yang diterima oleh aturan tersebut "
  "dan adanya state yang merantai antar bigram.")

h3("3.2.2 Prosedur Enkripsi")
p("Misalkan alfabet yang digunakan adalah 25 huruf tanpa J, dan setiap huruf dipetakan "
  "ke bilangan 0 sampai 24. Misalkan G adalah bujursangkar kunci hasil pembentukan dari "
  "kata kunci, dan misalkan vektor state awal adalah (o1, o2) yang diturunkan dari kata "
  "kunci. Prosedur enkripsi PlayChain adalah sebagai berikut:")
kode("MASUKAN : plainteks P, kata kunci K\n"
     "KELUARAN : cipherteks C\n"
     "\n"
     "1. G <- bujursangkar_kunci(K)\n"
     "2. (o1, o2) <- state_awal(K)\n"
     "3. B <- siapkan_bigram(P)          // daftar bigram\n"
     "4. untuk setiap bigram (p1, p2) di dalam B:\n"
     "5.     q1 <- (p1 + o1) mod 25\n"
     "6.     q2 <- (p2 + o2) mod 25\n"
     "7.     (c1, c2) <- Playfair_Enkripsi(q1, q2, G)\n"
     "8.     tambahkan (c1, c2) ke C\n"
     "9.     (o1, o2) <- (c1, c2)        // umpan balik\n"
     "10. kembalikan C",
     "Gambar 3.1 Pseudocode enkripsi PlayChain")
p("Langkah 5 dan 6 merupakan inti modifikasi, yaitu penggeseran bigram sebelum aturan "
  "Playfair. Langkah 7 menggunakan fungsi Playfair yang sama persis dengan algoritma "
  "asli. Langkah 9 merupakan mekanisme umpan balik yang membuat setiap bigram "
  "bergantung pada ciphertext bigram sebelumnya.")

h3("3.2.3 Prosedur Dekripsi")
p("Prosedur dekripsi merupakan kebalikan dari prosedur enkripsi. Karena operasi "
  "penggeseran menggunakan penjumlahan modular, maka pembalikannya menggunakan "
  "pengurangan modular. Prosedur dekripsinya adalah sebagai berikut:")
kode("MASUKAN : cipherteks C, kata kunci K\n"
     "KELUARAN : plainteks P\n"
     "\n"
     "1. G <- bujursangkar_kunci(K)\n"
     "2. (o1, o2) <- state_awal(K)\n"
     "3. untuk setiap bigram (c1, c2) di dalam C:\n"
     "4.     (q1, q2) <- Playfair_Dekripsi(c1, c2, G)\n"
     "5.     p1 <- (q1 - o1) mod 25\n"
     "6.     p2 <- (q2 - o2) mod 25\n"
     "7.     tambahkan (p1, p2) ke P\n"
     "8.     (o1, o2) <- (c1, c2)        // umpan balik\n"
     "9. kembalikan P",
     "Gambar 3.2 Pseudocode dekripsi PlayChain")
p("Perhatikan bahwa langkah 8 pada dekripsi menggunakan ciphertext (c1, c2), bukan "
  "plaintext hasil dekripsi. Hal ini penting agar nilai umpan balik pada proses "
  "dekripsi sama persis dengan nilai umpan balik pada proses enkripsi.")

h3("3.2.4 Penurunan Nilai Awal Chaining")
p("Nilai awal chaining diturunkan secara deterministik dari kata kunci sehingga "
  "pengirim dan penerima memperoleh nilai yang sama tanpa perlu mengirimkannya secara "
  "terpisah. Prosedurnya adalah sebagai berikut:")
kode("1. T <- normalisasi(K)             // kapital, buang J dan non-huruf\n"
     "2. h <- 0\n"
     "3. untuk setiap huruf x di dalam T:\n"
     "4.     h <- (h * 31 + indeks(x)) mod 25\n"
     "5. o1 <- h mod 25\n"
     "6. o2 <- (h div 25 + 7) mod 25\n"
     "7. jika o1 = o2 maka o2 <- (o2 + 1) mod 25",
     "Gambar 3.3 Penurunan nilai awal chaining dari kata kunci")
p("Langkah 7 merupakan hal penting. Nilai o1 dan o2 harus dijamin berbeda. Alasannya "
  "dijelaskan pada subbab berikut.")

h2("3.3 Analisis Kebenaran Algoritma")
p("Pada subbab ini dibuktikan bahwa dekripsi PlayChain selalu mengembalikan plainteks "
  "semula, dan dijelaskan mengapa sifat simetri bigram hilang.")
h3("3.3.1 Kebenaran Dekripsi")
p("Misalkan pada suatu langkah enkripsi berlaku q1 = (p1 + o1) mod 25 dan "
  "q2 = (p2 + o2) mod 25, kemudian (c1, c2) = Playfair_Enkripsi(q1, q2). Karena aturan "
  "Playfair bersifat reversibel, maka Playfair_Dekripsi(c1, c2) menghasilkan kembali "
  "(q1, q2). Selanjutnya pada dekripsi dihitung:")
kode("p1' = (q1 - o1) mod 25 = ((p1 + o1) - o1) mod 25 = p1 mod 25 = p1")
p("Hal yang sama berlaku untuk p2. Karena nilai umpan balik pada dekripsi menggunakan "
  "ciphertext yang sama dengan nilai umpan balik pada enkripsi, maka urutan offset yang "
  "dihasilkan juga identik. Dengan demikian dekripsi mengembalikan plainteks semula "
  "untuk setiap bigram.")
h3("3.3.2 Hilangnya Sifat Simetri Bigram")
p("Pada Playfair standar, sifat simetri muncul karena ketiga aturannya memperlakukan "
  "kedua huruf di dalam bigram secara setara. Jika bigram (a, b) dipertukarkan menjadi "
  "(b, a), maka hasilnya juga hanya bertukar posisi.")
p("Pada PlayChain, sebelum masuk ke aturan Playfair, huruf pertama digeser sejauh o1 dan "
  "huruf kedua digeser sejauh o2. Karena o1 tidak sama dengan o2, maka:")
kode("q(a, b) = ( a + o1 , b + o2 )\n"
     "q(b, a) = ( b + o1 , a + o2 )")
p("Kedua hasil tersebut bukan merupakan pertukaran posisi satu sama lain. Akibatnya "
  "masukan aturan Playfair untuk bigram (a, b) dan (b, a) tidak lagi simetris, sehingga "
  "sifat simetri pada ciphertext juga hilang. Inilah alasan mengapa nilai o1 dan o2 "
  "harus dijamin berbeda pada saat penurunan nilai awal chaining maupun pada saat "
  "pembaruan offset.")
h3("3.3.3 Hilangnya Pola Pengulangan Bigram")
p("Misalkan bigram plainteks yang sama muncul dua kali, yaitu pada langkah ke-i dan "
  "langkah ke-j dengan i tidak sama dengan j. Pada Playfair standar, kedua kemunculan "
  "tersebut menghasilkan ciphertext yang sama karena pemetaannya tetap.")
p("Pada PlayChain, kemunculan pertama menerima offset dari ciphertext langkah ke-(i-1), "
  "sedangkan kemunculan kedua menerima offset dari ciphertext langkah ke-(j-1). Karena "
  "ciphertext pada kedua posisi tersebut berbeda, maka offset yang diterima juga "
  "berbeda, sehingga ciphertext yang dihasilkan juga berbeda. Dengan demikian pola "
  "pengulangan bigram tidak lagi terlihat pada ciphertext.")

h2("3.4 Rancangan Program")
p("Program diimplementasikan menggunakan bahasa Python 3 tanpa pustaka tambahan. "
  "Struktur berkas program adalah sebagai berikut:")
tabel(
    ["Berkas", "Isi"],
    [
        ["playfair.py", "Kelas PlayfairStandar sebagai implementasi algoritma asli, "
                        "kelas PlayChain sebagai implementasi algoritma modifikasi, fungsi "
                        "pembentukan bujursangkar kunci, dan fungsi penyiapan bigram."],
        ["uji.py", "Modul pengujian yang menjalankan delapan kelompok uji, yaitu uji "
                   "fungsional, uji pola pengulangan bigram, uji sifat simetri, uji "
                   "chi-square, uji Index of Coincidence, uji efek longsoran, uji "
                   "sensitivitas kunci, dan uji performa."],
        ["main.py", "Program antarmuka baris perintah dengan menu untuk enkripsi dan "
                    "dekripsi teks, enkripsi dan dekripsi berkas teks, menampilkan "
                    "bujursangkar kunci, serta menjalankan pengujian."],
        ["README.md", "Dokumentasi singkat mengenai algoritma dan hasil pengujian."],
    ],
    "Tabel 3.1 Struktur berkas program",
    lebar=[3.0, 11.5],
)
p("Kelas PlayfairStandar dan kelas PlayChain dipisahkan secara sengaja. Pemisahan ini "
  "memungkinkan pengujian perbandingan dilakukan secara adil, karena kedua kelas "
  "menggunakan fungsi pembentukan bujursangkar dan fungsi penyiapan bigram yang sama "
  "persis. Kelas PlayChain memanggil metode enkripsi dan dekripsi dari kelas PlayfairStandar "
  "untuk menerapkan ketiga aturan asli, sehingga dapat dipastikan bahwa aturan "
  "tersebut tidak berubah.")

h2("3.5 Rancangan Pengujian")
p("Pengujian dirancang untuk membuktikan bahwa modifikasi berhasil memperbaiki "
  "kelemahan yang telah diidentifikasi, sekaligus memastikan bahwa fungsionalitas "
  "dasar cipher tetap terjaga. Rancangan pengujian ditunjukkan pada Tabel 3.2.")
tabel(
    ["No", "Pengujian", "Tujuan", "Ukuran"],
    [
        ["1", "Uji fungsional", "Memastikan dekripsi mengembalikan plainteks semula",
         "Status berhasil atau gagal"],
        ["2", "Pola pengulangan bigram", "Memastikan bigram plainteks yang sama tidak "
         "selalu menghasilkan ciphertext yang sama", "Jumlah ciphertext berbeda"],
        ["3", "Sifat simetri bigram", "Mengukur hilangnya sifat simetri AB/BA",
         "Persentase dari 625 pasangan"],
        ["4", "Distribusi frekuensi bigram", "Mengukur kemerataan distribusi bigram "
         "ciphertext", "Nilai chi-square"],
        ["5", "Index of Coincidence", "Mengukur kemerataan distribusi huruf ciphertext",
         "Nilai IC"],
        ["6", "Efek longsoran", "Mengukur penyebaran perubahan satu huruf plainteks",
         "Persentase huruf berubah"],
        ["7", "Sensitivitas kunci", "Mengukur pengaruh perubahan kata kunci",
         "Persentase huruf berubah"],
        ["8", "Performa", "Mengukur waktu enkripsi dan dekripsi", "Milidetik"],
    ],
    "Tabel 3.2 Rancangan pengujian",
    lebar=[1.0, 4.2, 5.5, 3.8],
)
p("Korpus uji yang digunakan adalah teks berbahasa Indonesia sepanjang 2.288 huruf "
  "mengenai topik kriptografi dan cipher klasik. Korpus ini dipilih karena panjangnya "
  "memadai untuk pengujian statistik pada 625 kategori bigram, dan karena kosakatanya "
  "mengandung banyak pengulangan kata sehingga cocok untuk menguji kelemahan pola "
  "pengulangan.")
p("Pengujian dilakukan dengan membandingkan hasil Playfair standar dan PlayChain pada "
  "korpus, kunci, dan tahap penyiapan bigram yang sama. Dengan demikian setiap "
  "perbedaan hasil dapat diatribusikan sepenuhnya kepada modifikasi yang dilakukan.")

# =============================================================================
# BAB IV HASIL DAN PEMBAHASAN
# =============================================================================

h1("BAB IV\nHASIL DAN PEMBAHASAN")

h2("4.1 Lingkungan Implementasi")
p("Program diimplementasikan dan diuji pada lingkungan berikut:")
tabel(
    ["Komponen", "Keterangan"],
    [
        ["Bahasa pemrograman", "Python 3.12"],
        ["Pustaka", "Tidak menggunakan pustaka tambahan (hanya pustaka standar)"],
        ["Sistem operasi", "Windows 11"],
        ["Berkas utama", "playfair.py, uji.py, main.py"],
    ],
    "Tabel 4.1 Lingkungan implementasi",
    lebar=[4.5, 10.0],
)
p("Parameter pengujian yang digunakan adalah kata kunci JALAN GANESHA SEPULUH yang "
  "menghasilkan bujursangkar ALNGESHPUBCDFIKMOQRTVWXYZ dengan nilai awal chaining "
  "(13, 7).")

h2("4.2 Penjelasan Program")
p("Bagian ini menjelaskan program secara bertahap, dimulai dari fungsi pembentukan "
  "bujursangkar kunci, penyiapan bigram, penerapan aturan Playfair, hingga inti "
  "modifikasi PlayChain.")

h3("4.2.1 Pembentukan Bujursangkar Kunci")
p("Fungsi buat_grid menerima kata kunci, membuang huruf berulang dan huruf J, "
  "menyambung huruf alfabet yang belum ada, lalu mengisikannya ke dalam bujursangkar "
  "5 x 5. Fungsi ini sekaligus mengembalikan kamus posisi yang memetakan setiap huruf "
  "ke pasangan baris dan kolom.")
kode('def buat_grid(kunci):\n'
     '    dasar = normalisasi_kunci(kunci)\n'
     '    urutan = []\n'
     '    for ch in dasar:\n'
     '        if ch not in urutan:\n'
     '            urutan.append(ch)\n'
     '    for ch in ALFABET:\n'
     '        if ch not in urutan:\n'
     '            urutan.append(ch)\n'
     '    posisi = {ch: (i // 5, i % 5) for i, ch in enumerate(urutan)}\n'
     '    return urutan, posisi',
     "Gambar 4.1 Fungsi pembentukan bujursangkar kunci")
p("Terdapat dua fungsi normalisasi yang berbeda, yaitu normalisasi untuk plainteks dan "
  "normalisasi_kunci untuk kata kunci. Perbedaan ini mengikuti materi kuliah, yaitu "
  "pada plainteks huruf J diganti dengan huruf I, sedangkan pada kata kunci huruf J "
  "dibuang. Sebagai contoh, kata kunci JALAN GANESHA SEPULUH menghasilkan ALNGESHPU, "
  "bukan IALNGESHPU.")

h3("4.2.2 Penyiapan Plainteks menjadi Bigram")
p("Fungsi siapkan_bigram menerapkan lima aturan penyiapan plainteks. Huruf kembar "
  "dipisahkan dengan huruf X, dan huruf X ditambahkan di akhir jika jumlah huruf ganjil.")
kode('def siapkan_bigram(teks):\n'
     '    teks = normalisasi(teks)\n'
     '    bigram = []\n'
     '    i = 0\n'
     '    while i < len(teks):\n'
     '        a = teks[i]\n'
     '        if i + 1 < len(teks):\n'
     '            b = teks[i + 1]\n'
     '            if a == b:\n'
     '                bigram.append(a + HURUF_PENGISI)\n'
     '                i += 1\n'
     '            else:\n'
     '                bigram.append(a + b)\n'
     '                i += 2\n'
     '        else:\n'
     '            bigram.append(a + HURUF_PENGISI)\n'
     '            i += 1\n'
     '    return bigram',
     "Gambar 4.2 Fungsi penyiapan bigram")

h3("4.2.3 Penerapan Tiga Aturan Playfair")
p("Metode enkripsi_bigram pada kelas PlayfairStandar menerapkan ketiga aturan Playfair "
  "berdasarkan posisi kedua huruf di dalam bujursangkar. Metode ini tidak dimodifikasi "
  "dan dipakai ulang oleh kelas PlayChain.")
kode('def enkripsi_bigram(self, a, b):\n'
     '    ra, ca = self.posisi[a]\n'
     '    rb, cb = self.posisi[b]\n'
     '    if ra == rb:\n'
     '        return (self.grid[ra * 5 + (ca + 1) % 5],\n'
     '                self.grid[rb * 5 + (cb + 1) % 5])\n'
     '    if ca == cb:\n'
     '        return (self.grid[((ra + 1) % 5) * 5 + ca],\n'
     '                self.grid[((rb + 1) % 5) * 5 + cb])\n'
     '    return (self.grid[ra * 5 + cb],\n'
     '            self.grid[rb * 5 + ca])',
     "Gambar 4.3 Metode penerapan tiga aturan Playfair (tidak dimodifikasi)")

h3("4.2.4 Inti Modifikasi: Chaining Aditif")
p("Inti modifikasi PlayChain terletak pada metode enkripsi_bigram milik kelas PlayChain. Metode "
  "ini menghitung offset dari state sebelumnya, menggeser kedua huruf plainteks, lalu "
  "memanggil aturan Playfair asli.")
kode('def enkripsi_bigram(self, p1, p2, prev):\n'
     '    o1, o2 = offset_chaining(prev)\n'
     '    q1 = ALFABET[(INDEKS[p1] + o1) % 25]\n'
     '    q2 = ALFABET[(INDEKS[p2] + o2) % 25]\n'
     '    return self.playfair.enkripsi_bigram(q1, q2)',
     "Gambar 4.4 Inti modifikasi PlayChain")
p("Fungsi offset_chaining memastikan kedua nilai offset selalu berbeda. Jaminan ini "
  "merupakan kunci hilangnya sifat simetri bigram.")
kode('def offset_chaining(prev):\n'
     '    o1, o2 = prev\n'
     '    if o1 == o2:\n'
     '        o2 = (o2 + 1) % 25\n'
     '    return o1, o2',
     "Gambar 4.5 Fungsi penjamin agar kedua offset berbeda")

h3("4.2.5 Pengulangan Proses untuk Seluruh Bigram")
p("Metode enkripsi pada kelas PlayChain mengulang proses untuk setiap bigram sambil "
  "memperbarui state umpan balik dengan ciphertext yang baru dihasilkan.")
kode('def enkripsi(self, teks):\n'
     '    hasil = []\n'
     '    prev = self.iv\n'
     '    for pasangan in siapkan_bigram(teks):\n'
     '        c1, c2 = self.enkripsi_bigram(pasangan[0], pasangan[1], prev)\n'
     '        hasil.append(c1 + c2)\n'
     '        prev = (INDEKS[c1], INDEKS[c2])\n'
     '    return "".join(hasil)',
     "Gambar 4.6 Metode enkripsi seluruh pesan pada PlayChain")

h2("4.3 Pengujian Enkripsi dan Dekripsi")
p("Pengujian fungsional dilakukan untuk memastikan bahwa proses dekripsi selalu "
  "mengembalikan plainteks yang telah disiapkan. Pengujian dilakukan pada delapan "
  "kasus yang mencakup huruf kembar, huruf J, jumlah huruf ganjil, tanda baca, dan "
  "pesan panjang.")
tabel(
    ["Kasus uji", "Panjang", "Playfair standar", "PlayChain"],
    [
        ["Pesan dari materi", "20", "Berhasil", "Berhasil"],
        ["Huruf kembar", "20", "Berhasil", "Berhasil"],
        ["Mengandung huruf J", "20", "Berhasil", "Berhasil"],
        ["Jumlah huruf ganjil", "6", "Berhasil", "Berhasil"],
        ["Satu huruf", "2", "Berhasil", "Berhasil"],
        ["Huruf kecil semua", "12", "Berhasil", "Berhasil"],
        ["Dengan tanda baca", "18", "Berhasil", "Berhasil"],
        ["Pesan panjang", "260", "Berhasil", "Berhasil"],
    ],
    "Tabel 4.2 Hasil pengujian fungsional",
    lebar=[4.5, 2.0, 4.0, 4.0],
)
p("Seluruh kasus uji berhasil pada kedua algoritma. Hasil Playfair standar juga "
  "diverifikasi terhadap contoh pada materi kuliah. Untuk plainteks temui ibu nanti "
  "malam dengan kata kunci JALAN GANESHA SEPULUH, implementasi menghasilkan cipherteks "
  "ZB RS FY KU PG LG RK VS NL QV yang sama persis dengan contoh pada materi. Hal ini "
  "menunjukkan bahwa implementasi algoritma asli sudah benar sebelum dimodifikasi.")
p("Contoh hasil enkripsi dan dekripsi PlayChain pada pesan yang sama adalah sebagai berikut:")
kode("Plainteks      : temui ibu nanti malam\n"
     "Setelah proses  : TEMUIXIBUNANTIMALAMX\n"
     "Bigram         : TE MU IX IB UN AN TI MA LA MX\n"
     "Ciphertext PlayChain : AR OA XY KX FC QF DR UQ NT XR\n"
     "Hasil dekripsi : TEMUIXIBUNANTIMALAMX\n"
     "Verifikasi     : BERHASIL",
     "Gambar 4.7 Contoh hasil enkripsi dan dekripsi PlayChain")
p("Hasil dekripsi menampilkan huruf X yang berasal dari tahap penyiapan bigram. Huruf "
  "X tersebut tidak dibuang secara otomatis karena X juga merupakan huruf yang sah di "
  "dalam alfabet, sehingga pembuangan otomatis bersifat heuristik dan berpotensi "
  "menghilangkan huruf X yang sebenarnya bagian dari plainteks.")

h2("4.4 Pengujian Kelemahan Pola Pengulangan Bigram")
p("Pengujian ini menggunakan plainteks yang memuat kata kriptografi sebanyak empat "
  "kali sehingga terdapat bigram plainteks yang berulang. Hasil enkripsi kedua "
  "algoritma ditunjukkan sebagai berikut:")
kode("Plainteks : KR IP TO GR AF IK RI PT OG RA FI KR IP TO GR AF\n"
     "            IK RI PT OG RA FI\n"
     "\n"
     "Playfair  : IT FU MQ UY NC KC YR BQ RL MG IK IT FU MQ UY NC\n"
     "            KC YR BQ RL MG IK\n"
     "\n"
     "PlayChain       : YZ LR KL TP RB WE GG AS RW DL KR OB XO TP XK NF\n"
     "            XS ML LC GR YQ IW",
     "Gambar 4.8 Perbandingan ciphertext pada plainteks dengan bigram berulang")
p("Pada ciphertext Playfair standar, pola pengulangan terlihat jelas. Bagian IT FU MQ "
  "UY NC KC YR BQ RL MG IK muncul dua kali, persis mengikuti pengulangan pada "
  "plainteks. Pada ciphertext PlayChain, tidak ada pengulangan yang terlihat. Setiap bigram "
  "plainteks yang sama menghasilkan ciphertext yang berbeda pada setiap kemunculan.")
tabel(
    ["Bigram plainteks", "Jumlah kemunculan", "Ciphertext berbeda (standar)",
     "Ciphertext berbeda (PlayChain)"],
    [
        ["KR", "2", "1", "2"],
        ["IP", "2", "1", "2"],
        ["TO", "2", "1", "2"],
        ["GR", "2", "1", "2"],
        ["AF", "2", "1", "2"],
        ["IK", "2", "1", "2"],
        ["RI", "2", "1", "2"],
        ["PT", "2", "1", "2"],
        ["OG", "2", "1", "2"],
        ["RA", "2", "1", "2"],
        ["FI", "2", "1", "2"],
    ],
    "Tabel 4.3 Jumlah ciphertext berbeda untuk bigram plainteks yang berulang",
    lebar=[3.2, 3.2, 4.2, 4.0],
)
p("Pada Playfair standar, setiap bigram plainteks selalu menghasilkan tepat satu "
  "ciphertext. Pada PlayChain, setiap kemunculan bigram plainteks menghasilkan ciphertext "
  "yang berbeda. Dengan demikian kelemahan pola pengulangan bigram berhasil "
  "dihilangkan.")

h2("4.5 Pengujian Sifat Simetri Bigram")
p("Pengujian ini memeriksa hubungan balik(E(a, b)) = E(b, a) untuk seluruh 625 "
  "kemungkinan pasangan bigram, yaitu 25 huruf dikali 25 huruf. Hasilnya ditunjukkan "
  "pada Tabel 4.4.")
tabel(
    ["Algoritma", "Jumlah simetris", "Persentase"],
    [
        ["Playfair standar", "625 dari 625", "100,0%"],
        ["PlayChain", "0 dari 625", "0,0%"],
    ],
    "Tabel 4.4 Hasil pengujian sifat simetri bigram",
    lebar=[5.5, 4.5, 4.5],
)
p("Pada Playfair standar, seluruh 625 pasangan bersifat simetris. Hal ini sesuai "
  "dengan sifat yang dijelaskan pada Bab II, yaitu ketiga aturan Playfair "
  "memperlakukan kedua huruf secara setara sehingga ciphertext kebalikannya selalu "
  "merupakan cermin dari ciphertext aslinya. Contohnya ditunjukkan pada Tabel 4.5.")
tabel(
    ["Bigram plainteks", "Ciphertext", "Bigram kebalikan", "Ciphertext"],
    [
        ["AB", "ES", "BA", "SE"],
        ["AC", "SM", "CA", "MS"],
        ["AD", "LC", "DA", "CL"],
        ["AE", "LA", "EA", "AL"],
        ["AF", "NC", "FA", "CN"],
    ],
    "Tabel 4.5 Contoh sifat simetri pada Playfair standar",
    lebar=[3.5, 3.5, 3.5, 3.5],
)
p("Pada PlayChain, tidak ada satu pun dari 625 pasangan yang bersifat simetris. Bahkan "
  "pasangan berhuruf sama seperti AA dan BB juga tidak lagi simetris terhadap dirinya "
  "sendiri, karena kedua huruf digeser dengan offset yang berbeda. Dengan demikian "
  "kelemahan sifat simetri bigram berhasil dihilangkan sepenuhnya.")

h2("4.6 Pengujian Distribusi Frekuensi Bigram")
p("Pengujian ini menggunakan korpus sepanjang 2.288 huruf yang menghasilkan 990 "
  "bigram. Distribusi frekuensi bigram ciphertext diukur menggunakan uji chi-square. "
  "Semakin kecil nilai chi-square, semakin merata distribusi bigram dan semakin sulit "
  "ciphertext dianalisis dengan analisis frekuensi pasangan huruf.")
tabel(
    ["Algoritma", "Bigram unik", "Frekuensi maksimum", "Chi-square"],
    [
        ["Playfair standar", "216", "42", "5521,4"],
        ["PlayChain", "495", "6", "640,1"],
    ],
    "Tabel 4.6 Hasil pengujian distribusi frekuensi bigram",
    lebar=[4.5, 3.2, 3.8, 3.5],
)
p("Playfair standar hanya menghasilkan 216 bigram unik dari 625 kategori yang "
  "mungkin, dengan satu bigram muncul hingga 42 kali atau 4,24 persen dari seluruh "
  "ciphertext. PlayChain menghasilkan 495 bigram unik dengan frekuensi maksimum hanya 6 kali "
  "atau 0,61 persen. Nilai chi-square PlayChain juga jauh lebih kecil, yaitu 640,1 "
  "dibandingkan 5521,4 pada Playfair standar, atau sekitar seperdelapan dari nilai "
  "Playfair standar.")
p("Sepuluh bigram ciphertext yang paling sering muncul pada kedua algoritma "
  "ditunjukkan pada Tabel 4.7 dan Tabel 4.8.")
tabel(
    ["Peringkat", "Bigram", "Frekuensi", "Persentase"],
    [
        ["1", "LG", "42", "4,24%"],
        ["2", "NL", "26", "2,63%"],
        ["3", "AG", "23", "2,32%"],
        ["4", "CL", "20", "2,02%"],
        ["5", "FU", "19", "1,92%"],
        ["6", "GE", "19", "1,92%"],
        ["7", "GT", "18", "1,82%"],
        ["8", "FK", "18", "1,82%"],
        ["9", "MG", "16", "1,62%"],
        ["10", "UC", "16", "1,62%"],
    ],
    "Tabel 4.7 Sepuluh bigram tersering pada Playfair standar",
    lebar=[2.5, 3.0, 3.0, 3.5],
)
tabel(
    ["Peringkat", "Bigram", "Frekuensi", "Persentase"],
    [
        ["1", "LD", "6", "0,61%"],
        ["2", "ZS", "6", "0,61%"],
        ["3", "DK", "6", "0,61%"],
        ["4", "LR", "5", "0,51%"],
        ["5", "WS", "5", "0,51%"],
        ["6", "LT", "5", "0,51%"],
        ["7", "TG", "5", "0,51%"],
        ["8", "ZI", "5", "0,51%"],
        ["9", "VU", "5", "0,51%"],
        ["10", "KR", "5", "0,51%"],
    ],
    "Tabel 4.8 Sepuluh bigram tersering pada PlayChain",
    lebar=[2.5, 3.0, 3.0, 3.5],
)
p("Pada Playfair standar, bigram tersering muncul 42 kali, sedangkan pada PlayChain bigram "
  "tersering hanya muncul 6 kali. Artinya, pada PlayChain tidak ada bigram yang menonjol "
  "secara signifikan, sehingga kriptanalis tidak dapat menggunakan urutan frekuensi "
  "bigram untuk menebak plainteks.")

h2("4.7 Pengujian Index of Coincidence")
p("Index of Coincidence mengukur peluang dua huruf yang dipilih acak dari ciphertext "
  "merupakan huruf yang sama. Untuk 25 huruf, nilai acak sempurna adalah 0,0400, "
  "sedangkan bahasa alami memiliki nilai sekitar 0,060 sampai 0,070. Hasil pengukuran "
  "ditunjukkan pada Tabel 4.9.")
tabel(
    ["Sumber", "Index of Coincidence", "Rasio terhadap nilai acak"],
    [
        ["Acak sempurna (1/25)", "0,0400", "1,00"],
        ["Plainteks asli", "0,0725", "1,81"],
        ["Ciphertext Playfair standar", "0,0572", "1,43"],
        ["Ciphertext PlayChain", "0,0400", "1,00"],
    ],
    "Tabel 4.9 Hasil pengujian Index of Coincidence",
    lebar=[5.5, 4.5, 4.5],
)
p("Plainteks asli memiliki nilai Index of Coincidence 0,0725 yang khas untuk teks "
  "bahasa alami. Playfair standar menurunkannya menjadi 0,0572, tetapi nilainya masih "
  "berada di atas nilai acak. PlayChain menurunkannya hingga 0,0400, yaitu tepat sama dengan "
  "nilai acak sempurna untuk 25 huruf. Hal ini menunjukkan bahwa distribusi huruf pada "
  "ciphertext PlayChain sudah merata sepenuhnya, sehingga analisis frekuensi huruf tidak "
  "memberikan informasi apa pun.")

h2("4.8 Pengujian Efek Longsoran")
p("Efek longsoran diukur dengan mengubah satu huruf plainteks, kemudian menghitung "
  "persentase huruf ciphertext yang berubah. Pengujian dilakukan pada sejumlah posisi "
  "huruf yang tersebar di dalam pesan, dan huruf pengganti dipilih agar bigram tidak "
  "berubah menjadi huruf kembar. Hasilnya ditunjukkan pada Tabel 4.10.")
tabel(
    ["Algoritma", "Rata-rata", "Maksimum", "Minimum"],
    [
        ["Playfair standar", "0,48%", "0,58%", "0,29%"],
        ["PlayChain", "48,00%", "96,80%", "0,87%"],
    ],
    "Tabel 4.10 Hasil pengujian efek longsoran",
    lebar=[5.0, 3.5, 3.5, 3.5],
)
p("Pada Playfair standar, perubahan satu huruf plainteks hanya mempengaruhi satu "
  "bigram, sehingga paling banyak dua huruf ciphertext yang berubah. Untuk pesan "
  "sepanjang 344 huruf, itu setara 0,58 persen. Hasil pengujian menunjukkan rata-rata "
  "0,48 persen yang sesuai dengan perhitungan teoretis tersebut.")
p("Pada PlayChain, perubahan satu huruf merambat melalui mekanisme chaining ke seluruh "
  "bigram berikutnya. Rata-rata 48,00 persen menunjukkan bahwa hampir separuh "
  "ciphertext berubah, yaitu seluruh bagian setelah posisi yang diubah. Nilai minimum "
  "0,87 persen terjadi ketika perubahan dilakukan pada huruf terakhir, karena tidak "
  "ada bigram berikutnya yang terpengaruh.")
p("Nilai rata-rata yang mendekati 50 persen ini juga menunjukkan sifat penting lain, "
  "yaitu perubahan pada satu huruf tidak merusak bagian ciphertext sebelum posisi "
  "tersebut. Sifat ini disebut error propagation satu arah, dan sama dengan perilaku "
  "mode CBC pada cipher blok.")

h2("4.9 Pengujian Sensitivitas Kunci")
p("Pengujian sensitivitas kunci dilakukan pada dua skenario. Skenario pertama "
  "menggunakan dua kata kunci yang berbeda teks tetapi menghasilkan bujursangkar yang "
  "sama. Skenario kedua menggunakan dua kata kunci yang menghasilkan bujursangkar "
  "berbeda. Hasilnya ditunjukkan pada Tabel 4.11.")
tabel(
    ["Skenario", "Algoritma", "Bujursangkar sama", "Huruf berubah"],
    [
        ["A. Kunci JALAN GANESHA SEPULUH\nvs JALAN GANESHA SEPULUH HHH",
         "Playfair standar", "Ya", "0 (0,00%)"],
        ["A. Kunci JALAN GANESHA SEPULUH\nvs JALAN GANESHA SEPULUH HHH",
         "PlayChain", "Ya", "161 (93,60%)"],
        ["B. Kunci JALAN GANESHA SEPULUH\nvs JALAN GANESHA SEBELAS",
         "Playfair standar", "Tidak", "118 (68,60%)"],
        ["B. Kunci JALAN GANESHA SEPULUH\nvs JALAN GANESHA SEBELAS",
         "PlayChain", "Tidak", "164 (95,35%)"],
    ],
    "Tabel 4.11 Hasil pengujian sensitivitas kunci",
    lebar=[5.5, 3.5, 3.0, 3.0],
)
p("Hasil skenario pertama memperlihatkan temuan yang menarik. Pada Playfair standar, "
  "dua kata kunci yang berbeda teks tetapi menghasilkan bujursangkar yang sama "
  "menghasilkan ciphertext yang identik. Artinya, pada Playfair standar teks kata kunci "
  "sebenarnya tidak menambah keamanan apa pun di luar susunan bujursangkar yang "
  "dihasilkannya. Pada PlayChain, ciphertext berubah hingga 93,60 persen karena nilai awal "
  "chaining diturunkan dari teks kata kunci, bukan hanya dari susunan bujursangkar.")
p("Pada skenario kedua, kedua algoritma menghasilkan ciphertext yang berbeda karena "
  "susunan bujursangkarnya berubah. PlayChain memberikan perubahan yang lebih besar, yaitu "
  "95,35 persen dibandingkan 68,60 persen pada Playfair standar.")

h2("4.10 Pengujian Performa")
p("Pengujian performa dilakukan dengan mengukur waktu enkripsi dan dekripsi pada "
  "empat ukuran masukan. Setiap pengukuran diulang lima kali dan diambil nilai "
  "rata-ratanya. Hasilnya ditunjukkan pada Tabel 4.12.")
tabel(
    ["Ukuran (huruf)", "Std enkripsi (ms)", "PlayChain enkripsi (ms)",
     "Std dekripsi (ms)", "PlayChain dekripsi (ms)"],
    [
        ["88", "0,075", "0,117", "0,038", "0,065"],
        ["430", "0,272", "0,452", "0,186", "0,281"],
        ["1.724", "0,955", "1,263", "0,694", "1,003"],
        ["4.324", "2,265", "3,131", "1,789", "2,535"],
    ],
    "Tabel 4.12 Hasil pengujian performa",
    lebar=[2.8, 3.0, 3.0, 3.0, 3.0],
)
p("PlayChain memerlukan waktu sekitar 1,3 sampai 1,7 kali lebih lama dibandingkan Playfair "
  "standar. Tambahan waktu tersebut berasal dari dua operasi aritmetika modular per "
  "bigram, yaitu dua penjumlahan pada enkripsi atau dua pengurangan pada dekripsi, "
  "serta satu operasi pembaruan state. Meskipun demikian, untuk pesan sepanjang 4.324 "
  "huruf, PlayChain hanya memerlukan waktu sekitar 3,1 milidetik sehingga perbedaannya tidak "
  "signifikan dalam praktik.")

h2("4.11 Pembahasan")
p("Berdasarkan seluruh pengujian yang telah dilakukan, modifikasi PlayChain berhasil "
  "memperbaiki ketiga kelemahan Playfair Cipher yang diidentifikasi pada Bab II. "
  "Ringkasan hasil perbandingan ditunjukkan pada Tabel 4.13.")
tabel(
    ["No", "Aspek yang diuji", "Playfair standar", "PlayChain"],
    [
        ["1", "Enkripsi dan dekripsi", "Berhasil", "Berhasil"],
        ["2", "Bigram plainteks berulang", "Ciphertext selalu sama",
         "Ciphertext selalu berbeda"],
        ["3", "Sifat simetri bigram", "100,0%", "0,0%"],
        ["4", "Chi-square distribusi bigram", "5521,4", "640,1"],
        ["5", "Index of Coincidence", "0,0572", "0,0400"],
        ["6", "Efek longsoran", "0,48%", "48,00%"],
        ["7", "Sensitivitas kunci (bujursangkar sama)", "0,00%", "93,60%"],
        ["8", "Waktu enkripsi 4.324 huruf", "2,265 ms", "3,131 ms"],
    ],
    "Tabel 4.13 Ringkasan hasil perbandingan",
    lebar=[1.0, 5.5, 4.2, 4.2],
)
p("Hasil paling menonjol adalah hilangnya sifat simetri bigram secara menyeluruh, "
  "yaitu dari 100 persen menjadi 0 persen. Capaian ini bukan kebetulan, melainkan "
  "konsekuensi langsung dari jaminan bahwa kedua nilai offset selalu berbeda. Jika "
  "jaminan tersebut tidak ada, sifat simetri akan muncul kembali pada sebagian "
  "pasangan. Nilai Index of Coincidence yang turun tepat ke nilai acak sempurna, yaitu "
  "0,0400, juga menunjukkan bahwa distribusi huruf ciphertext PlayChain sudah sepenuhnya "
  "merata.")
p("Efek longsoran yang meningkat dari 0,48 persen menjadi 48,00 persen menunjukkan "
  "adanya penyebaran perubahan ke seluruh bagian ciphertext setelah posisi yang "
  "diubah. Hal ini membuat kriptanalis tidak dapat lagi memanfaatkan korelasi lokal "
  "antara plainteks dan ciphertext, yang merupakan dasar dari analisis frekuensi "
  "bigram.")
p("Meskipun demikian, modifikasi ini tetap memiliki keterbatasan yang perlu "
  "diperhatikan. Pertama, PlayChain masih merupakan cipher klasik dengan alfabet 25 huruf, "
  "sehingga tidak dapat mengenkripsi angka, tanda baca, atau berkas biner secara "
  "langsung. Kedua, karena sifat chaining, kesalahan pada satu bigram ciphertext akan "
  "menyebabkan seluruh plaintext setelahnya ikut salah saat dekripsi. Sifat ini sama "
  "dengan mode CBC, dan dalam praktiknya diatasi dengan menambahkan kode pendeteksi "
  "atau pengoreksi kesalahan. Ketiga, meskipun analisis frekuensi bigram menjadi jauh "
  "lebih sulit, PlayChain tetap dapat diserang dengan brute force terhadap ruang kunci yang "
  "berukuran 25 faktorial, walaupun ukuran tersebut sudah sangat besar untuk "
  "perhitungan manual.")
p("Perlu ditegaskan bahwa PlayChain tidak dimaksudkan sebagai pengganti algoritma "
  "kriptografi modern. Tujuan modifikasi ini adalah menunjukkan bagaimana sebuah "
  "kelemahan struktural pada cipher klasik dapat diperbaiki dengan menerapkan prinsip "
  "yang sama dengan mode operasi pada cipher blok modern, yaitu umpan balik berbasis "
  "ciphertext.")

# =============================================================================
# BAB V KESIMPULAN DAN SARAN
# =============================================================================

h1("BAB V\nKESIMPULAN DAN SARAN")

h2("5.1 Kesimpulan")
butir([
    "Playfair Cipher mengenkripsi pasangan huruf menggunakan bujursangkar 5 x 5 dan "
    "tiga aturan geser dan tukar sudut. Cipher ini memiliki tiga kelemahan, yaitu sifat "
    "simetri bigram, pola pengulangan bigram, dan distribusi frekuensi bigram yang "
    "belum merata.",
    "PlayChain berhasil dirancang dengan menambahkan chaining aditif "
    "sebelum aturan Playfair diterapkan. Setiap bigram digeser oleh offset yang "
    "diturunkan dari ciphertext bigram sebelumnya, sehingga pemetaan bigram menjadi "
    "berubah-ubah sepanjang pesan. Ketiga aturan dasar Playfair tetap digunakan tanpa "
    "perubahan.",
    "Modifikasi berhasil menghilangkan sifat simetri bigram sepenuhnya, yaitu dari 100 "
    "persen pada Playfair standar menjadi 0 persen pada PlayChain untuk seluruh 625 pasangan "
    "bigram yang diuji.",
    "Modifikasi berhasil menghilangkan pola pengulangan bigram. Setiap kemunculan "
    "bigram plainteks yang sama menghasilkan ciphertext yang berbeda, sedangkan pada "
    "Playfair standar selalu menghasilkan ciphertext yang sama.",
    "Distribusi frekuensi bigram ciphertext menjadi jauh lebih merata, ditunjukkan oleh "
    "penurunan nilai chi-square dari 5521,4 menjadi 640,1 dan penurunan Index of "
    "Coincidence dari 0,0572 menjadi 0,0400 yang tepat sama dengan nilai acak sempurna "
    "untuk 25 huruf.",
    "Efek longsoran meningkat dari 0,48 persen menjadi 48,00 persen, menunjukkan bahwa "
    "perubahan satu huruf plainteks menyebar ke hampir seluruh bagian ciphertext setelah "
    "posisi yang diubah.",
    "PlayChain tetap dapat melakukan enkripsi dan dekripsi dengan benar pada seluruh kasus "
    "uji, dengan tambahan waktu sekitar 1,3 sampai 1,7 kali dibandingkan Playfair "
    "standar.",
])

h2("5.2 Saran")
butir([
    "Penelitian selanjutnya dapat menguji PlayChain pada korpus berbahasa Inggris atau "
    "bahasa lain untuk melihat apakah peningkatan keamanan bersifat umum atau "
    "bergantung pada bahasa.",
    "Modifikasi dapat dikembangkan dengan menambahkan rotasi bujursangkar kunci pada "
    "setiap bigram sehingga kunci menjadi dinamis sepanjang pesan, bukan hanya nilai "
    "offset yang berubah.",
    "Dapat dikembangkan mekanisme pembuangan huruf X yang lebih akurat pada tahap "
    "dekripsi, misalnya dengan menyimpan informasi posisi huruf pengisi secara "
    "terpisah atau dengan menggunakan huruf pengisi yang tidak termasuk alfabet "
    "cipher.",
    "PlayChain dapat digabungkan dengan teknik steganografi, misalnya penyisipan ciphertext "
    "ke dalam citra menggunakan metode LSB dengan posisi piksel yang dipilih secara "
    "acak berdasarkan kunci.",
    "Perlu dilakukan pengujian kriptanalisis yang lebih menyeluruh, misalnya dengan "
    "pendekatan hill climbing atau simulated annealing, untuk mengukur secara kuantitatif "
    "tingkat kesulitan pemecahan ciphertext PlayChain.",
])

# =============================================================================
# DAFTAR PUSTAKA
# =============================================================================

h1("DAFTAR PUSTAKA")

daftar = [
    "Frobenius, A., & Hidayat, E. (2020). Steganografi LSB Dengan Modifikasi "
    "Kriptografi: Caesar, Vigenere, Hill Cipher dan Playfair Pada Image. Melek IT: "
    "Information Technology Journal, 6(1), 33-40. "
    "https://doi.org/10.30742/melekitjournal.v6i1.108",

    "Mittal, Y. (2020). Improved Playfair Cipher Algorithm. SSRN Electronic Journal. "
    "https://doi.org/10.2139/ssrn.3584686",

    "Munir, R. (2025). 04 - Ragam Cipher Klasik (Bagian 2). Bahan Kuliah IF4020 "
    "Kriptografi, Program Studi Teknik Informatika, Institut Teknologi Bandung.",

    "Munir, R. (2025). 05 - Ragam Cipher Klasik (Bagian 3). Bahan Kuliah IF4020 "
    "Kriptografi, Program Studi Teknik Informatika, Institut Teknologi Bandung.",

    "Munir, R. (2025). 07 - Serangan Terhadap Kriptografi. Bahan Kuliah IF4020 "
    "Kriptografi, Program Studi Teknik Informatika, Institut Teknologi Bandung.",

    "Munir, R. (2025). 14 - Block Cipher (Bagian 1). Bahan Kuliah IF4020 Kriptografi, "
    "Program Studi Teknik Informatika, Institut Teknologi Bandung.",

    "Pandey, A., & Badal, N. (2019). A Modified Circular Version of Playfair Cipher. "
    "SSRN Electronic Journal. https://doi.org/10.2139/ssrn.3351022",

    "Siswanto, A., Wahyuni, S., & Arta, Y. (2019). Combination Playfair Cipher "
    "Algorithm and LSB Steganography for Data Text Protection. Proceedings of the "
    "Second International Conference on Science, Engineering and Technology, 125-129. "
    "https://doi.org/10.5220/0009144501250129",

    "Stallings, W. (2017). Cryptography and Network Security: Principles and Practice "
    "(7th ed.). Pearson.",

    "Sukmawati, R., Riski, A., & Kamsyakawuni, A. (2021). Perbandingan Playfair Cipher "
    "dengan 3D Playfair Cipher pada Pengamanan Citra. Majalah Ilmiah Matematika dan "
    "Statistika, 21(1), 15. https://doi.org/10.19184/mims.v21i1.23116",

    "Villafuerte, R., Sison, A., & Medina, R. (2019). i3D-Playfair: An Improved 3D "
    "Playfair Cipher Algorithm. 2019 IEEE Eurasia Conference on IoT, Communication and "
    "Engineering (ECICE), 538-541. https://doi.org/10.1109/ecice47484.2019.8942655",

    "Wang, Y. (2021). A Classical Cipher - Playfair Cipher and Its Improved Versions. "
    "2021 International Conference on Electronic Information Engineering and Computer "
    "Science (EIECS), 123-126. https://doi.org/10.1109/eiecs53707.2021.9587989",
]

for i, ref in enumerate(sorted(daftar, key=lambda s: s.lower()), 1):
    pr = doc.add_paragraph()
    pr.paragraph_format.left_indent = Cm(1.0)
    pr.paragraph_format.first_line_indent = Cm(-1.0)
    pr.paragraph_format.space_after = Pt(8)
    pr.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pr.add_run(f"{i}. {ref}")

# =============================================================================
# LAMPIRAN
# =============================================================================

h1("LAMPIRAN\nKODE SUMBER PROGRAM")

p("Lampiran ini memuat kode sumber lengkap program. Kode sumber juga disertakan "
  "dalam bentuk berkas terpisah di dalam arsip program.")

for huruf, nama in zip("ABC", ("playfair.py", "uji.py", "main.py")):
    h3(f"{huruf}. Berkas {nama}")
    try:
        with open(nama, encoding="utf-8") as f:
            isi = f.read()
    except OSError:
        p(f"(berkas {nama} tidak ditemukan)")
        continue
    kode(isi, f"Gambar Lampiran: Kode sumber {nama}")

doc.save(OUT)
print("Laporan tersimpan:", OUT)
