/** Ce qui protège les deux adresses du site : arrêt d'urgence, provenance, taille, plafond du jour. */
export const reponse = (statut, donnees = null) =>
  new Response(donnees && JSON.stringify(donnees), { status: statut, headers: { "content-type": "application/json", "cache-control": "no-store" } });

/** -> la réponse de refus, ou null si la demande peut continuer. */
export function refuser(req, { env, tailleMax }) {
  if (env.API_EN_PAUSE === "true") return reponse(503, { error: "Service en pause. Réessayez plus tard." });
  if (req.method !== "POST") return reponse(405);
  const origine = req.headers.get("origin");
  if (origine && URL.parse(origine)?.host !== new URL(req.url).host) return reponse(403);
  if (Number(req.headers.get("content-length") ?? 0) > tailleMax) return reponse(413);
  return null;
}

/** Lit la demande sans dépasser la taille permise, même si l'en-tête ment. -> texte, ou null si c'est trop gros */
export async function lireCorps(req, tailleMax) {
  const morceaux = [];
  let taille = 0;
  for await (const m of req.body ?? []) {
    taille += m.byteLength;
    if (taille > tailleMax) return null;
    morceaux.push(m);
  }
  return Buffer.concat(morceaux).toString("utf8");
}

/** Les noms commencent par l'heure en millisecondes : les cinq premiers chiffres couvrent environ 28 heures. */
export const prefixeDuJour = (maintenant) => String(maintenant).slice(0, 5);
