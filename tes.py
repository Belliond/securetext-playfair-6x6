"""
Uji unit SecureText.

Jalankan: python -m unittest -v tes
"""

import unittest

from securetext import (SET, SecureText, buang_filler, buat_matriks,
                        metadata_dari_teks, metadata_ke_teks, normalisasi,
                        normalisasi_kunci, pulihkan_format, siapkan_pasangan)

KUNCI = "KRIPTOGRAFI"


class TestMatriks(unittest.TestCase):
    def test_matriks_acuan_kriptografi(self):
        urutan, posisi = buat_matriks("KRIPTOGRAFI")
        self.assertEqual("".join(urutan),
                         "KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789")
        self.assertEqual(posisi["0"], (4, 2))

    def test_matriks_36_unik(self):
        for kunci in ["", "AAA", "123", "kripto 123", "!!!"]:
            urutan, _ = buat_matriks(kunci)
            self.assertEqual(len(urutan), 36)
            self.assertEqual(sorted(urutan), sorted(SET))

    def test_normalisasi_kunci(self):
        # duplikat dibuang, urutan kemunculan pertama dipertahankan
        self.assertEqual(normalisasi_kunci("kripto-grafi 1"), "KRIPTOGAF1")


class TestNormalisasi(unittest.TestCase):
    def test_normalisasi_buang_dan_besar(self):
        inti, buang, kecil = normalisasi("Halo, Dunia!")
        self.assertEqual(inti, "HALODUNIA")
        self.assertEqual(buang, [[4, ","], [5, " "], [11, "!"]])
        self.assertEqual(kecil, [1, 2, 3, 5, 6, 7, 8])

    def test_pulihkan_format_roundtrip(self):
        inti, buang, kecil = normalisasi("Halo, Dunia!")
        self.assertEqual(pulihkan_format(inti, buang, kecil), "Halo, Dunia!")

    def test_normalisasi_angka(self):
        inti, _, _ = normalisasi("ITERA 2026")
        self.assertEqual(inti, "ITERA2026")


class TestPasangan(unittest.TestCase):
    def test_filler_kembar(self):
        self.assertEqual(siapkan_pasangan("BALLOON"), ("BALXLOON", [3]))

    def test_padding_ganjil(self):
        self.assertEqual(siapkan_pasangan("HALODUNIA"), ("HALODUNIAX", [9]))

    def test_filler_bukan_karakter_sama(self):
        self.assertEqual(siapkan_pasangan("XX"), ("XQXQ", [1, 3]))

    def test_buang_filler(self):
        self.assertEqual(buang_filler("BALXLOON", [3]), "BALLOON")


class TestPlayfair(unittest.TestCase):
    def setUp(self):
        self.s = SecureText(KUNCI)

    def test_bigram_baris(self):
        self.assertEqual(self.s.enkripsi_bigram("B", "A"), ("C", "F"))

    def test_bigram_kolom(self):
        self.assertEqual(self.s.enkripsi_bigram("K", "G"), ("G", "E"))

    def test_bigram_persegi(self):
        self.assertEqual(self.s.enkripsi_bigram("K", "A"), ("R", "G"))

    def test_dekripsi_balik(self):
        self.assertEqual(self.s.dekripsi_bigram("C", "F"), ("B", "A"))


class TestRoundTrip(unittest.TestCase):
    def test_roundtrip_materi(self):
        s = SecureText(KUNCI)
        ct, meta = s.enkripsi("BALLOON")
        self.assertEqual(ct, "CFNVNPDX")
        self.assertEqual(s.dekripsi(ct, meta), "BALLOON")

    def test_roundtrip_format(self):
        s = SecureText(KUNCI)
        ct, meta = s.enkripsi("Halo, Dunia!")
        self.assertEqual(ct, "SHNPFXJODS")
        self.assertEqual(meta, {"v": 1, "sisip": [9],
                                "buang": [[4, ","], [5, " "], [11, "!"]],
                                "kecil": [1, 2, 3, 5, 6, 7, 8]})
        self.assertEqual(s.dekripsi(ct, meta), "Halo, Dunia!")

    def test_roundtrip_karakter_filler_asli(self):
        s = SecureText(KUNCI)
        teks = "XEROX ZOO QUEUE 2026"
        ct, meta = s.enkripsi(teks)
        self.assertEqual(s.dekripsi(ct, meta), teks)

    def test_metadata_serialisasi(self):
        m = {"v": 1, "sisip": [3], "buang": [[5, " "]], "kecil": [0]}
        self.assertEqual(metadata_dari_teks(metadata_ke_teks(m)), m)

    def test_kosong_ditolak(self):
        s = SecureText(KUNCI)
        with self.assertRaises(ValueError):
            s.enkripsi("")
        with self.assertRaises(ValueError):
            s.enkripsi("!!!")

    def test_kunci_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            SecureText("")
        with self.assertRaises(ValueError):
            SecureText("!!!")

    def test_dekripsi_ganjil_ditolak(self):
        s = SecureText(KUNCI)
        with self.assertRaises(ValueError):
            s.dekripsi("ABC", {"v": 1, "sisip": [], "buang": [], "kecil": []})


class TestUji(unittest.TestCase):
    def test_semua_kasus_lulus(self):
        import uji
        hasil = uji.jalankan()
        gagal = [n for n, ok in hasil.items() if not ok]
        self.assertEqual(gagal, [], f"kasus gagal: {gagal}")

    def test_ada_sepuluh_kasus(self):
        import uji
        self.assertEqual(len(uji.jalankan()), 10)


class TestCLI(unittest.TestCase):
    def test_enkripsi_dekripsi_lewat_fungsi(self):
        import main
        ct, meta = main.enkripsi(KUNCI, "Halo, Dunia!")
        self.assertEqual(main.dekripsi(KUNCI, ct, meta), "Halo, Dunia!")


class TestJejak(unittest.TestCase):
    def test_jejak_enkripsi_konsisten(self):
        import jejak
        j = jejak.buat_jejak("enkripsi", KUNCI, "BALLOON")
        self.assertEqual(j["hasil"], "CFNVNPDX")
        self.assertEqual(j["matriks"],
                         list("KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789"))
        self.assertGreaterEqual(len(j["langkah"]), len(j["pasangan"]))

    def test_jejak_dekripsi_konsisten(self):
        import jejak
        j = jejak.buat_jejak(
            "dekripsi", KUNCI, "SHNPFXJODS",
            {"v": 1, "sisip": [9],
             "buang": [[4, ","], [5, " "], [11, "!"]],
             "kecil": [1, 2, 3, 5, 6, 7, 8]})
        self.assertEqual(j["hasil"], "Halo, Dunia!")


class TestChat(unittest.TestCase):
    def setUp(self):
        import server
        server._pesan_chat.clear()
        server._nomor_chat = 0

    def test_kirim_simpan_baca(self):
        import server
        p = server.simpan_pesan("Ana", "Halo, Dunia!", KUNCI)
        self.assertEqual(p["cipherteks"], "SHNPFXJODS")
        self.assertNotIn("Halo", p["cipherteks"])

        daftar = server.daftar_pesan()
        self.assertEqual(len(daftar), 1)
        self.assertEqual(daftar[0]["pengirim"], "Ana")
        self.assertNotIn("teks", daftar[0])

        self.assertEqual(server.baca_pesan(p["id"], KUNCI), "Halo, Dunia!")

    def test_baca_kunci_salah(self):
        import server
        p = server.simpan_pesan("Ana", "Rahasia", KUNCI)
        hasil = server.baca_pesan(p["id"], "KUNCI LAIN")
        self.assertNotEqual(hasil, "Rahasia")

    def test_baca_id_tidak_dikenal(self):
        import server
        with self.assertRaises(ValueError):
            server.baca_pesan(999, KUNCI)

    def test_simpan_dekripsi_memakai_metadata_kembar(self):
        import server
        terang = server.simpan_pesan("Enkripsi", "Halo, Dunia!", KUNCI)
        sandi = server.simpan_pesan("Dekripsi", "SHNPFXJODS", KUNCI, "dekripsi")
        self.assertEqual(sandi["cipherteks"], "SHNPFXJODS")
        self.assertEqual(sandi["metadata"], terang["metadata"])
        self.assertEqual(server.baca_pesan(sandi["id"], KUNCI), "Halo, Dunia!")

    def test_simpan_dekripsi_tanpa_kembar(self):
        import server
        p = server.simpan_pesan("Dekripsi", "cf nvn pdx", KUNCI, "dekripsi")
        self.assertEqual(p["cipherteks"], "CFNVNPDX")
        self.assertEqual(p["metadata"], server.METADATA_KOSONG)

    def test_simpan_dekripsi_ganjil_ditolak(self):
        import server
        with self.assertRaises(ValueError):
            server.simpan_pesan("Dekripsi", "ABC", KUNCI, "dekripsi")


try:                     # generator laporan tidak selalu ikut didistribusikan
    import buat_laporan
    ADA_LAPORAN = True
except ImportError:
    ADA_LAPORAN = False


class TestLaporan(unittest.TestCase):
    @unittest.skipUnless(ADA_LAPORAN, "buat_laporan.py tidak disertakan")
    def test_dokumen_dibuat(self):
        import os

        buat_laporan.buat()
        self.assertTrue(os.path.exists(buat_laporan.OUT))
        self.assertGreater(os.path.getsize(buat_laporan.OUT), 20000)


class TestSerangan(unittest.TestCase):
    def test_kerangka_bocor(self):
        import serangan
        ct, meta = SecureText(KUNCI).enkripsi("Halo, Dunia!")
        self.assertEqual(serangan.kerangka(ct, meta), "Xxxx, Xxxxx!")

    def test_kerangka_tanpa_buang(self):
        import serangan
        ct, meta = SecureText(KUNCI).enkripsi("HELLO")
        self.assertEqual(serangan.kerangka(ct, meta), "XXXXX")

    def test_serangan_aktif(self):
        import serangan
        h = serangan.serangan_berhasil(KUNCI)
        self.assertEqual(h["tamper_buang"], "Halo, Dunia?")
        self.assertEqual(h["tamper_sisip"], "Halo, Dunia!X")
        self.assertEqual(h["transfer_tamper"], "Transfer 5000")

    def test_bruteforce_mustahil(self):
        import serangan
        import math
        self.assertEqual(serangan.estimasi_bruteforce()["ruang"], math.factorial(36))
        self.assertGreater(serangan.estimasi_bruteforce()["tahun"], 1e20)

    def test_ciphertext_only_gagal(self):
        import serangan
        g = serangan.serangan_gagal(KUNCI)
        self.assertEqual(g["hasil_salah"], "Clmo, Jugqs!")


if __name__ == "__main__":
    unittest.main()
