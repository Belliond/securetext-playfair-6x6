"""
=============================================================================
 SERVER WEB — PLAYCHAIN
=============================================================================

Menjalankan situs penjelajah animasi PlayChain memakai pustaka standar Python saja
(modul http.server). Tidak perlu memasang Flask atau pustaka lain.

Jalankan:
    python server.py
lalu buka http://127.0.0.1:8000

Server hanya melayani dua hal:
    1. Berkas statis di dalam folder web/  (index.html, style.css, app.js)
    2. POST /api/jejak  -> memanggil jejak.buat_jejak() dan mengembalikan
       jejak langkah dalam bentuk JSON.

Seluruh perhitungan kriptografi terjadi di Python memakai playfair.py,
sehingga hasil di web selalu identik dengan program dan laporan.
=============================================================================
"""

from __future__ import annotations

import json
import mimetypes
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

from jejak import buat_jejak
from playfair import PlayChain, PlayfairStandar, siapkan_bigram

HOST = "127.0.0.1"
PORT = 8000
FOLDER_WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")

# Batas ukuran badan permintaan (byte) agar server tidak kehabisan memori.
BATAS_BADAN = 64 * 1024

mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")


class Penangan(BaseHTTPRequestHandler):
    server_version = "PlayChain/1.0"

    # -- utilitas ---------------------------------------------------------

    def _kirim(self, kode: int, isi: bytes, tipe: str) -> None:
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(isi)))
        # Jangan simpan cache saat pengembangan.
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(isi)

    def _json(self, kode: int, data: dict) -> None:
        isi = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self._kirim(kode, isi, "application/json; charset=utf-8")

    def _galat(self, kode: int, pesan: str) -> None:
        self._json(kode, {"galat": pesan})

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        # Ringkas: hanya catat permintaan API, bukan setiap berkas statis.
        if "/api/" in (args[0] if args else ""):
            sys.stderr.write(f"  {self.command} {args[0]}\n")

    # -- GET: berkas statis -----------------------------------------------

    def do_GET(self) -> None:  # noqa: N802
        jalur = unquote(urlparse(self.path).path)

        if jalur == "/":
            jalur = "/index.html"

        # Cegah path traversal: hanya boleh di dalam FOLDER_WEB.
        jalur_aman = os.path.normpath(jalur).lstrip("/\\")
        penuh = os.path.abspath(os.path.join(FOLDER_WEB, jalur_aman))

        if not penuh.startswith(os.path.abspath(FOLDER_WEB) + os.sep):
            self._galat(403, "Akses ditolak.")
            return

        if not os.path.isfile(penuh):
            self._galat(404, "Berkas tidak ditemukan.")
            return

        tipe = mimetypes.guess_type(penuh)[0] or "application/octet-stream"
        if tipe.startswith("text/") or tipe == "application/javascript":
            tipe += "; charset=utf-8"

        try:
            with open(penuh, "rb") as f:
                isi = f.read()
        except OSError:
            self._galat(500, "Berkas tidak dapat dibaca.")
            return

        self._kirim(200, isi, tipe)

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()

    # -- POST: API jejak ---------------------------------------------------

    def do_POST(self) -> None:  # noqa: N802
        jalur = urlparse(self.path).path

        if jalur == "/api/uji-simetri":
            self._uji_simetri()
            return
        if jalur == "/api/uji-ulang":
            self._uji_ulang()
            return
        if jalur != "/api/jejak":
            self._galat(404, "Endpoint tidak ditemukan.")
            return

        data = self._baca_json()
        if data is None:
            return

        teks = data.get("teks", "")
        kunci = data.get("kunci", "")
        mode = data.get("mode", "enkripsi")

        if not isinstance(teks, str) or not isinstance(kunci, str):
            self._galat(400, "Teks dan kunci harus berupa string.")
            return
        if mode not in ("enkripsi", "dekripsi"):
            self._galat(400, "Mode harus 'enkripsi' atau 'dekripsi'.")
            return

        try:
            hasil = buat_jejak(teks, kunci, mode)
        except ValueError as e:
            # Kesalahan masukan pengguna: bukan bug, jadi 400.
            self._galat(400, str(e))
            return
        except Exception:
            # Kesalahan tak terduga: catat, jangan bocorkan detail ke klien.
            traceback.print_exc()
            self._galat(500, "Terjadi kesalahan internal pada server.")
            return

        self._json(200, hasil)

    # -- pembaca badan permintaan -----------------------------------------

    def _baca_json(self):
        """Baca dan validasi badan JSON. Kembalikan None bila gagal."""
        panjang = self.headers.get("Content-Length")
        if panjang is None:
            self._galat(411, "Content-Length wajib ada.")
            return None

        try:
            panjang = int(panjang)
        except ValueError:
            self._galat(400, "Content-Length tidak valid.")
            return None

        if panjang > BATAS_BADAN:
            self._galat(413, "Permintaan terlalu besar.")
            return None

        mentah = self.rfile.read(panjang)
        try:
            data = json.loads(mentah.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._galat(400, "Badan permintaan bukan JSON yang sah.")
            return None

        if not isinstance(data, dict):
            self._galat(400, "Badan permintaan harus berupa objek JSON.")
            return None
        return data

    # -- uji kelemahan: simetri AB/BA -------------------------------------

    def _uji_simetri(self) -> None:
        """
        Tunjukkan sifat simetri AB/BA pada Playfair standar dan PlayChain.

        Playfair standar: E(a,b) menghasilkan XY, maka E(b,a) selalu YX.
        PlayChain: sifat itu hilang karena o1 != o2.
        """
        data = self._baca_json()
        if data is None:
            return

        bigram = data.get("bigram", "")
        kunci = data.get("kunci", "") or "JALAN GANESHA SEPULUH"

        if not isinstance(bigram, str) or not isinstance(kunci, str):
            self._galat(400, "Bigram dan kunci harus berupa string.")
            return

        bersih = "".join(c for c in bigram.upper() if c.isalpha())
        bersih = bersih.replace("J", "I")

        if len(bersih) != 2:
            self._galat(400, "Masukkan tepat 2 huruf, misalnya RE atau AB.")
            return

        a, b = bersih[0], bersih[1]

        try:
            std = PlayfairStandar(kunci)
            chain = PlayChain(kunci)
        except Exception:
            traceback.print_exc()
            self._galat(500, "Kunci tidak dapat diproses.")
            return

        # Playfair standar
        s_ab = "".join(std.enkripsi_bigram(a, b))
        s_ba = "".join(std.enkripsi_bigram(b, a))
        s_simetris = s_ba == s_ab[::-1]

        # PlayChain memakai IV sebagai state awal
        p_ab = "".join(chain.enkripsi_bigram(a, b, chain.iv))
        p_ba = "".join(chain.enkripsi_bigram(b, a, chain.iv))
        p_simetris = p_ba == p_ab[::-1]

        self._json(200, {
            "bigram": bersih,
            "kebalikan": b + a,
            "standar": {
                "ab": s_ab,
                "ba": s_ba,
                "simetris": s_simetris,
            },
            "chain": {
                "ab": p_ab,
                "ba": p_ba,
                "simetris": p_simetris,
                "iv": list(chain.iv),
            },
        })

    # -- uji kelemahan: bigram berulang -----------------------------------

    def _uji_ulang(self) -> None:
        """Tunjukkan bahwa bigram plainteks berulang memberi hasil berbeda di PlayChain."""
        data = self._baca_json()
        if data is None:
            return

        teks = data.get("teks", "")
        kunci = data.get("kunci", "") or "JALAN GANESHA SEPULUH"

        if not isinstance(teks, str) or not isinstance(kunci, str):
            self._galat(400, "Teks dan kunci harus berupa string.")
            return
        if not teks.strip():
            self._galat(400, "Teks tidak boleh kosong.")
            return

        try:
            std = PlayfairStandar(kunci)
            chain = PlayChain(kunci)
            bigram = siapkan_bigram(teks)
        except Exception:
            traceback.print_exc()
            self._galat(500, "Teks atau kunci tidak dapat diproses.")
            return

        if len(bigram) > 60:
            self._galat(400, "Teks terlalu panjang untuk uji ini (maksimum 60 bigram).")
            return

        ct_std = std.enkripsi(teks)
        ct_chain = chain.enkripsi(teks)
        bg_std = [ct_std[i:i + 2] for i in range(0, len(ct_std), 2)]
        bg_chain = [ct_chain[i:i + 2] for i in range(0, len(ct_chain), 2)]

        # Kelompokkan ciphertext per bigram plainteks. Posisi asal dicatat
        # agar pengulangan yang muncul akibat pergeseran bigram (misalnya
        # huruf X padding) tidak dianggap sebagai pengulangan kata.
        peta_std: dict[str, list[str]] = {}
        peta_chain: dict[str, list[str]] = {}
        posisi: dict[str, list[int]] = {}
        for i, (pl, s, p) in enumerate(zip(bigram, bg_std, bg_chain)):
            peta_std.setdefault(pl, []).append(s)
            peta_chain.setdefault(pl, []).append(p)
            posisi.setdefault(pl, []).append(i)

        baris = []
        for pl in bigram:
            if len(peta_std[pl]) < 2:
                continue
            if any(r["bigram"] == pl for r in baris):
                continue
            baris.append({
                "bigram": pl,
                "jumlah": len(peta_std[pl]),
                "posisi": posisi[pl],
                "standar_unik": len(set(peta_std[pl])),
                "chain_unik": len(set(peta_chain[pl])),
                "standar_semua": peta_std[pl],
                "chain_semua": peta_chain[pl],
            })

        self._json(200, {
            "bigram_plainteks": bigram,
            "standar": bg_std,
            "chain": bg_chain,
            "berulang": baris,
            "ada_pengulangan": bool(baris),
        })


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    server = ThreadingHTTPServer((HOST, PORT), Penangan)
    print("=" * 66)
    print("  PLAYCHAIN — Situs Animasi")
    print("=" * 66)
    print(f"  Buka di peramban : http://{HOST}:{PORT}")
    print("  Hentikan         : Ctrl + C")
    print()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
