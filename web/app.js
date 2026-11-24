/* =========================================================================
   PLAYCHAIN — Mesin animasi
   -------------------------------------------------------------------------
   Prinsip: JavaScript TIDAK menghitung apa pun. Seluruh isi frame (offset,
   huruf q, huruf c, posisi sel, aturan yang dipakai) dihitung oleh Python
   lewat jejak.py. Berkas ini hanya memutar ulang frame tersebut.
   ========================================================================= */

(() => {
  "use strict";

  // ------------------------------------------------------------------ state
  const S = {
    mode: "enkripsi",
    jejak: null,
    frame: 0,
    main: false,
    timer: null,
    kecepatan: 1,
  };

  const DURASI_DASAR = 900; // milidetik per langkah pada 1x

  // ------------------------------------------------------------------ elemen
  const $ = (id) => document.getElementById(id);

  const el = {
    kunci: $("kunci"),
    teks: $("teks"),
    labelTeks: $("labelTeks"),
    btnMulai: $("btnMulai"),
    pesanGalat: $("pesanGalat"),
    sakelar: Array.from(document.querySelectorAll(".sakelar-tombol")),

    kartuInfo: $("kartuInfo"),
    kartuTabel: $("kartuTabel"),
    infoKunci: $("infoKunci"),
    infoIv: $("infoIv"),
    infoBigram: $("infoBigram"),
    tabelIsi: $("tabelIsi"),

    lencana: $("lencana"),
    penghitung: $("penghitung"),
    grid: $("grid"),
    gridSisi: $("gridSisi"),
    overlay: $("overlay"),

    judulLangkah: $("judulLangkah"),
    deskripsi: $("deskripsi"),
    rumus: $("rumus"),
    strip: $("strip"),

    pitaLabel: $("pitaLabel"),
    pita: $("pita"),

    btnAwal: $("btnAwal"),
    btnMundur: $("btnMundur"),
    btnMain: $("btnMain"),
    btnMaju: $("btnMaju"),
    btnAkhir: $("btnAkhir"),
    kecepatan: $("kecepatan"),
    kemajuanIsi: $("kemajuanIsi"),
  };

  // ======================================================================
  //  PEMBANGUN GRID
  // ======================================================================

  function bangunGridKosong() {
    el.grid.innerHTML = "";
    el.gridSisi.innerHTML = "";
    for (let r = 0; r < 5; r++) {
      const s = document.createElement("span");
      s.textContent = String(r);
      el.gridSisi.appendChild(s);
    }
    for (let i = 0; i < 25; i++) {
      const sel = document.createElement("div");
      sel.className = "sel";
      sel.dataset.idx = String(i);
      sel.textContent = "";
      el.grid.appendChild(sel);
    }
  }

  function selKe(i) {
    return el.grid.children[i] || null;
  }

  // ======================================================================
  //  UTILITAS TAMPILAN
  // ======================================================================

  function bersihkanGrid() {
    for (const sel of el.grid.children) {
      sel.textContent = "";
      sel.className = "sel";
    }
    el.overlay.innerHTML = "";
  }

  function tandaiSel(idx, kelas, teks, denyut) {
    const sel = selKe(idx);
    if (!sel) return;
    if (kelas) sel.classList.add(kelas);
    if (teks != null) sel.textContent = teks;
    if (denyut) {
      sel.classList.remove("denyut");
      void sel.offsetWidth; // paksa reflow agar animasi dapat diulang
      sel.classList.add("denyut");
    }
  }

  // Gambar keliling persegi panjang untuk aturan 3 (tukar sudut).
  function gambarGaris(f) {
    el.overlay.innerHTML = "";
    if (!f.pos_q1 || !f.pos_q2 || !f.pos_c1 || !f.pos_c2) return;

    const kotakWadah = el.overlay.getBoundingClientRect();
    if (!kotakWadah.width) return;

    // Ambil titik tengah sel yang sebenarnya, agar jarak antar sel ikut
    // diperhitungkan dan garis tidak meleset.
    const titik = (pos) => {
      const [r, c] = pos;
      const sel = selKe(r * 5 + c);
      if (!sel) return null;
      const k = sel.getBoundingClientRect();
      return [
        k.left - kotakWadah.left + k.width / 2,
        k.top - kotakWadah.top + k.height / 2,
      ];
    };

    // Susun mengelilingi persegi panjang: q1 -> c1 -> q2 -> c2 -> q1.
    // q1 dan q2 adalah dua sudut yang diketahui (huruf hasil geseran),
    // c1 dan c2 adalah dua sudut hasil tukar.
    const urutan = [f.pos_q1, f.pos_c1, f.pos_q2, f.pos_c2];

    const ns = "http://www.w3.org/2000/svg";
    for (let i = 0; i < urutan.length; i++) {
      const a = titik(urutan[i]);
      const b = titik(urutan[(i + 1) % urutan.length]);
      if (!a || !b) continue;
      const l = document.createElementNS(ns, "line");
      l.setAttribute("x1", a[0]);
      l.setAttribute("y1", a[1]);
      l.setAttribute("x2", b[0]);
      l.setAttribute("y2", b[1]);
      el.overlay.appendChild(l);
      requestAnimationFrame(() => l.classList.add("tampil"));
    }
  }

  // ======================================================================
  //  STRIP HURUF (seluruh bigram, bigram aktif disorot)
  // ======================================================================

  function bangunStrip(bigram, aktifIdx, selesaiSampai) {
    el.strip.innerHTML = "";
    bigram.forEach((bg, i) => {
      const wadah = document.createElement("div");
      wadah.className = "strip-bigram";
      if (aktifIdx != null && i === aktifIdx) wadah.classList.add("aktif");
      else if (i < selesaiSampai) wadah.classList.add("selesai");
      else wadah.classList.add("menunggu");

      for (const ch of bg) {
        const s = document.createElement("span");
        s.textContent = ch;
        wadah.appendChild(s);
      }
      el.strip.appendChild(wadah);
    });
  }

  // ======================================================================
  //  PITA HASIL
  // ======================================================================

  function perbaruiPita(hasilSejauh, bigramAktifIdx, fase) {
    el.pita.innerHTML = "";
    if (!hasilSejauh) {
      const s = document.createElement("span");
      s.className = "redup";
      s.textContent = "Belum ada hasil";
      el.pita.appendChild(s);
      return;
    }
    const daftar = hasilSejauh.split(" ").filter(Boolean);
    const tandaiBaru = fase === "update" || fase === "selesai";
    daftar.forEach((bg, i) => {
      const s = document.createElement("span");
      s.className = "pita-bigram";
      if (tandaiBaru && i === daftar.length - 1) {
        s.classList.add("baru");
      }
      s.textContent = bg;
      el.pita.appendChild(s);
    });
  }

  // ======================================================================
  //  RENDER SATU FRAME
  // ======================================================================

  function render(f) {
    // --- judul & penjelasan -------------------------------------------
    el.judulLangkah.textContent = f.judul || "";
    el.deskripsi.textContent = f.penjelasan || "";
    el.rumus.textContent = f.rumus || "";

    // --- lencana fase --------------------------------------------------
    el.lencana.textContent = labelFase(f.fase);
    el.lencana.classList.toggle("aktif", f.fase !== "selesai");

    // --- grid: gambar ulang dari keadaan frame -------------------------
    bersihkanGrid();
    const grid = S.jejak.grid;

    // Tampilkan seluruh huruf grid hanya setelah tahap grid tercapai.
    const sudahGrid = ["grid", "iv", "offset", "geser", "aturan", "update", "selesai"]
      .includes(f.fase);
    if (sudahGrid) {
      for (let i = 0; i < 25; i++) {
        const sel = selKe(i);
        if (sel) sel.textContent = grid[i];
      }
    }

    // Sorot baris atau kolom untuk aturan 1 / 2
    if (f.aturan === "baris" && f.baris != null) {
      for (let c = 0; c < 5; c++) {
        selKe(f.baris * 5 + c)?.classList.add("sorot-baris");
      }
    } else if (f.aturan === "kolom" && f.kolom != null) {
      for (let r = 0; r < 5; r++) {
        selKe(r * 5 + f.kolom)?.classList.add("sorot-kolom");
      }
    }

    // Sorot sel q (hasil geseran) dan c (hasil aturan Playfair)
    const posQ = [];
    if (f.pos_q1) posQ.push(f.pos_q1);
    if (f.pos_q2) posQ.push(f.pos_q2);
    const posC = [];
    if (f.pos_c1) posC.push(f.pos_c1);
    if (f.pos_c2) posC.push(f.pos_c2);

    for (const [r, c] of posQ) tandaiSel(r * 5 + c, "q", null, false);
    for (const [r, c] of posC) tandaiSel(r * 5 + c, "c", null, true);

    // Garis hanya relevan untuk aturan 3
    if (f.aturan === "persegi") gambarGaris(f);

    // --- strip huruf ---------------------------------------------------
    const aktifIdx = f.bigram_index;
    const selesaiSampai =
      f.fase === "selesai"
        ? S.jejak.jumlah_bigram
        : (aktifIdx == null ? 0 : aktifIdx);
    bangunStrip(S.jejak.bigram, aktifIdx, selesaiSampai);

    // --- pita hasil ----------------------------------------------------
    perbaruiPita(f.hasil_sejauh, aktifIdx, f.fase);

    // --- tabel ringkasan ----------------------------------------------
    tandaiBarisTabel(aktifIdx, f.fase);

    // --- penghitung & kemajuan ----------------------------------------
    const total = S.jejak.frames.length;
    el.penghitung.textContent = `${S.frame + 1} / ${total}`;
    el.kemajuanIsi.style.width = `${((S.frame + 1) / total) * 100}%`;

    perbaruiKendali();
  }

  function labelFase(fase) {
    return {
      normalisasi: "Normalisasi",
      bigram: "Penyiapan bigram",
      grid: "Bujursangkar",
      iv: "Nilai awal",
      offset: "Ambil offset",
      geser: "Pergeseran",
      aturan: "Aturan Playfair",
      update: "Perbarui state",
      selesai: "Selesai",
    }[fase] || fase;
  }

  function tandaiBarisTabel(aktifIdx, fase) {
    const baris = el.tabelIsi.querySelectorAll("tr");
    const selesaiSemua = fase === "selesai";

    baris.forEach((tr, i) => {
      const sedang = !selesaiSemua && aktifIdx != null && i === aktifIdx;
      const sudahSelesai =
        selesaiSemua ||
        (aktifIdx != null && i < aktifIdx) ||
        (sedang && fase === "update");

      tr.classList.toggle("baris-aktif", sedang);

      const selHasil = tr.querySelector("td.hasil");
      if (selHasil) {
        const isi = S.jejak.ringkasan[i]?.hasil;
        selHasil.textContent = sudahSelesai && isi ? isi : "····";
      }
    });

    // Gulirkan baris aktif hanya bila benar-benar di luar pandangan.
    const aktif = el.tabelIsi.querySelector("tr.baris-aktif");
    if (aktif) {
      const kotak = aktif.closest(".tabel-bungkus");
      if (kotak) {
        const atas = aktif.offsetTop - kotak.offsetTop;
        const bawah = atas + aktif.offsetHeight;
        if (atas < kotak.scrollTop) {
          kotak.scrollTop = atas;
        } else if (bawah > kotak.scrollTop + kotak.clientHeight) {
          kotak.scrollTop = bawah - kotak.clientHeight;
        }
      }
    } else if (selesaiSemua) {
      // Saat selesai, tampilkan dari baris pertama.
      const kotak = el.tabelIsi.closest(".tabel-bungkus");
      if (kotak) kotak.scrollTop = 0;
    }
  }

  function resetPanggung() {
    jeda();
    S.jejak = null;
    S.frame = 0;
    bersihkanGrid();
    el.kartuInfo.hidden = true;
    el.kartuTabel.hidden = true;
    el.tabelIsi.innerHTML = "";
    el.lencana.textContent = "Siap";
    el.lencana.classList.remove("aktif");
    el.penghitung.textContent = "0 / 0";
    el.judulLangkah.textContent = "Masukkan teks lalu mulai animasi";
    el.deskripsi.textContent =
      "Setiap langkah akan dijelaskan di sini: cara offset diambil dari " +
      "ciphertext sebelumnya, pergeseran huruf, dan aturan Playfair yang dipakai.";
    el.rumus.textContent = "";
    el.strip.innerHTML = "";
    perbaruiPita("", null, null);
    el.kemajuanIsi.style.width = "0%";
    el.pesanGalat.hidden = true;
    perbaruiKendali();
  }

  // ======================================================================
  //  KENDALI
  // ======================================================================

  function perbaruiKendali() {
    const ada = !!S.jejak;
    const total = ada ? S.jejak.frames.length : 0;
    const diAwal = S.frame <= 0;
    const diAkhir = !ada || S.frame >= total - 1;

    el.btnAwal.disabled = !ada || diAwal;
    el.btnMundur.disabled = !ada || diAwal;
    el.btnMaju.disabled = !ada || diAkhir;
    el.btnAkhir.disabled = !ada || diAkhir;
    el.btnMain.disabled = !ada;
    // Tampilkan "putar ulang" bila sudah di frame terakhir dan tidak sedang main.
    el.btnMain.textContent = S.main ? "❚❚" : (diAkhir && ada ? "↻" : "▶");
  }

  function keFrame(i) {
    if (!S.jejak) return;
    const total = S.jejak.frames.length;
    S.frame = Math.max(0, Math.min(total - 1, i));
    render(S.jejak.frames[S.frame]);
  }

  function maju() {
    if (!S.jejak) return;
    if (S.frame >= S.jejak.frames.length - 1) {
      jeda();
      return;
    }
    keFrame(S.frame + 1);
  }

  function mundur() {
    if (!S.jejak) return;
    jeda();
    keFrame(S.frame - 1);
  }

  function mainkan() {
    if (!S.jejak) return;
    if (S.main) { jeda(); return; }
    if (S.frame >= S.jejak.frames.length - 1) keFrame(0);
    S.main = true;
    perbaruiKendali();
    jadwalkan();
  }

  function jadwalkan() {
    clearTimeout(S.timer);
    if (!S.main) return;
    S.timer = setTimeout(() => {
      if (!S.main) return;
      if (S.frame >= S.jejak.frames.length - 1) {
        jeda();
        return;
      }
      keFrame(S.frame + 1);
      // Hentikan pemutaran tepat setelah frame terakhir tampil.
      if (S.frame >= S.jejak.frames.length - 1) {
        jeda();
        return;
      }
      jadwalkan();
    }, DURASI_DASAR / S.kecepatan);
  }

  function jeda() {
    S.main = false;
    clearTimeout(S.timer);
    perbaruiKendali();
  }

  // ======================================================================
  //  PANGGIL SERVER
  // ======================================================================

  async function mulai() {
    jeda();
    el.pesanGalat.hidden = true;
    el.btnMulai.disabled = true;
    el.btnMulai.textContent = "Menghitung…";

    // Berkas dibuka langsung (file://) -> tidak ada server yang menjawab.
    if (location.protocol === "file:") {
      el.pesanGalat.innerHTML =
        "<strong>Halaman ini dibuka sebagai berkas, bukan lewat server.</strong><br>" +
        "Animasi butuh server Python untuk menghitung langkahnya.<br><br>" +
        "1. Buka terminal di folder <code>Tugas Besar</code><br>" +
        "2. Jalankan <code>python server.py</code><br>" +
        "3. Buka <code>http://127.0.0.1:8000</code> di peramban";
      el.pesanGalat.hidden = false;
      el.btnMulai.disabled = false;
      el.btnMulai.textContent = "Mulai animasi";
      return;
    }

    try {
      const res = await fetch("/api/jejak", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          teks: el.teks.value,
          kunci: el.kunci.value,
          mode: S.mode,
        }),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.galat || "Terjadi kesalahan.");

      S.jejak = data;
      S.frame = 0;

      // Isi panel info
      el.kartuInfo.hidden = false;
      el.kartuTabel.hidden = false;
      el.infoKunci.textContent = data.kunci_bersih || "—";
      el.infoIv.textContent = `(${data.iv[0]}, ${data.iv[1]})`;
      el.infoBigram.textContent = `${data.jumlah_bigram} bigram`;
      isiTabel(data.ringkasan);

      el.pitaLabel.textContent =
        S.mode === "enkripsi" ? "Ciphertext" : "Plaintext";
      $("stripLabel").textContent =
        S.mode === "enkripsi" ? "Bigram plainteks" : "Bigram cipherteks";

      render(data.frames[0]);

      // Langsung putar animasi agar pengguna tidak perlu klik dua kali.
      S.main = true;
      perbaruiKendali();
      jadwalkan();
    } catch (e) {
      // "Failed to fetch" hampir selalu berarti server tidak berjalan.
      const pesan = /fetch|network/i.test(e.message)
        ? "Tidak dapat menghubungi server. Pastikan <code>python server.py</code> " +
          "masih berjalan, lalu muat ulang halaman ini."
        : e.message;
      el.pesanGalat.innerHTML = pesan;
      el.pesanGalat.hidden = false;
    } finally {
      el.btnMulai.disabled = false;
      el.btnMulai.textContent = "Mulai animasi";
    }
  }

  function isiTabel(ringkasan) {
    el.tabelIsi.innerHTML = "";
    ringkasan.forEach((r, i) => {
      const tr = document.createElement("tr");
      tr.innerHTML =
        `<td>${i + 1}</td>` +
        `<td>${r.bigram}</td>` +
        `<td>${r.offset[0]}, ${r.offset[1]}</td>` +
        `<td class="hasil">····</td>`;
      el.tabelIsi.appendChild(tr);
    });
  }

  // ======================================================================
  //  PERISTIWA
  // ======================================================================

  el.sakelar.forEach((b) => {
    b.addEventListener("click", () => {
      if (b.classList.contains("aktif")) return;

      el.sakelar.forEach((x) => {
        x.classList.remove("aktif");
        x.setAttribute("aria-selected", "false");
      });
      b.classList.add("aktif");
      b.setAttribute("aria-selected", "true");

      S.mode = b.dataset.mode;
      el.labelTeks.textContent =
        S.mode === "enkripsi" ? "Plaintext" : "Ciphertext";

      // Ganti isi kotak teks agar langsung bisa dicoba, lalu bersihkan
      // panggung supaya tidak menampilkan sisa animasi mode sebelumnya.
      if (S.mode === "enkripsi") {
        el.teks.value = "temui ibu nanti malam";
      } else if (S.jejak) {
        el.teks.value = S.jejak.hasil;
      } else {
        el.teks.value = "AROAXYKXFCQFDRUQNTXR";
      }
      resetPanggung();
    });
  });

  el.btnMulai.addEventListener("click", mulai);
  el.btnMain.addEventListener("click", mainkan);
  el.btnMaju.addEventListener("click", () => { jeda(); maju(); });
  el.btnMundur.addEventListener("click", mundur);
  el.btnAwal.addEventListener("click", () => { jeda(); keFrame(0); });
  el.btnAkhir.addEventListener("click", () => {
    jeda();
    keFrame(S.jejak.frames.length - 1);
  });

  el.kecepatan.addEventListener("change", () => {
    S.kecepatan = parseFloat(el.kecepatan.value) || 1;
    if (S.main) jadwalkan();
  });

  // Pintasan papan tombol
  document.addEventListener("keydown", (e) => {
    const t = e.target;
    if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA")) return;

    if (e.key === " ") { e.preventDefault(); mainkan(); }
    else if (e.key === "ArrowRight") { e.preventDefault(); jeda(); maju(); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); mundur(); }
    else if (e.key === "Home") { e.preventDefault(); jeda(); keFrame(0); }
    else if (e.key === "End") {
      e.preventDefault();
      jeda();
      if (S.jejak) keFrame(S.jejak.frames.length - 1);
    }
  });

  // Contoh siap pakai
  document.querySelectorAll("[data-contoh]").forEach((b) => {
    b.addEventListener("click", () => {
      const jenis = b.dataset.contoh;
      if (jenis === "materi") {
        el.kunci.value = "JALAN GANESHA SEPULUH";
        el.teks.value = "temui ibu nanti malam";
      } else if (jenis === "ulang") {
        el.kunci.value = "JALAN GANESHA SEPULUH";
        el.teks.value = "kriptografi kriptografi kriptografi";
      } else if (jenis === "j") {
        el.kunci.value = "JALAN GANESHA SEPULUH";
        el.teks.value = "jajan di jalan jumat";
      }
      el.pesanGalat.hidden = true;
    });
  });

  // ======================================================================
  //  PANEL UJI KELEMAHAN
  // ======================================================================

  const ujiSimetri = $("ujiSimetri");
  const ujiUlang = $("ujiUlang");
  const hasilSimetri = $("hasilSimetri");
  const hasilUlang = $("hasilUlang");

  function barisHasil(nama, nilai, kelas) {
    const k = kelas ? ` ${kelas}` : "";
    return `<div class="baris"><span class="nama">${nama}</span>` +
           `<span class="nilai${k}">${nilai}</span></div>`;
  }

  async function kirimUji(jalur, badan) {
    const res = await fetch(jalur, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(badan),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.galat || "Terjadi kesalahan.");
    return data;
  }

  $("btnUjiSimetri").addEventListener("click", async () => {
    const tombol = $("btnUjiSimetri");
    tombol.disabled = true;
    try {
      const d = await kirimUji("/api/uji-simetri", {
        bigram: ujiSimetri.value,
        kunci: el.kunci.value,
      });

      const ab = d.bigram;
      const ba = d.kebalikan;
      let html = "";
      html += barisHasil(
        `Playfair ${ab}`,
        `→ ${d.standar.ab}`,
        "buruk");
      html += barisHasil(
        `Playfair ${ba}`,
        `→ ${d.standar.ba}`,
        "buruk");
      html += barisHasil(
        "Simetris?",
        d.standar.simetris ? "YA — bocor" : "tidak",
        d.standar.simetris ? "buruk" : "baik");

      html += `<div style="height:8px"></div>`;
      html += barisHasil(`PlayChain ${ab}`, `→ ${d.chain.ab}`, "baik");
      html += barisHasil(`PlayChain ${ba}`, `→ ${d.chain.ba}`, "baik");
      html += barisHasil(
        "Simetris?",
        d.chain.simetris ? "ya" : "TIDAK — aman",
        d.chain.simetris ? "buruk" : "baik");

      html += `<div class="simpul">`;
      if (d.standar.simetris && !d.chain.simetris) {
        html += `Playfair standar selalu membalik: ${ab} → ${d.standar.ab}, ` +
                `maka ${ba} → ${d.standar.ba}. Pola ini bisa dipakai ` +
                `kriptanalis. Pada PlayChain sifat itu hilang karena o1 ≠ o2.`;
      } else {
        html += `Pada PlayChain, ${ab} dan ${ba} tidak saling mencerminkan.`;
      }
      html += `</div>`;

      hasilSimetri.innerHTML = html;
      hasilSimetri.hidden = false;
    } catch (e) {
      hasilSimetri.innerHTML = `<span style="color:var(--merah)">${e.message}</span>`;
      hasilSimetri.hidden = false;
    } finally {
      tombol.disabled = false;
    }
  });

  $("btnUjiUlang").addEventListener("click", async () => {
    const tombol = $("btnUjiUlang");
    tombol.disabled = true;
    try {
      const d = await kirimUji("/api/uji-ulang", {
        teks: ujiUlang.value,
        kunci: el.kunci.value,
      });

      if (!d.ada_pengulangan) {
        hasilUlang.innerHTML =
          `<span style="color:var(--teks-samar)">Tidak ada bigram plainteks ` +
          `yang berulang pada teks ini. Coba ulangi katanya, misalnya ` +
          `"kriptografi kriptografi".</span>`;
        hasilUlang.hidden = false;
        return;
      }

      let html = "";
      html += barisHasil("Bigram berulang", `${d.berulang.length} jenis`, "");
      html += `<div style="height:6px"></div>`;
      for (const r of d.berulang.slice(0, 6)) {
        const pos = r.posisi.map((x) => x + 1).join(", ");
        html += `<div class="uji-kasus">`;
        html += `<div class="uji-kasus-kepala">${r.bigram} ` +
                `<span class="uji-pos">bigram ke-${pos}</span></div>`;
        html += `<div class="uji-baris2"><span class="uji-tag buruk">std</span>` +
                `<span class="uji-kode">${r.standar_semua.join(" ")}</span></div>`;
        html += `<div class="uji-baris2"><span class="uji-tag baik">PlayChain</span>` +
                `<span class="uji-kode">${r.chain_semua.join(" ")}</span></div>`;
        html += `</div>`;
      }
      html += `<div class="simpul">`;
      html += `Pada Playfair standar, bigram yang sama selalu menghasilkan ` +
              `ciphertext yang sama, sehingga pola pengulangan terlihat. ` +
              `Pada PlayChain hasilnya berbeda karena offset terus berubah.`;
      html += `</div>`;

      hasilUlang.innerHTML = html;
      hasilUlang.hidden = false;
    } catch (e) {
      hasilUlang.innerHTML = `<span style="color:var(--merah)">${e.message}</span>`;
      hasilUlang.hidden = false;
    } finally {
      tombol.disabled = false;
    }
  });

  // Gambar ulang garis bila jendela berubah ukuran.
  window.addEventListener("resize", () => {
    if (S.jejak) render(S.jejak.frames[S.frame]);
  });

  // ======================================================================
  //  AWAL
  // ======================================================================

  bangunGridKosong();
  perbaruiKendali();
})();
