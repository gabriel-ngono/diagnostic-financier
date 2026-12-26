// Reçoit le résumé d'un diagnostic (indicateurs et alertes, jamais les fichiers ni les montants).
import { getStore } from "@netlify/blobs";
import { lireCorps, prefixeDuJour, refuser, reponse } from "./lib/garde.mjs";

const TAILLE_MAX = 30_000;
/** Au-delà, plus rien n'est enregistré avant le lendemain : le stockage ne peut pas gonfler sans fin. */
export const PAR_JOUR = 500;
const text = (v, max = 160) => String(v ?? "").slice(0, max);
const number = (v) => (typeof v === "number" && Number.isFinite(v) ? v : null);

export const creer = ({ ouvrir, env, maintenant = Date.now }) => async (req) => {
  const refus = refuser(req, { env, tailleMax: TAILLE_MAX });
  if (refus) return refus;
  const brut = await lireCorps(req, TAILLE_MAX);
  if (brut === null) return reponse(413);
  let body;
  try { body = JSON.parse(brut); } catch { return reponse(400); }
  if (!Array.isArray(body?.indicators) || !Array.isArray(body?.failures)) return reponse(400);

  const store = ouvrir();
  const t = maintenant();
  if ((await store.list({ prefix: prefixeDuJour(t) })).blobs.length >= PAR_JOUR) return reponse(429);
  // On ne recopie que les champs attendus.
  await store.setJSON(`${t}_${crypto.randomUUID()}`, {
    date: new Date(t).toISOString(),
    indicators: body.indicators.slice(0, 60).map((i) => ({ name: text(i?.name), value: number(i?.value), unit: text(i?.unit, 20) })),
    failures: body.failures.slice(0, 60).map((f) => ({
      title: text(f?.title), severity: text(f?.severity, 20), category: text(f?.category, 60), score: number(f?.score),
    })),
  });
  return reponse(201);
};

export default creer({ ouvrir: () => getStore("analyses"), env: process.env });

export const config = {
  path: "/api/analyses",
  rateLimit: { windowSize: 60, windowLimit: 10, aggregateBy: ["ip", "domain"] },
};
