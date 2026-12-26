// Liste et suppression des diagnostics, protégées par la variable ADMIN_PASSWORD.
import { createHash, timingSafeEqual } from "node:crypto";
import { getStore } from "@netlify/blobs";
import { lireCorps, refuser, reponse } from "./lib/garde.mjs";

const TAILLE_MAX = 2000;
const hash = (s) => createHash("sha256").update(s).digest();

export const creer = ({ ouvrir, env }) => async (req) => {
  const refus = refuser(req, { env, tailleMax: TAILLE_MAX });
  if (refus) return refus;
  const attendu = env.ADMIN_PASSWORD || "";
  if (attendu.length < 12) {
    return reponse(503, { error: "Accès non configuré : définissez ADMIN_PASSWORD (12 caractères minimum) dans Netlify, puis republiez le site." });
  }
  let body;
  try { body = JSON.parse(await lireCorps(req, TAILLE_MAX)); } catch { return reponse(400, { error: "Demande illisible." }); }
  if (!timingSafeEqual(hash(String(body?.password ?? "")), hash(attendu))) return reponse(401, { error: "Mot de passe incorrect." });

  const store = ouvrir();
  if (body.action === "delete") {
    if (!/^\d{13}_[0-9a-f-]{36}$/.test(String(body.id))) return reponse(400, { error: "Diagnostic inconnu." });
    await store.delete(body.id);
    return reponse(200, { ok: true });
  }
  // Les noms commencent par l'heure : les plus récents d'abord.
  const noms = (await store.list()).blobs.map((b) => b.key).sort().reverse();
  const items = await Promise.all(noms.slice(0, 200).map(async (id) => ({ id, ...(await store.get(id, { type: "json" })) })));
  return reponse(200, { total: noms.length, items });
};

export default creer({ ouvrir: () => getStore({ name: "analyses", consistency: "strong" }), env: process.env });

export const config = {
  path: "/api/admin",
  rateLimit: { windowSize: 60, windowLimit: 8, aggregateBy: ["ip", "domain"] },
};
