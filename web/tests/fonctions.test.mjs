import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { describe, it } from 'node:test';
import { fileURLToPath } from 'node:url';
import { creer as creerAdmin } from '../functions/admin.mjs';
import { PAR_JOUR, creer as creerAnalyses } from '../functions/analyses.mjs';
import { creerMemoire } from '../functions/lib/memoire.mjs';

const SITE = 'https://exemple.test';
const SECRET = 'secret-de-test-local';
const demande = (chemin, corps, entetes = {}, methode = 'POST') =>
  new Request(SITE + chemin, { method: methode, headers: { 'content-type': 'application/json', origin: SITE, ...entetes }, body: methode === 'GET' ? undefined : typeof corps === 'string' ? corps : JSON.stringify(corps) });
const RESUME = { indicators: [{ name: 'Marge nette', value: 8.7, unit: '%', inputs: { revenue: 45e6 } }], failures: [{ title: 'Liquidité', severity: 'ÉLEVÉE', category: 'LIQUIDITE', score: 70 }], documents: ['plan-secret.pdf'] };
const monde = (env = {}) => {
  const store = creerMemoire();
  const temps = { t: Date.UTC(2026, 11, 26) };
  const options = { ouvrir: () => store, env: { ADMIN_PASSWORD: SECRET, ...env }, maintenant: () => temps.t };
  return { store, temps, envoyer: creerAnalyses(options), admin: creerAdmin(options) };
};

describe('réception des diagnostics', () => {
  it('ne garde que les indicateurs et les alertes', async () => {
    const { store, envoyer } = monde();
    assert.equal((await envoyer(demande('/api/analyses', RESUME))).status, 201);
    const garde = JSON.stringify([...store.donnees.values()]);
    assert.match(garde, /Marge nette/);
    assert.doesNotMatch(garde, /plan-secret|45000000|inputs/);
  });
  it('refuse une autre provenance, une provenance illisible, une autre méthode et une demande illisible', async () => {
    const { envoyer } = monde();
    assert.equal((await envoyer(demande('/api/analyses', RESUME, { origin: 'https://autre.test' }))).status, 403);
    assert.equal((await envoyer(demande('/api/analyses', RESUME, { origin: 'null' }))).status, 403);
    assert.equal((await envoyer(demande('/api/analyses', null, {}, 'GET'))).status, 405);
    assert.equal((await envoyer(demande('/api/analyses', '{'))).status, 400);
    assert.equal((await envoyer(demande('/api/analyses', {}))).status, 400);
  });
  it('refuse un envoi trop lourd, que la taille soit annoncée ou cachée', async () => {
    const { store, envoyer } = monde();
    assert.equal((await envoyer(demande('/api/analyses', RESUME, { 'content-length': '900000' }))).status, 413);
    assert.equal((await envoyer(demande('/api/analyses', 'x'.repeat(31_000)))).status, 413);
    assert.equal(store.donnees.size, 0);
  });
  it('s\'arrête au plafond du jour, puis reprend', async () => {
    const { store, temps, envoyer } = monde();
    for (let i = 0; i < PAR_JOUR; i += 1) await store.setJSON(`${temps.t - i}_x`, {});
    assert.equal((await envoyer(demande('/api/analyses', RESUME))).status, 429);
    temps.t += 2 * 86400_000;
    assert.equal((await envoyer(demande('/api/analyses', RESUME))).status, 201);
  });
  it('arrêt d\'urgence : plus rien n\'est lu ni enregistré', async () => {
    const { store, envoyer, admin } = monde({ API_EN_PAUSE: 'true' });
    assert.equal((await envoyer(demande('/api/analyses', RESUME))).status, 503);
    assert.equal((await admin(demande('/api/admin', { password: SECRET }))).status, 503);
    assert.equal(store.donnees.size, 0);
  });
});

describe('administration', () => {
  it('reste fermée sans mot de passe assez long, et refuse un mauvais mot de passe', async () => {
    assert.equal((await monde({ ADMIN_PASSWORD: 'court' }).admin(demande('/api/admin', { password: 'court' }))).status, 503);
    assert.equal((await monde({ ADMIN_PASSWORD: '' }).admin(demande('/api/admin', { password: '' }))).status, 503);
    const { admin } = monde();
    for (const password of ['', 'faux', undefined, null, 12]) assert.equal((await admin(demande('/api/admin', { password }))).status, 401);
    assert.equal((await admin(demande('/api/admin', '{'))).status, 400);
  });
  it('liste les plus récents d\'abord et supprime un seul diagnostic', async () => {
    const { temps, store, envoyer, admin } = monde();
    await envoyer(demande('/api/analyses', RESUME));
    temps.t += 1000;
    await envoyer(demande('/api/analyses', { ...RESUME, failures: [] }));
    const { total, items } = await (await admin(demande('/api/admin', { password: SECRET }))).json();
    assert.equal(total, 2);
    assert.equal(items[0].failures.length, 0);
    assert.equal((await admin(demande('/api/admin', { password: SECRET, action: 'delete', id: '../autre' }))).status, 400);
    assert.equal((await admin(demande('/api/admin', { password: SECRET, action: 'delete', id: items[0].id }))).status, 200);
    assert.deepEqual([...store.donnees.keys()], [items[1].id]);
  });
});

it('chaque fonction en ligne a une limite par visiteur, et aucune ne se relance toute seule', async () => {
  const dossier = fileURLToPath(new URL('../functions/', import.meta.url));
  for (const f of readdirSync(dossier).filter((n) => n.endsWith('.mjs'))) {
    const { config } = await import(`../functions/${f}`);
    assert.ok(config.rateLimit.windowLimit <= 10, f);
    assert.equal(config.schedule, undefined);
    assert.doesNotMatch(readFileSync(dossier + f, 'utf8'), /setInterval|setTimeout|fetch\(/, f);
  }
});
