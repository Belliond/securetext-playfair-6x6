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

function renderGrid(matriks, frame) {
  const posSorot = kumpulanSel(frame ? frame.pos_sel : []);
  const posHasil = kumpulanSel(frame ? frame.pos_hasil : []);
  const grid = el("grid");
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

function renderStrip(frame) {
  const wadah = el("pasangan");
  wadah.innerHTML = "";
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
    wadah.appendChild(div);
  });
}

function renderSorot(frame) {
  const wadah = el("sorot");
  wadah.innerHTML = "";
  if (!frame) return;
  if (frame.masukan && frame.hasil) {
    wadah.textContent =
      `${frame.masukan[0]}${frame.masukan[1]}  \u2192  ${frame.hasil[0]}${frame.hasil[1]}` +
      (frame.aturan ? `   (aturan ${frame.aturan})` : "");
  } else if (frame.result_text) {
    wadah.textContent = frame.result_text;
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
// Ruang chat
// ---------------------------------------------------------------------------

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

function renderPesan(daftar) {
  const wadah = el("chat-daftar");
  const tanda = daftar.map((m) => m.id).join(",");
  if (tanda === state.tandaChat && wadah.childElementCount) return;
  state.tandaChat = tanda;
  wadah.innerHTML = "";
  if (!daftar.length) {
    const p = document.createElement("p");
    p.className = "pesan-kosong";
    p.textContent = "Belum ada pesan. Kirim yang pertama.";
    wadah.appendChild(p);
    return;
  }

  daftar.forEach((m) => {
    const kotak = document.createElement("div");
    kotak.className = "pesan-kotak";

    const kepala = document.createElement("div");
    kepala.className = "pesan-kepala";
    kepala.textContent = `${m.pengirim} \u00b7 ${waktuSingkat(m.waktu)}`;

    const kode = document.createElement("code");
    kode.className = "pesan-kode";
    kode.textContent = m.cipherteks;

    const baris = document.createElement("div");
    baris.className = "pesan-isi";
    const kiri = document.createElement("div");
    kiri.appendChild(kepala);
    kiri.appendChild(kode);

    const tombol = document.createElement("button");
    tombol.className = "kecil";
    tombol.textContent = "Baca";
    tombol.addEventListener("click", () => bacaSatuPesan(m.id, kiri));

    baris.appendChild(kiri);
    baris.appendChild(tombol);
    kotak.appendChild(baris);
    wadah.appendChild(kotak);
  });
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
    renderPesan(data.pesan || []);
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

  el("chat-kirim").disabled = true;
  try {
    const resp = await fetch("/api/kirim", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pengirim: el("chat-nama").value,
        teks,
        kunci: el("chat-kunci").value,
      }),
    });
    const data = await resp.json();
    if (!resp.ok) {
      tampilkanGalatChat(data.galat || "Gagal mengirim pesan.");
      return;
    }
    el("chat-teks").value = "";
    await muatPesan();
  } catch (e) {
    tampilkanGalatChat("Gagal menghubungi server: " + e.message);
  } finally {
    el("chat-kirim").disabled = false;
  }
}

async function bacaSatuPesan(id, kiri) {
  const ada = kiri.querySelector(".pesan-terang");
  if (ada) ada.remove();

  try {
    const resp = await fetch("/api/baca", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id, kunci: el("chat-kunci").value }),
    });
    const data = await resp.json();

    const baris = document.createElement("span");
    if (!resp.ok) {
      baris.className = "pesan-kode";
      baris.textContent = "[" + (data.galat || "gagal dibaca") + "]";
    } else {
      baris.className = "pesan-terang";
      baris.textContent = data.teks;
    }
    kiri.appendChild(baris);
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

el("chat-kirim").addEventListener("click", kirimPesan);
el("chat-muat").addEventListener("click", muatPesan);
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
