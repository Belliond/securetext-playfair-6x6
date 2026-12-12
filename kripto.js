"use strict";
/* =============================================================================
 * PORT JAVASCRIPT DARI securetext.py + jejak.py
 * -----------------------------------------------------------------------------
 * Dipakai agar situs dapat berjalan mandiri TANPA backend Python (misalnya di
 * GitHub Pages). Rumusnya sengaja dibuat identik dengan modul Python; vektor
 * ujinya diperiksa oleh dok/uji_kripto_js.mjs.
 * ============================================================================= */
const Kripto = (() => {
  const SET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
  const UKURAN = 6;
  const FILLER = ["X", "Q", "Z"];
  const BATAS_KARAKTER = 400;

  // -- matriks ---------------------------------------------------------------
  function normalisasiKunci(kunci) {
    const hasil = [];
    for (const ch of String(kunci).toUpperCase()) {
      if (SET.includes(ch) && !hasil.includes(ch)) hasil.push(ch);
    }
    return hasil.join("");
  }

  function buatMatriks(kunci) {
    const urutan = [...normalisasiKunci(kunci)];
    for (const ch of SET) if (!urutan.includes(ch)) urutan.push(ch);
    const posisi = {};
    urutan.forEach((ch, i) => { posisi[ch] = [Math.floor(i / UKURAN), i % UKURAN]; });
    return { grid: urutan, posisi };
  }

  // -- normalisasi & pemulihan format ---------------------------------------
  function normalisasi(teks) {
    const hasil = [], buang = [], kecil = [];
    [...String(teks)].forEach((ch, i) => {
      const besar = ch.toUpperCase();
      if (SET.includes(besar)) {
        if (ch !== ch.toUpperCase()) kecil.push(hasil.length);
        hasil.push(besar);
      } else {
        buang.push([i, ch]);
      }
    });
    return { inti: hasil.join(""), buang, kecil };
  }

  function pulihkanFormat(inti, buang, kecil) {
    const total = inti.length + buang.length;
    const hasil = new Array(total).fill(null);
    for (const [pos, ch] of buang) hasil[pos] = ch;
    const kecilSet = new Set(kecil);
    let j = 0;
    for (let i = 0; i < total; i++) {
      if (hasil[i] === null) {
        let ch = inti[j];
        if (kecilSet.has(j)) ch = ch.toLowerCase();
        hasil[i] = ch;
        j++;
      }
    }
    return hasil.join("");
  }

  // -- filler dinamis & penyiapan pasangan ----------------------------------
  function pilihFiller(ch) {
    for (const f of FILLER) if (f !== ch) return f;
    return FILLER[0];
  }

  function siapkanPasangan(inti) {
    const hasil = [], sisip = [];
    let i = 0;
    const n = inti.length;
    while (i < n) {
      const a = inti[i];
      if (i + 1 < n) {
        const b = inti[i + 1];
        if (a === b) {
          hasil.push(a); sisip.push(hasil.length);
          hasil.push(pilihFiller(a)); i += 1;
        } else {
          hasil.push(a); hasil.push(b); i += 2;
        }
      } else {
        hasil.push(a); sisip.push(hasil.length);
        hasil.push(pilihFiller(a)); i += 1;
      }
    }
    return { pad: hasil.join(""), sisip };
  }

  function buangFiller(pad, sisip) {
    const set = new Set(sisip);
    return [...pad].filter((_, i) => !set.has(i)).join("");
  }

  // -- kelas SecureText ------------------------------------------------------
  function securetext(kunci) {
    if (!normalisasiKunci(kunci)) {
      throw new Error("kata kunci tidak boleh kosong dan harus memuat "
        + "setidaknya satu huruf atau angka");
    }
    const { grid, posisi } = buatMatriks(kunci);
    const at = (r, c) => grid[r * UKURAN + c];
    const geser = (k) => ((k % UKURAN) + UKURAN) % UKURAN;

    function bigram(a, b, arah) {
      const [ra, ca] = posisi[a], [rb, cb] = posisi[b];
      if (ra === rb) {
        const d = arah === "enkripsi" ? 1 : -1;
        return [at(ra, geser(ca + d)), at(rb, geser(cb + d))];
      }
      if (ca === cb) {
        const d = arah === "enkripsi" ? 1 : -1;
        return [at(geser(ra + d), ca), at(geser(rb + d), cb)];
      }
      return [at(ra, cb), at(rb, ca)];
    }

    function enkripsi(teks) {
      const { inti, buang, kecil } = normalisasi(teks);
      if (!inti) throw new Error("teks tidak boleh kosong dan harus memuat huruf atau angka");
      const { pad, sisip } = siapkanPasangan(inti);
      let out = "";
      for (let i = 0; i < pad.length; i += 2) {
        out += bigram(pad[i], pad[i + 1], "enkripsi").join("");
      }
      return [out, { v: 1, sisip, buang, kecil }];
    }

    function dekripsi(cipherteks, metadata) {
      const bersih = [...String(cipherteks).toUpperCase()]
        .filter((ch) => !/\s/.test(ch)).join("");
      if (!bersih) throw new Error("cipherteks tidak boleh kosong");
      if ([...bersih].some((ch) => !SET.includes(ch))) {
        throw new Error("cipherteks memuat karakter di luar huruf A-Z dan angka 0-9");
      }
      if (bersih.length % 2) {
        throw new Error(`panjang cipherteks harus genap, tetapi ${bersih.length} karakter`);
      }
      let out = "";
      for (let i = 0; i < bersih.length; i += 2) {
        out += bigram(bersih[i], bersih[i + 1], "dekripsi").join("");
      }
      const inti = buangFiller(out, metadata.sisip || []);
      return pulihkanFormat(inti, metadata.buang || [], metadata.kecil || []);
    }

    return { grid, posisi, bigram, enkripsi, dekripsi };
  }

  // -- jejak langkah (port jejak.py) ----------------------------------------
  function aturanPlayfair(st, a, b) {
    const [ra, ca] = st.posisi[a], [rb, cb] = st.posisi[b];
    if (ra === rb) return ["baris", [[ra, ca], [rb, cb]]];
    if (ca === cb) return ["kolom", [[ra, ca], [rb, cb]]];
    return ["persegi", [[ra, ca], [rb, cb], [ra, cb], [rb, ca]]];
  }

  function bingkai(fase, judul, penjelasan, extra) {
    return Object.assign({
      fase, judul, penjelasan,
      teks_inti: null, sorot_inti: [], pad: null, sorot_pad: [],
      pasangan: [], sorot_pasangan: [], aturan: null, masukan: null,
      hasil: null, pos_a: null, pos_b: null, pos_hasil: null,
      pos_sel: [], baris: null, kolom: null,
    }, extra || {});
  }

  function pisahPasangan(pad) {
    const out = [];
    for (let i = 0; i < pad.length; i += 2) out.push(pad.slice(i, i + 2));
    return out;
  }

  function teksAturan(aturan, a, b, arah) {
    if (aturan === "baris") {
      return arah === "enkripsi"
        ? `'${a}' dan '${b}' satu baris, tiap karakter digeser 1 sel ke kanan.`
        : `'${a}' dan '${b}' satu baris, tiap karakter digeser 1 sel ke kiri (kebalikan enkripsi).`;
    }
    if (aturan === "kolom") {
      return arah === "enkripsi"
        ? `'${a}' dan '${b}' satu kolom, tiap karakter digeser 1 sel ke bawah.`
        : `'${a}' dan '${b}' satu kolom, tiap karakter digeser 1 sel ke atas (kebalikan enkripsi).`;
    }
    return arah === "enkripsi"
      ? `'${a}' dan '${b}' beda baris dan kolom; sudut persegi panjangnya ditukar.`
      : `'${a}' dan '${b}' beda baris dan kolom; sudut persegi panjangnya ditukar (sama dengan enkripsi).`;
  }

  function buatJejak(mode, kunci, teks, metadata) {
    if (mode !== "enkripsi" && mode !== "dekripsi") {
      throw new Error("mode harus 'enkripsi' atau 'dekripsi'");
    }
    if (typeof teks !== "string" || !teks.trim()) throw new Error("teks tidak boleh kosong");
    const st = securetext(kunci);
    const langkah = [];

    langkah.push(bingkai("matriks", "Membentuk matriks 6 x 6",
      "Kata kunci disaring menjadi karakter unik (huruf besar, hanya A-Z "
      + "dan 0-9). Sisa karakter yang belum ada disambungkan pada akhirnya "
      + "secara berurutan, lalu diisikan ke matriks 6 x 6 baris per baris."));

    if (mode === "enkripsi") {
      const { inti, buang, kecil } = normalisasi(teks);
      if (!inti) throw new Error("teks tidak memuat huruf atau angka");
      if (inti.length > BATAS_KARAKTER) {
        throw new Error(`teks terlalu panjang untuk animasi (${inti.length} karakter). Maksimum ${BATAS_KARAKTER}.`);
      }
      const { pad, sisip } = siapkanPasangan(inti);
      const pasangan = pisahPasangan(pad);

      const catatan = [
        `Teks asli ${teks.length} karakter.`,
        `Karakter yang dibuang: ${buang.length} (spasi, tanda baca, atau simbol).`,
      ];
      if (kecil.length) catatan.push(`Posisi yang aslinya huruf kecil dicatat: ${kecil.length}.`);
      catatan.push(`Teks inti: ${inti}`);
      langkah.push(bingkai("normalisasi", "Normalisasi teks", catatan.join(" "),
        { teks_inti: inti, pad: inti }));

      const ket = sisip.length
        ? `Ditemukan ${sisip.length} posisi yang perlu disisipi huruf pengisi `
          + "(X/Q/Z) karena pasangan kembar atau jumlah karakter ganjil."
        : "Tidak ada pasangan kembar dan jumlah karakter genap.";
      langkah.push(bingkai("pasangan", "Menyiapkan pasangan dan huruf pengisi", ket,
        { teks_inti: inti, pad, sisip, pasangan, sorot_pad: [...sisip] }));

      const setSisip = new Set(sisip);
      pasangan.forEach((dua, i) => {
        const mulai = i * 2;
        const ada = [mulai, mulai + 1].filter((p) => setSisip.has(p));
        const rinci = ada.length
          ? `Karakter ke-${mulai + 1} dan ke-${mulai + 2} digabung menjadi `
            + `'${dua}'. Salah satunya huruf pengisi, jadi bukan bagian asli teks.`
          : `Karakter ke-${mulai + 1} dan ke-${mulai + 2} teks inti digabung `
            + `menjadi pasangan '${dua}'.`;
        langkah.push(bingkai("pisah", `Memisahkan ${i + 1}/${pasangan.length}: ${dua}`, rinci,
          { teks_inti: inti, pad, pasangan: pasangan.slice(0, i + 1),
            sorot_pasangan: [i], sorot_pad: ada }));
      });

      const hasilBagian = [];
      pasangan.forEach(([a, b], i) => {
        const [ra, ca] = st.posisi[a], [rb, cb] = st.posisi[b];
        langkah.push(bingkai("cari",
          `Pasangan ${i + 1}/${pasangan.length}: mencari ${a}${b} di tabel`,
          `'${a}' ada di baris ${ra + 1}, kolom ${ca + 1}. `
          + `'${b}' ada di baris ${rb + 1}, kolom ${cb + 1}.`,
          { teks_inti: inti, pad, pasangan, sorot_pasangan: [i], masukan: [a, b],
            pos_a: [ra, ca], pos_b: [rb, cb], pos_sel: [[ra, ca], [rb, cb]],
            result_text: `${a} \u2192 baris ${ra + 1} kolom ${ca + 1}`
              + `    ${b} \u2192 baris ${rb + 1} kolom ${cb + 1}` }));

        const hasilAturan = aturanPlayfair(st, a, b);
        const aturan = hasilAturan[0];
        const [c1, c2] = st.bigram(a, b, "enkripsi");
        langkah.push(bingkai("aturan",
          `Pasangan ${i + 1}/${pasangan.length}: ${a}${b} \u2192 ${c1}${c2}`,
          teksAturan(aturan, a, b, "enkripsi"),
          { teks_inti: inti, pad, pasangan, sorot_pasangan: [i], aturan,
            masukan: [a, b], hasil: [c1, c2], pos_a: [ra, ca], pos_b: [rb, cb],
            pos_hasil: [st.posisi[c1], st.posisi[c2]], pos_sel: hasilAturan[1],
            result_text: `${a}${b} \u2192 ${c1}${c2}   (aturan ${aturan})` }));
        hasilBagian.push(c1 + c2);
      });

      const ct = hasilBagian.join("");
      langkah.push(bingkai("selesai", "Cipherteks selesai",
        `Seluruh ${pasangan.length} pasangan selesai dienkripsi. Metadata `
        + "mencatat posisi filler dan info format asli agar plainteks dapat "
        + "dipulihkan persis.",
        { teks_inti: inti, pad, pasangan, hasil: ct }));

      const meta = { v: 1, sisip, buang, kecil };
      const acuan = st.enkripsi(teks)[0];
      if (ct !== acuan) throw new Error(`Jejak tidak konsisten: ${ct} vs ${acuan}`);
      return { mode, kunci, teks_asli: teks, matriks: [...st.grid], teks_inti: inti,
        buang, kecil, pad, sisip, pasangan, metadata: meta, hasil: ct, langkah };
    }

    // ===================== DEKRIPSI =====================
    if (metadata === null || metadata === undefined) {
      throw new Error("dekripsi membutuhkan metadata");
    }
    const bersih = [...String(teks).toUpperCase()]
      .filter((ch) => !/\s/.test(ch)).join("");
    if (!bersih) throw new Error("cipherteks tidak boleh kosong");
    if ([...bersih].some((ch) => !SET.includes(ch))) {
      throw new Error("cipherteks memuat karakter yang tidak didukung");
    }
    if (bersih.length % 2) {
      throw new Error(`panjang cipherteks harus genap, tetapi ${bersih.length} karakter`);
    }
    if (bersih.length > BATAS_KARAKTER) throw new Error("cipherteks terlalu panjang untuk animasi");
    const pasangan = pisahPasangan(bersih);

    langkah.push(bingkai("normalisasi", "Membersihkan cipherteks",
      "Spasi pada cipherteks diabaikan, huruf dijadikan kapital. Cipherteks "
      + "harus memuat karakter A-Z / 0-9 dengan jumlah genap.",
      { teks_inti: bersih, pad: bersih }));
    langkah.push(bingkai("pasangan", "Memecah cipherteks menjadi pasangan",
      `${bersih.length} karakter cipherteks dipecah menjadi ${pasangan.length} pasangan.`,
      { teks_inti: bersih, pad: bersih, pasangan }));

    pasangan.forEach((dua, i) => {
      const mulai = i * 2;
      langkah.push(bingkai("pisah", `Memisahkan ${i + 1}/${pasangan.length}: ${dua}`,
        `Karakter ke-${mulai + 1} dan ke-${mulai + 2} cipherteks digabung `
        + `menjadi pasangan '${dua}'.`,
        { teks_inti: bersih, pad: bersih, pasangan: pasangan.slice(0, i + 1),
          sorot_pasangan: [i] }));
    });

    const hasilBagian = [];
    pasangan.forEach(([a, b], i) => {
      const [ra, ca] = st.posisi[a], [rb, cb] = st.posisi[b];
      langkah.push(bingkai("cari",
        `Pasangan ${i + 1}/${pasangan.length}: mencari ${a}${b} di tabel`,
        `'${a}' ada di baris ${ra + 1}, kolom ${ca + 1}. `
        + `'${b}' ada di baris ${rb + 1}, kolom ${cb + 1}.`,
        { teks_inti: bersih, pad: bersih, pasangan, sorot_pasangan: [i], masukan: [a, b],
          pos_a: [ra, ca], pos_b: [rb, cb], pos_sel: [[ra, ca], [rb, cb]],
          result_text: `${a} \u2192 baris ${ra + 1} kolom ${ca + 1}`
            + `    ${b} \u2192 baris ${rb + 1} kolom ${cb + 1}` }));

      const hasilAturan = aturanPlayfair(st, a, b);
      const aturan = hasilAturan[0];
      const [p1, p2] = st.bigram(a, b, "dekripsi");
      langkah.push(bingkai("aturan",
        `Pasangan ${i + 1}/${pasangan.length}: ${a}${b} \u2192 ${p1}${p2}`,
        teksAturan(aturan, a, b, "dekripsi"),
        { teks_inti: bersih, pad: bersih, pasangan, sorot_pasangan: [i], aturan,
          masukan: [a, b], hasil: [p1, p2], pos_a: [ra, ca], pos_b: [rb, cb],
          pos_hasil: [st.posisi[p1], st.posisi[p2]], pos_sel: hasilAturan[1],
          result_text: `${a}${b} \u2192 ${p1}${p2}   (aturan ${aturan})` }));
      hasilBagian.push(p1 + p2);
    });

    const pad = hasilBagian.join("");
    const sisip = metadata.sisip || [];
    const inti = buangFiller(pad, sisip);
    langkah.push(bingkai("filler", "Membuang filler",
      `Karakter pada posisi ${sisip.length ? sisip.join(", ") : "\u2014"} dibuang `
      + "karena itu filler buatan, bukan bagian dari plainteks.",
      { teks_inti: inti, pad, pasangan, sorot_pad: [...sisip] }));

    const plaintext = pulihkanFormat(inti, metadata.buang || [], metadata.kecil || []);
    langkah.push(bingkai("selesai", "Plainteks selesai",
      "Format asli dipulihkan memakai metadata: spasi dan tanda baca "
      + "dikembalikan ke posisinya, huruf kecil dikembalikan.",
      { teks_inti: inti, pad, pasangan, hasil: plaintext }));

    const acuan = st.dekripsi(teks, metadata);
    if (plaintext !== acuan) throw new Error(`Jejak tidak konsisten: ${plaintext} vs ${acuan}`);
    return { mode, kunci, teks_asli: teks, matriks: [...st.grid], teks_inti: bersih,
      buang: metadata.buang || [], kecil: metadata.kecil || [], pad, sisip, pasangan,
      metadata, hasil: plaintext, langkah };
  }

  function kerangka(cipherteks, metadata) {
    const buang = new Map((metadata.buang || []).map(([p, c]) => [p, c]));
    const kecil = new Set(metadata.kecil || []);
    const intiLen = cipherteks.length - (metadata.sisip || []).length;
    const total = intiLen + buang.size;
    let out = "", core = 0;
    for (let i = 0; i < total; i++) {
      if (buang.has(i)) out += buang.get(i);
      else { out += kecil.has(core) ? "x" : "X"; core++; }
    }
    return out;
  }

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

  return {
    SET, UKURAN, FILLER, SecureText: securetext,
    normalisasi, buatMatriks, pulihkanFormat, buatJejak, kerangka, usikMetadata,
    metadataKosong: { v: 1, sisip: [], buang: [], kecil: [] },
  };
})();

if (typeof module !== "undefined" && module.exports) module.exports = Kripto;
