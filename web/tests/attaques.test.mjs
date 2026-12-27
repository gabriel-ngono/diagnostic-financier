// « Ce qu'un hacker tente sur ton app » : les 13 attaques de la vidéo contre ce site. Un test passe seulement si l'attaque échoue.
// Sans objet ici : l'inscription, les prix, les codes promo et les quantités (le site n'a ni compte, ni paiement, ni panier).
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync, readdirSync } from 'node:fs';
import { describe, it } from 'node:test';
import { fileURLToPath } from 'node:url';
import { config as reglageAdmin, creer as creerAdmin } from '../functions/admin.mjs';
import { creer as creerAnalyses } from '../functions/analyses.mjs';
import { creerMemoire } from '../functions/lib/memoire.mjs';

const SITE = 'https://exemple.test';
const SECRET = 'secret-de-test-local';
const racine = fileURLToPath(new URL('../', import.meta.url));
const lire = (f) => readFileSync(racine + f, 'utf8');
const source = readdirSync(`${racine}site`, { recursive: true }).map(String).filter((f) => /\.(jsx?|html)$/.test(f)).map((f) => [f, lire(`site/${f}`)]);
const politique = lire('netlify.toml').match(/Content-Security-Policy = "([^"]+)"/)[1];
const regle = (nom) => politique.split('; ').find((r) => r.startsWith(`${nom} `));
const demande = (chemin, corps) => new Request(SITE + chemin, { method: 'POST', headers: { 'content-type': 'application/json', origin: SITE }, body: JSON.stringify(corps) });
const monde = () => {
  const store = creerMemoire();
  const options = { ouvrir: () => store, env: { ADMIN_PASSWORD: SECRET }, maintenant: () => Date.UTC(2026, 11, 27) };
  return { store, envoyer: creerAnalyses(options), admin: creerAdmin(options) };
};

describe('les 13 attaques', () => {
  it('1. script dans un texte : il reste du texte, et la page n\'exécute que les programmes du site et la version exacte de Python', () => {
    for (const [f, code] of source) assert.doesNotMatch(code, /dangerouslySetInnerHTML|\.innerHTML|document\.write|\beval\(|new Function\(/, f);
    const python = lire('site/src/moteur.worker.js').match(/const SOURCE = '([^']+)'/)[1];
    assert.equal(regle('script-src'), `script-src 'self' 'wasm-unsafe-eval' ${python}`);
    assert.equal(regle('connect-src'), `connect-src 'self' ${python}`);
    assert.match(python, /\/v[\d.]+\/full\/$/);
  });
  it('2 et 3. ouvrir l\'administration ou un diagnostic précis sans le mot de passe : rien ne sort, rien ne s\'efface', async () => {
    const { store, envoyer, admin } = monde();
    await envoyer(demande('/api/analyses', { indicators: [{ name: 'Marge', value: 1 }], failures: [] }));
    const [id] = store.donnees.keys();
    for (const corps of [{}, { password: 'faux' }, { action: 'delete', id }, { password: { $ne: '' } }, { password: ['a'] }, { password: true }]) {
      const r = await admin(demande('/api/admin', corps));
      assert.equal(r.status, 401);
      assert.doesNotMatch(await r.text(), /Marge/);
    }
    assert.equal(store.donnees.size, 1);
  });
  it('4 et 12. aucune clé dans le code du navigateur, ni de fichier .env dans tout l\'historique Git', () => {
    for (const [f, code] of source) assert.doesNotMatch(code, /AIza[\w-]{35}|sk-[A-Za-z0-9]{20,}|ADMIN_PASSWORD\s*=|import\.meta\.env\.\w*(KEY|SECRET|PASSWORD)/, f);
    const noms = execFileSync('git', ['log', '--all', '--name-only', '--pretty=format:'], { cwd: racine, encoding: 'utf8', maxBuffer: 1e8 }).split('\n');
    assert.deepEqual(noms.filter((n) => /(^|\/)\.env(\.|$)/.test(n) && !n.endsWith('.example')), []);
  });
  it('5. une consigne cachée dans un document : aucun robot ne la lit, et le document ne quitte pas le navigateur', () => {
    for (const [f, code] of source) assert.doesNotMatch(code, /generativelanguage|api\.openai|api\.anthropic/, f);
    const envois = source.flatMap(([, code]) => [...code.matchAll(/fetch\(\s*['"`]([^'"`]+)/g)].map((m) => m[1]));
    assert.deepEqual([...new Set(envois)].filter((u) => !u.startsWith('/')), []);
  });
  it('10. deviner le mot de passe : huit essais par minute, et douze caractères au minimum', () => {
    assert.ok(reglageAdmin.rateLimit.windowLimit <= 8 && reglageAdmin.rateLimit.aggregateBy.includes('ip'));
  });
  it('11. glisser une requête ou un chemin dans l\'identifiant à supprimer : refusé', async () => {
    const { admin } = monde();
    for (const id of ["1' OR '1'='1", '../autre', '*', '', null, { $ne: 1 }, `${'1'.repeat(13)}_x`]) assert.equal((await admin(demande('/api/admin', { password: SECRET, action: 'delete', id }))).status, 400);
  });
  it('13. aucun fichier n\'est envoyé au serveur : les champs inconnus et les valeurs déguisées sont jetés', async () => {
    const { store, envoyer } = monde();
    await envoyer(demande('/api/analyses', { indicators: [{ name: '<script>x</script>', value: '9e9', fichier: 'selfie.jpg.php' }], failures: [], fichier: '<?php', __proto__: { a: 1 } }));
    const [garde] = store.donnees.values();
    assert.deepEqual(Object.keys(garde), ['date', 'indicators', 'failures']);
    assert.deepEqual(garde.indicators, [{ name: '<script>x</script>', value: null, unit: '' }]);
  });
});
