"use strict";

const el = (id) => document.getElementById(id);

// Nama kedua HP. HP kiri mengirim plainteks, HP kanan mengirim cipherteks.
const KIRI = "Enkripsi";
const KANAN = "Dekripsi";

const state = { data: null, tandaChat: null };

const terangLokal = new Map(); // id -> plainteks yang diketahui peramban ini
const dibukaLokal = new Map(); // id -> plainteks hasil "Buka" pada HP dekripsi
const panggung = { data: null, index: 0, timer: null, selesai: null };
const kurangiGerak = window.matchMedia("(prefers-reduced-motion: reduce)");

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
  wadah.innerHTML = "";
  matriks.forEach((ch, i) => {
    const d = document.createElement("div");
    d.className = "sel";
    if (posSorot.has(i)) d.classList.add("sorot");
    if (posHasil.has(i)) d.classList.add("hasil");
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
  isiHP(el("hp-kiri-pesan"), daftar, gelembungTerang,
    "Belum ada pesan. Kirim yang pertama.");
  isiHP(el("hp-kanan-pesan"), daftar, gelembungSandi,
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
      const r = await fetch("/api/baca", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: m.id, kunci }),
      });
      const j = await r.json();
      if (r.ok) terangLokal.set(m.id, j.teks);
    } catch (e) {
      /* biarkan tampil sebagai elipsis */
    }
  }));
}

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
      [...dibukaLokal.keys()].join(",");
    if (tanda === state.tandaChat) return;
    state.tandaChat = tanda;
    await lengkapiTerang(daftar);
    gambarChat(daftar);
  } catch (e) {
    tampilkanGalatChat("Gagal menghubungi server: " + e.message);
  }
}

// Matriks untuk keadaan diam diambil dari /api/proses (bukan dihitung di JS).
async function muatMatriks() {
  try {
    const resp = await fetch("/api/proses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "enkripsi", kunci: el("kunci").value, teks: "A" }),
    });
    if (!resp.ok) return;
    state.data = await resp.json();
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
    const respKirim = await fetch("/api/kirim", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pengirim: kiri ? KIRI : KANAN, teks, kunci, mode,
      }),
    });
    const kirimHasil = await respKirim.json();
    if (!respKirim.ok) {
      tampilkanGalatChat(kirimHasil.galat || "Gagal mengirim pesan.");
      return;
    }

    const respProses = await fetch("/api/proses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        mode, kunci, teks: kirimHasil.cipherteks, metadata: kirimHasil.metadata,
      }),
    });
    const proses = await respProses.json();
    teksEl.value = "";

    const tampilkan = async () => {
      if (kiri) {
        terangLokal.set(kirimHasil.id, teks);
      } else if (respProses.ok) {
        terangLokal.set(kirimHasil.id, proses.hasil);
        dibukaLokal.set(kirimHasil.id, proses.hasil);
      }
      await muatPesan();
    };

    if (respProses.ok) {
      mulaiProses(proses, tampilkan);
    } else {
      await tampilkan();
    }
  } catch (e) {
    tampilkanGalatChat("Gagal menghubungi server: " + e.message);
  } finally {
    btn.disabled = false;
  }
}

async function bukaPesan(m) {
  tampilkanGalatChat("");
  try {
    const resp = await fetch("/api/proses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        mode: "dekripsi", kunci: el("kunci").value,
        teks: m.cipherteks, metadata: m.metadata,
      }),
    });
    const data = await resp.json();
    if (!resp.ok) {
      tampilkanGalatChat(data.galat || "Gagal mendekripsi pesan.");
      return;
    }
    mulaiProses(data, () => {
      dibukaLokal.set(m.id, data.hasil);
      terangLokal.set(m.id, data.hasil);
      return muatPesan();
    });
  } catch (e) {
    tampilkanGalatChat("Gagal menghubungi server: " + e.message);
  }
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

(async () => {
  await muatMatriks();
  tampilkanIdle();
})();
muatPesan();
setInterval(muatPesan, 4000);
