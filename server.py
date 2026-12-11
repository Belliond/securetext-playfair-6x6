"""
=============================================================================
 SERVER WEB — SECURETEXT
=============================================================================

 Menjalankan situs SecureText memakai pustaka standar Python (http.server).
 Tidak perlu memasang Flask atau pustaka lain.

 Jalankan:
     python server.py
 lalu buka http://127.0.0.1:8000

 Server melayani:
     1. Berkas statis di dalam folder web/
     2. POST /api/proses -> memanggil jejak.buat_jejak() dan mengembalikan
        jejak langkah dalam bentuk JSON.

 Seluruh perhitungan kriptografi terjadi di Python (securetext.py), sehingga
 hasil di web selalu identik dengan program inti dan laporan.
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

HOST = "127.0.0.1"
PORT = 8000
FOLDER_WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
BATAS_BADAN = 64 * 1024

mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")


class Penangan(BaseHTTPRequestHandler):
    server_version = "SecureText/1.0"

    # -- utilitas ---------------------------------------------------------

    def _kirim(self, kode: int, isi: bytes, tipe: str) -> None:
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(isi)))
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
        if "/api/" in (args[0] if args else ""):
            sys.stderr.write(f"  {self.command} {args[0]}\n")

    # -- GET: berkas statis -----------------------------------------------

    def do_GET(self) -> None:  # noqa: N802
        jalur = unquote(urlparse(self.path).path)
        if jalur == "/":
            jalur = "/index.html"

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
        if jalur != "/api/proses":
            self._galat(404, "Endpoint tidak ditemukan.")
            return

        data = self._baca_json()
        if data is None:
            return

        teks = data.get("teks", "")
        kunci = data.get("kunci", "")
        mode = data.get("mode", "enkripsi")
        metadata = data.get("metadata")

        if not isinstance(teks, str) or not isinstance(kunci, str):
            self._galat(400, "Teks dan kunci harus berupa string.")
            return
        if mode not in ("enkripsi", "dekripsi"):
            self._galat(400, "Mode harus 'enkripsi' atau 'dekripsi'.")
            return
        if metadata is not None and not isinstance(metadata, dict):
            self._galat(400, "Metadata harus berupa objek JSON.")
            return

        try:
            hasil = buat_jejak(mode, kunci, teks, metadata)
        except ValueError as e:
            self._galat(400, str(e))
            return
        except Exception:
            traceback.print_exc()
            self._galat(500, "Terjadi kesalahan internal pada server.")
            return

        self._json(200, hasil)

    # -- pembaca badan permintaan -----------------------------------------

    def _baca_json(self):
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


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    server = ThreadingHTTPServer((HOST, PORT), Penangan)
    print("=" * 66)
    print("  SECURETEXT — Situs Modified Playfair 6 x 6")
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
