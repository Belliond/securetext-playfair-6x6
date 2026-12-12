# Animasi Serangan pada Kartu Tengah — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Tombol "Simulasi Serangan" menukar isi kartu tengah menjadi animasi empat langkah serangan Eve, dan klik kedua mengembalikan matriks 6x6.

**Architecture:** Satu anak baru `#kartu-serangan` di dalam `#proses`; kelas `mode-serangan` pada `#proses` menyembunyikan anak lain lewat satu aturan CSS. Logika pemilihan metadata yang diusik dipisah menjadi fungsi murni `Kripto.usikMetadata` agar bisa diuji oleh harness Node yang sudah ada; sisanya presentasi DOM.

**Tech Stack:** HTML, CSS, JavaScript (tanpa build step, tanpa dependensi baru), Node untuk vektor uji `web/kripto.js`.

**Spec:** `docs/superpowers/specs/2026-12-13-animasi-serangan-kartu-design.md`

## Global Constraints

- Tanpa dependensi baru. Tanpa Python saat runtime.
- Seluruh teks antarmuka berbahasa Indonesia.
- Animasi tidak boleh menampilkan matriks seolah Eve mendekripsi.
- Modal lama (Gambar 4.13, tab brute force) tidak dihapus dan tidak diubah.
- `dok/tangkapan.py` dan `buat_laporan.py` tidak disentuh.
- Metadata dari chat tidak boleh diubah di tempat.

## Review Focus

1. **Metadata dibagi antar pesan.** `api.pesan()` mengembalikan objek pesan yang
   metadatanya juga dipakai riwayat chat; mengubahnya di tempat akan merusak
   pesan asli setelah modal/saklar ditutup. Harapan: data chat identik sebelum
   dan sesudah animasi. Diuji di Task 1 (tanpa mutasi) dan diperiksa manual di
   Task 4.
2. **Belum ada pesan sama sekali.** Panel harus tetap berjalan memakai contoh
   `Halo, Dunia!`, bukan gagal senyap. Diperiksa Task 4.
3. **Pesan tanpa `buang`** (mis. `HELLO`). Langkah 3 harus dilewati tanpa galat;
   animasi menjadi tiga langkah. Diuji Task 1 (`null`) dan diperiksa Task 4.
4. **Klik tombol berulang cepat.** Timer lama harus dihentikan; teks langkah
   tidak boleh menumpuk atau berkedip dobel. Diperiksa Task 4.
5. **`prefers-reduced-motion: reduce`.** Semua langkah tampil seketika, tidak
   ada timer berjalan. Diperiksa Task 4.

---

### Task 1: Fungsi murni `Kripto.usikMetadata`

**Files:**
- Modify: `web/kripto.js` (tambah fungsi sebelum `return {` pada baris 375, lalu daftarkan di objek ekspor)
- Test: `dok/uji_kripto_js.mjs` (tambah blok uji sebelum baris terakhir)

**Interfaces:**
- Produces: `Kripto.usikMetadata(metadata) -> { metadata, posisi, dari, ke } | null`
  - `metadata` adalah salinan dangkal-baru dengan `buang` yang disalin; masukan asli tidak berubah.
  - `posisi` = indeks di dalam teks asli; `dari` = karakter lama; `ke` = karakter pengganti.
  - Mengembalikan `null` bila `metadata.buang` kosong atau tidak ada.

- [ ] **Step 1: Tulis uji yang gagal**

Tambahkan di `dok/uji_kripto_js.mjs`, setelah blok `kerangka`:

```js
const metaSpasi = { v: 1, sisip: [9, 11], buang: [[4, " "], [8, " "]], kecil: [0, 1, 2, 3, 4, 5, 6] };
const usik = K.usikMetadata(metaSpasi);
samakan(usik.posisi, 8, "usik posisi entri buang terakhir");
samakan([usik.dari, usik.ke], [" ", "-"], "usik spasi jadi strip");
samakan(usik.metadata.buang, [[4, " "], [8, "-"]], "usik hanya mengubah entri terakhir");
samakan(metaSpasi.buang, [[4, " "], [8, " "]], "usik tidak mengubah masukan");
samakan(K.usikMetadata({ v: 1, sisip: [], buang: [], kecil: [] }), null, "usik tanpa buang");
samakan(K.usikMetadata({ v: 1, sisip: [], buang: [[11, "!"]], kecil: [] }).ke, "?", "usik tanda seru");
samakan(K.usikMetadata({ v: 1, sisip: [], buang: [[4, ","]], kecil: [] }).ke, ".", "usik koma");
```

- [ ] **Step 2: Jalankan uji, pastikan gagal**

Run: `node dok/uji_kripto_js.mjs`
Expected: `GAGAL usik ...` (atau galat `K.usikMetadata is not a function`) pada baris-baris baru, exit code bukan 0.

- [ ] **Step 3: Implementasi di `web/kripto.js`**

```js
// Salin metadata lalu ganti karakter pada entri buang terakhir.
function usikMetadata(metadata) {
  const buang = (metadata.buang || []).map(([p, c]) => [p, c]);
  if (!buang.length) return null;
  const [posisi, dari] = buang[buang.length - 1];
  const peta = { " ": "-", "!": "?", ",": "." };
  const ke = peta[dari] || "?";
  buang[buang.length - 1] = [posisi, ke];
  return { metadata: { ...metadata, buang }, posisi, dari, ke };
}
```

Daftarkan `usikMetadata` pada objek `return { ... }` di akhir IIFE, sebaris dengan `kerangka`.

- [ ] **Step 4: Jalankan uji, pastikan lulus**

Run: `node dok/uji_kripto_js.mjs`
Expected: semua baris `ok`, termasuk tujuh baris `usik ...`, dan exit code 0.

- [ ] **Step 5: Commit**

```bash
git add web/kripto.js dok/uji_kripto_js.mjs
git commit -m "feat(web): tambah usikMetadata untuk animasi serangan"
```

---

### Task 2: Panel `#kartu-serangan` dan saklar dua arah

**Files:**
- Modify: `web/index.html:101` (sisipkan panel sebelum `</div>` penutup `#proses`)
- Modify: `web/style.css` (dekat aturan `.proses`)
- Modify: `web/app.js:494-519` (di sekitar `bukaSerangan`/`tutupSerangan`)

**Interfaces:**
- Consumes: `Kripto.usikMetadata` (Task 1), `Kripto.kerangka`, `Kripto.SecureText`, `el`, `api.pesan`.
- Produces:
  - `toggleSerangan()` — dipanggil tombol `#buka-serangan`; dua arah.
  - `jalankanAnimasiSerangan(cipherteks, metadata)` — dipanggil Task 3 untuk isi animasi. Task 2 memasang versi sementara yang hanya menampilkan keempat langkah sekaligus.
  - `hentikanAnimasiSerangan()` — Task 2 kosong, Task 3 mengisi pembersihan timer.

- [ ] **Step 1: Tambah markup panel di `web/index.html`**

Sisipkan sebagai anak terakhir `#proses`, tepat setelah `<div class="proses-info">…</div>` yang berakhir di baris 101:

```html
      <div id="kartu-serangan" class="serangan-kartu" aria-live="polite" hidden>
        <p class="serangan-kartu-judul">Simulasi Serangan</p>
        <ol class="serangan-langkah">
          <li data-langkah="1">
            <b>Eve menyadap paket</b>
            <code id="serangan-paket"></code>
            <span class="serangan-note">Dua barang ini, tanpa kunci.</span>
          </li>
          <li data-langkah="2">
            <b>Struktur pesan bocor</b>
            <code id="serangan-pola"></code>
            <span class="serangan-note">Tanpa kunci pun, pola pesan terbaca.</span>
          </li>
          <li data-langkah="3">
            <b>Eve mengubah metadata</b>
            <code id="serangan-ubah"></code>
            <span class="serangan-note">Cipherteks tidak disentuh sama sekali.</span>
          </li>
          <li data-langkah="4">
            <b>Bob membuka pesan</b>
            <code id="serangan-buka" class="serangan-hasil-eve"></code>
            <span class="serangan-note">Bob memakai kunci asli. Hasilnya sudah diubah Eve.</span>
          </li>
        </ol>
        <div class="serangan-aksi">
          <button id="ulang-serangan" type="button">Putar ulang</button>
          <button id="detail-serangan" type="button">Ubah metadata sendiri</button>
        </div>
      </div>
```

- [ ] **Step 2: Tambah CSS di `web/style.css`**

```css
.proses.mode-serangan > :not(#kartu-serangan){display:none}
.serangan-kartu{display:flex;flex-direction:column;gap:12px}
.serangan-kartu-judul{margin:0;font-size:13px;font-weight:900;text-transform:uppercase;letter-spacing:1px}
.serangan-langkah{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.serangan-langkah li{display:flex;flex-direction:column;gap:4px;padding:10px 12px;border:2px solid var(--garis, #111);background:#fff;opacity:.25}
.serangan-langkah li[hidden]{display:none}
.serangan-langkah li.tampil{opacity:1}
.serangan-langkah code{font-size:15px;letter-spacing:.5px;word-break:break-all}
.serangan-note{font-size:12px;font-weight:700}
.serangan-hasil-eve{color:#0a7a2f;font-weight:900}
.serangan-aksi{display:flex;gap:8px;flex-wrap:wrap}
@media (prefers-reduced-motion: reduce){
  .serangan-langkah li{opacity:1}
}
```

- [ ] **Step 3: Implementasi saklar di `web/app.js`**

Letakkan setelah `tutupSerangan()`:

```js
// Saklar dua arah: kartu tengah <-> panel animasi serangan.
let seranganAktif = false;

async function toggleSerangan() {
  if (seranganAktif) { tutupKartuSerangan(); return; }
  try {
    const daftar = await api.pesan();
    let cipherteks, metadata;
    if (daftar.length) {
      const m = daftar[daftar.length - 1];
      cipherteks = m.cipherteks;
      metadata = m.metadata;
    } else {
      [cipherteks, metadata] = Kripto.SecureText(el("kunci").value).enkripsi("Halo, Dunia!");
    }
    sasaranSerangan = { cipherteks, metadata };
    seranganAktif = true;
    el("proses").classList.add("mode-serangan");
    el("kartu-serangan").hidden = false;
    el("buka-serangan").textContent = "Kembali ke Matriks";
    jalankanAnimasiSerangan(cipherteks, metadata);
  } catch (e) {
    tampilkanGalatChat(e.message);
  }
}

function tutupKartuSerangan() {
  seranganAktif = false;
  hentikanAnimasiSerangan();
  el("proses").classList.remove("mode-serangan");
  el("kartu-serangan").hidden = true;
  el("buka-serangan").textContent = "Simulasi Serangan";
}
```

Versi sementara dua fungsi animasi (diganti di Task 3):

```js
function jalankanAnimasiSerangan(cipherteks, metadata) {
  const usik = Kripto.usikMetadata(metadata);
  el("serangan-paket").textContent = cipherteks;
  el("serangan-pola").textContent = Kripto.kerangka(cipherteks, metadata);
  el("serangan-ubah").textContent = usik
    ? `[${usik.posisi}, "${usik.dari}"]  ->  [${usik.posisi}, "${usik.ke}"]`
    : "(tidak ada karakter untuk diubah)";
  el("serangan-buka").textContent = usik
    ? Kripto.SecureText(el("kunci").value).dekripsi(cipherteks, usik.metadata)
    : Kripto.SecureText(el("kunci").value).dekripsi(cipherteks, metadata);
  document.querySelectorAll("#kartu-serangan .serangan-langkah li")
    .forEach((li) => li.classList.add("tampil"));
  el("kartu-serangan").querySelector('[data-langkah="3"]').hidden = !usik;
}

function hentikanAnimasiSerangan() {}
```

Ganti pendengar tombol di baris 593:

```js
el("buka-serangan").addEventListener("click", toggleSerangan);
```

Tambahkan dua pendengar setelahnya:

```js
el("ulang-serangan").addEventListener("click", () => {
  if (sasaranSerangan) jalankanAnimasiSerangan(sasaranSerangan.cipherteks, sasaranSerangan.metadata);
});
el("detail-serangan").addEventListener("click", () => bukaSerangan());
```

- [ ] **Step 4: Verifikasi manual**

Run: `python -m http.server 8000 --directory web` lalu buka `http://localhost:8000/`
Expected: klik "Simulasi Serangan" → kartu tengah berganti panel dengan empat langkah berisi `HAZGAFZ23U3U`/`SHNPFXJODS` dan kerangkanya; label tombol menjadi "Kembali ke Matriks"; klik lagi → matriks 6x6 kembali seperti semula, label pulih.

- [ ] **Step 5: Commit**

```bash
git add web/index.html web/style.css web/app.js
git commit -m "feat(web): tukar kartu tengah jadi panel serangan"
```

---

### Task 3: Animasi berurutan, reduced motion, dan pembersihan timer

**Files:**
- Modify: `web/app.js` (ganti isi `jalankanAnimasiSerangan` dan `hentikanAnimasiSerangan`)
- Modify: `web/style.css` (keyframe sorot untuk langkah 3)

**Interfaces:**
- Consumes: `jalankanAnimasiSerangan(cipherteks, metadata)` dan `hentikanAnimasiSerangan()` dari Task 2.
- Produces: tidak ada nama baru; perilaku timer.

- [ ] **Step 1: Tulis versi berurutan**

```js
let timerSerangan = [];

function hentikanAnimasiSerangan() {
  timerSerangan.forEach((t) => { clearTimeout(t); clearInterval(t); });
  timerSerangan = [];
}

function jalankanAnimasiSerangan(cipherteks, metadata) {
  hentikanAnimasiSerangan();
  const usik = Kripto.usikMetadata(metadata);
  const pola = Kripto.kerangka(cipherteks, metadata);
  const buka = usik
    ? Kripto.SecureText(el("kunci").value).dekripsi(cipherteks, usik.metadata)
    : Kripto.SecureText(el("kunci").value).dekripsi(cipherteks, metadata);

  el("serangan-paket").textContent = "";   // diisi bertahap
  el("serangan-pola").textContent = "";
  el("serangan-ubah").textContent = usik
    ? `[${usik.posisi}, "${usik.dari}"]  ->  [${usik.posisi}, "${usik.ke}"]`
    : "";
  el("serangan-buka").textContent = "";    // diisi bertahap
  const langkah = [...document.querySelectorAll("#kartu-serangan .serangan-langkah li")];
  langkah.forEach((li) => { li.classList.remove("tampil", "sorot"); li.hidden = false; });
  langkah[2].hidden = !usik;

  const tampil = (i) => langkah[i].classList.add("tampil");
  const isiPerlahan = (node, teks, jeda) => {
    [...teks].forEach((ch, i) => {
      timerSerangan.push(setTimeout(() => { node.textContent += ch; }, i * jeda));
    });
    return teks.length * jeda;
  };

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    langkah.forEach((li) => li.classList.add("tampil"));
    el("serangan-paket").textContent = cipherteks;
    el("serangan-pola").textContent = pola;
    el("serangan-buka").textContent = buka;
    return;
  }

  let t = 0;
  timerSerangan.push(setTimeout(() => { tampil(0); el("serangan-paket").textContent = cipherteks; }, t));
  t += 1200;
  timerSerangan.push(setTimeout(() => { tampil(1); }, t));
  t += isiPerlahan(el("serangan-pola"), pola, 90);
  t += 400;
  if (usik) {
    timerSerangan.push(setTimeout(() => { tampil(2); langkah[2].classList.add("sorot"); }, t));
    t += 1200;
  }
  timerSerangan.push(setTimeout(() => { tampil(3); el("serangan-buka").textContent = buka; }, t));
}
```

- [ ] **Step 2: Tambah keyframe sorot di `web/style.css`**

```css
@keyframes serangan-sorot{
  0%,100%{background:#fff}
  50%{background:#ffd6d6;border-color:var(--merah, #e33)}
}
.serangan-langkah li.sorot{animation:serangan-sorot .6s ease-in-out 2}
@media (prefers-reduced-motion: reduce){
  .serangan-langkah li.sorot{animation:none}
}
```

- [ ] **Step 3: Verifikasi manual**

Run: `python -m http.server 8000 --directory web` lalu buka `http://localhost:8000/`
Expected: langkah muncul satu per satu (±5 detik total), kerangka mengetik karakter demi karakter, langkah 3 berkedip merah; klik "Putar ulang" mengulang dari awal tanpa teks ganda; klik "Kembali ke Matriks" di tengah animasi menghentikan semuanya tanpa galat konsol. Pesan `HELLO` (tanpa `buang`) menampilkan tiga langkah.

- [ ] **Step 4: Commit**

```bash
git add web/app.js web/style.css
git commit -m "feat(web): animasi bertahap serangan dengan reduced motion"
```

---

### Task 4: Verifikasi menyeluruh dan terbitkan

**Files:**
- None (verifikasi dan deploy).

- [ ] **Step 1: Jalankan seluruh uji otomatis**

Run: `node dok/uji_kripto_js.mjs`
Expected: semua `ok`, exit code 0.

Run: `python -m unittest tes`
Expected: `Ran 38 tests ... OK`. Catatan: `TestLaporan` menulis ulang DOCX di akar repo; jalankan `git checkout -- "Laporan Tugas Besar Kriptografi - SecureText.docx"` bila berkas itu ikut berubah.

- [ ] **Step 2: Uji lima kasus Review Focus di peramban**

Dengan server statis berjalan:
1. Kirim `arya gay 100` dari HP kiri, lalu klik "Simulasi Serangan" → paket `HAZGAFZ23U3U`, kerangka `xxxx xxx XXX`, ubahan `[8, " "] -> [8, "-"]`, hasil `arya-gay-100`.
2. Tutup panel, pastikan bubble di HP kanan masih menampilkan `arya gay 100` (metadata tidak rusak).
3. Muat ulang halaman dengan penyimpanan kosong, klik tombol → panel tetap jalan memakai `Halo, Dunia!`.
4. Kirim `HELLO`, klik tombol → tiga langkah, tanpa galat.
5. Aktifkan reduced motion (DevTools → Rendering → Emulate `prefers-reduced-motion`), klik tombol → semua langkah langsung tampil.

- [ ] **Step 3: Commit sisa dan push**

```bash
git add docs/
git commit -m "docs: rancangan dan rencana animasi serangan kartu"
git push origin simulasi-serangan
```

- [ ] **Step 4: Terbitkan ke GitHub Pages**

Deploy ulang `web/` ke cabang `gh-pages` dengan cara yang sama seperti commit `1531ffd` (periksa `git log gh-pages --oneline -3` untuk memastikan metodenya). Expected: commit baru di `gh-pages` yang memuat `web/index.html` dengan `id="kartu-serangan"`.

- [ ] **Step 5: Verifikasi situs live**

Buka `https://belliond.github.io/securetext-playfair-6x6/`, klik "Simulasi Serangan".
Expected: kartu tengah berganti panel empat langkah; klik kedua mengembalikan matriks. Bila masih versi lama, tunggu 1–2 menit lalu muat ulang dengan cache dibersihkan.