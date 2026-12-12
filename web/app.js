"use strict";

const el = (id) => document.getElementById(id);

// Nama kedua HP. HP kiri mengirim plainteks, HP kanan mengirim cipherteks.
const KIRI = "Enkripsi";
const KANAN = "Dekripsi";

const state = { data: null, tandaChat: null };

// Id pesan yang animasinya belum selesai: tampil di HP pengirim, disembunyikan
// di HP penerima sampai animasi selesai.
const pending = new Set();

const terangLokal = new Map(); // id -> plainteks yang diketahui peramban ini
const dibukaLokal = new Map(); // id -> plainteks hasil "Buka" pada HP dekripsi
const panggung = { data: null, index: 0, timer: null, selesai: null };

// ---------------------------------------------------------------------------
// Sumber data: server Python bila ada, jika tidak dihitung di JS (mode mandiri)
// ---------------------------------------------------------------------------

const METADATA_KOSONG = { v: 1, sisip: [], buang: [], kecil: [] };

// Penyimpanan lokal: HANYA cipherteks + metadata, tanpa plainteks maupun kunci.
// Dipakai hanya saat backend tidak tersedia (mis. dibuka statis di GitHub Pages).
const toko = {
  pesan: [],
  nomor: 0,
  cari(cipherteks) {
    for (let i = this.pesan.length - 1; i >= 0; i--) {
      if (this.pesan[i].cipherteks === cipherteks) return { ...this.pesan[i].metadata };
    }
    return null;
  },
  simpan(pengirim, teks, kunci, mode) {
    let cipherteks, metadata;
    if (mode === "dekripsi") {
      cipherteks = [...teks.toUpperCase()].filter((c) => !/\s/.test(c)).join("");
      metadata = this.cari(cipherteks) || { ...METADATA_KOSONG };
      Kripto.SecureText(kunci).dekripsi(cipherteks, metadata); // validasi
    } else {
      [cipherteks, metadata] = Kripto.SecureText(kunci).enkripsi(teks);
    }
    this.nomor += 1;
    const pesan = { id: this.nomor, pengirim, cipherteks, metadata, waktu: Date.now() / 1000 };
    this.pesan.push(pesan);
    return pesan;
  },
  semua() {
    return this.pesan.map((p) => ({ ...p, metadata: { ...p.metadata } }));
  },
  baca(id, kunci) {
    const pesan = this.pesan.find((p) => p.id === id);
    if (!pesan) throw new Error("pesan tidak ditemukan");
    return Kripto.SecureText(kunci).dekripsi(pesan.cipherteks, pesan.metadata);
  },
};

const api = {
  server: null,
  async deteksi() {
    if (this.server === null) {
      try {
        this.server = (await fetch("/api/pesan", { cache: "no-store" })).ok;
      } catch (e) {
        this.server = false;
      }
    }
    return this.server;
  },
  async _kirimJson(jalur, isi, galatBawaan) {
    const r = await fetch(jalur, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(isi),
    });
    const j = await r.json();
    if (!r.ok) throw new Error(j.galat || galatBawaan);
    return j;
  },
  async pesan() {
    if (await this.deteksi()) {
      const r = await fetch("/api/pesan");
      const j = await r.json();
      if (!r.ok) throw new Error(j.galat || "Gagal memuat pesan.");
      return j.pesan || [];
    }
    return toko.semua();
  },
  async kirim(pengirim, teks, kunci, mode) {
    if (await this.deteksi()) {
      return this._kirimJson("/api/kirim", { pengirim, teks, kunci, mode },
        "Gagal mengirim pesan.");
    }
    const p = toko.simpan(pengirim, teks, kunci, mode);
    return { id: p.id, cipherteks: p.cipherteks, metadata: p.metadata };
  },
  async baca(id, kunci) {
    if (await this.deteksi()) {
      return (await this._kirimJson("/api/baca", { id, kunci },
        "Gagal mendekripsi pesan.")).teks;
    }
    return toko.baca(id, kunci);
  },
  async proses(mode, kunci, teks, metadata) {
    if (await this.deteksi()) {
      return this._kirimJson("/api/proses", { mode, kunci, teks, metadata },
        "Gagal memproses.");
    }
    return Kripto.buatJejak(mode, kunci, teks, metadata);
  },
};

// ---------------------------------------------------------------------------
// Utilitas
// ---------------------------------------------------------------------------

function posKey(r, c) {
  return r * 6 + c;
}

function kumpulanSel(daftar) {
  const s = new Set();
  (daftar || []).forEach((p) => s.add(posKey(p[0], p[1])));
  return s;
}

function tampilkanGalatChat(pesan) {
  const g = el("chat-galat");
  if (!pesan) {
    g.hidden = true;
    g.textContent = "";
    return;
  }
  g.hidden = false;
  g.textContent = pesan;
}

function waktuSingkat(s) {
  return new Date(s * 1000).toLocaleTimeString("id-ID", {
    hour: "2-digit", minute: "2-digit",
  });
}

// ---------------------------------------------------------------------------
// Render kerangka proses (matriks + strip pasangan + baris sorot)
// ---------------------------------------------------------------------------

function renderGrid(matriks, frame, wadah) {
  const posSorot = kumpulanSel(frame ? frame.pos_sel : []);
  const posHasil = kumpulanSel(frame ? frame.pos_hasil : []);
  // Hanya kotak HASIL (hijau) yang muncul bergantian. Kotak masukan (biru)
  // dibiarkan tanpa delay sehingga muncul serentak.
  const delay = new Map();
  ((frame && frame.pos_hasil) || []).forEach((p, i) => {
    const k = posKey(p[0], p[1]);
    if (!delay.has(k)) delay.set(k, 0.5 + i * 0.7);
  });
  wadah.innerHTML = "";
  matriks.forEach((ch, i) => {
    const d = document.createElement("div");
    d.className = "sel";
    if (posSorot.has(i)) d.classList.add("sorot");
    if (posHasil.has(i)) d.classList.add("hasil");
    if (delay.has(i)) d.style.setProperty("--delay", delay.get(i) + "s");
    d.textContent = ch;
    wadah.appendChild(d);
  });
}

function renderStrip(frame, wadah) {
  wadah.innerHTML = "";
  if (!frame || !frame.pasangan || !frame.pasangan.length) return;

  const aktif = new Set(frame.sorot_pasangan || []);
  const fillerSet = new Set(frame.sorot_pad || []);

  frame.pasangan.forEach((pas, i) => {
    const div = document.createElement("div");
    div.className = "pas" + (aktif.has(i) ? " aktif" : "");
    [...pas].forEach((ch, j) => {
      const span = document.createElement("span");
      span.textContent = ch;
      if (fillerSet.has(i * 2 + j)) span.className = "filler";
      div.appendChild(span);
    });
    wadah.appendChild(div);
  });
}

function renderSorot(frame, wadah) {
  wadah.textContent = "";
  if (!frame) return;
  if (frame.masukan && frame.hasil) {
    wadah.textContent =
      `${frame.masukan[0]}${frame.masukan[1]}  \u2192  ${frame.hasil[0]}${frame.hasil[1]}` +
      (frame.aturan ? `   (aturan ${frame.aturan})` : "");
  } else if (frame.result_text) {
    wadah.textContent = frame.result_text;
  }
}

// ---------------------------------------------------------------------------
// Animasi proses (panel tengah)
// ---------------------------------------------------------------------------

function hasilSejauh(d, sampai) {
  let s = "";
  for (let k = 0; k <= sampai; k++) {
    const f = d.langkah[k];
    if (f.fase === "aturan" && f.hasil && f.hasil.length === 2) s += f.hasil.join("");
  }
  return s;
}

function gambarPanggung(i) {
  const d = panggung.data;
  panggung.index = Math.max(0, Math.min(i, d.langkah.length - 1));
  const frame = d.langkah[panggung.index];

  el("proses-judul").textContent = frame.judul;
  el("proses-fase").textContent = `${panggung.index + 1} / ${d.langkah.length}`;
  el("proses-teks").textContent = frame.penjelasan;
  renderGrid(d.matriks, frame, el("proses-grid"));
  renderStrip(frame, el("proses-pasangan"));
  renderSorot(frame, el("proses-sorot"));
  el("proses-hasil").textContent =
    frame.fase === "selesai" ? d.hasil : (hasilSejauh(d, panggung.index) || "\u2014");
}

function tampilkanIdle() {
  if (panggung.timer || panggung.selesai || !state.data) return;
  panggung.data = null;
  el("proses-judul").textContent = "Menunggu";
  el("proses-fase").textContent = "0 / 0";
  el("proses-hasil").textContent = "\u2014";
  el("proses-teks").textContent =
    "Kirim pesan dari salah satu HP untuk melihat proses enkripsi/dekripsi.";
  renderGrid(state.data.matriks, null, el("proses-grid"));
  renderStrip(null, el("proses-pasangan"));
  renderSorot(null, el("proses-sorot"));
}

function jedaFrame(f) {
  switch (f.fase) {
    case "aturan": return 1700;
    case "cari": return 900;
    case "pisah": return 520;
    case "selesai": return 1500;
    case "matriks": return 950;
    default: return 850;
  }
}

function selesaikanPanggung() {
  clearTimeout(panggung.timer);
  panggung.timer = null;
  const cb = panggung.selesai;
  panggung.selesai = null;
  if (cb) cb();
}

function lanjutPanggung() {
  const d = panggung.data;
  const f = d.langkah[panggung.index];
  panggung.timer = setTimeout(() => {
    panggung.timer = null;
    if (panggung.index >= d.langkah.length - 1) {
      selesaikanPanggung();
      return;
    }
    gambarPanggung(panggung.index + 1);
    lanjutPanggung();
  }, jedaFrame(f));
}

// Gulirkan panel ke layar — penting di HP, tempat panel berada di bawah HP.
function tampilkanPanel() {
  const p = el("proses");
  if (!p) return;
  const r = p.getBoundingClientRect();
  const terlihat = r.top < window.innerHeight - 80 && r.bottom > 80;
  if (!terlihat) p.scrollIntoView({ behavior: "smooth", block: "start" });
}

function mulaiProses(data, saatSelesai) {
  if (panggung.selesai) selesaikanPanggung();
  panggung.data = data;
  panggung.selesai = saatSelesai || null;
  tampilkanPanel();
  gambarPanggung(0);
  lanjutPanggung();
}

// ---------------------------------------------------------------------------
// Gelembung HP
// ---------------------------------------------------------------------------

function jamSpan(m, keluar) {
  const jam = document.createElement("span");
  jam.className = "jam";
  jam.textContent = waktuSingkat(m.waktu) + (keluar ? " \u2713\u2713" : "");
  return jam;
}

// HP Enkripsi: setiap pesan tampil sebagai plainteks.
function gelembungTerang(m) {
  const div = document.createElement("div");
  div.className = "gelembung " + (m.pengirim === KIRI ? "keluar" : "masuk");
  const isi = document.createElement("span");
  isi.className = "terang";
  isi.textContent = terangLokal.get(m.id) ?? "\u2026";
  div.appendChild(isi);
  div.appendChild(jamSpan(m, m.pengirim === KIRI));
  return div;
}

// HP Dekripsi: setiap pesan tampil sebagai cipherteks, dengan tombol Buka.
function gelembungSandi(m) {
  const div = document.createElement("div");
  div.className = "gelembung " + (m.pengirim === KANAN ? "keluar" : "masuk");
  const kode = document.createElement("code");
  kode.textContent = m.cipherteks;
  div.appendChild(kode);
  if (dibukaLokal.has(m.id)) {
    const isi = document.createElement("span");
    isi.className = "terang";
    isi.textContent = dibukaLokal.get(m.id);
    div.appendChild(isi);
  } else {
    const buka = document.createElement("button");
    buka.type = "button";
    buka.className = "buka";
    buka.innerHTML =
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>' +
      "Buka";
    buka.addEventListener("click", () => bukaPesan(m));
    div.appendChild(buka);
  }
  div.appendChild(jamSpan(m, m.pengirim === KANAN));
  return div;
}

function isiHP(wadah, daftar, bikin, kosong) {
  wadah.innerHTML = "";
  if (!daftar.length) {
    const p = document.createElement("p");
    p.className = "hp-kosong";
    p.textContent = kosong;
    wadah.appendChild(p);
    return;
  }
  daftar.forEach((m) => wadah.appendChild(bikin(m)));
  wadah.scrollTop = wadah.scrollHeight;
}

function gambarChat(daftar) {
  // Pesan yang animasinya belum selesai hanya tampil di HP pengirimnya.
  const untukKiri = daftar.filter((m) => !(pending.has(m.id) && m.pengirim !== KIRI));
  const untukKanan = daftar.filter((m) => !(pending.has(m.id) && m.pengirim !== KANAN));
  isiHP(el("hp-kiri-pesan"), untukKiri, gelembungTerang,
    "Belum ada pesan. Kirim yang pertama.");
  isiHP(el("hp-kanan-pesan"), untukKanan, gelembungSandi,
    "Menunggu pesan.");
}

// ---------------------------------------------------------------------------
// Muat / kirim / buka
// ---------------------------------------------------------------------------

// HP kiri perlu plainteks setiap pesan. Lengkapi pesan lama lewat /api/baca
// (hanya berhasil bila kunci benar); hasilnya di-cache per id.
async function lengkapiTerang(daftar) {
  const kunci = el("kunci").value;
  const perlu = daftar.filter((m) => !terangLokal.has(m.id));
  await Promise.all(perlu.map(async (m) => {
    try {
      terangLokal.set(m.id, await api.baca(m.id, kunci));
    } catch (e) {
      /* biarkan tampil sebagai elipsis */
    }
  }));
}

async function muatPesan() {
  tampilkanGalatChat("");
  try {
    const daftar = await api.pesan();
    const tanda = daftar.map((m) => m.id).join(",") + "|" +
      [...dibukaLokal.keys()].join(",") + "|" + [...pending].join(",");
    if (tanda === state.tandaChat) return;
    state.tandaChat = tanda;
    await lengkapiTerang(daftar);
    gambarChat(daftar);
  } catch (e) {
    tampilkanGalatChat("Gagal memuat pesan: " + e.message);
  }
}

// Matriks untuk keadaan diam diambil dari api.proses (bukan dihitung di UI).
async function muatMatriks() {
  try {
    state.data = await api.proses("enkripsi", el("kunci").value, "A", null);
  } catch (e) {
    /* biarkan panel kosong */
  }
}

async function kirim(arah) {
  const kiri = arah === "kiri";
  const mode = kiri ? "enkripsi" : "dekripsi";
  const teksEl = el(kiri ? "kiri-teks" : "kanan-teks");
  const btn = el(kiri ? "kiri-kirim" : "kanan-kirim");
  const teks = teksEl.value;

  tampilkanGalatChat("");
  if (!teks.trim()) {
    tampilkanGalatChat("Tulis pesan terlebih dahulu.");
    return;
  }

  const kunci = el("kunci").value;
  btn.disabled = true;
  try {
    let kirimHasil;
    try {
      kirimHasil = await api.kirim(kiri ? KIRI : KANAN, teks, kunci, mode);
    } catch (e) {
      tampilkanGalatChat(e.message);
      return;
    }

    // Tampilkan langsung di HP pengirim; HP penerima menunggu animasi selesai.
    if (kiri) terangLokal.set(kirimHasil.id, teks);
    pending.add(kirimHasil.id);
    teksEl.value = "";
    await muatPesan();

    let proses = null;
    try {
      // Enkripsi: jejak dibuat dari plainteks asli (bukan cipherteks), agar
      // HASIL panel sama persis dengan cipherteks yang dikirim.
      proses = await api.proses(mode, kunci,
        kiri ? teks : kirimHasil.cipherteks, kirimHasil.metadata);
    } catch (e) {
      /* tampilkan tanpa animasi bila jejak gagal */
    }

    const selesai = async () => {
      if (!kiri && proses) {
        terangLokal.set(kirimHasil.id, proses.hasil);
        dibukaLokal.set(kirimHasil.id, proses.hasil);
      }
      pending.delete(kirimHasil.id);
      await muatPesan();
    };

    if (proses) {
      mulaiProses(proses, selesai);
    } else {
      await selesai();
    }
  } catch (e) {
    tampilkanGalatChat("Terjadi kesalahan: " + e.message);
  } finally {
    btn.disabled = false;
  }
}

async function bukaPesan(m) {
  tampilkanGalatChat("");
  try {
    const data = await api.proses("dekripsi", el("kunci").value,
      m.cipherteks, m.metadata);
    mulaiProses(data, () => {
      dibukaLokal.set(m.id, data.hasil);
      terangLokal.set(m.id, data.hasil);
      return muatPesan();
    });
  } catch (e) {
    tampilkanGalatChat(e.message);
  }
}

// ---------------------------------------------------------------------------
// Modal "Simulasi Serangan"
// ---------------------------------------------------------------------------

let sasaranSerangan = null; // { cipherteks, metadata } pesan yang diserang

async function bukaSerangan() {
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
    el("serangan-ct").textContent = cipherteks;
    el("serangan-meta").value = JSON.stringify(metadata, null, 2);
    el("serangan-kerangka").textContent = Kripto.kerangka(cipherteks, metadata);
    el("serangan-hasil").textContent = "\u2014";
    el("modal-serangan").hidden = false;
    pasangTab("berhasil");
  } catch (e) {
    tampilkanGalatChat(e.message);
  }
}

function tutupSerangan() {
  el("modal-serangan").hidden = true;
}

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

  el("serangan-paket").textContent = "";
  el("serangan-meta-paket").textContent = "";
  el("serangan-pola").textContent = "";
  el("serangan-ubah").textContent = usik
    ? `[${usik.posisi}, "${usik.dari}"]  ->  [${usik.posisi}, "${usik.ke}"]`
    : "";
  el("serangan-buka").textContent = "";
  const langkah = [...document.querySelectorAll("#kartu-serangan .serangan-langkah li")];
  langkah.forEach((li) => { li.classList.remove("tampil", "sorot"); li.hidden = false; });
  langkah[2].hidden = !usik;

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    langkah.forEach((li) => li.classList.add("tampil"));
    el("serangan-paket").textContent = cipherteks;
    el("serangan-meta-paket").textContent = JSON.stringify(metadata);
    el("serangan-pola").textContent = pola;
    el("serangan-buka").textContent = buka;
    return;
  }

  const tampil = (i) => langkah[i].classList.add("tampil");
  const isiPerlahan = (node, teks, jeda, mulai) => {
    [...teks].forEach((ch, i) => {
      timerSerangan.push(setTimeout(() => { node.textContent += ch; }, mulai + i * jeda));
    });
    return teks.length * jeda;
  };

  let t = 0;
  timerSerangan.push(setTimeout(() => {
    tampil(0);
    el("serangan-paket").textContent = cipherteks;
    el("serangan-meta-paket").textContent = JSON.stringify(metadata);
  }, t));
  t += 1400;
  timerSerangan.push(setTimeout(() => { tampil(1); }, t));
  t += 500;
  t += isiPerlahan(el("serangan-pola"), pola, 90, t);
  if (usik) {
    timerSerangan.push(setTimeout(() => {
      tampil(2);
      langkah[2].classList.add("sorot");
    }, t));
    t += 1400;
  }
  timerSerangan.push(setTimeout(() => {
    tampil(3);
    el("serangan-buka").textContent = buka;
  }, t));
}

function pasangTab(nama) {
  const berhasil = nama === "berhasil";
  el("serangan-berhasil").hidden = !berhasil;
  el("serangan-gagal").hidden = berhasil;
  el("tab-berhasil").classList.toggle("aktif", berhasil);
  el("tab-gagal").classList.toggle("aktif", !berhasil);
}

function terapkanSerangan() {
  try {
    const meta = JSON.parse(el("serangan-meta").value);
    el("serangan-hasil").textContent =
      Kripto.SecureText(el("kunci").value).dekripsi(sasaranSerangan.cipherteks, meta);
  } catch (e) {
    el("serangan-hasil").textContent = "GALAT: " + e.message;
  }
}

// Brute force ditampilkan sebagai estimasi (tidak ada loop jutaan kali).
function hitungSeranganGagal() {
  let ruang = 1;
  for (let i = 36; i > 1; i--) ruang *= i;
  const tahun = ruang / 1e9 / (365.25 * 24 * 3600);
  el("bruteforce-hasil").textContent =
    `Ruang kunci 36! \u2248 ${ruang.toExponential(2)}; ` +
    `pada 10^9 kunci/detik \u2248 ${tahun.toExponential(2)} tahun \u2192 GAGAL`;
  el("serangan-gagal-hasil").textContent =
    Kripto.SecureText("SALAH").dekripsi(sasaranSerangan.cipherteks, sasaranSerangan.metadata);
}

// ---------------------------------------------------------------------------
// Inisialisasi
// ---------------------------------------------------------------------------

el("salin-hasil").addEventListener("click", async () => {
  const teks = el("proses-hasil").textContent;
  if (!teks || teks === "\u2014") return;
  try {
    await navigator.clipboard.writeText(teks);
    const b = el("salin-hasil");
    b.classList.add("tersalin");
    setTimeout(() => b.classList.remove("tersalin"), 900);
  } catch (e) {
    /* abaikan */
  }
});

el("kiri-kirim").addEventListener("click", () => kirim("kiri"));
el("kanan-kirim").addEventListener("click", () => kirim("kanan"));
["kiri-teks", "kanan-teks"].forEach((id) =>
  el(id).addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      kirim(id === "kiri-teks" ? "kiri" : "kanan");
    }
  }));

// Ganti kunci: buang cache plainteks lalu muat ulang matriks + pesan.
let timerKunci = null;
el("kunci").addEventListener("input", () => {
  clearTimeout(timerKunci);
  timerKunci = setTimeout(async () => {
    terangLokal.clear();
    dibukaLokal.clear();
    state.tandaChat = null;
    await muatMatriks();
    if (!panggung.timer && !panggung.selesai) tampilkanIdle();
    await muatPesan();
  }, 400);
});

// Modal "Simulasi Serangan".
el("buka-serangan").addEventListener("click", toggleSerangan);
el("ulang-serangan").addEventListener("click", () => {
  if (sasaranSerangan) jalankanAnimasiSerangan(sasaranSerangan.cipherteks, sasaranSerangan.metadata);
});
el("detail-serangan").addEventListener("click", () => bukaSerangan());
el("tutup-serangan").addEventListener("click", tutupSerangan);
el("tab-berhasil").addEventListener("click", () => pasangTab("berhasil"));
el("tab-gagal").addEventListener("click", () => pasangTab("gagal"));
el("terapkan-serangan").addEventListener("click", terapkanSerangan);
el("coba-bruteforce").addEventListener("click", hitungSeranganGagal);
el("modal-serangan").addEventListener("click", (e) => {
  if (e.target === el("modal-serangan")) tutupSerangan(); // klik latar menutup
});

(async () => {
  await api.deteksi();
  await muatMatriks();
  tampilkanIdle();
  await muatPesan();
  // Polling hanya perlu saat memakai server (server bisa berubah dari luar).
  if (api.server) setInterval(muatPesan, 4000);
  // Dipakai tangkapan layar: ?serangan=1 membuka modal, ?serangan=kartu membuka
  // panel animasi pada kartu tengah.
  const modeSerangan = new URLSearchParams(location.search).get("serangan");
  if (modeSerangan === "kartu") await toggleSerangan();
  else if (modeSerangan) await bukaSerangan();
})();
