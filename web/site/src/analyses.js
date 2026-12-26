// Les analyses restent dans ce navigateur : ce que la personne a saisi et ce qui a été trouvé, jamais le document lui-même.
const CLE = 'diagnostic-analyses';
const MAX = 30;

export function lireAnalyses() {
  try { const l = JSON.parse(localStorage.getItem(CLE)); return Array.isArray(l) ? l : []; } catch { return []; }
}
function ecrire(liste) {
  try { localStorage.setItem(CLE, JSON.stringify(liste.slice(0, MAX))); return true; } catch { return false; }
}
/** -> true si l'analyse a pu être gardée (un navigateur en mode privé peut refuser). */
export const garder = (analyse) => ecrire([analyse, ...lireAnalyses().filter((a) => a.id !== analyse.id)]);
export const oublier = (id) => ecrire(lireAnalyses().filter((a) => a.id !== id));
export function toutOublier() {
  try { localStorage.removeItem(CLE); } catch { /* rien n'était gardé */ }
  indexedDB?.deleteDatabase?.('/data'); // historique de l'ancienne version du site
}
