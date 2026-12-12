/* Vektor uji port JavaScript (web/kripto.js) terhadap nilai acuan dari
 * securetext.py. Jalankan dari akar proyek:  node dok/uji_kripto_js.mjs */
import { createRequire } from "node:module";
import path from "node:path";

const require = createRequire(import.meta.url);
const K = require(path.resolve("web/kripto.js"));

let gagal = 0;
const samakan = (dapat, harap, label) => {
  const a = JSON.stringify(dapat), b = JSON.stringify(harap);
  if (a !== b) { gagal++; console.log(`  GAGAL ${label}: ${a} != ${b}`); }
  else console.log(`  ok   ${label}`);
};

const st = K.SecureText("KRIPTOGRAFI");
samakan(st.grid.join(""), "KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789", "matriks KRIPTOGRAFI");

const [baloon] = st.enkripsi("BALLOON");
samakan(baloon, "CFNVNPDX", "BALLOON -> CFNVNPDX");

const [ct, meta] = st.enkripsi("Halo, Dunia!");
samakan(ct, "SHNPFXJODS", "Halo, Dunia! cipherteks");
samakan(meta, { v: 1, sisip: [9], buang: [[4, ","], [5, " "], [11, "!"]],
  kecil: [1, 2, 3, 5, 6, 7, 8] }, "Halo, Dunia! metadata");
samakan(st.dekripsi(ct, meta), "Halo, Dunia!", "round-trip Halo, Dunia!");

samakan(K.kerangka("SHNPFXJODS", meta), "Xxxx, Xxxxx!", "kerangka Halo, Dunia!");
const [ctH, metaH] = st.enkripsi("HELLO");
samakan(K.kerangka(ctH, metaH), "XXXXX", "kerangka tanpa buang/kecil");

for (const s of ["XEROX ZOO QUEUE 2026", "AAAA", "z9z9", "abc123", "BALLOON"]) {
  const [c, m] = st.enkripsi(s);
  samakan(st.dekripsi(c, m), s, `round-trip ${JSON.stringify(s)}`);
}

const j = K.buatJejak("enkripsi", "KRIPTOGRAFI", "Halo, Dunia!");
samakan(j.hasil, "SHNPFXJODS", "jejak enkripsi hasil");
samakan(j.matriks.join(""), "KRIPTOGAFBCDEHJLMNQSUVWXYZ0123456789", "jejak matriks");
const j2 = K.buatJejak("dekripsi", "KRIPTOGRAFI", "SHNPFXJODS", meta);
samakan(j2.hasil, "Halo, Dunia!", "jejak dekripsi hasil");

console.log(gagal ? `\n${gagal} UJI GAGAL` : `\nSEMUA UJI JS LULUS (${j.langkah.length} langkah jejak)`);
process.exit(gagal ? 1 : 0);
