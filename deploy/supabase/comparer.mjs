// Compare deux sauvegardes par l'API (dossiers _bilan.json) : nombre de lignes par table.
// Usage : node comparer.mjs /sauv/api-... /sauv/nouvelle-...
import { readFileSync } from "node:fs";
const [a, b] = process.argv.slice(2);
const lire = (d) => JSON.parse(readFileSync(`${d}/_bilan.json`, "utf8"));
const A = lire(a), B = lire(b);
const noms = [...new Set([...Object.keys(A), ...Object.keys(B)])].sort();
let ecarts = 0;
for (const t of noms) {
  const x = A[t], y = B[t];
  if (!x || !y) { console.log(`MANQUE  ${t}: ancienne=${x?.lignes ?? "absente"} nouvelle=${y?.lignes ?? "absente"}`); ecarts++; continue; }
  if (!x.complet || !y.complet) { console.log(`INCOMPLET ${t}`); if (!y.complet) ecarts++; continue; }
  if (x.lignes !== y.lignes) { console.log(`ÉCART   ${t}: ancienne=${x.lignes} nouvelle=${y.lignes}`); ecarts++; }
}
console.log(ecarts ? `\n${ecarts} différence(s) sur ${noms.length} tables.` : `\nIdentiques : ${noms.length} tables, mêmes nombres de lignes.`);
process.exit(ecarts ? 1 : 0);
