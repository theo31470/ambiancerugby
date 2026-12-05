// Sauvegarde de secours par l'API Supabase (sans le mot de passe de la base).
// Lit toutes les tables publiques (par pages de 1000 lignes, avec reprises) et les comptes utilisateurs.
// Écrit un dossier horodaté dans /sauv : une ligne JSON par enregistrement. Ne modifie rien dans la base.
// Lancement : voir deploy/mettre-a-jour.sh ou la commande donnée par Claude (docker run … node:22-alpine).
import { mkdirSync, createWriteStream, writeFileSync } from "node:fs";

const URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
const KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
if (!URL || !KEY) { console.error("NEXT_PUBLIC_SUPABASE_URL ou SUPABASE_SERVICE_ROLE_KEY manquant"); process.exit(1); }

const jour = new Date().toISOString().slice(0, 16).replace(/[:T]/g, "-");
const dossier = `/sauv/${process.env.SAUV_NOM ?? "api"}-${jour}`;
mkdirSync(dossier, { recursive: true });
const H = { apikey: KEY, authorization: `Bearer ${KEY}` };
const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

async function get(url, extra = {}, essais = 8) {
  for (let i = 1; i <= essais; i++) {
    try {
      const r = await fetch(url, { headers: { ...H, ...extra }, signal: AbortSignal.timeout(60_000) });
      if (r.ok || r.status === 206) return r;
      if (r.status === 404 || r.status === 400) return r;
      console.log(`  HTTP ${r.status}, nouvel essai ${i}/${essais}`);
    } catch (e) { console.log(`  ${e.name}, nouvel essai ${i}/${essais}`); }
    await attendre(Math.min(30_000, 2000 * i));
  }
  return null;
}

// liste des tables exposées par l'API
const r0 = await get(`${URL}/rest/v1/`, { accept: "application/openapi+json" });
if (!r0 || !r0.ok) { console.error("Impossible de lire la liste des tables (base trop lente ?). Réessayer plus tard."); process.exit(2); }
const api = await r0.json();
const tables = Object.keys(api.paths ?? {}).filter((p) => p !== "/" && !p.startsWith("/rpc/")).map((p) => p.slice(1)).sort();
console.log(`${tables.length} tables à sauvegarder`);

const bilan = {};
for (const t of tables) {
  const f = createWriteStream(`${dossier}/${t}.jsonl`);
  let debut = 0, total = 0, ok = true;
  for (;;) {
    const r = await get(`${URL}/rest/v1/${t}?select=*`, { range: `${debut}-${debut + 999}`, "range-unit": "items" });
    if (!r || !r.ok) { ok = false; break; }
    const lignes = await r.json();
    for (const l of lignes) f.write(JSON.stringify(l) + "\n");
    total += lignes.length;
    if (lignes.length < 1000) break;
    debut += 1000;
  }
  f.end();
  bilan[t] = { lignes: total, complet: ok };
  console.log(`${ok ? "OK " : "KO "} ${t}: ${total} lignes`);
}

// comptes utilisateurs (Auth)
{
  const f = createWriteStream(`${dossier}/_auth_users.jsonl`);
  let page = 1, total = 0, ok = true;
  for (;;) {
    const r = await get(`${URL}/auth/v1/admin/users?page=${page}&per_page=200`);
    if (!r || !r.ok) { ok = false; break; }
    const j = await r.json();
    const us = j.users ?? [];
    for (const u of us) f.write(JSON.stringify(u) + "\n");
    total += us.length;
    if (us.length < 200) break;
    page++;
  }
  f.end();
  bilan._auth_users = { lignes: total, complet: ok };
  console.log(`${ok ? "OK " : "KO "} comptes utilisateurs: ${total}`);
}

writeFileSync(`${dossier}/_bilan.json`, JSON.stringify(bilan, null, 2));
const ko = Object.entries(bilan).filter(([, v]) => !v.complet).map(([k]) => k);
console.log(ko.length ? `\nINCOMPLET : ${ko.join(", ")} (relancer plus tard)` : "\nSauvegarde complète.");
console.log(`Dossier : ${dossier}`);
