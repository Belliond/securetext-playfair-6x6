"""
=============================================================================
 PEMBUAT TANGKAPAN LAYAR LAPORAN SECURETEXT
=============================================================================

 Menghasilkan PNG nyata lewat Chrome headless untuk Bab IV laporan:

   1. Tampilan web SecureText (server dijalankan sementara), termasuk modal
      "Simulasi Serangan" lewat `?serangan=1`.
   2. Keluaran `python uji.py` dalam gaya terminal.
   3. Keluaran `python serangan.py` dalam gaya terminal.
   4. Listing kode sumber tiap berkas.

 Jalankan: python dok/tangkapan.py
=============================================================================
"""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
KELUARAN = AKAR / "dok" / "lampiran"
SEMENTARA = AKAR / "dok" / "_html"

CHROME = next((p for p in [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
] if os.path.exists(p)), None)

BERKAS_KODE = [
    "securetext.py", "jejak.py", "main.py", "uji.py", "serangan.py", "server.py",
    "web/index.html", "web/style.css", "web/kripto.js", "web/app.js",
]


def gaya_dasar(judul: str) -> str:
    return f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<title>{html.escape(judul)}</title><style>
*{{box-sizing:border-box}}
body{{margin:0;font-family:"Consolas","Courier New",monospace;background:#0f1420;color:#dbe3f0}}
.bar{{background:#1a2130;border-bottom:1px solid #2f3a50;padding:10px 16px;color:#9aa7bd;font-size:13px}}
.bar b{{color:#e7ecf5}}
pre{{margin:0;padding:18px 20px;font-size:13px;line-height:1.45;white-space:pre;overflow:hidden}}
.kode{{counter-reset:baris}}
.kode .baris{{display:block}}
.kode .baris::before{{counter-increment:baris;content:counter(baris);display:inline-block;width:38px;color:#55617a;text-align:right;margin-right:14px}}
</style></head><body>
<div class="bar"><b>SecureText</b> &mdash; {html.escape(judul)}</div>
"""


def tulis(path: Path, isi: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(isi, encoding="utf-8")


def tangkap(url: str, keluar: Path, ukuran: str) -> None:
    if CHROME is None:
        raise SystemExit("Chrome/Edge tidak ditemukan.")
    keluar.parent.mkdir(parents=True, exist_ok=True)
    profil = tempfile.mkdtemp(prefix="securetext-chrome-")
    cmd = [
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--no-first-run", "--no-default-browser-check",
        f"--user-data-dir={profil}",
        f"--window-size={ukuran}", "--virtual-time-budget=8000",
        f"--screenshot={keluar}", url,
    ]
    try:
        subprocess.run(cmd, check=True, timeout=60,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        shutil.rmtree(profil, ignore_errors=True)
    print(f"  -> {keluar.relative_to(AKAR)}")


# ---------------------------------------------------------------------------
# 1. Terminal: keluaran uji.py
# ---------------------------------------------------------------------------

def tangkapan_uji() -> None:
    print("[1] Keluaran uji.py (terminal)")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    hasil = subprocess.run([sys.executable, "uji.py"], cwd=AKAR, env=env,
                           capture_output=True, text=True, timeout=60)
    keluaran = (hasil.stdout or "") + (hasil.stderr or "")

    halaman = gaya_dasar("Keluaran pengujian (python uji.py)")
    halaman += f'<pre>{html.escape(keluaran)}</pre></body></html>'
    file_html = SEMENTARA / "uji.html"
    tulis(file_html, halaman)
    tangkap(file_html.as_uri(), KELUARAN / "uji.png", "1000,760")

    # Transkrip contoh penggunaan modul inti
    hasil = subprocess.run([sys.executable, "dok/demo_cli.py"], cwd=AKAR,
                           env=env, capture_output=True, text=True, timeout=60)
    keluaran = (hasil.stdout or "") + (hasil.stderr or "")
    halaman = gaya_dasar("Contoh penggunaan (python dok/demo_cli.py)")
    halaman += f'<pre>{html.escape(keluaran)}</pre></body></html>'
    file_html = SEMENTARA / "cli.html"
    tulis(file_html, halaman)
    tangkap(file_html.as_uri(), KELUARAN / "cli.png", "1000,760")


# ---------------------------------------------------------------------------
# 1b. Terminal: keluaran serangan.py
# ---------------------------------------------------------------------------

def tangkapan_serangan() -> None:
    print("[1b] Keluaran serangan.py (terminal)")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    hasil = subprocess.run([sys.executable, "serangan.py"], cwd=AKAR, env=env,
                           capture_output=True, text=True, timeout=60)
    keluaran = (hasil.stdout or "") + (hasil.stderr or "")

    halaman = gaya_dasar("Keluaran simulasi serangan (python serangan.py)")
    halaman += f'<pre>{html.escape(keluaran)}</pre></body></html>'
    file_html = SEMENTARA / "serangan.html"
    tulis(file_html, halaman)
    tangkap(file_html.as_uri(), KELUARAN / "serangan.png", "1000,900")


# ---------------------------------------------------------------------------
# 2. Listing kode sumber
# ---------------------------------------------------------------------------

def tangkapan_kode() -> None:
    print("[2] Listing kode sumber")
    for nama in BERKAS_KODE:
        sumber = (AKAR / nama).read_text(encoding="utf-8")
        baris = "\n".join(
            f'<span class="baris">{html.escape(b)}</span>'
            for b in sumber.split("\n"))
        halaman = gaya_dasar(f"Kode sumber: {nama}")
        halaman += f'<pre class="kode">{baris}</pre></body></html>'
        file_html = SEMENTARA / ("kode_" + nama.replace("/", "_") + ".html")
        tulis(file_html, halaman)

        tinggi = min(4000, 180 + len(sumber.split("\n")) * 20)
        nama_png = "kode_" + nama.replace("/", "_").replace(".", "_") + ".png"
        tangkap(file_html.as_uri(), KELUARAN / nama_png, f"1000,{tinggi}")


# ---------------------------------------------------------------------------
# 3. Tampilan web (server dijalankan sementara)
# ---------------------------------------------------------------------------

def tangkapan_web() -> None:
    print("[3] Tampilan web SecureText")
    server = subprocess.Popen([sys.executable, "server.py"], cwd=AKAR,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(2.0)
        # Semai satu pesan contoh agar ruang chat tidak kosong pada tangkapan layar.
        badan = json.dumps({
            "pengirim": "Enkripsi", "teks": "Halo, Dunia!",
            "kunci": "KRIPTOGRAFI", "mode": "enkripsi",
        }).encode("utf-8")
        try:
            urllib.request.urlopen(urllib.request.Request(
                "http://127.0.0.1:8000/api/kirim", data=badan,
                headers={"Content-Type": "application/json"}), timeout=10).read()
        except OSError as e:
            print(f"  (peringatan: gagal menyemai pesan contoh: {e})")
        time.sleep(1.0)
        tangkap("http://127.0.0.1:8000/", KELUARAN / "web.png", "1500,1050")
        tangkap("http://127.0.0.1:8000/?serangan=1", KELUARAN / "serangan_web.png", "1500,1050")
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    KELUARAN.mkdir(parents=True, exist_ok=True)
    print("=" * 60)
    print(" TANGKAPAN LAYAR LAPORAN SECURETEXT")
    print("=" * 60)
    tangkapan_uji()
    tangkapan_serangan()
    tangkapan_kode()
    tangkapan_web()
    print("=" * 60)
    print(f" Selesai. Berkas PNG ada di {KELUARAN.relative_to(AKAR)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
