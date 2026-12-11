"use strict";

const el = (id) => document.getElementById(id);

const state = { data: null, index: 0, timer: null, tandaChat: null };

const PESAN_CONTOH = {
  enkripsi: "Halo, Dunia!",
  dekripsi: "SHNPFXJODS",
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

function tampilkanGalat(pesan) {
  const g = el("galat");
  if (!pesan) {
    g.hidden = true;
    g.textContent = "";
    return;
  }
  g.hidden = false;
  g.textContent = pesan;
}

// ---------------------------------------------------------------------------
// Render
// ---------------------------------------------------------------------------

function renderGrid(matriks, frame, wadah) {
  const posSorot = kumpulanSel(frame ? frame.pos_sel : []);
  const posHasil = kumpulanSel(frame ? frame.pos_hasil : []);
  const grid = wadah || el("grid");
  grid.innerHTML = "";
  matriks.forEach((ch, i) => {
    const d = document.createElement("div");
    d.className = "sel";
    if (posSorot.has(i)) d.classList.add("sorot");
    if (posHasil.has(i)) d.classList.add("hasil");
    d.textContent = ch;
    grid.appendChild(d);
  });
}

function renderStrip(frame, wadah) {
  const kotak = wadah || el("pasangan");
  kotak.innerHTML = "";
  if (!frame || !frame.pasangan || !frame.pasangan.length) return;

  const aktif = new Set(frame.sorot_pasangan || []);
  const fillerSet = new Set(frame.sorot_pad || []);

  frame.pasangan.forEach((pas, i) => {
    const div = document.createElement("div");
    div.className = "pas" + (aktif.has(i) ? " aktif" : "");
    [...pas].forEach((ch, j) => {
      const gi = i * 2 + j;
      const span = document.createElement("span");
      span.textContent = ch;
      if (fillerSet.has(gi)) span.className = "filler";
      div.appendChild(span);
    });
    kotak.appendChild(div);
  });
}

function renderSorot(frame, wadah) {
  const kotak = wadah || el("sorot");
  kotak.innerHTML = "";
  if (!frame) return;
  if (frame.masukan && frame.hasil) {
    kotak.textContent =
      `${frame.masukan[0]}${frame.masukan[1]}  \u2192  ${frame.hasil[0]}${frame.hasil[1]}` +
      (frame.aturan ? `   (aturan ${frame.aturan})` : "");
  } else if (frame.result_text) {
    kotak.textContent = frame.result_text;
  }
}

function renderHasil(data) {
  el("judul-hasil").textContent =
    data.mode === "enkripsi" ? "Ciphertext" : "Plaintext";
  el("teks-hasil").textContent = data.hasil;

  const panel = el("panel-meta-out");
  if (data.mode === "enkripsi") {
    panel.style.display = "block";
    el("metadata-out").textContent = JSON.stringify(data.metadata);
  } else {
    panel.style.display = "none";
  }
}

function renderLangkah(i) {
  const d = state.data;
  if (!d) return;
  state.index = Math.max(0, Math.min(i, d.langkah.length - 1));
  const frame = d.langkah[state.index];

  el("penghitung").textContent = `${state.index + 1} / ${d.langkah.length}`;
  el("judul-langkah").textContent = frame.judul;
  el("penjelasan").textContent = frame.penjelasan;

  renderGrid(d.matriks, frame);
  renderStrip(frame);
  renderSorot(frame);
  renderHasil(d);
}

// ---------------------------------------------------------------------------
// Pemutar langkah
// ---------------------------------------------------------------------------

function setPutar(aktif) {
  const t = el("putar");
  t.classList.toggle("memutar", aktif);
  t.setAttribute("aria-label", aktif ? "Jeda langkah" : "Putar langkah");
}

function hentikan() {
  clearInterval(state.timer);
  state.timer = null;
  setPutar(false);
}

function putar() {
  if (state.timer) {
    hentikan();
    return;
  }
  if (!state.data) return;
  setPutar(true);
  state.timer = setInterval(() => {
    if (state.index >= state.data.langkah.length - 1) {
      hentikan();
      return;
    }
    renderLangkah(state.index + 1);
  }, 900);
}

function maju() {
  hentikan();
  if (state.data) renderLangkah(state.index + 1);
}

function mundur() {
  hentikan();
  if (state.data) renderLangkah(state.index - 1);
}

// ---------------------------------------------------------------------------
// Kirim ke server
// ---------------------------------------------------------------------------

function modeAktif() {
  return document.querySelector('input[name="mode"]:checked').value;
}

async function proses() {
  hentikan();
  tampilkanGalat("");

  const mode = modeAktif();
  const badan = {
    mode,
    kunci: el("kunci").value,
    teks: el("teks").value,
  };

  if (mode === "dekripsi") {
    const teksMeta = el("metadata").value.trim();
    if (!teksMeta) {
      tampilkanGalat("Mode dekripsi membutuhkan metadata. Tempel metadata JSON.");
      return;
    }
    try {
      badan.metadata = JSON.parse(teksMeta);
    } catch (e) {
      tampilkanGalat("Metadata bukan JSON yang sah.");
      return;
    }
  }

  el("proses").disabled = true;
  try {
    const resp = await fetch("/api/proses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(badan),
    });
    const data = await resp.json();
    if (!resp.ok) {
      tampilkanGalat(data.galat || "Terjadi kesalahan.");
      return;
    }
    state.data = data;
    const cocok = location.hash.match(/^#(\d+)$/);
    renderLangkah(cocok ? parseInt(cocok[1], 10) : 0);
    tampilkanIdle();
  } catch (e) {
    tampilkanGalat("Gagal menghubungi server: " + e.message);
  } finally {
    el("proses").disabled = false;
  }
}

// ---------------------------------------------------------------------------
// Perpindahan mode
// ---------------------------------------------------------------------------

function terapkanMode() {
  const mode = modeAktif();
  const dekripsi = mode === "dekripsi";
  el("label-teks").textContent = dekripsi ? "Teks (ciphertext)" : "Teks (plainteks)";
  el("blok-metadata").style.display = dekripsi ? "block" : "none";
  el("teks").value = PESAN_CONTOH[mode];
  el("teks").placeholder = PESAN_CONTOH[mode];
  if (dekripsi && !el("metadata").value.trim()) {
    el("metadata").placeholder =
      '{"v":1,"sisip":[9],"buang":[[4,","],[5," "],[11,"!"]],"kecil":[1,2,3,5,6,7,8]}';
  }
}

// ---------------------------------------------------------------------------
// Salin
// ---------------------------------------------------------------------------

async function salin(idTombol, idTeks) {
  try {
    await navigator.clipboard.writeText(el(idTeks).textContent);
    const t = el(idTombol);
    const asal = t.textContent;
    t.textContent = "tersalin";
    setTimeout(() => (t.textContent = asal), 1200);
  } catch (e) {
    /* abaikan */
  }
}

// ---------------------------------------------------------------------------
// Ruang chat: dua HP ala WhatsApp + animasi proses di tengah
// ---------------------------------------------------------------------------

const terangLokal = new Map(); // id -> plainteks yang diketahui peramban ini
const dibukaLokal = new Map(); // id -> plainteks hasil "Buka" di peramban ini
const panggung = { data: null, index: 0, timer: null, selesai: null };
const kurangiGerak = window.matchMedia("(prefers-reduced-motion: reduce)");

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
  const d = new Date(s * 1000);
  return d.toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" });
}

// --- animasi proses (panel tengah) ----------------------------------------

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
    "Kirim pesan atau tekan Buka pada pesan masuk untuk melihat prosesnya.";
  renderGrid(state.data.matriks, null, el("proses-grid"));
  renderStrip(null, el("proses-pasangan"));
  renderSorot(null, el("proses-sorot"));
}

function jedaFrame(f) {
  switch (f.fase) {
    case "aturan": return 1250;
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

function mulaiProses(data, saatSelesai) {
  if (panggung.selesai) selesaikanPanggung();
  panggung.data = data;
  panggung.selesai = saatSelesai || null;

  if (kurangiGerak.matches) {
    gambarPanggung(data.langkah.length - 1);
    selesaikanPanggung();
    return;
  }
  gambarPanggung(0);
  lanjutPanggung();
}

// --- gelembung HP ---------------------------------------------------------

function gelembungKeluar(m, teks) {
  const div = document.createElement("div");
  div.className = "gelembung keluar";
  const isi = document.createElement("span");
  isi.className = "terang";
  isi.textContent = teks;
  div.appendChild(isi);
  const jam = document.createElement("span");
  jam.className = "jam";
  jam.textContent = `${waktuSingkat(m.waktu)} \u2713\u2713`;
  div.appendChild(jam);
  return div;
}

function gelembungMasuk(m) {
  const div = document.createElement("div");
  div.className = "gelembung masuk";
  if (dibukaLokal.has(m.id)) {
    const isi = document.createElement("span");
    isi.className = "terang";
    isi.textContent = dibukaLokal.get(m.id);
    div.appendChild(isi);
  } else {
    const kode = document.createElement("code");
    kode.textContent = m.cipherteks;
    div.appendChild(kode);
    const buka = document.createElement("button");
    buka.type = "button";
    buka.className = "buka";
    buka.textContent = "Buka";
    buka.addEventListener("click", () => bukaPesan(m));
    div.appendChild(buka);
  }
  const jam = document.createElement("span");
  jam.className = "jam";
  jam.textContent = waktuSingkat(m.waktu);
  div.appendChild(jam);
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
  isiHP(el("hp-kiri-pesan"), daftar,
    (m) => gelembungKeluar(m, terangLokal.has(m.id) ? terangLokal.get(m.id) : m.cipherteks),
    "Belum ada pesan. Kirim yang pertama.");
  isiHP(el("hp-kanan-pesan"), daftar, gelembungMasuk,
    "Menunggu pesan masuk.");
}

// HP kiri = pengirim: lengkapi plainteks pesan lama dengan membukanya di
// server (hanya berhasil bila kunci benar). Hasilnya di-cache per id.
async function lengkapiTerang(daftar) {
  const kunci = el("chat-kunci").value;
  const perlu = daftar.filter((m) => !terangLokal.has(m.id));
  if (!perlu.length) return;
  await Promise.all(perlu.map(async (m) => {
    try {
      const r = await fetch("/api/baca", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: m.id, kunci }),
      });
      const j = await r.json();
      if (r.ok) terangLokal.set(m.id, j.teks);
    } catch (e) {
      /* biarkan tampil sebagai cipherteks */
    }
  }));
}

// --- muat, kirim, buka ----------------------------------------------------

async function muatPesan() {
  tampilkanGalatChat("");
  try {
    const resp = await fetch("/api/pesan");
    const data = await resp.json();
    if (!resp.ok) {
      tampilkanGalatChat(data.galat || "Gagal memuat pesan.");
      return;
    }
    const daftar = data.pesan || [];
    const tanda = daftar.map((m) => m.id).join(",") + "|" +
      [...dibukaLokal.keys()].join(",") + "|" + el("chat-kunci").value;
    if (tanda === state.tandaChat) return;
    state.tandaChat = tanda;
    await lengkapiTerang(daftar);
    gambarChat(daftar);
  } catch (e) {
    tampilkanGalatChat("Gagal menghubungi server: " + e.message);
  }
}

async function kirimPesan() {
  tampilkanGalatChat("");
  const teks = el("chat-teks").value;
  if (!teks.trim()) {
    tampilkanGalatChat("Tulis pesan terlebih dahulu.");
    return;
  }
  const kunci = el("chat-kunci").value;
  el("chat-kirim").disabled = true;
  try {
    const [respKirim, respProses] = await Promise.all([
      fetch("/api/kirim", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pengirim: el("chat-nama").value, teks, kunci }),
      }),
      fetch("/api/proses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode: "enkripsi", kunci, teks }),
      }),
    ]);

    const kirim = await respKirim.json();
    if (!respKirim.ok) {
      tampilkanGalatChat(kirim.galat || "Gagal mengirim pesan.");
      return;
    }

    const proses = await respProses.json();
    el("chat-teks").value = "";
    const tampilkan = () => {
      terangLokal.set(kirim.id, teks);
      return muatPesan();
    };
    if (respProses.ok) {
      mulaiProses(proses, tampilkan);
    } else {
      await tampilkan();
    }
  } catch (e) {
    tampilkanGalatChat("Gagal menghubungi server: " + e.message);
  } finally {
    el("chat-kirim").disabled = false;
  }
}

async function bukaPesan(m) {
  tampilkanGalatChat("");
  const kunci = el("chat-kunci").value;
  try {
    const resp = await fetch("/api/proses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        mode: "dekripsi", kunci, teks: m.cipherteks, metadata: m.metadata,
      }),
    });
    const data = await resp.json();
    if (!resp.ok) {
      tampilkanGalatChat(data.galat || "Gagal mendekripsi pesan.");
      return;
    }
    mulaiProses(data, () => {
      dibukaLokal.set(m.id, data.hasil);
      return muatPesan();
    });
  } catch (e) {
    tampilkanGalatChat("Gagal menghubungi server: " + e.message);
  }
}

// ---------------------------------------------------------------------------
// Inisialisasi
// ---------------------------------------------------------------------------

document.querySelectorAll('input[name="mode"]').forEach((r) =>
  r.addEventListener("change", terapkanMode));
el("proses").addEventListener("click", proses);
el("maju").addEventListener("click", maju);
el("mundur").addEventListener("click", mundur);
el("putar").addEventListener("click", putar);
el("salin-hasil").addEventListener("click", () => salin("salin-hasil", "teks-hasil"));
el("salin-meta").addEventListener("click", () => salin("salin-meta", "metadata-out"));

const namaKiri = el("chat-nama");
namaKiri.addEventListener("input", () => {
  el("hp-kiri-nama").textContent = namaKiri.value.trim() || "Anonim";
});
el("chat-kirim").addEventListener("click", kirimPesan);
el("chat-teks").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    kirimPesan();
  }
});

terapkanMode();
proses();
muatPesan();
setInterval(muatPesan, 4000);
